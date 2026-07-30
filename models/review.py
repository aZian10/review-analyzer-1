from pydantic import BaseModel, Field
from typing import Optional

class Review(BaseModel):
    source_file: str
    original_text: str
    translated_text: Optional[str] = None
    original_tokens: int = 0
    translated_tokens: int = 0
    token_savings: int = 0