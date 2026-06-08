import logging
from typing import List

import httpx

from core.config import settings
from models.asp import TradeRemind, TgTokenRequest, UserTg

logger = logging.getLogger(__name__)


class ASPApiService:
    def __init__(self) -> None:
        self.base_url = settings.asp_api_url.rstrip("/")
        self.headers = {
            "TgBot-Service-Password": settings.service_password,
            "Content-Type": "application/json",
        }
        self.timeout = 15.0
        # Disable SSL verification for self-signed certificates
        # * Remove this in production with valid certificates
        self.verify = False

    async def bind_tg_token(self, tg_token: str, tg_id: str) -> bool:
        """Bind telegram account using auth token. POST /api/user/tgToken."""
        url = f"{self.base_url}/api/user/tgToken"
        payload = TgTokenRequest(tg_token=tg_token, tg_id=tg_id).model_dump(by_alias=True)

        try:
            async with httpx.AsyncClient(timeout=self.timeout, verify=self.verify) as client:
                response = await client.post(url, json=payload, headers=self.headers)

            if response.status_code in (200, 202):
                logger.info("TG token bound successfully tg_id=%s", tg_id)
                return True

            logger.warning(
                "Failed to bind TG token tg_id=%s status=%s body=%s",
                tg_id, response.status_code, response.text,
            )
            return False

        except httpx.RequestError as exc:
            logger.exception("Request error while binding TG token tg_id=%s: %s", tg_id, exc)
            return False

    async def get_all_users(self) -> List[UserTg]:
        """Fetch all users. GET /api/user."""
        url = f"{self.base_url}/api/user/user"

        try:
            async with httpx.AsyncClient(timeout=self.timeout, verify=self.verify) as client:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()

            users = [UserTg(**item) for item in response.json()]
            logger.info("Fetched %s users", len(users))
            return users

        except httpx.HTTPStatusError as exc:
            logger.error(
                "HTTP error while fetching users: status=%s body=%s",
                exc.response.status_code, exc.response.text,
            )
            return []
        except Exception as exc:
            logger.exception("Unexpected error while fetching users: %s", exc)
            return []

    async def get_actual_reminders(self) -> List[TradeRemind]:
        """Fetch all actual (not yet sent) reminders. GET /api/tradeRemind/byuser/actual."""
        url = f"{self.base_url}/api/tradeRemind/byuser/actual"

        try:
            async with httpx.AsyncClient(timeout=self.timeout, verify=self.verify) as client:
                response = await client.get(url, headers=self.headers)
                response.raise_for_status()

            reminders = [TradeRemind(**item) for item in response.json()]
            logger.info("Fetched %s actual reminders", len(reminders))
            return reminders

        except httpx.HTTPStatusError as exc:
            logger.error(
                "HTTP error while fetching actual reminders: status=%s body=%s",
                exc.response.status_code, exc.response.text,
            )
            return []
        except Exception as exc:
            logger.exception("Unexpected error while fetching actual reminders: %s", exc)
            return []

    async def delete_reminder(self, remind_id: int) -> bool:
        """Delete actual reminder by id. DELETE /api/tradeRemind/byuser/actual/{remindId}."""
        url = f"{self.base_url}/api/tradeRemind/byuser/actual/{remind_id}"

        try:
            async with httpx.AsyncClient(timeout=self.timeout, verify=self.verify) as client:
                response = await client.delete(url, headers=self.headers)

            if response.status_code == 204:
                logger.info("Reminder deleted remind_id=%s", remind_id)
                return True

            logger.warning(
                "Failed to delete reminder remind_id=%s status=%s body=%s",
                remind_id, response.status_code, response.text,
            )
            return False

        except httpx.RequestError as exc:
            logger.exception("Request error while deleting reminder remind_id=%s: %s", remind_id, exc)
            return False