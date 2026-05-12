import os
import math
from typing import Optional

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

ITEMS_PER_PAGE = 8


def file_browser_keyboard(
    path: str,
    page: int = 0,
    items: Optional[list] = None,
) -> InlineKeyboardMarkup:
    """Build file browser keyboard with pagination."""
    if items is None:
        items = []

    total_pages = max(1, math.ceil(len(items) / ITEMS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))
    start = page * ITEMS_PER_PAGE
    end = start + ITEMS_PER_PAGE
    page_items = items[start:end]

    buttons = []

    for i, item in enumerate(page_items, start=start):
        name = item["name"]
        is_dir = item["is_dir"]
        icon = "📁" if is_dir else _file_icon(name)
        size_str = ""
        if not is_dir and item.get("size") is not None:
            size_str = f" ({_format_size(item['size'])})"

        display = f"{icon} {name}{size_str}"
        if len(display) > 40:
            display = display[:37] + "..."

        if is_dir:
            cb_data = f"fex:cd_i:{i}"
        else:
            cb_data = f"fex:file_i:{i}"

        buttons.append([InlineKeyboardButton(text=display, callback_data=cb_data)])

    # Pagination row
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton(text="◀️", callback_data=f"fex:page:{page - 1}"))
    nav_row.append(InlineKeyboardButton(text=f"{page + 1}/{total_pages}", callback_data="fex:noop"))
    if page < total_pages - 1:
        nav_row.append(InlineKeyboardButton(text="▶️", callback_data=f"fex:page:{page + 1}"))
    if nav_row:
        buttons.append(nav_row)

    # Action row
    buttons.append([
        InlineKeyboardButton(text="⬆️ Up", callback_data="fex:up"),
        InlineKeyboardButton(text="📂 Drives", callback_data="fex:drives"),
        InlineKeyboardButton(text="📤 Upload here", callback_data="fex:upload"),
    ])
    buttons.append([
        InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back"),
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def file_action_keyboard(filename: str) -> InlineKeyboardMarkup:
    """Action menu for a selected file."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📤 Send to Telegram", callback_data="fex:send"),
            InlineKeyboardButton(text="ℹ️ Info", callback_data="fex:info"),
        ],
        [
            InlineKeyboardButton(text="🗑 Delete", callback_data="fex:delete"),
            InlineKeyboardButton(text="◀️ Back", callback_data="fex:back"),
        ],
    ])


def drives_keyboard(drives: list[str]) -> InlineKeyboardMarkup:
    """Show available drives."""
    buttons = []
    for drive in drives:
        buttons.append([InlineKeyboardButton(text=f"💿 {drive}", callback_data=f"fex:drive:{drive}")])
    buttons.append([InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def delete_confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Yes, delete", callback_data="fex:confirm_delete"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="fex:back"),
        ]
    ])


def _file_icon(name: str) -> str:
    ext = os.path.splitext(name)[1].lower()
    icons = {
        ".py": "🐍", ".js": "📜", ".ts": "📜", ".html": "🌐", ".css": "🎨",
        ".json": "📋", ".xml": "📋", ".yaml": "📋", ".yml": "📋",
        ".txt": "📄", ".md": "📄", ".log": "📄",
        ".jpg": "🖼", ".jpeg": "🖼", ".png": "🖼", ".gif": "🖼", ".webp": "🖼",
        ".mp4": "🎬", ".mkv": "🎬", ".avi": "🎬", ".webm": "🎬", ".mov": "🎬",
        ".mp3": "🎵", ".wav": "🎵", ".flac": "🎵", ".aac": "🎵", ".ogg": "🎵",
        ".zip": "📦", ".rar": "📦", ".7z": "📦", ".tar": "📦", ".gz": "📦",
        ".exe": "⚙️", ".msi": "⚙️", ".bat": "⚙️", ".cmd": "⚙️", ".ps1": "⚙️",
        ".pdf": "📕",
    }
    return icons.get(ext, "📄")


def _format_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f}{unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f}TB"
