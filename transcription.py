import subprocess
from pathlib import Path
from faster_whisper import WhisperModel

def extract_audio(media_file: str, output_wav: str) -> None:
    Path(output_wav).parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-i", media_file, "-vn", "-ac", "1", "-ar", "16000",
           "-c:a", "pcm_s16le", output_wav]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"Audio extraction failed: {result.stderr[-1000:]}")

def transcribe(audio_file: str, model_size: str = "small") -> list[dict]:
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_file, vad_filter=True, beam_size=5)
    return [{"start": float(s.start), "end": float(s.end), "text": s.text.strip()}
            for s in segments if s.text.strip()]
