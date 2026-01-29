import os
from dataclasses import dataclass

import markdown
from openai import OpenAI

# ---- OpenAI setup ----
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set")

client = OpenAI(api_key=OPENAI_API_KEY)


# ---- Data model ----
@dataclass
class SummaryResult:
    summary: str
    truncated: bool


# ---- Main summarizer ----
def summarize_document(
    text: str,
    model: str,
    force_llm: bool = False
) -> SummaryResult:

    # Safety truncate (important for production)
    max_chars = 20_000
    truncated = len(text) > max_chars
    if truncated:
        text = text[:max_chars]

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a professional document summarization assistant. "
                    "Use clear headings, bullet points where appropriate, "
                    "and structured formatting."
                )
            },
            {
                "role": "user",
                "content": f"Summarize the following document clearly and concisely:\n\n{text}"
            }
        ],
        temperature=0.3,
        timeout=30
    )

    # Raw markdown text from LLM
    raw_text = response.choices[0].message.content

    # Convert markdown (**bold**, lists, etc.) → clean HTML
    summary_html = markdown.markdown(raw_text)

    return SummaryResult(
        summary=summary_html,
        truncated=truncated
    )
