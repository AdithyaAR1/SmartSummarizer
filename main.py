import os
import uuid
from fastapi import FastAPI, UploadFile, File, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# ---- Load .env ----
BASE_DIR = os.path.dirname(__file__)
load_dotenv(os.path.join(BASE_DIR, ".env"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not found! Check your .env file")

# ---- Import project modules ----
from core.extractor import extract_text
from core.summarizer import summarize_document
from core.usage_limiter import check_and_consume_usage
from db.models import init_db
from storage.document_store import save_document, get_document, list_documents

# ---- Thread safety ----
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

# ---- FastAPI ----
app = FastAPI(title="SmartSummarizer – Universal Backend (OpenAI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://smart-summarizer-frontend.vercel.app",
        "https://smart-summarizer-frontend-ujco.vercel.app",
        "https://smart-summarizer-frontend-5lxj.vercel.app",
        "https://smart-summarizer-frontend-gtj3.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.on_event("startup")
def startup():
    init_db()
    print("Backend started successfully!")
    print("OpenAI key loaded:", bool(OPENAI_API_KEY))
    print("OpenAI model locked to:", OPENAI_MODEL)

@app.get("/")
def root():
    return {"status": "SmartSummarizer backend running (OpenAI)"}

@app.post("/upload")
async def upload_file(user_id: str = Query(...), file: UploadFile = File(...)):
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

    return {"document_id": document_id, "filename": file.filename}

@app.post("/summarize")
async def summarize(user_id: str = Query(...), document_id: str = Query(...)):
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

@app.get("/history")
def document_history(user_id: str = Query(...)):
    return {
        "user_id": user_id,
        "documents": list_documents(user_id)
    }
