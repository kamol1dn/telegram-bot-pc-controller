import os

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext

from bot.states.ytdlp import YtdlpState
from bot.keyboards.ytdlp import ytdlp_format_keyboard, ytdlp_cancel_keyboard
from bot.services.ytdlp_service import get_video_info, download_video
from bot.keyboards.main_menu import back_button
from bot.config import DOWNLOADS_DIR

router = Router()

MAX_SEND_SIZE = 50 * 1024 * 1024


@router.callback_query(F.data == "menu:download")
async def cb_download_menu(callback: CallbackQuery, state: FSMContext):
    await state.set_state(YtdlpState.waiting_url)
    text = (
        "📥 <b>yt-dlp Downloader</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Send me a URL to download.\n"
        "Supports YouTube, Twitter, Instagram, etc.\n\n"
        "Or use: <code>/download URL</code>"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("download"))
async def cmd_download(message: Message, state: FSMContext):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await state.set_state(YtdlpState.waiting_url)
        await message.answer("📥 Send me a URL to download:")
        return
    url = args[1].strip()
    await _handle_url(message, state, url)


@router.message(YtdlpState.waiting_url)
async def handle_url_message(message: Message, state: FSMContext):
    url = message.text.strip() if message.text else ""
    if not url.startswith(("http://", "https://")):
        await message.answer("❌ Please send a valid URL (starting with http/https)")
        return
    await _handle_url(message, state, url)


async def _handle_url(message: Message, state: FSMContext, url: str):
    msg = await message.answer("🔍 Fetching video info...")
    info = await get_video_info(url)

    await state.set_state(YtdlpState.picking_format)
    await state.update_data(url=url, info=info)

    if info:
        dur = ""
        if info.get("duration"):
            mins = info["duration"] // 60
            secs = info["duration"] % 60
            dur = f"\n⏱ Duration: {mins}:{secs:02d}"
        text = (
            f"🎬 <b>{info['title']}</b>\n"
            f"👤 {info['uploader']}{dur}\n\n"
            f"Pick a format:"
        )
    else:
        text = "📥 <b>Download</b>\n\nCouldn't fetch info. Pick a format anyway:"

    await msg.edit_text(text, reply_markup=ytdlp_format_keyboard(url))


@router.callback_query(F.data.startswith("yt:fmt:"))
async def cb_pick_format(callback: CallbackQuery, state: FSMContext):
    format_key = callback.data.split(":")[2]
    data = await state.get_data()
    url = data.get("url")

    if not url:
        await callback.answer("❌ No URL set")
        return

    await state.set_state(YtdlpState.downloading)
    await callback.answer("📥 Starting download...")

    chat_id = callback.message.chat.id
    message_id = callback.message.message_id
    bot = callback.bot

    await bot.edit_message_text(
        text="📥 <b>Starting download...</b>",
        chat_id=chat_id,
        message_id=message_id,
        reply_markup=ytdlp_cancel_keyboard(),
    )

    async def progress_cb(text: str):
        try:
            await bot.edit_message_text(
                text=text, chat_id=chat_id, message_id=message_id,
                reply_markup=ytdlp_cancel_keyboard(),
            )
        except Exception:
            pass

    filepath, error = await download_video(url, format_key, progress_cb)
    await state.clear()

    if error:
        await bot.edit_message_text(
            text=f"❌ <b>Download failed</b>\n\n<pre>{error}</pre>",
            chat_id=chat_id, message_id=message_id,
            reply_markup=back_button(),
        )
        return

    if filepath and os.path.isfile(filepath):
        size = os.path.getsize(filepath)
        fname = os.path.basename(filepath)

        if size <= MAX_SEND_SIZE:
            await bot.edit_message_text(
                text=f"📤 Sending <b>{fname}</b>...",
                chat_id=chat_id, message_id=message_id,
            )
            try:
                file = FSInputFile(filepath)
                await bot.send_document(chat_id=chat_id, document=file, caption=f"📥 {fname}")
            except Exception as e:
                await bot.send_message(chat_id=chat_id, text=f"❌ Send failed: {e}")
        else:
            from bot.services.system_info import format_bytes
            await bot.edit_message_text(
                text=(
                    f"✅ <b>Downloaded!</b>\n\n"
                    f"📄 {fname}\n"
                    f"📏 {format_bytes(size)}\n"
                    f"📂 <code>{filepath}</code>\n\n"
                    f"⚠️ File too large to send via Telegram (>50MB)"
                ),
                chat_id=chat_id, message_id=message_id,
                reply_markup=back_button(),
            )
    else:
        await bot.edit_message_text(
            text="✅ <b>Download complete!</b>\n\nFile saved to Downloads folder.",
            chat_id=chat_id, message_id=message_id,
            reply_markup=back_button(),
        )


@router.callback_query(F.data == "yt:cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Download cancelled.", reply_markup=back_button())
    await callback.answer()


@router.callback_query(F.data == "yt:kill")
async def cb_kill(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer("⚠️ Cancellation requested (download may still finish)")
    try:
        await callback.message.edit_text("⏹ Download cancelled.", reply_markup=back_button())
    except Exception:
        pass
