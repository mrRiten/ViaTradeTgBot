import logging
from datetime import datetime

from aiogram import Bot
from aiogram.exceptions import TelegramBadRequest, TelegramForbiddenError

from services.api_service import ASPApiService

logger = logging.getLogger(__name__)


class ReminderService:
    def __init__(self, api_service: ASPApiService) -> None:
        self.api_service = api_service

    async def send_due_reminders(self, bot: Bot) -> None:
        """Main scheduler job: fetch users + actual reminders and send due ones."""
        logger.info("Starting reminder check job")

        users = await self.api_service.get_all_users()
        reminders = await self.api_service.get_actual_reminders()

        if not users or not reminders:
            logger.info("Nothing to process: users=%s reminders=%s", len(users), len(reminders))
            return

        # Build tg_id lookup by user id
        tg_by_user_id: dict[int, str] = {
            u.id: u.tg_id for u in users if u.tg_id
        }

        now = datetime.now()
        sent_count = 0

        for reminder in reminders:
            if reminder.date_time > now:
                continue

            tg_id = tg_by_user_id.get(reminder.user_id)
            if not tg_id:
                logger.warning("No tg_id for user_id=%s, skipping remind_id=%s", reminder.user_id, reminder.id)
                continue

            await self._send_and_cleanup(bot=bot, tg_id=tg_id, reminder=reminder)
            sent_count += 1

        logger.info("Reminder check job finished, sent=%s", sent_count)

    async def _send_and_cleanup(self, bot: Bot, tg_id: str, reminder) -> None:
        text = (
            f"⏰ Напоминание!\n\n"
            f"{reminder.text_remind}\n\n"
        )

        try:
            await bot.send_message(chat_id=tg_id, text=text)
            logger.info("Reminder sent remind_id=%s tg_id=%s", reminder.id, tg_id)

            deleted = await self.api_service.delete_reminder(reminder.id)
            if not deleted:
                logger.warning(
                    "Reminder sent but not removed on backend remind_id=%s *",
                    reminder.id,
                )

        except TelegramForbiddenError:
            logger.warning("User blocked bot tg_id=%s remind_id=%s", tg_id, reminder.id)
        except TelegramBadRequest as exc:
            logger.error(
                "Bad request remind_id=%s tg_id=%s error=%s",
                reminder.id, tg_id, exc,
            )
        except Exception as exc:
            logger.exception(
                "Unexpected error sending reminder remind_id=%s tg_id=%s: %s",
                reminder.id, tg_id, exc,
            )
