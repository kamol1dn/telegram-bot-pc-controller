import asyncio

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton

from bot.keyboards.main_menu import back_button

router = Router()

MAX_OUTPUT = 4000  # Telegram message limit


@router.callback_query(F.data == "menu:shell")
async def cb_shell_menu(callback):
    text = (
        "💻 <b>Shell</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Run PowerShell commands remotely.\n\n"
        "Usage: <code>/sh command</code>\n"
        "Example: <code>/sh dir C:\\</code>\n"
        "Timeout: 60s"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("sh"))
async def cmd_shell(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: <code>/sh command</code>")
        return

    command = args[1]
    msg = await message.answer(f"💻 Running: <code>{_escape(command[:100])}</code>...")

    try:
        proc = await asyncio.create_subprocess_exec(
            "powershell", "-NoProfile", "-Command", command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        try:
            stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=60)
        except asyncio.TimeoutError:
            proc.kill()
            await msg.edit_text(
                f"⏰ <b>Timed out (60s)</b>\n\n<code>{_escape(command[:100])}</code>",
                reply_markup=back_button(),
            )
            return

        output = stdout.decode("utf-8", errors="replace").strip()
        exit_code = proc.returncode

        if not output:
            output = "(no output)"

        # Truncate if too long
        truncated = False
        if len(output) > MAX_OUTPUT:
            output = output[:MAX_OUTPUT]
            truncated = True

        icon = "✅" if exit_code == 0 else "❌"
        text = (
            f"{icon} <b>Exit code: {exit_code}</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"<pre>{_escape(output)}</pre>"
        )
        if truncated:
            text += "\n\n⚠️ <i>Output truncated (4000 char limit)</i>"

        await msg.edit_text(text, reply_markup=back_button())

    except Exception as e:
        await msg.edit_text(f"❌ Error: {_escape(str(e))}", reply_markup=back_button())


def _escape(text: str) -> str:
    """Escape HTML special chars."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
