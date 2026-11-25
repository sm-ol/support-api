from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Literal

class TicketCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=2000)

class TicketRead(BaseModel):
    id: int
    title: str
    description: str
    status: str
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TicketStatusUpdate(BaseModel):
    status: Literal["new", "in_progress", "done"]