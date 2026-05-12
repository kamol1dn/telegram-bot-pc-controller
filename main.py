import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import BOT_TOKEN, ALLOWED_USER_ID
from bot.middlewares.auth import AuthMiddleware

# Import all routers
from bot.handlers.start import router as start_router
from bot.handlers.system import router as system_router
from bot.handlers.monitor import router as monitor_router
from bot.handlers.power import router as power_router
from bot.handlers.network import router as network_router
from bot.handlers.files import router as files_router
from bot.handlers.ytdlp import router as ytdlp_router
from bot.handlers.convert import router as convert_router
from bot.handlers.shell import router as shell_router
from bot.handlers.clipboard import router as clipboard_router
from bot.handlers.screenshot import router as screenshot_router
from bot.handlers.notes import router as notes_router
from bot.handlers.timer import router as timer_router
from bot.handlers.notify import router as notify_router
from bot.handlers.open_url import router as open_url_router


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    """Send a startup notification to the owner."""
    try:
        await bot.send_message(
            chat_id=ALLOWED_USER_ID,
            text="✅ <b>Laptop Controller is online!</b>\n\nType /start to open the control panel.",
        )
    except Exception as e:
        logger.warning(f"Could not send startup notification: {e}")


async def main():
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())

    # Register auth middleware globally (all updates go through this)
    dp.message.outer_middleware(AuthMiddleware())
    dp.callback_query.outer_middleware(AuthMiddleware())

    # Include all routers
    dp.include_routers(
        start_router,
        system_router,
        monitor_router,
        power_router,
        network_router,
        files_router,
        ytdlp_router,
        convert_router,
        shell_router,
        clipboard_router,
        screenshot_router,
        notes_router,
        timer_router,
        notify_router,
        open_url_router,
    )

    # Startup hook
    dp.startup.register(on_startup)

    logger.info("Bot starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
