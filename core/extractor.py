import io
import os
import tempfile
from pathlib import Path
from fastapi import UploadFile, HTTPException

# ---- OpenMP / MKL safety (Windows + Conda + ML stack) ----
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

# ------------------- Text & Docs -------------------
import pdfplumber
import pytesseract
from PIL import Image, ImageSequence
from ebooklib import epub, ITEM_DOCUMENT
from openpyxl import load_workbook
import docx
import pptx
from bs4 import BeautifulSoup

# ------------------- Media -------------------
from moviepy.video.io.VideoFileClip import VideoFileClip
from faster_whisper import WhisperModel

# ------------------- Optional HEIC / HEIF -------------------
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
    HEIF_SUPPORTED = True
except Exception:
    HEIF_SUPPORTED = False


# =================== Whisper ===================
WHISPER_MODEL = WhisperModel(
    "base",
    device="cpu",
    compute_type="float32"
)


# =================== OCR ===================
def ocr_image(image: Image.Image) -> str:
    image = image.convert("L")  # grayscale
    return pytesseract.image_to_string(image, lang="eng")


# =================== PDF ===================
def extract_pdf(contents: bytes) -> str:
    text = []

    with pdfplumber.open(io.BytesIO(contents)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text and page_text.strip():
                text.append(page_text)
                continue

            # OCR fallback (scanned PDFs)
            try:
                image = page.to_image(resolution=300).original
                ocr_text = ocr_image(image)
                if ocr_text.strip():
                    text.append(ocr_text)
            except Exception:
                pass

    return "\n".join(text)


# =================== MAIN EXTRACTOR ===================
async def extract_text(file: UploadFile) -> str:
    if not file.filename:
        raise HTTPException(400, "Missing filename")

    ext = Path(file.filename).suffix.lower()
    contents = await file.read()

    # ---------- TEXT ----------
    if ext in [".txt", ".md", ".csv", ".json", ".xml", ".html", ".rtf", ".tex"]:
        return contents.decode("utf-8", errors="ignore")

    # ---------- PDF ----------
    if ext == ".pdf":
        return extract_pdf(contents)

    # ---------- DOCX ----------
    if ext == ".docx":
        doc = docx.Document(io.BytesIO(contents))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())

    # ---------- XLSX ----------
    if ext == ".xlsx":
        wb = load_workbook(io.BytesIO(contents), data_only=True)
        lines = []
        for sheet in wb.worksheets:
            for row in sheet.iter_rows(values_only=True):
                row_text = [str(c) for c in row if c is not None]
                if row_text:
                    lines.append(", ".join(row_text))
        return "\n".join(lines)

    # ---------- PPTX ----------
    if ext == ".pptx":
        prs = pptx.Presentation(io.BytesIO(contents))
        lines = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    lines.append(shape.text)
        return "\n".join(lines)

    # ---------- EPUB (HTML → CLEAN TEXT) ----------
    if ext == ".epub":
        book = epub.read_epub(io.BytesIO(contents))
        sections = []

        for item in book.get_items():
            if item.get_type() == ITEM_DOCUMENT:
                html = item.get_content().decode("utf-8", errors="ignore")
                soup = BeautifulSoup(html, "lxml")

                # Remove scripts/styles
                for tag in soup(["script", "style", "noscript"]):
                    tag.decompose()

                text = soup.get_text(separator="\n")
                cleaned = [
                    line.strip()
                    for line in text.splitlines()
                    if line.strip()
                ]

                if cleaned:
                    sections.append("\n".join(cleaned))

        return "\n\n".join(sections)

    # ---------- IMAGES ----------
    if ext in [".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".webp", ".gif", ".heic", ".heif"]:
        if ext in [".heic", ".heif"] and not HEIF_SUPPORTED:
            raise HTTPException(400, "HEIC/HEIF support not installed")

        image = Image.open(io.BytesIO(contents))

        # GIF → first frame only
        if ext == ".gif":
            image = next(ImageSequence.Iterator(image))

        return ocr_image(image)

    # ---------- AUDIO ----------
    if ext in [".mp3", ".wav", ".m4a", ".flac", ".ogg"]:
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(contents)
            tmp_path = tmp.name

        try:
            segments, _ = WHISPER_MODEL.transcribe(tmp_path)
            return " ".join(seg.text for seg in segments)
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass

    # ---------- VIDEO ----------
    if ext in [".mp4", ".mov", ".avi", ".mkv", ".webm"]:
        video_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
        audio_tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")

        try:
            video_tmp.write(contents)
            video_tmp.close()

            clip = VideoFileClip(video_tmp.name)

            if clip.audio is None:
                raise HTTPException(400, "Video contains no audio track")

            if clip.duration > 600:
                raise HTTPException(400, "Video too long (max 10 minutes)")

            clip.audio.write_audiofile(audio_tmp.name, logger=None)
            clip.audio.close()
            clip.close()

            segments, _ = WHISPER_MODEL.transcribe(audio_tmp.name)
            text = " ".join(seg.text for seg in segments).strip()

            if not text:
                raise HTTPException(400, "Audio present but no speech detected")

            return text

        finally:
            for f in [video_tmp.name, audio_tmp.name]:
                try:
                    os.remove(f)
                except Exception:
                    pass

    # ---------- UNSUPPORTED ----------
    raise HTTPException(400, f"Unsupported file type: {ext}")
