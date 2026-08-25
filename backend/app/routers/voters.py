import os
import shutil
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.config import settings
from app import models, schemas, services
from app.fingerprint import matcher

router = APIRouter(prefix="/api/voters", tags=["voters"])


@router.post("/register", response_model=schemas.VoterRegisterResponse)
def register_voter(
    full_name: str = Form(...),
    voter_id_number: str = Form(...),
    age: int = Form(None),
    gender: str = Form(None),
    fingerprint: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    # 1. ID card number must be unique
    existing = db.query(models.Voter).filter(models.Voter.voter_id_number == voter_id_number).first()
    if existing:
        raise HTTPException(400, "This ID card number is already registered.")

    # 2. Save the raw capture temporarily and extract its descriptor
    ext = os.path.splitext(fingerprint.filename)[1] or ".jpg"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest_path = os.path.join(settings.upload_dir, "fingerprints", filename)
    with open(dest_path, "wb") as f:
        shutil.copyfileobj(fingerprint.file, f)

    descriptor = matcher.extract_descriptor(dest_path)
    if descriptor is None or len(descriptor) < 2:
        os.remove(dest_path)
        raise HTTPException(
            422,
            "Could not extract a usable fingerprint pattern from this image. "
            "Please retry with a clearer scan.",
        )

    # 3. Reject re-enrollment: this same finger must not already belong to another voter
    outcome = services.identify_probe(db, descriptor)
    if outcome.matched:
        os.remove(dest_path)
        services.log_event(
            db, "DUPLICATE_BLOCKED",
            f"Attempted re-registration matched existing voter_id={outcome.voter_id} (score={outcome.score:.3f})",
        )
        raise HTTPException(
            409,
            f"This fingerprint is already registered to another voter (match score {outcome.score:.2f}). "
            "Duplicate registration is not allowed.",
        )

    voter = models.Voter(
        full_name=full_name,
        voter_id_number=voter_id_number,
        age=age,
        gender=gender,
        fingerprint_path=dest_path,
        fingerprint_template=matcher.serialize_descriptor(descriptor),
    )
    db.add(voter)
    db.commit()
    db.refresh(voter)

    services.log_event(db, "REGISTER", f"voter_id={voter.id} name={full_name}")

    return schemas.VoterRegisterResponse(
        voter=voter,
        message="Voter registered successfully. You can now proceed to vote.",
    )
