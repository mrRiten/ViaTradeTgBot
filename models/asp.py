from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class UserTg(BaseModel):
    """User entity returned by /api/user."""
    model_config = ConfigDict(populate_by_name=True)

    id: int
    login: str
    tg_id: str | None = Field(default=None, alias="tgId")
    register_date: datetime = Field(..., alias="registerDate")
    last_login_date: datetime | None = Field(default=None, alias="lastLoginDate")


class TradeRemind(BaseModel):
    """TradeRemind entity returned by /api/tradeRemind/byuser/actual."""
    model_config = ConfigDict(populate_by_name=True)

    id: int
    text_remind: str = Field(..., alias="textRemind")
    date_time: datetime = Field(..., alias="dateTime")
    trade_code_id: int = Field(..., alias="tradeCodeId")
    user_id: int = Field(..., alias="userId")


class TgTokenRequest(BaseModel):
    """Payload for POST /api/user/tgToken."""
    tg_token: str = Field(..., alias="tgToken")
    tg_id: str = Field(..., alias="tgId")

    model_config = ConfigDict(populate_by_name=True)