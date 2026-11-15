"""Turn rendered slides and their script into an explicitly labeled rehearsal."""
import json
import os
import subprocess
from pathlib import Path


build = Path(".build")
ff = os.environ.get("FINA_FFMPEG", "ffmpeg")
narration = json.loads((build / "narration.json").read_text())
for i, line in enumerate(narration, 1):
    audio, target = build / f"voice-{i}.aiff", build / f"clip-{i}.mp4"
    subprocess.run(["say", "-v", "Samantha", "-r", "167", "-o", str(audio), line],
                   check=True)
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y",
                    "-loop", "1", "-framerate", "12", "-i", str(build / f"slide-{i}.png"),
                    "-i", str(audio), "-af", "apad=pad_dur=0.6", "-shortest",
                    "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", str(target)],
                   check=True)
concat = build / "sequence.txt"
concat.write_text("".join(f"file clip-{i}.mp4\n" for i in range(1, len(narration) + 1)))
output = "deliverables/FINA4150-project4-v1.mp4"
subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y",
                "-f", "concat", "-safe", "1", "-i", str(concat), "-c", "copy",
                "-movflags", "+faststart", output], check=True)
subprocess.run([ff, "-hide_banner", "-i", output, "-map", "0:v:0", "-map", "0:a:0",
                "-f", "null", "-"], check=True)
