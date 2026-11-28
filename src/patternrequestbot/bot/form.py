from dataclasses import dataclass

from patternrequestbot.bot.texts import (
    get_contact_text,
    get_message_text,
    get_name_text,
)


@dataclass(frozen=True)
class Field:
    key: str
    label: str
    prompt: str
    limit: int = 150
    optional: bool = False


BASE_FIELDS = (
    Field("name", "Имя", get_name_text, 80),
    Field("contact", "Контакт", get_contact_text),
    Field("message", "Сообщение", get_message_text, 1000),
)

# Замените примеры своими полями или оставьте пустой кортеж ().
EXTRA_FIELDS = (
    Field("deadline", "Срок", "К какому сроку нужно помочь?", optional=True),
)
FIELDS = BASE_FIELDS + EXTRA_FIELDS

if len({field.key for field in FIELDS}) != len(FIELDS):
    raise ValueError("Ключи полей анкеты должны быть уникальными")


def prompt(index: int) -> str:
    field = FIELDS[index]
    hint = "\n\nЧтобы пропустить: /skip." if field.optional else ""
    return f"{index + 1}/{len(FIELDS)}. {field.prompt}{hint}\n\nОтмена: /cancel."
