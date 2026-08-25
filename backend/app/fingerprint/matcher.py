"""
Fingerprint feature extraction & matching engine.

Pipeline:
  1. Preprocess the raw fingerprint image (grayscale, CLAHE contrast
     enhancement, denoising) to normalise ridge visibility across
     different scanner/lighting conditions.
  2. Extract ORB keypoints + binary descriptors. ORB is used (rather than
     SIFT/SURF) because it is patent-free, fast, and works well on the
     high-frequency ridge/valley texture of fingerprint images.
  3. Store the descriptor set as the voter's enrollment "template" —
     NOT the raw image — so matching never needs to touch the original
     picture again.
  4. At verification time, extract descriptors from the probe image and
     compare against every enrolled template using a Brute-Force Hamming
     matcher with Lowe's ratio test. The match score is the fraction of
     descriptors that pass the ratio test, symmetrised against template
     size so partial/rotated captures aren't unfairly penalised.

This is a classical, dependency-light approach (OpenCV + NumPy only) --
good enough to produce genuine, measurable FAR/FRR numbers on a public
fingerprint dataset (see benchmark/benchmark.py), while staying simple
enough to explain in an interview.
"""

from __future__ import annotations

import base64
import json
from dataclasses import dataclass
from typing import List, Optional, Tuple

import cv2
import numpy as np

from app.config import settings

ORB_FEATURES = 500


def _orb():
    return cv2.ORB_create(nfeatures=ORB_FEATURES, scaleFactor=1.2, nlevels=8)


def preprocess(image_gray: np.ndarray) -> np.ndarray:
    """Contrast-normalise and denoise a raw fingerprint capture."""
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(image_gray)
    denoised = cv2.fastNlMeansDenoising(enhanced, h=10)
    return denoised


def extract_descriptor(image_path: str) -> Optional[np.ndarray]:
    """Read an image from disk and return its ORB descriptor matrix (or None)."""
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return None
    return extract_descriptor_from_array(img)


def extract_descriptor_from_array(img_gray: np.ndarray) -> Optional[np.ndarray]:
    img_gray = preprocess(img_gray)
    orb = _orb()
    _, descriptors = orb.detectAndCompute(img_gray, None)
    return descriptors


def serialize_descriptor(descriptor: Optional[np.ndarray]) -> str:
    """Turn an ORB descriptor matrix into a JSON string for DB storage."""
    if descriptor is None or descriptor.size == 0:
        return json.dumps({"shape": [0, 0], "data": ""})
    payload = {
        "shape": list(descriptor.shape),
        "data": base64.b64encode(descriptor.tobytes()).decode("ascii"),
    }
    return json.dumps(payload)


def deserialize_descriptor(raw: str) -> Optional[np.ndarray]:
    payload = json.loads(raw)
    shape = tuple(payload["shape"])
    if shape[0] == 0:
        return None
    data = base64.b64decode(payload["data"])
    arr = np.frombuffer(data, dtype=np.uint8).reshape(shape)
    return arr


def compare_descriptors(desc_a: Optional[np.ndarray], desc_b: Optional[np.ndarray]) -> float:
    """
    Return a similarity score in [0, 1] between two ORB descriptor sets
    using a Brute-Force Hamming matcher + Lowe's ratio test.
    """
    if desc_a is None or desc_b is None or len(desc_a) < 2 or len(desc_b) < 2:
        return 0.0

    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    knn_matches = bf.knnMatch(desc_a, desc_b, k=2)

    good = 0
    for pair in knn_matches:
        if len(pair) < 2:
            continue
        m, n = pair
        if m.distance < 0.75 * n.distance:
            good += 1

    denom = min(len(desc_a), len(desc_b))
    if denom == 0:
        return 0.0
    return good / denom


@dataclass
class MatchCandidate:
    voter_id: int
    voter_name: str
    descriptor: Optional[np.ndarray]


@dataclass
class MatchOutcome:
    matched: bool
    voter_id: Optional[int]
    voter_name: Optional[str]
    score: float


def identify(probe_descriptor: Optional[np.ndarray],
             candidates: List[MatchCandidate],
             threshold: Optional[float] = None) -> MatchOutcome:
    """
    1:N identification — compare the probe against every enrolled voter
    and return the best match if it clears the acceptance threshold.
    """
    threshold = threshold if threshold is not None else settings.fingerprint_match_threshold

    best_score = 0.0
    best: Optional[MatchCandidate] = None

    for cand in candidates:
        score = compare_descriptors(probe_descriptor, cand.descriptor)
        if score > best_score:
            best_score = score
            best = cand

    if best is not None and best_score >= threshold:
        return MatchOutcome(True, best.voter_id, best.voter_name, best_score)
    return MatchOutcome(False, None, None, best_score)
