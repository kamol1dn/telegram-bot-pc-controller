import os
import string
from datetime import datetime
from typing import Optional


def list_directory(path: str) -> list[dict]:
    """List directory contents sorted: folders first, then files."""
    items = []
    try:
        for entry in os.scandir(path):
            try:
                stat = entry.stat()
                items.append({
                    "name": entry.name,
                    "is_dir": entry.is_dir(),
                    "size": stat.st_size if not entry.is_dir() else None,
                    "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                })
            except (PermissionError, OSError):
                items.append({
                    "name": entry.name,
                    "is_dir": entry.is_dir(),
                    "size": None,
                    "modified": None,
                })
    except PermissionError:
        return []
    except FileNotFoundError:
        return []

    # Sort: directories first, then alphabetically
    items.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))
    return items


def get_file_info(filepath: str) -> Optional[dict]:
    """Get detailed file info."""
    try:
        stat = os.stat(filepath)
        return {
            "name": os.path.basename(filepath),
            "path": filepath,
            "size": stat.st_size,
            "created": datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
            "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "is_dir": os.path.isdir(filepath),
        }
    except (OSError, FileNotFoundError):
        return None


def delete_file(filepath: str) -> bool:
    """Delete a file. Returns True on success."""
    try:
        if os.path.isfile(filepath):
            os.remove(filepath)
            return True
        elif os.path.isdir(filepath):
            os.rmdir(filepath)  # Only empty dirs
            return True
    except OSError:
        return False
    return False


def get_drives() -> list[str]:
    """Get available drive letters on Windows."""
    drives = []
    for letter in string.ascii_uppercase:
        drive = f"{letter}:\\"
        if os.path.exists(drive):
            drives.append(drive)
    return drives


def format_file_size(size_bytes: int) -> str:
    """Format bytes to human-readable."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"
