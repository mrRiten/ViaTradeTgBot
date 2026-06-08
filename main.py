import asyncio
import logging

from aiogram import Bot, Dispatcher
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.handlers import router as bot_router
from core.config import settings
from core.logger import setup_logging
from jobs.scheduler import check_and_send_reminders


async def main() -> None:
    setup_logging()
    logger = logging.getLogger(__name__)

    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(bot_router)

    scheduler = AsyncIOScheduler(timezone=settings.timezone)
    scheduler.add_job(
        check_and_send_reminders,
        trigger="cron",
        minute="*",
        second=0,
        args=[bot],
        id="reminder_job",
        replace_existing=True,
    )
    scheduler.start()

    logger.info("Bot and scheduler started")

    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown()
        await bot.session.close()
        logger.info("Bot stopped")
        

if __name__ == "__main__":
    asyncio.run(main())
