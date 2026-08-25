import os
import shutil
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings
from app.security import get_current_admin
from app import models, schemas

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ---------- Elections ----------

@router.post("/elections", response_model=schemas.ElectionOut)
def create_election(payload: schemas.ElectionCreate, db: Session = Depends(get_db),
                     _admin: str = Depends(get_current_admin)):
    election = models.Election(title=payload.title, description=payload.description or "")
    db.add(election)
    db.commit()
    db.refresh(election)
    return election


@router.get("/elections", response_model=list[schemas.ElectionOut])
def list_elections(db: Session = Depends(get_db), _admin: str = Depends(get_current_admin)):
    return db.query(models.Election).order_by(models.Election.created_at.desc()).all()


@router.patch("/elections/{election_id}/toggle", response_model=schemas.ElectionOut)
def toggle_election(election_id: int, db: Session = Depends(get_db),
                     _admin: str = Depends(get_current_admin)):
    election = db.query(models.Election).get(election_id)
    if not election:
        raise HTTPException(404, "Election not found")
    election.is_active = not election.is_active
    db.commit()
    db.refresh(election)
    return election


# ---------- Candidates ----------

@router.post("/candidates", response_model=schemas.CandidateOut)
def add_candidate(
    election_id: int = Form(...),
    name: str = Form(...),
    party: str = Form(""),
    symbol: str = Form(""),
    photo: UploadFile = File(...),
    db: Session = Depends(get_db),
    _admin: str = Depends(get_current_admin),
):
    election = db.query(models.Election).get(election_id)
    if not election:
        raise HTTPException(404, "Election not found")

    ext = os.path.splitext(photo.filename)[1] or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest_path = os.path.join(settings.upload_dir, "candidates", filename)
    with open(dest_path, "wb") as f:
        shutil.copyfileobj(photo.file, f)

    candidate = models.Candidate(
        election_id=election_id,
        name=name,
        party=party,
        symbol=symbol,
        photo_path=dest_path,
    )
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


@router.delete("/candidates/{candidate_id}")
def delete_candidate(candidate_id: int, db: Session = Depends(get_db),
                      _admin: str = Depends(get_current_admin)):
    candidate = db.query(models.Candidate).get(candidate_id)
    if not candidate:
        raise HTTPException(404, "Candidate not found")
    db.delete(candidate)
    db.commit()
    return {"success": True}


# ---------- Voters ----------

@router.get("/voters", response_model=list[schemas.VoterOut])
def list_voters(db: Session = Depends(get_db), _admin: str = Depends(get_current_admin)):
    return db.query(models.Voter).order_by(models.Voter.registered_at.desc()).all()


# ---------- Audit log ----------

@router.get("/audit-logs")
def list_audit_logs(limit: int = 200, db: Session = Depends(get_db),
                     _admin: str = Depends(get_current_admin)):
    logs = (
        db.query(models.AuditLog)
        .order_by(models.AuditLog.created_at.desc())
        .limit(limit)
        .all()
    )
    return [
        {"id": l.id, "event_type": l.event_type, "detail": l.detail, "created_at": l.created_at}
        for l in logs
    ]
