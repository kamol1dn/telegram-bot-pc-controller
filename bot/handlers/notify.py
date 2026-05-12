from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from bot.keyboards.main_menu import back_button

router = Router()


@router.callback_query(F.data == "menu:notify")
async def cb_notify_menu(callback: CallbackQuery):
    text = (
        "🔔 <b>Notification</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━\n"
        "Push a Windows notification to your laptop.\n\n"
        "Usage: <code>/notify Your message here</code>"
    )
    await callback.message.edit_text(text, reply_markup=back_button())
    await callback.answer()


@router.message(Command("notify"))
async def cmd_notify(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: <code>/notify message</code>")
        return

    text = args[1]
    try:
        from plyer import notification

        notification.notify(
            title="📬 Telegram Bot",
            message=text,
            app_name="Laptop Controller",
            timeout=10,
        )
        await message.answer(f"🔔 Notification sent:\n<i>{text}</i>", reply_markup=back_button())
    except ImportError:
        # Fallback to PowerShell toast
        import asyncio
        ps_cmd = (
            f'[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, '
            f'ContentType = WindowsRuntime] > $null; '
            f'$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent('
            f'[Windows.UI.Notifications.ToastTemplateType]::ToastText01); '
            f'$template.GetElementsByTagName("text").Item(0).AppendChild('
            f'$template.CreateTextNode("{text}")) > $null; '
            f'$toast = [Windows.UI.Notifications.ToastNotification]::new($template); '
            f'[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("Laptop Controller")'
            f'.Show($toast)'
        )
        proc = await asyncio.create_subprocess_exec(
            "powershell", "-NoProfile", "-Command", ps_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        await proc.communicate()
        await message.answer(f"🔔 Notification sent:\n<i>{text}</i>", reply_markup=back_button())
    except Exception as e:
        await message.answer(f"❌ Failed: {e}", reply_markup=back_button())
