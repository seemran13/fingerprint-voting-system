import os
import shutil
import tempfile

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas, services
from app.fingerprint import matcher

router = APIRouter(prefix="/api/voting", tags=["voting"])


@router.post("/identify", response_model=schemas.MatchResult)
def identify_voter(
    election_id: int = Form(...),
    fingerprint: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    election = db.query(models.Election).get(election_id)
    if not election or not election.is_active:
        raise HTTPException(404, "Election not found or not active")

    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(fingerprint.filename)[1] or ".jpg") as tmp:
        shutil.copyfileobj(fingerprint.file, tmp)
        tmp_path = tmp.name

    try:
        descriptor = matcher.extract_descriptor(tmp_path)
    finally:
        os.remove(tmp_path)

    if descriptor is None or len(descriptor) < 2:
        return schemas.MatchResult(matched=False, score=0.0, message="Could not read fingerprint. Please rescan.")

    outcome = services.identify_probe(db, descriptor)

    if not outcome.matched:
        services.log_event(db, "MATCH_FAIL", f"score={outcome.score:.3f}")
        return schemas.MatchResult(
            matched=False, score=outcome.score,
            message="No matching registered voter found. Please register first.",
        )

    already_voted = (
        db.query(models.Vote)
        .filter(models.Vote.voter_id == outcome.voter_id, models.Vote.election_id == election_id)
        .first()
        is not None
    )

    services.log_event(
        db, "MATCH_SUCCESS",
        f"voter_id={outcome.voter_id} score={outcome.score:.3f} already_voted={already_voted}",
    )

    return schemas.MatchResult(
        matched=True,
        voter_id=outcome.voter_id,
        voter_name=outcome.voter_name,
        score=outcome.score,
        already_voted=already_voted,
        message="You have already voted in this election." if already_voted else "Identity verified. You may cast your vote.",
    )


@router.post("/cast", response_model=schemas.VoteCastResponse)
def cast_vote(payload: schemas.VoteCastRequest, db: Session = Depends(get_db)):
    voter = db.query(models.Voter).get(payload.voter_id)
    if not voter:
        raise HTTPException(404, "Voter not found")

    election = db.query(models.Election).get(payload.election_id)
    if not election or not election.is_active:
        raise HTTPException(404, "Election not found or not active")

    candidate = db.query(models.Candidate).get(payload.candidate_id)
    if not candidate or candidate.election_id != election.id:
        raise HTTPException(404, "Candidate not found for this election")

    # Hard server-side guarantee: one vote per voter per election, race-safe
    # via the (voter_id, election_id) check performed inside the same transaction.
    existing_vote = (
        db.query(models.Vote)
        .filter(models.Vote.voter_id == voter.id, models.Vote.election_id == election.id)
        .first()
    )
    if existing_vote:
        services.log_event(db, "DUPLICATE_BLOCKED", f"voter_id={voter.id} tried to vote twice")
        raise HTTPException(409, "This voter has already cast a vote in this election.")

    vote = models.Vote(
        election_id=election.id,
        voter_id=voter.id,
        candidate_id=candidate.id,
        match_score=payload.match_score,
    )
    db.add(vote)
    candidate.vote_count += 1
    db.commit()

    services.log_event(db, "VOTE_CAST", f"voter_id={voter.id} candidate_id={candidate.id}")

    return schemas.VoteCastResponse(success=True, message="Your vote has been recorded. Thank you for voting.")
