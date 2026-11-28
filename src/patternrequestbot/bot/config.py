from dataclasses import dataclass, field
from os import getenv

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    token: str = field(repr=False)
    admin_id: int

    @classmethod
    def load(cls):
        load_dotenv()
        token = getenv("BOT_TOKEN", "").strip()
        if not token:
            raise SystemExit("Заполните BOT_TOKEN в .env")
        try:
            admin_id = int(getenv("ADMIN_ID", ""))
            if admin_id <= 0:
                raise ValueError
        except ValueError:
            raise SystemExit("ADMIN_ID должен быть положительным числовым ID пользователя") from None
        return cls(token, admin_id)
