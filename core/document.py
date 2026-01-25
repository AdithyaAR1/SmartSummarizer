import uuid
from dataclasses import dataclass

@dataclass
class Document:
    id: str
    filename: str
    text: str
    char_count: int

    @classmethod
    def from_text(cls, filename: str, text: str):
        clean_text = text.strip()
        return cls(
            id=str(uuid.uuid4()),
            filename=filename,
            text=clean_text,
            char_count=len(clean_text)
        )
