import io
import os
import tempfile

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, BufferedInputFile

from bot.keyboards.main_menu import back_button

router = Router()


@router.callback_query(F.data == "menu:screenshot")
async def cb_screenshot(callback: CallbackQuery):
    await callback.answer("📸 Capturing...")
    await _take_and_send(callback.message)


@router.message(Command("screenshot"))
async def cmd_screenshot(message: Message):
    await _take_and_send(message)


async def _take_and_send(message: Message):
    try:
        from PIL import ImageGrab

        img = ImageGrab.grab()

        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        buf.seek(0)

        photo = BufferedInputFile(buf.read(), filename="screenshot.png")
        await message.answer_photo(photo, caption="📸 Screenshot")

    except ImportError:
        await message.answer("❌ Pillow not installed: <code>pip install Pillow</code>")
    except Exception as e:
        await message.answer(f"❌ Screenshot failed: {e}", reply_markup=back_button())
