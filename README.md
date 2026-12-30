# SmartSummarizer

SmartSummarizer turns documents, scans, audio and video into concise summaries. This repository holds the whole project: a FastAPI backend and a Next.js web app.

▶️ [Watch the demo](https://www.linkedin.com/posts/adithya-a-r-663267261_built-smartsummarizer-an-ai-powered-saas-style-activity-7421509421865938944-UDGe)

| Part | Folder | Built with | Hosted on |
|---|---|---|---|
| Backend API | repository root | Python, FastAPI, OpenAI, Tesseract OCR, Faster-Whisper, SQLite | Render |
| Web app | [`frontend/`](frontend) | TypeScript, React, Next.js, Tailwind CSS | Vercel |

## How it works

1. The web app sends a file to `POST /upload`.
2. The backend detects the file type and extracts the text. Scanned pages and images go through OCR, and audio and video through speech-to-text.
3. The text is saved, and the API returns a document ID.
4. The web app calls `POST /summarize`, which sends the text to a language model and returns a summary.

Main code: [`main.py`](main.py) (API), [`core/extractor.py`](core/extractor.py) (text extraction), [`core/summarizer.py`](core/summarizer.py) (summaries), [`frontend/app/components/FileUpload.tsx`](frontend/app/components/FileUpload.tsx) (upload screen).

## Privacy and limits

- Each browser gets a random ID, so visitors cannot list or open each other's files. There are no accounts.
- Files can be up to 25 MB, and the first 20,000 characters are summarized.
- Each visitor can process 200,000 characters a day, and the whole demo 1,000,000.
- API keys are read from the server's environment and are never in this repository.

## Run it locally

**Backend.** Tesseract must be installed on your computer.

```bash
pip install -r requirements.txt
export OPENAI_API_KEY=your-key      # or put it in a .env file
uvicorn main:app --reload
```

**Web app**, in a second terminal:

```bash
cd frontend
npm install
echo "NEXT_PUBLIC_API_BASE=http://localhost:8000" > .env.local
npm run dev
```

Open http://localhost:3000.

---

# Backend details

## Core Responsibilities

- Accept and validate multimodal inputs
- Detect input modality and route to appropriate processing pipelines
- Perform OCR, speech-to-text, and text normalization
- Generate structured summaries using LLMs
- Expose clean, consistent REST APIs for frontend integration

---

## Supported Inputs

- **Documents & Text:** PDF, DOCX, TXT, PPTX, XLSX, HTML, EPUB  
- **Images (OCR):** PNG, JPG/JPEG, TIFF, BMP  
- **Audio:** MP3, WAV, M4A  
- **Video:** MP4 (audio extraction + summarization)

---

## Architecture Overview

The backend follows a layered, API-driven architecture:

1. **Ingestion Layer**
   - Detects input type
   - Validates file format and size
   - Normalizes request payloads
     
2. **Pre-processing Layer**
   - OCR for image inputs
   - Speech-to-text for audio and video
   - Text normalization for document formats

3. **Summarization Layer**
   - Prompt-driven LLM summarization
   - Token-aware handling of long inputs
   - Structured output generation
     
4. **API Response Layer**
   - Returns clean JSON responses
   - Optimized for frontend rendering and UX

Each layer is intentionally decoupled, allowing independent scaling or replacement.

---

## Deployment Status

- **Deployment:** Fully deployed and operational
- **Platform:** Render
- **Access:** Public backend API

The backend is independently testable via API calls and actively powers the deployed frontend.

---

## Tech Stack

- Python
- FastAPI
- LLM APIs
- OCR & Speech Processing Libraries
- Environment-based configuration (no hardcoded secrets)

---

## Design Principles

- API-first architecture
- Modular AI pipelines
- Cost-aware inference handling
- Clear separation of concerns
- Production-oriented deployment mindset

---

## Future Enhancements

- Authentication and access control
- Request-level rate limiting
- Persistent storage for summaries
- Background job handling for long-running tasks

