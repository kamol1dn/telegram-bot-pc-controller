from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def monitor_idle_keyboard() -> InlineKeyboardMarkup:
    """Keyboard when monitor is idle."""
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔄 Refresh", callback_data="mon:refresh"),
            InlineKeyboardButton(text="▶️ Start Live", callback_data="mon:start"),
        ],
        [InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back")],
    ])


def monitor_live_keyboard(wake_locked: bool = False) -> InlineKeyboardMarkup:
    """Keyboard during live monitoring."""
    buttons = []
    if not wake_locked:
        buttons.append([
            InlineKeyboardButton(text="🔒 Wake Lock (2h)", callback_data="mon:wakelock"),
            InlineKeyboardButton(text="⏹ Stop", callback_data="mon:stop"),
        ])
    else:
        buttons.append([
            InlineKeyboardButton(text="🔓 Unlock", callback_data="mon:unlock"),
            InlineKeyboardButton(text="⏹ Stop", callback_data="mon:stop"),
        ])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
