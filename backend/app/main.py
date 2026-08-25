from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app import models  # noqa: F401  (ensures models are registered before create_all)
from app.config import settings
from app.routers import auth, admin, candidates, voters, voting, results

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Fingerprint Voting System API",
    description="Biometric voter registration, identity verification, and vote-casting backend.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(candidates.router)
app.include_router(voters.router)
app.include_router(voting.router)
app.include_router(results.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
