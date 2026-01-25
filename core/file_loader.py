"""
SmartSummarizer – Universal File Loader
Author: Adithya A R
"""

from pathlib import Path
import pandas as pd
import fitz  # PyMuPDF
from PIL import Image
from bs4 import BeautifulSoup
from docx import Document

class FileLoaderError(Exception):
    """Custom exception for file loading issues."""
    pass

def load_file(file_path: str) -> str:
    path = Path(file_path)
    if not path.exists():
        raise FileLoaderError(f"File not found: {file_path}")

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _load_pdf(path)
    elif suffix in [".txt", ".md"]:
        return _load_text(path)
    elif suffix in [".csv", ".xls", ".xlsx"]:
        return _load_spreadsheet(path)
    elif suffix == ".docx":
        return _load_docx(path)
    elif suffix in [".html", ".htm"]:
        return _load_html(path)
    elif suffix in [".png", ".jpg", ".jpeg"]:
        return _load_image_stub(path)
    elif suffix in [".wav", ".mp3"]:
        return _load_audio_stub(path)
    elif suffix == ".mp4":
        return _load_video_stub(path)
    else:
        raise FileLoaderError(f"Unsupported file type: {suffix}")

def _load_pdf(path: Path) -> str:
    text_chunks = []
    with fitz.open(path) as pdf:
        for page_num, page in enumerate(pdf, start=1):
            page_text = page.get_text()
            if page_text.strip():
                text_chunks.append(f"\n--- Page {page_num} ---\n{page_text}")
    return "\n".join(text_chunks) if text_chunks else "[PDF detected, but no extractable text found.]"

def _load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")

def _load_spreadsheet(path: Path) -> str:
    try:
        if path.suffix == ".csv":
            df = pd.read_csv(path)
            file_type = "CSV"
        else:
            df = pd.read_excel(path, engine="openpyxl")
            file_type = "Excel"
    except Exception as e:
        raise FileLoaderError(f"Spreadsheet error: {e}")
    return "\n".join([
        f"{file_type} File Summary:",
        "",
        "Columns:",
        ", ".join(df.columns),
        "",
        "First 5 rows:",
        df.head().to_string(index=False)
    ])

def _load_docx(path: Path) -> str:
    doc = Document(path)
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs) if paragraphs else "[DOCX detected, but no readable text found.]"

def _load_html(path: Path) -> str:
    html = path.read_text(encoding="utf-8", errors="ignore")
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    lines = [line.strip() for line in soup.get_text(separator="\n").splitlines() if line.strip()]
    return "\n".join(lines)

def _load_image_stub(path: Path) -> str:
    with Image.open(path) as img:
        img.verify()
    return "[Image detected. OCR will be applied later.]"

def _load_audio_stub(path: Path) -> str:
    return "[Audio detected. Transcription will be applied later.]"

def _load_video_stub(path: Path) -> str:
    return "[Video detected. Audio extraction + transcription will be applied later.]"
