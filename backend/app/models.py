from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class Receipt(BaseModel):
    filename: str
    text: str
    extracted_date: Optional[str] = None
    extracted_total: Optional[str] = None
    processed_at: datetime = Field(default_factory=datetime.utcnow)

