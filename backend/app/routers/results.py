from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/api/results", tags=["results"])


@router.get("/{election_id}", response_model=schemas.ElectionResults)
def get_results(election_id: int, db: Session = Depends(get_db)):
    election = db.query(models.Election).get(election_id)
    if not election:
        raise HTTPException(404, "Election not found")

    candidates = db.query(models.Candidate).filter(models.Candidate.election_id == election_id).all()
    total_votes = sum(c.vote_count for c in candidates)
    total_registered = db.query(models.Voter).count()

    rows = [
        schemas.ResultRow(
            candidate_id=c.id,
            name=c.name,
            party=c.party,
            votes=c.vote_count,
            percentage=round((c.vote_count / total_votes * 100), 2) if total_votes else 0.0,
        )
        for c in sorted(candidates, key=lambda c: c.vote_count, reverse=True)
    ]

    turnout = round((total_votes / total_registered * 100), 2) if total_registered else 0.0

    return schemas.ElectionResults(
        election_id=election.id,
        title=election.title,
        total_votes=total_votes,
        turnout_percentage=turnout,
        results=rows,
    )
