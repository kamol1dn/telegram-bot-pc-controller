import asyncio
import re
from datetime import datetime

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot.keyboards.main_menu import back_button

router = Router()

# Active timers per chat: {chat_id: {timer_id: asyncio.Task}}
_active_timers: dict[int, dict[str, asyncio.Task]] = {}
_timer_counter = 0


def _parse_duration(text: str) -> int | None:
    """Parse duration string like '25m', '1h30m', '90s' into seconds."""
    pattern = r"(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)s)?"
    match = re.fullmatch(pattern, text.strip())
    if not match:
        return None
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    total = hours * 3600 + minutes * 60 + seconds
    return total if total > 0 else None


@router.callback_query(F.data == "menu:timer")
async def cb_timer_menu(callback: CallbackQuery):
    text = (
        "⏱ <b>Timer</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Set a countdown timer that pings you.\n\n"
        "<code>/timer 25m</code> — 25 minutes\n"
        "<code>/timer 1h30m</code> — 1.5 hours\n"
        "<code>/timer 90s</code> — 90 seconds\n"
        "<code>/timers</code> — list active timers"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("timer"))
async def cmd_timer(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: <code>/timer 25m</code>")
        return

    duration = _parse_duration(args[1])
    if duration is None:
        await message.answer("❌ Invalid format. Use: <code>25m</code>, <code>1h30m</code>, <code>90s</code>")
        return

    global _timer_counter
    _timer_counter += 1
    timer_id = f"t{_timer_counter}"
    chat_id = message.chat.id

    if chat_id not in _active_timers:
        _active_timers[chat_id] = {}

    cancel_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Cancel", callback_data=f"timer:cancel:{timer_id}")]
    ])

    mins = duration // 60
    secs = duration % 60
    time_str = f"{mins}m{secs}s" if secs else f"{mins}m"
    if mins >= 60:
        time_str = f"{mins // 60}h{mins % 60}m"

    msg = await message.answer(
        f"⏱ Timer <b>#{timer_id}</b> set for <b>{time_str}</b>",
        reply_markup=cancel_kb,
    )

    async def timer_task():
        try:
            await asyncio.sleep(duration)
            await message.answer(
                f"🔔 <b>Timer #{timer_id} is up!</b>\n\n⏱ {time_str} elapsed!",
            )
        except asyncio.CancelledError:
            pass
        finally:
            if chat_id in _active_timers:
                _active_timers[chat_id].pop(timer_id, None)

    task = asyncio.create_task(timer_task())
    _active_timers[chat_id][timer_id] = task


@router.callback_query(F.data.startswith("timer:cancel:"))
async def cb_cancel_timer(callback: CallbackQuery):
    timer_id = callback.data.split(":")[2]
    chat_id = callback.message.chat.id

    if chat_id in _active_timers and timer_id in _active_timers[chat_id]:
        _active_timers[chat_id][timer_id].cancel()
        del _active_timers[chat_id][timer_id]
        await callback.message.edit_text(f"❌ Timer #{timer_id} cancelled.")
        await callback.answer("Timer cancelled")
    else:
        await callback.answer("Timer not found or already finished")


@router.message(Command("timers"))
async def cmd_timers(message: Message):
    chat_id = message.chat.id
    timers = _active_timers.get(chat_id, {})

    if not timers:
        await message.answer("⏱ No active timers.", reply_markup=back_button())
        return

    lines = ["⏱ <b>Active Timers</b>", "━━━━━━━━━━━━━━━━━━━━━"]
    for tid, task in timers.items():
        status = "🟢 Running" if not task.done() else "✅ Done"
        lines.append(f"  • #{tid}: {status}")

    await message.answer("\n".join(lines), reply_markup=back_button())
