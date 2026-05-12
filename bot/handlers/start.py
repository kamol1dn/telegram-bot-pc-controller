from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery

from bot.keyboards.main_menu import main_menu_keyboard

router = Router()

WELCOME_TEXT = (
    "🎛 <b>Laptop Controller</b>\n"
    "━━━━━━━━━━━━━━━━━━━━━\n"
    "Your personal control panel.\n"
    "Pick a tool from the menu below:"
)


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(WELCOME_TEXT, reply_markup=main_menu_keyboard())


@router.callback_query(F.data == "menu:back")
async def cb_back_to_menu(callback: CallbackQuery):
    await callback.message.edit_text(WELCOME_TEXT, reply_markup=main_menu_keyboard())
    await callback.answer()
