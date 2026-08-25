from typing import List, Optional

from sqlalchemy.orm import Session

from app import models
from app.fingerprint import matcher


def load_all_candidates(db: Session) -> List[matcher.MatchCandidate]:
    """Build the in-memory list of enrolled fingerprint templates for 1:N matching."""
    voters = db.query(models.Voter).all()
    out = []
    for v in voters:
        desc = matcher.deserialize_descriptor(v.fingerprint_template)
        out.append(matcher.MatchCandidate(voter_id=v.id, voter_name=v.full_name, descriptor=desc))
    return out


def log_event(db: Session, event_type: str, detail: str = ""):
    entry = models.AuditLog(event_type=event_type, detail=detail)
    db.add(entry)
    db.commit()


def identify_probe(db: Session, probe_descriptor, threshold: Optional[float] = None) -> matcher.MatchOutcome:
    candidates = load_all_candidates(db)
    return matcher.identify(probe_descriptor, candidates, threshold=threshold)
