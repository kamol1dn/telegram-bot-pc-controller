import os
import webbrowser

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from bot.keyboards.main_menu import back_button

router = Router()


@router.callback_query(F.data == "menu:open")
async def cb_open_menu(callback: CallbackQuery):
    text = (
        "🌍 <b>Open</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Open a URL or file on your laptop.\n\n"
        "<code>/open https://example.com</code>\n"
        "<code>/open C:\\path\\to\\file.pdf</code>"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("open"))
async def cmd_open(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: <code>/open url_or_filepath</code>")
        return

    target = args[1].strip()

    try:
        if target.startswith(("http://", "https://")):
            webbrowser.open(target)
            await message.answer(f"🌍 Opened in browser:\n<code>{target}</code>", reply_markup=back_button())
        elif os.path.exists(target):
            os.startfile(target)
            await message.answer(f"📂 Opened:\n<code>{target}</code>", reply_markup=back_button())
        else:
            await message.answer(f"❌ Not found: <code>{target}</code>", reply_markup=back_button())
    except Exception as e:
        await message.answer(f"❌ Failed: {e}", reply_markup=back_button())
