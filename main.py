import os
import uuid
from fastapi import FastAPI, UploadFile, File, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# --------------------------------------------------
# Load environment variables (local only; Render ignores .env)
# --------------------------------------------------

BASE_DIR = os.path.dirname(__file__)
load_dotenv(os.path.join(BASE_DIR, ".env"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")  # safer default
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not found!")

# --------------------------------------------------
# Import project modules
# --------------------------------------------------

from core.extractor import extract_text
from core.summarizer import summarize_document
from core.usage_limiter import check_and_consume_usage
from db.models import init_db
from storage.document_store import save_document, get_document, list_documents

# --------------------------------------------------
# Thread safety (important for Render / HF / BLAS)
# --------------------------------------------------

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# --------------------------------------------------
# FastAPI app
# --------------------------------------------------

app = FastAPI(title="SmartSummarizer – Universal Backend (OpenAI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TEMP: restrict later to Vercel domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Startup
# --------------------------------------------------

@app.on_event("startup")
def startup():
    init_db()
    print("Backend started successfully")
    print("OpenAI key loaded:", bool(OPENAI_API_KEY))
    print("OpenAI model:", OPENAI_MODEL)
    print("OpenAI base URL:", OPENAI_BASE_URL)

# --------------------------------------------------
# Health checks
# --------------------------------------------------

@app.get("/")
def root():
    return {"status": "SmartSummarizer backend running"}

@app.get("/health/openai")
def openai_health():
    """
    Verifies outbound connectivity to OpenAI from Render.
    """
    try:
        from openai import OpenAI
        client = OpenAI(
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL
        )
        client.models.list()
        return {"openai": "reachable"}
    except Exception as e:
        return {"openai": "unreachable", "error": str(e)}

# --------------------------------------------------
# Upload endpoint
# --------------------------------------------------

@app.post("/upload")
async def upload_file(
    user_id: str = Query(...),
    file: UploadFile = File(...)
):
    text = await extract_text(file)

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable content")

    check_and_consume_usage(user_id, len(text))

    document_id = str(uuid.uuid4())

    save_document(
        document_id=document_id,
        user_id=user_id,
        filename=file.filename,
        text=text
    )

    return {
        "document_id": document_id,
        "filename": file.filename
    }

# --------------------------------------------------
# Summarization endpoint
# --------------------------------------------------

@app.post("/summarize")
async def summarize(
    user_id: str = Query(...),
    document_id: str = Query(...)
):
    doc = get_document(document_id, user_id)

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    text = doc["text"]
    filename = doc["filename"].lower()

    force_llm = filename.endswith((".mp3", ".mp4", ".wav", ".m4a"))

    check_and_consume_usage(user_id, min(len(text), 25_000))

    result = summarize_document(
        text=text,
        model=OPENAI_MODEL,
        force_llm=force_llm
    )

    return {
        "document_id": document_id,
        "summary": result.summary,
        "truncated": result.truncated
    }

# --------------------------------------------------
# History
# --------------------------------------------------

@app.get("/history")
def document_history(user_id: str = Query(...)):
    return {
        "user_id": user_id,
        "documents": list_documents(user_id)
    }
