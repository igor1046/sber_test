from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class Note(BaseModel):
    """Контракт объекта заметки в успешных ответах Notes API."""

    model_config = ConfigDict(extra="ignore")

    id: str
    title: str
    description: str
    category: Literal["Home", "Work", "Personal"]
    completed: bool
    created_at: datetime
    updated_at: datetime
    user_id: str


class NoteResponse(BaseModel):
    """Контракт успешного ответа API с одной заметкой."""

    model_config = ConfigDict(extra="ignore")

    success: bool
    status: int
    message: str
    data: Note
