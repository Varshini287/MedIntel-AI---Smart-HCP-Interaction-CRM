import uuid
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class InteractionCreate(BaseModel):
    hcp_name: str
    topic: str
    summary: str
    sentiment: Optional[str] = "neutral"
    samples_given: Optional[List[str]] = []
    channel: Optional[str] = "form"


class InteractionUpdate(BaseModel):
    topic: Optional[str] = None
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    samples_given: Optional[List[str]] = None


class InteractionOut(BaseModel):
    id: uuid.UUID
    hcp_id: uuid.UUID
    topic: Optional[str]
    summary: Optional[str]
    sentiment: Optional[str]
    samples_given: Optional[List[str]]
    channel: Optional[str]
    compliance_flag: Optional[str]
    interaction_date: datetime

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    message: str
    rep_id: Optional[str] = None