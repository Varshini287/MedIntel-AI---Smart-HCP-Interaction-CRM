import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum, ARRAY, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from .database import Base
import enum


class ChannelEnum(str, enum.Enum):
    form = "form"
    chat = "chat"


class SentimentEnum(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class FollowupStatusEnum(str, enum.Enum):
    pending = "pending"
    done = "done"


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    specialty = Column(String)
    hospital_affiliation = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    interactions = relationship("Interaction", back_populates="hcp")


class Rep(Base):
    __tablename__ = "reps"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    email = Column(String, unique=True)

    interactions = relationship("Interaction", back_populates="rep")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hcp_id = Column(UUID(as_uuid=True), ForeignKey("hcps.id"), nullable=False)
    rep_id = Column(UUID(as_uuid=True), ForeignKey("reps.id"), nullable=True)
    interaction_date = Column(DateTime(timezone=True), server_default=func.now())
    channel = Column(Enum(ChannelEnum), default=ChannelEnum.form)
    topic = Column(String)
    summary = Column(Text)
    sentiment = Column(Enum(SentimentEnum), default=SentimentEnum.neutral)
    samples_given = Column(ARRAY(String), default=list)
    raw_input = Column(Text, nullable=True)
    compliance_flag = Column(String, default="clean")  # "clean" or "review"
    compliance_reason = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    hcp = relationship("HCP", back_populates="interactions")
    rep = relationship("Rep", back_populates="interactions")
    followups = relationship("Followup", back_populates="interaction")


class Followup(Base):
    __tablename__ = "followups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    interaction_id = Column(UUID(as_uuid=True), ForeignKey("interactions.id"), nullable=False)
    due_date = Column(DateTime(timezone=True))
    description = Column(Text)
    status = Column(Enum(FollowupStatusEnum), default=FollowupStatusEnum.pending)

    interaction = relationship("Interaction", back_populates="followups")