from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👤 Мой аккаунт")],
            [KeyboardButton(text="🔔 Мои напоминания")],
        ],
        resize_keyboard=True,
    )
