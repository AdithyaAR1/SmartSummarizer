import os
from openai import OpenAI

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not set")

client = OpenAI(api_key=OPENAI_API_KEY)


def summarize_document(text: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional document summarizer."},
            {"role": "user", "content": f"Summarize this document clearly:\n\n{text}"}
        ],
        temperature=0.3,
        timeout=30
    )

    return response.choices[0].message.content
