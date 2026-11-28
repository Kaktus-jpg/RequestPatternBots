import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage, SimpleEventIsolation
from aiogram.types import BotCommand

from patternrequestbot.bot.config import Settings
from patternrequestbot.bot.handlers.requests import router


async def main():
    settings = Settings.load()
    dp = Dispatcher(storage=MemoryStorage(), events_isolation=SimpleEventIsolation())
    dp.include_router(router)
    async with Bot(
        settings.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    ) as bot:
        await bot.set_my_commands(
            [
                BotCommand(command="start", description="Приветствие"),
                BotCommand(command="request", description="Оставить заявку"),
                BotCommand(command="cancel", description="Отменить анкету"),
                BotCommand(command="retry", description="Повторить отправку"),
            ]
        )
        await dp.start_polling(bot, settings=settings, close_bot_session=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
