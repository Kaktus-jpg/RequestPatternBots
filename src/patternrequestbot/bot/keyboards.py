from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from patternrequestbot.bot.texts import back_main_btn_text, request_btn_text

OPEN_FORM = "request:open"


def request_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=request_btn_text, callback_data=OPEN_FORM),
            ]
        ]
    )


def back_main_keyboard():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=back_main_btn_text, callback_data="start")]
        ]
    )
