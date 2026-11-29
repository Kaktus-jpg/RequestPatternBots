import logging
from uuid import uuid4

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from patternrequestbot.bot.config import Settings
from patternrequestbot.bot.form import FIELDS, prompt
from patternrequestbot.bot.keyboards import (
    OPEN_FORM,
    back_main_keyboard,
    request_keyboard,
)
from patternrequestbot.bot.services.delivery import deliver, render_request
from patternrequestbot.bot.texts import (
    main_menu_text,
    no_active_questionnaire_text,
    no_active_request_to_retry_text,
    pending_msg_text,
    questionnaire_is_canceled_text,
    questionnaire_is_field_text,
    questionnaire_key_error_text,
    questionnaire_send_error_text,
    request_accept_text,
    write_msg_text,
)

logger = logging.getLogger(__name__)
router = Router(name=__name__)
router.message.filter(F.chat.type == "private")


class Request(StatesGroup):
    collecting = State()
    pending = State()


@router.callback_query(F.data == "start")
@router.message(CommandStart())
async def start(event: Message | CallbackQuery):
    if isinstance(event, Message):
        await event.answer(
            text=main_menu_text,
            reply_markup=request_keyboard(),
        )
    elif isinstance(event, CallbackQuery):
        await event.answer()
        if isinstance(event.message, Message):
            await event.message.edit_reply_markup(reply_markup=None)
        await event.message.answer(
            text=main_menu_text,
            reply_markup=request_keyboard(),
        )


async def open_form(message: Message, state: FSMContext):
    current = await state.get_state()
    if current == Request.pending.state:
        await message.answer(questionnaire_is_field_text)
        return
    if current == Request.collecting.state:
        data = await state.get_data()
        await message.answer(prompt(data["index"]))
        return
    await state.set_data({"index": 0, "answers": {}, "request_id": uuid4().hex[:12]})
    await state.set_state(Request.collecting)
    await message.answer(prompt(0))


@router.message(Command("request"))
async def request_command(message: Message, state: FSMContext):
    await open_form(message, state)


@router.callback_query(F.data == OPEN_FORM)
async def request_button(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    message = callback.message
    await message.edit_reply_markup(reply_markup=None)

    if isinstance(message, Message) and message.chat.type == "private":
        await open_form(message, state)


@router.message(Command("cancel"))
async def cancel(message: Message, state: FSMContext):
    active = await state.get_state() is not None
    await state.clear()
    await message.answer(
        questionnaire_is_canceled_text if active else no_active_questionnaire_text,
        reply_markup=request_keyboard(),
    )


async def submit(message: Message, state: FSMContext, bot: Bot, settings: Settings):
    data = await state.get_data()
    request_id = data["request_id"]
    user = message.from_user
    text = render_request(request_id, user.id, user.username, FIELDS, data["answers"])
    try:
        await deliver(bot, settings.admin_id, request_id, text)
    except TelegramAPIError as exc:
        logger.warning("Заявка %s: ошибка доставки %s", request_id, type(exc).__name__)
        await message.answer(questionnaire_send_error_text)
        return

    answers = data.get("answers")

    try:
        form_data = {
            "request_id": request_id,
            "name": answers["name"],
            "contact": answers["contact"],
            "message": answers["message"],
        }
    except KeyError:
        await message.answer(
            questionnaire_key_error_text, reply_markup=request_keyboard()
        )
    else:
        await message.answer(
            request_accept_text.format_map(form_data), reply_markup=back_main_keyboard()
        )
        await state.set_state(Request.pending)


@router.message(Command("retry"))
async def retry(message: Message, state: FSMContext, bot: Bot, settings: Settings):
    if await state.get_state() == Request.pending.state:
        await submit(message, state, bot, settings)
    else:
        await message.answer(
            no_active_request_to_retry_text,
            reply_markup=back_main_keyboard(),
        )


@router.message(Request.collecting)
async def collect(message: Message, state: FSMContext, bot: Bot, settings: Settings):
    data = await state.get_data()
    index = data["index"]
    field = FIELDS[index]
    value = (message.text or "").strip()
    if value == "/skip" and field.optional:
        value = None
    elif value.startswith("/") or not value or len(value) > field.limit:
        await message.answer(
            write_msg_text.format(limit=field.limit, text=prompt(index))
        )
        return
    answers = {**data["answers"], field.key: value}
    await state.update_data(index=index + 1, answers=answers)
    if index + 1 < len(FIELDS):
        await message.answer(prompt(index + 1))
        return
    await state.set_state(Request.pending)
    await submit(message, state, bot, settings)


@router.message(Request.pending)
async def pending(message: Message):
    await message.answer(pending_msg_text)
