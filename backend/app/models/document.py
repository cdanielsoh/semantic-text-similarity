from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Document(BaseModel):
    id: str
    filename: str
    file_path: str
    text_content: Optional[str] = None
    upload_time: datetime
    file_size: int

class DocumentUpload(BaseModel):
    filename: str