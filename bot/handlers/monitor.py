import asyncio

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from bot.services.system_info import build_stats_text
from bot.services.monitor_loop import get_monitor, remove_monitor, MonitorTask
from bot.keyboards.monitor import monitor_idle_keyboard, monitor_live_keyboard
from bot.keyboards.main_menu import back_button

router = Router()


def _build_idle_text() -> str:
    """Build monitor text when idle (same as stats but with monitor header)."""
    lines = ["🖥 <b>Monitor</b>", "━━━━━━━━━━━━━━━━━━━━━"]
    # Reuse stats text but strip its header
    stats = build_stats_text()
    # Remove first two lines (header + separator)
    stats_lines = stats.split("\n")[2:]
    lines.extend(stats_lines)
    return "\n".join(lines)


@router.message(Command("monitor"))
async def cmd_monitor(message: Message):
    text = _build_idle_text()
    await message.answer(text, reply_markup=monitor_idle_keyboard())


@router.callback_query(F.data == "menu:monitor")
async def cb_monitor_menu(callback: CallbackQuery):
    text = _build_idle_text()
    await callback.message.edit_text(text, reply_markup=monitor_idle_keyboard())
    await callback.answer()


@router.callback_query(F.data == "mon:refresh")
async def cb_refresh(callback: CallbackQuery):
    text = _build_idle_text()
    try:
        await callback.message.edit_text(text, reply_markup=monitor_idle_keyboard())
    except Exception:
        pass  # Message content didn't change
    await callback.answer("🔄 Refreshed")


@router.callback_query(F.data == "mon:start")
async def cb_start_live(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    message_id = callback.message.message_id
    bot = callback.bot

    monitor = get_monitor(chat_id)
    if monitor.is_running:
        await callback.answer("Already running!")
        return

    monitor = MonitorTask()
    # Store in registry
    from bot.services.monitor_loop import _active_monitors
    _active_monitors[chat_id] = monitor

    await callback.answer("▶️ Live monitor started")

    async def update_callback(text: str, is_final: bool):
        kb = monitor_idle_keyboard() if is_final else monitor_live_keyboard(monitor.is_wake_locked)
        try:
            await bot.edit_message_text(
                text=text,
                chat_id=chat_id,
                message_id=message_id,
                reply_markup=kb,
            )
        except Exception:
            pass  # Message not modified (same content)

    # Run monitor in background task
    monitor._task = asyncio.create_task(monitor.start(update_callback))


@router.callback_query(F.data == "mon:wakelock")
async def cb_wake_lock(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    monitor = get_monitor(chat_id)
    if monitor.is_running:
        monitor.enable_wake_lock()
        await callback.answer("🔒 Wake Lock enabled — 2 hours")
    else:
        await callback.answer("Monitor not running")


@router.callback_query(F.data == "mon:unlock")
async def cb_unlock(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    monitor = get_monitor(chat_id)
    if monitor.is_running:
        monitor.disable_wake_lock()
        await callback.answer("🔓 Wake Lock disabled — 30s remaining")
    else:
        await callback.answer("Monitor not running")


@router.callback_query(F.data == "mon:stop")
async def cb_stop(callback: CallbackQuery):
    chat_id = callback.message.chat.id
    remove_monitor(chat_id)
    text = _build_idle_text()
    try:
        await callback.message.edit_text(text, reply_markup=monitor_idle_keyboard())
    except Exception:
        pass
    await callback.answer("⏹ Monitor stopped")
