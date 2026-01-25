from pydantic import BaseModel
from typing import Optional

class UploadRequest(BaseModel):
    user_id: str
    file_name: str
    file_content: bytes  # Raw file bytes

class SummaryResponse(BaseModel):
    document_id: str
    summary: str
    truncated: bool
