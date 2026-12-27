# ClipForge AI — AI worker integration starter

## Added in this version
- Celery + Redis background worker
- FFmpeg audio extraction and clip rendering
- Faster-Whisper transcription (CPU/int8)
- Transcript heuristic moment candidate ranking (transparent baseline, not a trained viral predictor)
- Dual landscape 16:9 and portrait 9:16 render outputs
- Job status and clip result persistence
- Media serving route for rendered preview assets

## Honest source access limitation
The official YouTube Data API and Twitch Helix API provide metadata, not a general downloadable VOD stream. Kick support also needs an approved API/media-access route. This project deliberately does not scrape, bypass access controls, or download platform VODs through unofficial methods.

A trusted provider adapter must place a media file that the user is authorized to process inside `MEDIA_ROOT`, then call the internal process endpoint. Protect that internal endpoint with authentication/network restrictions before deployment. Do not expose it publicly as-is.

## Local setup
1. `cp backend/.env.example backend/.env`
2. `docker compose up --build`
3. API docs: http://localhost:8000/docs
4. Frontend: serve `frontend/` with `python -m http.server 5500 --directory frontend`
5. In a trusted local development environment, place an authorized test video under `./media_data/jobs/<job-id>/source.mp4` (the named Docker volume must be mounted/copied appropriately), then call:
   `POST /api/internal/jobs/{job_id}/process`
   body: `{"authorized_media_path":"/data/jobs/<job-id>/source.mp4"}`

The worker stores clips under `/data/jobs/<job-id>/clips/`. API returns the portrait preview URL; landscape output is generated alongside it.

## Production checklist
- Use managed PostgreSQL (SQLite is local-only).
- Use private object storage (S3/R2) and signed preview URLs instead of local media volume.
- Add auth and rate limits; secure the internal process endpoint with a service token.
- Add a provider-approved media adapter and legal review for each platform.
- Use a separate worker with adequate CPU/RAM. Free web tiers generally cannot run long FFmpeg jobs reliably.
- Improve ranking with a calibrated model / multimodal model and include human review. Current score is a heuristic based on transcript cues and must not be marketed as a guaranteed virality prediction.
- Add subtitle burn-in / selectable caption files and export job queue as a later milestone.
