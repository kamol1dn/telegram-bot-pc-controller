from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def main_menu_keyboard() -> InlineKeyboardMarkup:
    """Build the main control panel menu."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📊 Stats", callback_data="menu:stats"),
            InlineKeyboardButton(text="🖥 Monitor", callback_data="menu:monitor"),
            InlineKeyboardButton(text="⚡ Power", callback_data="menu:power"),
        ],
        [
            InlineKeyboardButton(text="🌐 Network", callback_data="menu:network"),
            InlineKeyboardButton(text="📁 Files", callback_data="menu:files"),
            InlineKeyboardButton(text="📥 Download", callback_data="menu:download"),
        ],
        [
            InlineKeyboardButton(text="🔄 Convert", callback_data="menu:convert"),
            InlineKeyboardButton(text="💻 Shell", callback_data="menu:shell"),
            InlineKeyboardButton(text="📋 Clipboard", callback_data="menu:clip"),
        ],
        [
            InlineKeyboardButton(text="📸 Screenshot", callback_data="menu:screenshot"),
            InlineKeyboardButton(text="📝 Notes", callback_data="menu:notes"),
            InlineKeyboardButton(text="⏱ Timer", callback_data="menu:timer"),
        ],
        [
            InlineKeyboardButton(text="🔔 Notify", callback_data="menu:notify"),
            InlineKeyboardButton(text="🌍 Open", callback_data="menu:open"),
        ],
    ])


def back_button() -> InlineKeyboardMarkup:
    """Single back-to-menu button."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back")]
    ])
