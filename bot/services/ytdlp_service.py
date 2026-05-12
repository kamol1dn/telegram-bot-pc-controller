import asyncio
import json
import os
import re
from typing import Optional, Callable, Awaitable

from bot.config import DOWNLOADS_DIR


FORMAT_MAP = {
    "best": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    "1080": "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080]",
    "720": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720]",
    "480": "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480]",
    "mp4": "bestvideo+bestaudio/best",
    "mp4_1080": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "mp4_720": "bestvideo[height<=720]+bestaudio/best[height<=720]",
    "mp4_480": "bestvideo[height<=480]+bestaudio/best[height<=480]",
    "audio": "bestaudio/best",
    "flac": "bestaudio/best",
}

PROGRESS_RE = re.compile(
    r"\[download\]\s+(\d+\.?\d*)%\s+of\s+~?\s*(\S+)\s+at\s+(\S+)\s+ETA\s+(\S+)"
)


async def get_video_info(url: str) -> Optional[dict]:
    """Fetch video info using yt-dlp --dump-json."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "yt-dlp", "--dump-json", "--no-download", url,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)
        if proc.returncode == 0:
            data = json.loads(stdout.decode())
            return {
                "title": data.get("title", "Unknown"),
                "duration": data.get("duration"),
                "uploader": data.get("uploader", "Unknown"),
                "thumbnail": data.get("thumbnail"),
            }
        return None
    except Exception:
        return None


async def download_video(
    url: str,
    format_key: str,
    progress_callback: Optional[Callable[[str], Awaitable[None]]] = None,
) -> tuple[Optional[str], Optional[str]]:
    """
    Download video with yt-dlp.
    Returns (filepath, error_message).
    """
    fmt = FORMAT_MAP.get(format_key, FORMAT_MAP["best"])

    args = [
        "yt-dlp",
        "-f", fmt,
        "--newline",  # Progress on separate lines
        "-o", os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s"),
    ]

    if format_key == "audio":
        args.extend(["--extract-audio", "--audio-format", "mp3"])
    elif format_key == "flac":
        args.extend(["--extract-audio", "--audio-format", "flac"])
    elif format_key.startswith("mp4"):
        args.extend(["--recode-video", "mp4"])

    args.append(url)

    try:
        proc = await asyncio.create_subprocess_exec(
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        output_lines = []
        last_progress_update = 0
        filepath = None

        async for line_bytes in proc.stdout:
            line = line_bytes.decode("utf-8", errors="replace").strip()
            output_lines.append(line)

            # Parse progress
            if progress_callback and "[download]" in line:
                match = PROGRESS_RE.search(line)
                if match:
                    pct = match.group(1)
                    size = match.group(2)
                    speed = match.group(3)
                    eta = match.group(4)
                    import time
                    now = time.time()
                    # Throttle updates to every 3 seconds
                    if now - last_progress_update >= 3:
                        last_progress_update = now
                        progress_text = (
                            f"📥 <b>Downloading...</b>\n"
                            f"━━━━━━━━━━━━━━━━━━━━━\n"
                            f"📊 {pct}% of {size}\n"
                            f"⚡ Speed: {speed}\n"
                            f"⏱ ETA: {eta}"
                        )
                        await progress_callback(progress_text)

            # Detect output file
            if "[Merger]" in line or "Destination:" in line or "[ExtractAudio]" in line:
                # Try to extract filename
                for part in line.split('"'):
                    if os.path.sep in part or "/" in part:
                        if os.path.exists(part):
                            filepath = part

        await proc.wait()

        # Try to find downloaded file
        if not filepath:
            for l in reversed(output_lines):
                if "has already been downloaded" in l or "[download]" in l:
                    # Extract path from various formats
                    for token in l.split():
                        if os.path.exists(token):
                            filepath = token
                            break

        # Fallback: find most recent file in downloads
        if not filepath:
            filepath = _find_newest_file(DOWNLOADS_DIR)

        if proc.returncode == 0:
            return filepath, None
        else:
            err = "\n".join(output_lines[-5:])
            return None, f"yt-dlp exited with code {proc.returncode}:\n{err}"

    except asyncio.TimeoutError:
        return None, "Download timed out"
    except FileNotFoundError:
        return None, "yt-dlp not found. Install: pip install yt-dlp"
    except Exception as e:
        return None, str(e)


def _find_newest_file(directory: str) -> Optional[str]:
    """Find the most recently modified file in a directory."""
    try:
        files = [
            os.path.join(directory, f)
            for f in os.listdir(directory)
            if os.path.isfile(os.path.join(directory, f))
        ]
        if not files:
            return None
        return max(files, key=os.path.getmtime)
    except Exception:
        return None
