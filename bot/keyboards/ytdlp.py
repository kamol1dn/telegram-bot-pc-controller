from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def ytdlp_format_keyboard(url: str) -> InlineKeyboardMarkup:
    """Format picker for yt-dlp downloads."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🎬 Best Video", callback_data="yt:fmt:best"),
            InlineKeyboardButton(text="📺 1080p", callback_data="yt:fmt:1080"),
        ],
        [
            InlineKeyboardButton(text="📺 720p", callback_data="yt:fmt:720"),
            InlineKeyboardButton(text="📺 480p", callback_data="yt:fmt:480"),
        ],
        [
            InlineKeyboardButton(text="🎵 Audio Only (MP3)", callback_data="yt:fmt:audio"),
            InlineKeyboardButton(text="🎵 Audio (FLAC)", callback_data="yt:fmt:flac"),
        ],
        [InlineKeyboardButton(text="🎞 MP4 Reconvert (Best)", callback_data="yt:fmt:mp4")],
        [
            InlineKeyboardButton(text="🎞 MP4 Reconvert 1080p", callback_data="yt:fmt:mp4_1080"),
            InlineKeyboardButton(text="🎞 MP4 Reconvert 720p", callback_data="yt:fmt:mp4_720"),
        ],
        [InlineKeyboardButton(text="🎞 MP4 Reconvert 480p", callback_data="yt:fmt:mp4_480")],
        [InlineKeyboardButton(text="❌ Cancel", callback_data="yt:cancel")],
    ])


def ytdlp_cancel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Cancel Download", callback_data="yt:kill")],
    ])
