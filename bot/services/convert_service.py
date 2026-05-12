import asyncio
import os
import re
from typing import Optional, Callable, Awaitable

from bot.config import DOWNLOADS_DIR


AUDIO_FORMATS = ["mp3", "aac", "wav", "flac", "ogg"]
VIDEO_FORMATS = ["mp4", "webm", "avi", "mkv"]
ALL_FORMATS = AUDIO_FORMATS + VIDEO_FORMATS


async def convert_file(
    input_path: str,
    output_format: str,
    progress_callback: Optional[Callable[[str], Awaitable[None]]] = None,
) -> tuple[Optional[str], Optional[str]]:
    """
    Convert a file using ffmpeg.
    Returns (output_path, error_message).
    """
    if output_format not in ALL_FORMATS:
        return None, f"Unsupported format: {output_format}"

    base = os.path.splitext(os.path.basename(input_path))[0]
    output_path = os.path.join(DOWNLOADS_DIR, f"{base}_converted.{output_format}")

    args = ["ffmpeg", "-i", input_path, "-y"]

    if output_format in AUDIO_FORMATS:
        if output_format == "mp3":
            args.extend(["-vn", "-acodec", "libmp3lame", "-ab", "192k"])
        elif output_format == "aac":
            args.extend(["-vn", "-acodec", "aac", "-ab", "192k"])
        elif output_format == "wav":
            args.extend(["-vn", "-acodec", "pcm_s16le"])
        elif output_format == "flac":
            args.extend(["-vn", "-acodec", "flac"])
        elif output_format == "ogg":
            args.extend(["-vn", "-acodec", "libvorbis"])
    else:
        if output_format == "mp4":
            args.extend(["-c:v", "libx264", "-c:a", "aac"])
        elif output_format == "webm":
            args.extend(["-c:v", "libvpx-vp9", "-c:a", "libopus"])
        elif output_format == "avi":
            args.extend(["-c:v", "mpeg4", "-c:a", "mp3"])
        elif output_format == "mkv":
            args.extend(["-c:v", "copy", "-c:a", "copy"])

    args.append(output_path)

    try:
        proc = await asyncio.create_subprocess_exec(
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        async for line_bytes in proc.stdout:
            line = line_bytes.decode("utf-8", errors="replace").strip()
            if progress_callback and ("time=" in line or "size=" in line):
                time_match = re.search(r"time=(\d+:\d+:\d+\.\d+)", line)
                if time_match:
                    await progress_callback(f"⏳ Converting... {time_match.group(1)}")

        await proc.wait()

        if proc.returncode == 0 and os.path.isfile(output_path):
            return output_path, None
        return None, f"ffmpeg exited with code {proc.returncode}"

    except FileNotFoundError:
        return None, "ffmpeg not found. Please install ffmpeg."
    except Exception as e:
        return None, str(e)
