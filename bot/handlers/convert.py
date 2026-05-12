import os

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from bot.states.convert import ConvertState
from bot.services.convert_service import convert_file, AUDIO_FORMATS, VIDEO_FORMATS
from bot.keyboards.main_menu import back_button
from bot.config import DOWNLOADS_DIR

router = Router()

MAX_SEND_SIZE = 50 * 1024 * 1024


def _convert_format_keyboard() -> InlineKeyboardMarkup:
    buttons = []
    row = []
    for fmt in AUDIO_FORMATS:
        row.append(InlineKeyboardButton(text=f"🎵 {fmt.upper()}", callback_data=f"conv:fmt:{fmt}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
        row = []
    for fmt in VIDEO_FORMATS:
        row.append(InlineKeyboardButton(text=f"🎬 {fmt.upper()}", callback_data=f"conv:fmt:{fmt}"))
        if len(row) == 3:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton(text="❌ Cancel", callback_data="conv:cancel")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.callback_query(F.data == "menu:convert")
async def cb_convert_menu(callback: CallbackQuery, state: FSMContext):
    await state.set_state(ConvertState.waiting_file)
    text = (
        "🔄 <b>FFmpeg Converter</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Send me a file to convert.\n"
        "Or use: <code>/convert</code>"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("convert"))
async def cmd_convert(message: Message, state: FSMContext):
    await state.set_state(ConvertState.waiting_file)
    await message.answer("🔄 Send me a file to convert:")


@router.message(ConvertState.waiting_file, F.document)
async def handle_convert_file(message: Message, state: FSMContext, bot: Bot):
    doc = message.document
    filename = doc.file_name or "file"
    filepath = os.path.join(DOWNLOADS_DIR, filename)

    msg = await message.answer(f"📥 Downloading <b>{filename}</b>...")
    try:
        await bot.download(doc, destination=filepath)
    except Exception as e:
        await msg.edit_text(f"❌ Download failed: {e}")
        return

    await state.set_state(ConvertState.picking_format)
    await state.update_data(input_file=filepath)

    text = f"📄 <b>{filename}</b>\n\nPick output format:"
    await msg.edit_text(text, reply_markup=_convert_format_keyboard())


@router.callback_query(F.data.startswith("conv:fmt:"))
async def cb_pick_convert_format(callback: CallbackQuery, state: FSMContext):
    fmt = callback.data.split(":")[2]
    data = await state.get_data()
    input_file = data.get("input_file")

    if not input_file or not os.path.isfile(input_file):
        await callback.answer("❌ Input file not found")
        await state.clear()
        return

    await state.set_state(ConvertState.converting)
    await callback.answer(f"🔄 Converting to {fmt.upper()}...")

    chat_id = callback.message.chat.id
    message_id = callback.message.message_id
    bot = callback.bot

    await bot.edit_message_text(
        text=f"🔄 <b>Converting to {fmt.upper()}...</b>",
        chat_id=chat_id, message_id=message_id,
    )

    async def progress_cb(text: str):
        try:
            await bot.edit_message_text(
                text=text, chat_id=chat_id, message_id=message_id,
            )
        except Exception:
            pass

    output_path, error = await convert_file(input_file, fmt, progress_cb)
    await state.clear()

    if error:
        await bot.edit_message_text(
            text=f"❌ <b>Conversion failed</b>\n\n<pre>{error}</pre>",
            chat_id=chat_id, message_id=message_id,
            reply_markup=back_button(),
        )
        return

    if output_path and os.path.isfile(output_path):
        size = os.path.getsize(output_path)
        fname = os.path.basename(output_path)

        if size <= MAX_SEND_SIZE:
            await bot.edit_message_text(
                text=f"📤 Sending <b>{fname}</b>...",
                chat_id=chat_id, message_id=message_id,
            )
            file = FSInputFile(output_path)
            await bot.send_document(chat_id=chat_id, document=file, caption=f"🔄 {fname}")
            await bot.edit_message_text(
                text=f"✅ <b>Converted!</b> {fname}",
                chat_id=chat_id, message_id=message_id,
                reply_markup=back_button(),
            )
        else:
            from bot.services.system_info import format_bytes
            await bot.edit_message_text(
                text=(
                    f"✅ <b>Converted!</b>\n\n"
                    f"📄 {fname}\n📏 {format_bytes(size)}\n"
                    f"📂 <code>{output_path}</code>\n\n"
                    f"⚠️ Too large for Telegram (>50MB)"
                ),
                chat_id=chat_id, message_id=message_id,
                reply_markup=back_button(),
            )


@router.callback_query(F.data == "conv:cancel")
async def cb_convert_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Conversion cancelled.", reply_markup=back_button())
    await callback.answer()
