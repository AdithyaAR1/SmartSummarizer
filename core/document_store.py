import uuid

# In-memory store (v1)
# Replace with DB / Redis in production scale
DOCUMENT_STORE = {}

def create_document(user_id: str, filename: str, text: str) -> str:
    document_id = str(uuid.uuid4())

    DOCUMENT_STORE[document_id] = {
        "document_id": document_id,
        "user_id": user_id,
        "filename": filename,
        "text": text,
        "chars": len(text),
    }

    return document_id


def get_document(document_id: str):
    return DOCUMENT_STORE.get(document_id)
