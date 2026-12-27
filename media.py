import os
from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter()
MEDIA_ROOT = Path(os.getenv("MEDIA_ROOT", "/data")).resolve()

@router.get("/media/{path:path}")
def serve_media(path: str):
    target = (MEDIA_ROOT / path).resolve()
    if not str(target).startswith(str(MEDIA_ROOT)) or not target.is_file():
        raise HTTPException(404, "Media not found.")
    return FileResponse(target, media_type="video/mp4")
