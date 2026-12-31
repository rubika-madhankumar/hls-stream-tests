"""Generate a 10 second HLS test stream with FFmpeg."""
import subprocess
from pathlib import Path


def make_stream(out_dir="stream"):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "lavfi", "-i", "testsrc=duration=10:size=640x360:rate=25",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-g", "50",
         "-f", "hls", "-hls_time", "2", "-hls_playlist_type", "vod",
         str(out / "index.m3u8")],
        check=True,
    )
    return out


if __name__ == "__main__":
    print("Stream created in", make_stream())
