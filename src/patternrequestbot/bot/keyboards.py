from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

OPEN_FORM = "request:open"


def request_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Оставить заявку ✏️", callback_data=OPEN_FORM),
            ]
        ]
    )


def back_main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="В главное меню ↩️", callback_data="start")]
        ]
    )
