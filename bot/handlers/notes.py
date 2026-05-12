from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot.services.notes_service import get_notes, add_note, clear_notes
from bot.keyboards.main_menu import back_button

router = Router()


def _notes_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🗑 Clear All", callback_data="notes:clear"),
            InlineKeyboardButton(text="🔄 Refresh", callback_data="notes:refresh"),
        ],
        [InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back")],
    ])


def _build_notes_text() -> str:
    notes = get_notes()
    lines = ["📝 <b>Quick Notes</b>", "━━━━━━━━━━━━━━━━━━━━━"]
    if not notes:
        lines.append("\n<i>No notes yet.</i>")
        lines.append("\nAdd: <code>/notes add your text here</code>")
    else:
        lines.append(f"\n📊 {len(notes)} notes:\n")
        for i, note in enumerate(notes[-20:], 1):  # Show last 20
            lines.append(f"  {i}. {_escape(note)}")
        if len(notes) > 20:
            lines.insert(3, f"<i>(showing last 20 of {len(notes)})</i>")
    return "\n".join(lines)


@router.callback_query(F.data == "menu:notes")
async def cb_notes_menu(callback: CallbackQuery):
    text = _build_notes_text()
    await callback.message.edit_text(text, reply_markup=_notes_keyboard())
    await callback.answer()


@router.callback_query(F.data == "notes:refresh")
async def cb_notes_refresh(callback: CallbackQuery):
    text = _build_notes_text()
    try:
        await callback.message.edit_text(text, reply_markup=_notes_keyboard())
    except Exception:
        pass
    await callback.answer("🔄 Refreshed")


@router.callback_query(F.data == "notes:clear")
async def cb_notes_clear(callback: CallbackQuery):
    clear_notes()
    text = _build_notes_text()
    await callback.message.edit_text(text, reply_markup=_notes_keyboard())
    await callback.answer("🗑 Notes cleared")


@router.message(Command("notes"))
async def cmd_notes(message: Message):
    args = message.text.split(maxsplit=2)

    if len(args) >= 3 and args[1].lower() == "add":
        note_text = args[2]
        count = add_note(note_text)
        await message.answer(f"✅ Note added (#{count})", reply_markup=back_button())
    elif len(args) >= 2 and args[1].lower() == "clear":
        clear_notes()
        await message.answer("🗑 All notes cleared.", reply_markup=back_button())
    else:
        text = _build_notes_text()
        await message.answer(text, reply_markup=_notes_keyboard())


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
