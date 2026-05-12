from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from bot.services.network_service import run_speedtest, run_ping, check_port, get_connections, scan_wifi
from bot.keyboards.main_menu import back_button

router = Router()


def _network_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🚀 Speedtest", callback_data="net:speedtest"),
            InlineKeyboardButton(text="📡 Ping", callback_data="net:ping_prompt"),
        ],
        [
            InlineKeyboardButton(text="🔌 Connections", callback_data="net:connections"),
            InlineKeyboardButton(text="📶 Wi-Fi Scan", callback_data="net:wifi"),
        ],
        [InlineKeyboardButton(text="◀️ Back to Menu", callback_data="menu:back")],
    ])


@router.callback_query(F.data == "menu:network")
async def cb_network_menu(callback: CallbackQuery):
    text = "🌐 <b>Network Tools</b>\n━━━━━━━━━━━━━━━━━━━━━\nPick a tool or use commands:\n<code>/ping host</code>\n<code>/port host port</code>"
    await callback.message.edit_text(text, reply_markup=_network_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "net:speedtest")
async def cb_speedtest(callback: CallbackQuery):
    await callback.answer("🚀 Running speedtest...")
    await callback.message.edit_text("🚀 <b>Running speedtest...</b>\nThis may take 30-60 seconds.")
    result = await run_speedtest()
    text = f"🚀 <b>Speedtest Results</b>\n━━━━━━━━━━━━━━━━━━━━━\n<pre>{result}</pre>"
    await callback.message.edit_text(text, reply_markup=_network_menu_kb())


@router.message(Command("speedtest"))
async def cmd_speedtest(message: Message):
    msg = await message.answer("🚀 <b>Running speedtest...</b>")
    result = await run_speedtest()
    text = f"🚀 <b>Speedtest Results</b>\n━━━━━━━━━━━━━━━━━━━━━\n<pre>{result}</pre>"
    await msg.edit_text(text, reply_markup=back_button())


@router.callback_query(F.data == "net:ping_prompt")
async def cb_ping_prompt(callback: CallbackQuery):
    text = "📡 <b>Ping</b>\n\nSend: <code>/ping hostname_or_ip</code>"
    await callback.message.edit_text(text, reply_markup=_network_menu_kb())
    await callback.answer()


@router.message(Command("ping"))
async def cmd_ping(message: Message):
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Usage: <code>/ping hostname_or_ip</code>")
        return
    host = args[1]
    msg = await message.answer(f"📡 Pinging <code>{host}</code>...")
    result = await run_ping(host)
    text = f"📡 <b>Ping: {host}</b>\n━━━━━━━━━━━━━━━━━━━━━\n<pre>{result}</pre>"
    await msg.edit_text(text, reply_markup=back_button())


@router.message(Command("port"))
async def cmd_port(message: Message):
    args = message.text.split()
    if len(args) < 3:
        await message.answer("Usage: <code>/port host port</code>")
        return
    host, port_str = args[1], args[2]
    try:
        port = int(port_str)
    except ValueError:
        await message.answer("❌ Port must be a number")
        return
    msg = await message.answer(f"🔌 Checking {host}:{port}...")
    is_open = await check_port(host, port)
    icon = "✅ Open" if is_open else "❌ Closed"
    await msg.edit_text(f"🔌 <b>{host}:{port}</b> — {icon}", reply_markup=back_button())


@router.callback_query(F.data == "net:connections")
async def cb_connections(callback: CallbackQuery):
    conns = await get_connections()
    lines = ["🔌 <b>Active Connections</b>", "━━━━━━━━━━━━━━━━━━━━━", "<pre>"]
    for c in conns:
        lines.append(f"{c['status']:12s} {c['remote']}")
    lines.append("</pre>")
    await callback.message.edit_text("\n".join(lines), reply_markup=_network_menu_kb())
    await callback.answer()


@router.message(Command("connections"))
async def cmd_connections(message: Message):
    conns = await get_connections()
    lines = ["🔌 <b>Active Connections</b>", "━━━━━━━━━━━━━━━━━━━━━", "<pre>"]
    for c in conns:
        lines.append(f"{c['status']:12s} {c['remote']}")
    lines.append("</pre>")
    await message.answer("\n".join(lines), reply_markup=back_button())


@router.callback_query(F.data == "net:wifi")
async def cb_wifi(callback: CallbackQuery):
    await callback.answer("📶 Scanning...")
    result = await scan_wifi()
    text = f"📶 <b>Wi-Fi Networks</b>\n━━━━━━━━━━━━━━━━━━━━━\n<pre>{result}</pre>"
    await callback.message.edit_text(text, reply_markup=_network_menu_kb())


@router.message(Command("wifi"))
async def cmd_wifi(message: Message):
    msg = await message.answer("📶 Scanning Wi-Fi networks...")
    result = await scan_wifi()
    text = f"📶 <b>Wi-Fi Networks</b>\n━━━━━━━━━━━━━━━━━━━━━\n<pre>{result}</pre>"
    await msg.edit_text(text, reply_markup=back_button())
