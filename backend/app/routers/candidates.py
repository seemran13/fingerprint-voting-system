from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/elections", tags=["candidates"])


@router.get("", response_model=list[schemas.ElectionOut])
def list_active_elections(db: Session = Depends(get_db)):
    return db.query(models.Election).filter(models.Election.is_active == True).all()  # noqa: E712


@router.get("/{election_id}/candidates", response_model=list[schemas.CandidateOut])
def list_candidates(election_id: int, db: Session = Depends(get_db)):
    election = db.query(models.Election).get(election_id)
    if not election:
        raise HTTPException(404, "Election not found")
    return db.query(models.Candidate).filter(models.Candidate.election_id == election_id).all()
