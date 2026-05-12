from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from bot.keyboards.main_menu import back_button

router = Router()


@router.callback_query(F.data == "menu:clip")
async def cb_clip_menu(callback: CallbackQuery):
    text = (
        "📋 <b>Clipboard</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "<code>/clip</code> — read clipboard\n"
        "<code>/clip set text here</code> — write to clipboard"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("clip"))
async def cmd_clip(message: Message):
    args = message.text.split(maxsplit=2)

    if len(args) >= 3 and args[1].lower() == "set":
        # Write to clipboard
        text_to_copy = args[2]
        try:
            import pyperclip
            pyperclip.copy(text_to_copy)
            await message.answer(
                f"✅ Copied to clipboard:\n<pre>{_escape(text_to_copy[:500])}</pre>",
                reply_markup=back_button(),
            )
        except Exception as e:
            await message.answer(f"❌ Failed: {e}", reply_markup=back_button())
    else:
        # Read clipboard
        try:
            import pyperclip
            content = pyperclip.paste()
            if not content:
                await message.answer("📋 Clipboard is empty", reply_markup=back_button())
            else:
                if len(content) > 3000:
                    content = content[:3000] + "\n...(truncated)"
                await message.answer(
                    f"📋 <b>Clipboard</b>\n━━━━━━━━━━━━━━━━━━━━━\n<pre>{_escape(content)}</pre>",
                    reply_markup=back_button(),
                )
        except Exception as e:
            await message.answer(f"❌ Failed: {e}", reply_markup=back_button())


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
