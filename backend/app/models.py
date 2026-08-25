import datetime as dt

from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float
)
from sqlalchemy.orm import relationship

from app.database import Base


class Election(Base):
    __tablename__ = "elections"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, default="")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=dt.datetime.utcnow)

    candidates = relationship("Candidate", back_populates="election", cascade="all, delete-orphan")
    votes = relationship("Vote", back_populates="election", cascade="all, delete-orphan")


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    name = Column(String(255), nullable=False)
    party = Column(String(255), default="")
    symbol = Column(String(255), default="")
    photo_path = Column(String(512), default="")
    vote_count = Column(Integer, default=0)

    election = relationship("Election", back_populates="candidates")


class Voter(Base):
    __tablename__ = "voters"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    voter_id_number = Column(String(100), unique=True, nullable=False, index=True)  # govt ID card number
    age = Column(Integer, nullable=True)
    gender = Column(String(20), nullable=True)
    fingerprint_path = Column(String(512), nullable=False)
    fingerprint_template = Column(Text, nullable=False)  # serialized feature descriptor (JSON)
    registered_at = Column(DateTime, default=dt.datetime.utcnow)

    votes = relationship("Vote", back_populates="voter")


class Vote(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    election_id = Column(Integer, ForeignKey("elections.id"), nullable=False)
    voter_id = Column(Integer, ForeignKey("voters.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    cast_at = Column(DateTime, default=dt.datetime.utcnow)
    match_score = Column(Float, default=0.0)  # fingerprint match confidence at time of voting

    election = relationship("Election", back_populates="votes")
    voter = relationship("Voter", back_populates="votes")
    candidate = relationship("Candidate")


class AuditLog(Base):
    """Tamper-evident log of every sensitive action (registration, match attempt, vote cast)."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(100), nullable=False)  # REGISTER, MATCH_SUCCESS, MATCH_FAIL, VOTE_CAST, DUPLICATE_BLOCKED
    detail = Column(Text, default="")
    created_at = Column(DateTime, default=dt.datetime.utcnow)
