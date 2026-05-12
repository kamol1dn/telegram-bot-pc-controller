import os

from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext

from bot.states.files import FileExplorerState
from bot.keyboards.files import (
    file_browser_keyboard, file_action_keyboard, drives_keyboard,
    delete_confirm_keyboard,
)
from bot.services.file_service import (
    list_directory, get_file_info, delete_file, get_drives, format_file_size,
)
from bot.keyboards.main_menu import back_button
from bot.config import DOWNLOADS_DIR

router = Router()

MAX_SEND_SIZE = 50 * 1024 * 1024  # 50MB


async def _show_dir(message_or_callback, path: str, state: FSMContext, page: int = 0):
    """Show directory contents."""
    items = list_directory(path)
    await state.set_state(FileExplorerState.browsing)
    await state.update_data(current_path=path, page=page, items_count=len(items), items=items)

    short_path = path
    if len(short_path) > 40:
        short_path = "..." + short_path[-37:]

    text = (
        f"📁 <b>File Explorer</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📂 <code>{short_path}</code>\n"
        f"📊 {len(items)} items"
    )
    kb = file_browser_keyboard(path, page, items)

    if isinstance(message_or_callback, CallbackQuery):
        try:
            await message_or_callback.message.edit_text(text, reply_markup=kb)
        except Exception:
            await message_or_callback.message.answer(text, reply_markup=kb)
    else:
        await message_or_callback.answer(text, reply_markup=kb)


@router.message(Command("files"))
async def cmd_files(message: Message, state: FSMContext):
    args = message.text.split(maxsplit=1)
    path = args[1] if len(args) > 1 else DOWNLOADS_DIR
    if not os.path.isdir(path):
        await message.answer(f"❌ Not a directory: <code>{path}</code>")
        return
    await _show_dir(message, path, state)


@router.callback_query(F.data == "menu:files")
async def cb_files_menu(callback: CallbackQuery, state: FSMContext):
    await _show_dir(callback, DOWNLOADS_DIR, state)
    await callback.answer()


@router.callback_query(F.data.startswith("fex:cd:") | F.data.startswith("fex:cd_i:"))
async def cb_cd(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    items = data.get("items", [])
    current = data.get("current_path", DOWNLOADS_DIR)
    if callback.data.startswith("fex:cd_i:"):
        try:
            idx = int(callback.data.split(":", 2)[2])
            item = items[idx] if 0 <= idx < len(items) else None
            dirname = item["name"] if item else None
        except (ValueError, KeyError, TypeError):
            dirname = None
    else:
        dirname = callback.data.split(":", 2)[2]

    if not dirname:
        await callback.answer("❌ Directory not found")
        return

    new_path = os.path.join(current, dirname)
    if os.path.isdir(new_path):
        await _show_dir(callback, new_path, state)
    else:
        await callback.answer("❌ Directory not found")
    await callback.answer()


@router.callback_query(F.data == "fex:up")
async def cb_up(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    current = data.get("current_path", DOWNLOADS_DIR)
    parent = os.path.dirname(current)
    if parent and parent != current:
        await _show_dir(callback, parent, state)
    else:
        await callback.answer("Already at root")
    await callback.answer()


@router.callback_query(F.data.startswith("fex:page:"))
async def cb_page(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split(":")[2])
    data = await state.get_data()
    current = data.get("current_path", DOWNLOADS_DIR)
    await _show_dir(callback, current, state, page)
    await callback.answer()


@router.callback_query(F.data == "fex:drives")
async def cb_drives(callback: CallbackQuery, state: FSMContext):
    drives = get_drives()
    text = "💿 <b>Available Drives</b>\n━━━━━━━━━━━━━━━━━━━━━"
    await callback.message.edit_text(text, reply_markup=drives_keyboard(drives))
    await callback.answer()


@router.callback_query(F.data.startswith("fex:drive:"))
async def cb_drive(callback: CallbackQuery, state: FSMContext):
    drive = callback.data.split(":", 2)[2]
    await _show_dir(callback, drive, state)
    await callback.answer()


@router.callback_query(F.data.startswith("fex:file:") | F.data.startswith("fex:file_i:"))
async def cb_file_selected(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    items = data.get("items", [])
    current = data.get("current_path", DOWNLOADS_DIR)
    if callback.data.startswith("fex:file_i:"):
        try:
            idx = int(callback.data.split(":", 2)[2])
            item = items[idx] if 0 <= idx < len(items) else None
            filename = item["name"] if item else None
        except (ValueError, KeyError, TypeError):
            filename = None
    else:
        filename = callback.data.split(":", 2)[2]

    if not filename:
        await callback.answer("❌ File not found")
        return

    filepath = os.path.join(current, filename)

    info = get_file_info(filepath)
    if not info:
        await callback.answer("❌ File not found")
        return

    await state.set_state(FileExplorerState.file_action)
    await state.update_data(selected_file=filepath)

    text = (
        f"📄 <b>File: {info['name']}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"📏 Size: {format_file_size(info['size'])}\n"
        f"📅 Modified: {info['modified']}\n"
        f"📅 Created: {info['created']}\n"
        f"📂 Path: <code>{info['path']}</code>"
    )
    await callback.message.edit_text(text, reply_markup=file_action_keyboard(filename))
    await callback.answer()


@router.callback_query(F.data == "fex:send")
async def cb_send_file(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    filepath = data.get("selected_file")
    if not filepath or not os.path.isfile(filepath):
        await callback.answer("❌ File not found")
        return

    size = os.path.getsize(filepath)
    if size > MAX_SEND_SIZE:
        await callback.answer(f"❌ File too large ({format_file_size(size)}). Max 50MB.")
        return

    await callback.answer("📤 Sending...")
    try:
        file = FSInputFile(filepath)
        await callback.message.answer_document(file, caption=f"📄 {os.path.basename(filepath)}")
    except Exception as e:
        await callback.message.answer(f"❌ Failed to send: {e}")


@router.callback_query(F.data == "fex:info")
async def cb_file_info(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    filepath = data.get("selected_file")
    info = get_file_info(filepath)
    if info:
        await callback.answer(
            f"Size: {format_file_size(info['size'])}\n"
            f"Modified: {info['modified']}",
            show_alert=True,
        )
    else:
        await callback.answer("❌ File not found")


@router.callback_query(F.data == "fex:delete")
async def cb_delete_prompt(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    filepath = data.get("selected_file")
    name = os.path.basename(filepath) if filepath else "?"
    text = f"🗑 <b>Delete {name}?</b>\n\nThis cannot be undone."
    await callback.message.edit_text(text, reply_markup=delete_confirm_keyboard())
    await callback.answer()


@router.callback_query(F.data == "fex:confirm_delete")
async def cb_confirm_delete(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    filepath = data.get("selected_file")
    if filepath and delete_file(filepath):
        await callback.answer("✅ Deleted")
        # Go back to directory
        current = data.get("current_path", DOWNLOADS_DIR)
        await _show_dir(callback, current, state)
    else:
        await callback.answer("❌ Failed to delete")


@router.callback_query(F.data == "fex:back")
async def cb_back_to_dir(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    current = data.get("current_path", DOWNLOADS_DIR)
    await _show_dir(callback, current, state)
    await callback.answer()


@router.callback_query(F.data == "fex:upload")
async def cb_upload_prompt(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    current = data.get("current_path", DOWNLOADS_DIR)
    await state.set_state(FileExplorerState.waiting_upload)
    text = (
        f"📤 <b>Upload File</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Send me a file and I'll save it to:\n"
        f"<code>{current}</code>\n\n"
        f"Or type /cancel to go back."
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(FileExplorerState.waiting_upload, F.document)
async def handle_upload(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    save_dir = data.get("current_path", DOWNLOADS_DIR)

    doc = message.document
    filename = doc.file_name or "uploaded_file"
    filepath = os.path.join(save_dir, filename)

    msg = await message.answer(f"📥 Downloading <b>{filename}</b>...")
    try:
        await bot.download(doc, destination=filepath)
        await msg.edit_text(
            f"✅ Saved to <code>{filepath}</code>\n"
            f"📏 Size: {format_file_size(doc.file_size or 0)}"
        )
    except Exception as e:
        await msg.edit_text(f"❌ Upload failed: {e}")

    await state.clear()


@router.callback_query(F.data == "fex:noop")
async def cb_noop(callback: CallbackQuery):
    await callback.answer()
