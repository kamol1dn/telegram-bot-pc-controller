from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from bot.services.system_info import (
    build_stats_text,
    get_local_ips,
    get_public_ip,
    get_battery,
    get_uptime,
    get_top_processes,
    _progress_bar,
)
from bot.keyboards.main_menu import back_button

from datetime import timedelta

router = Router()


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    text = build_stats_text()
    await message.answer(text, reply_markup=back_button())


@router.callback_query(F.data == "menu:stats")
async def cb_stats(callback: CallbackQuery):
    text = build_stats_text()
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("ip"))
async def cmd_ip(message: Message):
    msg = await message.answer("🔍 Fetching IP info...")
    public_ip = await get_public_ip()
    local_ips = get_local_ips()

    lines = ["🌐 <b>IP Address Info</b>", "━━━━━━━━━━━━━━━━━━━━━"]
    lines.append(f"\n🌍 <b>Public IP:</b> <code>{public_ip}</code>")
    lines.append(f"\n🏠 <b>Local IPs:</b>")
    for ip in local_ips:
        lines.append(f"   • <code>{ip}</code>")

    await msg.edit_text("\n".join(lines), reply_markup=back_button())


@router.message(Command("battery"))
async def cmd_battery(message: Message):
    bat = get_battery()
    if not bat:
        await message.answer("🔋 No battery detected (desktop?)", reply_markup=back_button())
        return

    icon = "🔌" if bat["plugged"] else "🔋"
    status = "Charging" if bat["plugged"] else "Discharging"
    bar = _progress_bar(bat["percent"])
    time_left = ""
    if bat["secs_left"] and not bat["plugged"]:
        time_left = f"\n⏱ Time remaining: {timedelta(seconds=bat['secs_left'])}"

    text = (
        f"{icon} <b>Battery</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"Level: {bat['percent']}% {bar}\n"
        f"Status: {status}{time_left}"
    )
    await message.answer(text, reply_markup=back_button())


@router.message(Command("uptime"))
async def cmd_uptime(message: Message):
    up = get_uptime()
    text = (
        f"⏰ <b>Uptime</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕐 Up for: <code>{up['uptime']}</code>\n"
        f"🔄 Boot time: <code>{up['boot_time']}</code>"
    )
    await message.answer(text, reply_markup=back_button())


@router.message(Command("procs"))
async def cmd_procs(message: Message):
    procs = get_top_processes(15)
    lines = ["⚙️ <b>Top Processes (by CPU)</b>", "━━━━━━━━━━━━━━━━━━━━━", ""]
    lines.append("<pre>")
    lines.append(f"{'PID':>7}  {'CPU%':>5}  {'RAM%':>5}  Name")
    lines.append("─" * 40)
    for p in procs:
        name = p["name"][:20]
        lines.append(f"{p['pid']:>7}  {p['cpu']:>5.1f}  {p['ram']:>5.1f}  {name}")
    lines.append("</pre>")
    await message.answer("\n".join(lines), reply_markup=back_button())
