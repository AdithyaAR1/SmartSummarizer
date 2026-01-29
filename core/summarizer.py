"""
SmartSummarizer – Production Summarization Core (OpenAI)
Author: Adithya A R
"""

import re
import os
from dataclasses import dataclass
from openai import OpenAI

# ------------------ Config ------------------

MAX_INPUT_CHARS = 25_000
MAX_OUTPUT_TOKENS = 700


# ------------------ Types ------------------

@dataclass
class SummaryResult:
    summary: str
    truncated: bool


# ------------------ Helpers ------------------

def _clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\[.*?\]", "", text)
    return text.strip()


# ------------------ Core Logic ------------------

def summarize_document(
    text: str,
    model: str,
    force_llm: bool = False
) -> SummaryResult:
    """
    Summarize extracted document text using OpenAI.
    """

    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return SummaryResult(
            summary="AI summarization unavailable: API key missing.",
            truncated=False
        )

    client = OpenAI(api_key=api_key)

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
            model=model,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=MAX_OUTPUT_TOKENS,
            temperature=0.3,
        )

        summary_text = response.choices[0].message.content.strip()

        if not summary_text:
            summary_text = "Failed to generate summary. Empty response."

        return SummaryResult(
            summary=summary_text,
            truncated=truncated
        )

    except Exception as e:
        print("OPENAI ERROR >>>", repr(e))
        return SummaryResult(
            summary=f"Failed to generate summary. OpenAI error: {e}",
            truncated=truncated
        )
