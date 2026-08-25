# Architecture

## Overview

```
┌──────────────┐        REST/JSON        ┌───────────────────┐        SQL        ┌──────────┐
│   React SPA  │ ───────────────────────▶│   FastAPI backend  │ ─────────────────▶│  MySQL   │
│  (Vite, JS)  │◀─────────────────────── │                     │◀───────────────── │ / SQLite │
└──────────────┘                          └─────────┬───────────┘                  └──────────┘
                                                      │
                                                      ▼
                                          ┌───────────────────────┐
                                          │ Fingerprint Matcher    │
                                          │ (OpenCV ORB + Hamming) │
                                          └───────────────────────┘
```

## Request flow: registering a voter

1. Voter fills in name + government ID number, uploads a fingerprint image.
2. Backend checks the ID number is not already registered.
3. The image is saved to `uploads/fingerprints/`, then run through
   `app/fingerprint/matcher.py::extract_descriptor`, which:
   - Applies CLAHE contrast enhancement + denoising.
   - Extracts up to 500 ORB keypoints/descriptors from the ridge texture.
4. The new descriptor is compared (1:N) against every already-enrolled
   voter's descriptor. If any match clears the acceptance threshold, the
   registration is **rejected** — this is what stops the same person (or
   the same finger) enrolling twice under different names.
5. If no match is found, the descriptor is serialized to JSON and stored
   as the voter's `fingerprint_template` — the raw image is never re-read
   for matching again.

## Request flow: casting a vote

1. Voter picks an active election and scans their finger.
2. `/api/voting/identify` extracts a descriptor from the probe image and
   runs the same 1:N identification against all enrolled voters.
3. If a match is found, the backend checks whether that voter already has
   a `Vote` row for this election.
4. If not, the frontend shows the candidate list; the voter picks one and
   `/api/voting/cast` is called.
5. The backend re-checks the "already voted" constraint at the database
   level (a `UNIQUE(voter_id, election_id)` constraint in the MySQL
   schema) immediately before inserting the vote — this is what makes the
   guarantee race-safe, not just UI-level.
6. Every registration, match attempt, duplicate block, and vote cast is
   written to an append-only `audit_logs` table.

## Why ORB instead of a deep-learning fingerprint model

- No GPU or large pretrained weights needed — runs anywhere OpenCV runs.
- Deterministic, explainable matching (you can point at the exact
  keypoints two fingerprints share).
- Patent-free (unlike SIFT/SURF), fast enough for the throughput numbers
  in `benchmark/report.md`.
- Easy to swap out later: the matcher module is isolated behind
  `extract_descriptor()` / `compare_descriptors()`, so replacing it with
  a CNN embedding model (e.g. a Siamese network) later only touches one
  file.

## Security notes

- Admin routes require a JWT bearer token (`app/security.py`).
- Fingerprint **images** are stored, but matching only ever uses the
  extracted descriptor — the image itself is never compared pixel-by-pixel.
- Duplicate protection is enforced in two independent places: fingerprint
  matching (biometric layer) and the DB unique constraint (data layer).
- CORS is wide open (`allow_origins=["*"]`) for local development —
  restrict this to your real frontend origin before deploying.
