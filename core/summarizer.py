import os
from dataclasses import dataclass
from openai import OpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set")

client = OpenAI(api_key=OPENAI_API_KEY)


@dataclass
class SummaryResult:
    summary: str
    truncated: bool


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
                "content": "You are a professional document summarization assistant."
            },
            {
                "role": "user",
                "content": f"Summarize the following document clearly and concisely:\n\n{text}"
            }
        ],
        temperature=0.3,
        timeout=30
    )

    summary_text = response.choices[0].message.content

    return SummaryResult(
        summary=summary_text,
        truncated=truncated
    )
