def render_request(request_id, user_id, username, fields, answers):
    handle = f"@{username}" if username else "не указан"
    rows = [f"Заявка #{request_id}", f"Telegram ID: {user_id}", f"Username: {handle}", ""]
    rows.extend(f"{field.label}: {answers.get(field.key) or '—'}" for field in fields)
    return "\n".join(rows)


def telegram_length(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


async def deliver(bot, admin_id: int, request_id: str, text: str) -> None:
    if telegram_length(text) <= 4096:
        await bot.send_message(admin_id, text, parse_mode=None)
    else:
        from aiogram.types import BufferedInputFile

        document = BufferedInputFile(text.encode("utf-8"), filename=f"request-{request_id}.txt")
        await bot.send_document(admin_id, document, caption=f"Заявка #{request_id}")
