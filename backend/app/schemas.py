import datetime as dt
from typing import Optional, List

from pydantic import BaseModel, ConfigDict


# ---------- Auth ----------

class AdminLogin(BaseModel):
    username: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Election ----------

class ElectionCreate(BaseModel):
    title: str
    description: Optional[str] = ""


class ElectionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    is_active: bool
    created_at: dt.datetime


# ---------- Candidate ----------

class CandidateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    election_id: int
    name: str
    party: str
    symbol: str
    photo_path: str
    vote_count: int


# ---------- Voter ----------

class VoterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    full_name: str
    voter_id_number: str
    age: Optional[int]
    gender: Optional[str]
    registered_at: dt.datetime


class VoterRegisterResponse(BaseModel):
    voter: VoterOut
    message: str


# ---------- Voting ----------

class MatchResult(BaseModel):
    matched: bool
    voter_id: Optional[int] = None
    voter_name: Optional[str] = None
    score: float
    already_voted: Optional[bool] = None
    message: str


class VoteCastRequest(BaseModel):
    voter_id: int
    election_id: int
    candidate_id: int
    match_score: float


class VoteCastResponse(BaseModel):
    success: bool
    message: str


# ---------- Results ----------

class ResultRow(BaseModel):
    candidate_id: int
    name: str
    party: str
    votes: int
    percentage: float


class ElectionResults(BaseModel):
    election_id: int
    title: str
    total_votes: int
    turnout_percentage: float
    results: List[ResultRow]
