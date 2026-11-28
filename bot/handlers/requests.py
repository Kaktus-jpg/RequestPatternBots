import logging
from uuid import uuid4

from aiogram import Bot, F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.config import Settings
from bot.form import FIELDS, prompt
from bot.keyboards import OPEN_FORM, request_keyboard, back_main_keyboard
from bot.services.delivery import deliver, render_request

logger = logging.getLogger(__name__)
router = Router(name=__name__)
router.message.filter(F.chat.type == "private")


class Request(StatesGroup):
    collecting = State()
    pending = State()


@router.callback_query(F.data == 'start')
@router.message(CommandStart())
async def start(event: Message | CallbackQuery):
    text = "Здравствуйте! Вам чем-нибудь помочь? Оставьте заявку кнопкой или командой /request.\nОтветы анкеты будут отправлены администратору. 😊"
    if isinstance(event, Message):
        await event.answer(
            text=text,
            reply_markup=request_keyboard(),
        )
    elif isinstance(event, CallbackQuery):
        await event.answer()
        if isinstance(event.message, Message):
            await event.message.edit_reply_markup(reply_markup=None)
        await event.message.answer(
            text=text,
            reply_markup=request_keyboard(),
        )


async def open_form(message: Message, state: FSMContext):
    current = await state.get_state()
    if current == Request.pending.state:
        await message.answer("Анкета заполнена. Повторить отправку: /retry. Отменить: /cancel.")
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
    await message.answer("Анкета отменена." if active else "Нет активной анкеты.", reply_markup=back_main_keyboard())


async def submit(message: Message, state: FSMContext, bot: Bot, settings: Settings):
    data = await state.get_data()
    request_id = data["request_id"]
    user = message.from_user
    text = render_request(request_id, user.id, user.username, FIELDS, data["answers"])
    try:
        await deliver(bot, settings.admin_id, request_id, text)
    except TelegramAPIError as exc:
        logger.warning("Заявка %s: ошибка доставки %s", request_id, type(exc).__name__)
        await message.answer("Не получилось подтвердить доставку. Ответы сохранены. "
                             "Попробуйте позже: /retry. Отмена: /cancel.")
        return
    await state.clear()
    await message.answer(f"Заявка #{request_id} отправлена администратору. Спасибо! 💫", reply_markup=back_main_keyboard())


@router.message(Command("retry"))
async def retry(message: Message, state: FSMContext, bot: Bot, settings: Settings):
    if await state.get_state() == Request.pending.state:
        await submit(message, state, bot, settings)
    else:
        await message.answer("Нет заполненной заявки для повторной отправки.", reply_markup=back_main_keyboard())


@router.message(Request.collecting)
async def collect(message: Message, state: FSMContext, bot: Bot, settings: Settings):
    data = await state.get_data()
    index = data["index"]
    field = FIELDS[index]
    value = (message.text or "").strip()
    if value == "/skip" and field.optional:
        value = None
    elif value.startswith("/") or not value or len(value) > field.limit:
        await message.answer(f"Нужен текст от 1 до {field.limit} символов.\n{prompt(index)}")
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
    await message.answer("Повторить отправку: /retry. Отменить: /cancel.")
