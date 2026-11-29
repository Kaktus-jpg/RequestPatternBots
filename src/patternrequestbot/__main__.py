import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage, SimpleEventIsolation
from aiogram.types import BotCommand

from patternrequestbot.bot.config import Settings
from patternrequestbot.bot.handlers.requests import router
from patternrequestbot.bot.texts import (
    cmd_cancel_description,
    cmd_request_description,
    cmd_retry_description,
    cmd_start_description,
)


async def main():
    settings = Settings.load()
    dp = Dispatcher(storage=MemoryStorage(), events_isolation=SimpleEventIsolation())
    dp.include_router(router)
    async with Bot(
        settings.token, default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    ) as bot:
        await bot.set_my_commands(
            [
                BotCommand(command="start", description=cmd_start_description),
                BotCommand(command="request", description=cmd_request_description),
                BotCommand(command="cancel", description=cmd_cancel_description),
                BotCommand(command="retry", description=cmd_retry_description),
            ]
        )
        await dp.start_polling(bot, settings=settings, close_bot_session=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
