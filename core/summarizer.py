"""
SmartSummarizer – Production Summarization Core (OpenAI)
Author: Adithya A R
"""

import re
import os
from dataclasses import dataclass
from dotenv import load_dotenv
from openai import OpenAI

# ---- Load .env ----
BASE_DIR = os.path.dirname(__file__)
load_dotenv(os.path.join(BASE_DIR, "..", ".env"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

MAX_INPUT_CHARS = 25_000
MAX_OUTPUT_TOKENS = 700

client = OpenAI(api_key=OPENAI_API_KEY)

@dataclass
class SummaryResult:
    summary: str
    truncated: bool


def _clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\[.*?\]", "", text)
    return text.strip()


def summarize_document(
    text: str,
    api_key: str = None,
    model: str = None,
    force_llm: bool = False
) -> SummaryResult:

    if not OPENAI_API_KEY:
        return SummaryResult(
            summary="AI summarization unavailable: API key missing.",
            truncated=False
        )

    text = _clean_text(text)
    truncated = False

    if len(text) > MAX_INPUT_CHARS:
        text = text[:MAX_INPUT_CHARS]
        truncated = True

    prompt = f"""
Summarize the following content.

Instructions:
- Write 5–7 clear sentences as a paragraph
- Then list 3–5 key bullet points
- Focus on meaning and ideas
- Ignore repetition, timestamps, greetings
- Do NOT quote verbatim
- No titles, emojis, or metadata

Content:
{text}
"""

    try:
        response = client.chat.completions.create(
            model=model or OPENAI_MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=MAX_OUTPUT_TOKENS,
            temperature=0.3,
        )

        summary_text = response.choices[0].message.content.strip()

        if not summary_text:
            summary_text = "Failed to generate summary. Empty response."

        return SummaryResult(summary=summary_text, truncated=truncated)

    except Exception as e:
        return SummaryResult(
            summary=f"Failed to generate summary. OpenAI error: {e}",
            truncated=truncated
        )
