from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str

class Note(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(index=True)
    original_filename: str
    raw_text: str
    summary: Optional[str] = None
    questions: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
