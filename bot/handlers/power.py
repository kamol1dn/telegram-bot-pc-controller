import asyncio
import subprocess

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot.keyboards.main_menu import back_button

router = Router()


def _power_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🔴 Shutdown", callback_data="pwr:shutdown"),
            InlineKeyboardButton(text="🔄 Reboot", callback_data="pwr:reboot"),
        ],
        [
            InlineKeyboardButton(text="😴 Sleep", callback_data="pwr:sleep"),
            InlineKeyboardButton(text="🔒 Lock", callback_data="pwr:lock"),
        ],
        [
            InlineKeyboardButton(text="❌ Cancel Pending", callback_data="pwr:cancel"),
        ],
        [InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back")],
    ])


def _confirm_keyboard(action: str, delay: int = 0) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Confirm", callback_data=f"pwr:confirm:{action}:{delay}"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="pwr:menu"),
        ]
    ])


@router.callback_query(F.data == "menu:power")
async def cb_power_menu(callback: CallbackQuery):
    text = (
        "⚡ <b>Power Control</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Choose an action:"
    )
    await callback.message.edit_text(text, reply_markup=_power_menu_keyboard())
    await callback.answer()


@router.callback_query(F.data == "pwr:menu")
async def cb_power_back(callback: CallbackQuery):
    text = (
        "⚡ <b>Power Control</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Choose an action:"
    )
    await callback.message.edit_text(text, reply_markup=_power_menu_keyboard())
    await callback.answer()


@router.message(Command("shutdown"))
async def cmd_shutdown(message: Message):
    args = message.text.split()
    delay = int(args[1]) if len(args) > 1 else 0
    text = f"🔴 <b>Shutdown</b> in <b>{delay} min</b>?\n\nThis will shut down your laptop."
    await message.answer(text, reply_markup=_confirm_keyboard("shutdown", delay * 60))


@router.callback_query(F.data == "pwr:shutdown")
async def cb_shutdown(callback: CallbackQuery):
    text = "🔴 <b>Shutdown now?</b>\n\nUse /shutdown <minutes> for a delayed shutdown."
    await callback.message.edit_text(text, reply_markup=_confirm_keyboard("shutdown", 0))
    await callback.answer()


@router.message(Command("reboot"))
async def cmd_reboot(message: Message):
    args = message.text.split()
    delay = int(args[1]) if len(args) > 1 else 0
    text = f"🔄 <b>Reboot</b> in <b>{delay} min</b>?"
    await message.answer(text, reply_markup=_confirm_keyboard("reboot", delay * 60))


@router.callback_query(F.data == "pwr:reboot")
async def cb_reboot(callback: CallbackQuery):
    text = "🔄 <b>Reboot now?</b>"
    await callback.message.edit_text(text, reply_markup=_confirm_keyboard("reboot", 0))
    await callback.answer()


@router.callback_query(F.data == "pwr:sleep")
async def cb_sleep(callback: CallbackQuery):
    text = "😴 <b>Put laptop to sleep?</b>"
    await callback.message.edit_text(text, reply_markup=_confirm_keyboard("sleep", 0))
    await callback.answer()


@router.callback_query(F.data == "pwr:lock")
async def cb_lock(callback: CallbackQuery):
    text = "🔒 <b>Lock screen?</b>"
    await callback.message.edit_text(text, reply_markup=_confirm_keyboard("lock", 0))
    await callback.answer()


@router.callback_query(F.data.startswith("pwr:confirm:"))
async def cb_confirm(callback: CallbackQuery):
    parts = callback.data.split(":")
    action = parts[2]
    delay = int(parts[3]) if len(parts) > 3 else 0

    try:
        if action == "shutdown":
            subprocess.Popen(f"shutdown /s /t {delay}", shell=True)
            msg = f"🔴 Shutdown scheduled in {delay}s" if delay > 0 else "🔴 Shutting down..."
        elif action == "reboot":
            subprocess.Popen(f"shutdown /r /t {delay}", shell=True)
            msg = f"🔄 Reboot scheduled in {delay}s" if delay > 0 else "🔄 Rebooting..."
        elif action == "sleep":
            subprocess.Popen("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
            msg = "😴 Going to sleep..."
        elif action == "lock":
            subprocess.Popen("rundll32.exe user32.dll,LockWorkStation", shell=True)
            msg = "🔒 Screen locked"
        else:
            msg = "❓ Unknown action"

        await callback.message.edit_text(msg, reply_markup=back_button())
    except Exception as e:
        await callback.message.edit_text(f"❌ Error: {e}", reply_markup=back_button())
    await callback.answer()


@router.callback_query(F.data == "pwr:cancel")
async def cb_cancel_shutdown(callback: CallbackQuery):
    try:
        subprocess.Popen("shutdown /a", shell=True)
        await callback.message.edit_text(
            "✅ Pending shutdown/reboot cancelled.",
            reply_markup=_power_menu_keyboard(),
        )
    except Exception as e:
        await callback.message.edit_text(f"❌ Error: {e}", reply_markup=back_button())
    await callback.answer()


@router.message(Command("sleep"))
async def cmd_sleep(message: Message):
    text = "😴 <b>Put laptop to sleep?</b>"
    await message.answer(text, reply_markup=_confirm_keyboard("sleep", 0))


@router.message(Command("lock"))
async def cmd_lock(message: Message):
    text = "🔒 <b>Lock screen?</b>"
    await message.answer(text, reply_markup=_confirm_keyboard("lock", 0))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message):
    try:
        subprocess.Popen("shutdown /a", shell=True)
        await message.answer("✅ Pending shutdown/reboot cancelled.", reply_markup=back_button())
    except Exception as e:
        await message.answer(f"❌ Error: {e}", reply_markup=back_button())
