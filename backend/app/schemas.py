from pydantic import BaseModel
from datetime import datetime


class SessionCreate(BaseModel):
    session_type: str
    duration_minutes: int
    completed: bool = True


class SessionResponse(BaseModel):
    id: int
    session_type: str
    duration_minutes: int
    completed: bool
    created_at: datetime

    class Config:
        from_attributes = True