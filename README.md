# SmartSummarizer – Backend
## Overview
SmartSummarizer Backend is a cloud-deployed, API-first AI service responsible for ingesting multimodal inputs, running them through modular AI pipelines, and returning structured summaries optimized for frontend consumption.

The backend is designed to mirror **real-world AI SaaS architecture** — modular, extensible, and frontend-agnostic.

---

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

## Demo

A walkthrough video demonstrating backend-driven functionality is available here:

▶️ https://www.linkedin.com/posts/adithya-a-r-663267261_built-smartsummarizer-an-ai-powered-saas-style-activity-7421509421865938944-UDGe?utm_source=share&utm_medium=member_desktop&rcm=ACoAAEBJwOsB6o0cB9UayqsIL-mjUvFnUsCY4wQ

---

## Future Enhancements

- Authentication and access control
- Request-level rate limiting
- Persistent storage for summaries
- Background job handling for long-running tasks

