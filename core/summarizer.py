import os
import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
import asyncio

# ---------- APP SETUP ----------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- OPENAI CLIENT ----------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not found in environment variables")

client = OpenAI(api_key=OPENAI_API_KEY)

# ---------- IN-MEMORY STORAGE (TEMP) ----------
documents = {}

# ---------- ROUTES ----------
@app.get("/")
def root():
    return {"status": "SmartSummarizer backend running"}

@app.post("/upload")
async def upload_file(user_id: str, file: UploadFile = File(...)):
    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    document_id = str(uuid.uuid4())
    documents[document_id] = content.decode("utf-8", errors="ignore")

    return {
        "document_id": document_id,
        "message": "File uploaded successfully"
    }

@app.post("/summarize")
async def summarize(user_id: str, document_id: str):
    if document_id not in documents:
        raise HTTPException(status_code=404, detail="Document not found")

    text = documents[document_id][:12000]  # safety cap

    try:
        # Timeout protection for Render
        response = await asyncio.to_thread(
            lambda: client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional document summarizer."
                    },
                    {
                        "role": "user",
                        "content": f"Summarize the following document clearly:\n\n{text}"
                    }
                ],
                temperature=0.3,
                timeout=30
            )
        )

        summary = response.choices[0].message.content

        return {
            "summary": summary
        }

    except Exception as e:
        print("OPENAI ERROR >>>", repr(e))
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate summary. OpenAI error: {str(e)}"
        )
