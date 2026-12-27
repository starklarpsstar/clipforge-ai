import subprocess
from pathlib import Path

def render_clip(source: str, output: str, start: float, end: float,
                aspect: str = "9:16", height: int = 1080) -> None:
    if height not in (480, 720, 1080):
        raise ValueError("Export height must be 480, 720 or 1080.")
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    if aspect == "9:16":
        vf = f"scale=-2:{height},crop=ih*9/16:ih"
    elif aspect == "16:9":
        vf = f"scale=-2:{height},crop=iw:iw*9/16"
    else:
        raise ValueError("Aspect ratio must be 16:9 or 9:16.")
    cmd = ["ffmpeg", "-y", "-ss", str(start), "-i", source, "-t", str(end-start),
           "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", output]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"FFmpeg render failed: {result.stderr[-1200:]}")
