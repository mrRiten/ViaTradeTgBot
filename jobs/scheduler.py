import logging

from aiogram import Bot

from services.api_service import ASPApiService
from services.reminder_service import ReminderService

logger = logging.getLogger(__name__)

api_service = ASPApiService()
reminder_service = ReminderService(api_service)


async def check_and_send_reminders(bot: Bot) -> None:
    logger.info("Scheduler triggered")
    await reminder_service.send_due_reminders(bot)
