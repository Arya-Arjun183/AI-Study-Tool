from pydantic import BaseModel
from typing import List, Optional

class Token(BaseModel):
    access_token: str
    token_type: str

class StudyPackOut(BaseModel):
    id: int
    summary: Optional[str]
    questions: Optional[List[str]]

class NoteCreate(BaseModel):
    filename: str
