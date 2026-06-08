import logging

from aiogram import F, Router, types
from aiogram.filters import CommandObject, CommandStart

from bot.keyboards import get_main_menu
from services.api_service import ASPApiService

logger = logging.getLogger(__name__)

router = Router()

api_service = ASPApiService()

@router.message(CommandStart(deep_link=True))
async def cmd_start_with_token(message: types.Message, command: CommandObject) -> None:
    """Handler for /start {token} deep link."""
    tg_id = str(message.from_user.id)
    token = command.args  # aiogram сам распарсит токен
    
    logger.info("Deep link received tg_id=%s token=%s***", tg_id, token[:4])
    
    success = await api_service.bind_tg_token(tg_token=token, tg_id=tg_id)
    
    if success:
        await message.answer(
            "✅ Аккаунт успешно привязан!",
            reply_markup=get_main_menu(),
        )
    else:
        await message.answer("❌ Не удалось привязать аккаунт.")


@router.message(F.text == "👤 Мой аккаунт")
async def show_account(message: types.Message) -> None:
    tg_id = str(message.from_user.id) if message.from_user else ""

    users = await api_service.get_all_users()
    current = next((u for u in users if u.tg_id == tg_id), None)

    if not current:
        await message.answer("Аккаунт не найден. Используйте /start {токен} для привязки.")
        return

    await message.answer(
        f"👤 Ваш аккаунт\n\n"
        f"ID: <code>{current.id}</code>\n"
        f"Логин: <code>{current.login}</code>\n"
        f"Регистрация: <code>{current.register_date}</code>\n"
        f"Telegram ID: <code>{tg_id}</code>",
        parse_mode="HTML",
    )


@router.message(F.text == "🔔 Мои напоминания")
async def show_reminders(message: types.Message) -> None:
    tg_id = str(message.from_user.id) if message.from_user else ""

    users = await api_service.get_all_users()
    current = next((u for u in users if u.tg_id == tg_id), None)

    if not current:
        await message.answer("Аккаунт не найден. Используйте /start {токен} для привязки.")
        return

    all_reminders = await api_service.get_actual_reminders()
    reminders = [r for r in all_reminders if r.user_id == current.id]

    if not reminders:
        await message.answer("У вас нет активных напоминаний.")
        return

    text = "🗓 Ваши активные напоминания:\n\n"
    for r in sorted(reminders, key=lambda x: x.date_time):
        date_str = r.date_time.strftime("%d.%m %H:%M")
        text += f"🔹 {date_str}: {r.text_remind}\n"

    await message.answer(text)
