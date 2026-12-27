from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from uuid import uuid4
from .config import settings
from .db import Base, engine, get_db
from .models import Job, Clip
from .schemas import CreateJob, ProcessJob
from .providers import identify_provider, get_metadata
from .worker import process_media
from .media import router as media_router

Base.metadata.create_all(bind=engine)
app = FastAPI(title=settings.app_name, version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=[x.strip() for x in settings.cors_origins.split(",")],
                   allow_credentials=False, allow_methods=["*"], allow_headers=["*"])
app.include_router(media_router)

@app.get("/health")
def health():
    return {"ok": True, "service": "clipforge-api"}

@app.post("/api/jobs")
async def create_job(payload: CreateJob, db: Session = Depends(get_db)):
    if payload.min_seconds > payload.max_seconds:
        raise HTTPException(400, "min_seconds must be less than or equal to max_seconds.")
    try:
        provider, item_id = identify_provider(str(payload.url))
        metadata = await get_metadata(provider, item_id)
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(502, f"Provider API error: {str(e)[:180]}")
    job_id = str(uuid4())
    job = Job(id=job_id, source_url=str(payload.url), provider=provider,
              title=metadata.get("title"), status="needs_media_access", progress=0,
              message=metadata["message"])
    db.add(job); db.commit()
    return {"id": job_id, "provider": provider, "title": job.title,
            "status": job.status, "progress": 0, "message": job.message,
            "media_access": metadata["access"],
            "next_step": "A trusted platform adapter must provide an authorized media file before processing."}

@app.post("/api/internal/jobs/{job_id}/process")
def start_processing(job_id: str, payload: ProcessJob, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found.")
    # Internal endpoint must be protected by network policy/API key before production deployment.
    job.status, job.progress, job.message = "queued", 1, "Queued for AI analysis."
    db.commit()
    task = process_media.delay(job_id, payload.authorized_media_path)
    return {"job_id": job_id, "task_id": task.id, "status": "queued"}

@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, "Job not found.")
    return {"id": job.id, "provider": job.provider, "title": job.title,
            "status": job.status, "progress": job.progress, "message": job.message,
            "clips": [{"id": c.id, "title": c.title, "start": c.start_seconds,
                       "end": c.end_seconds, "score": c.score, "reason": c.reason,
                       "preview_url": c.preview_url} for c in job.clips]}

@app.get("/api/jobs/{job_id}/clips")
def get_clips(job_id: str, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job: raise HTTPException(404, "Job not found.")
    return {"items": [{"id": c.id, "title": c.title, "start": c.start_seconds,
                       "end": c.end_seconds, "score": c.score, "reason": c.reason,
                       "preview_url": c.preview_url} for c in job.clips]}

@app.post("/api/clips/{clip_id}/export")
def export_clip(clip_id: str, body: dict, db: Session = Depends(get_db)):
    clip = db.get(Clip, clip_id)
    if not clip: raise HTTPException(404, "Clip not found.")
    quality, fmt = body.get("quality", "1080p"), body.get("format", "9:16")
    if quality not in ("480p", "720p", "1080p") or fmt not in ("16:9", "9:16"):
        raise HTTPException(400, "Invalid export settings.")
    raise HTTPException(501, "Use the worker render task for a new export; export queue endpoint is the next integration step.")
