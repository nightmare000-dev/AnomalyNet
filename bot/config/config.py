from dataclasses import dataclass
from environs import Env

ADMIN_CHAT_ID = 0


@dataclass
class TgBot:
    token: str  # Токен для доступа к телеграм-боту
    admin_id: int  # Chat id владельца: только ему приходят уведомления об атаках


@dataclass
class AlertServer:
    host: str  # Адрес, на котором бот принимает данные от сайта
    port: int


@dataclass
class LogSettings:
    level: str


@dataclass
class Config:
    bot: TgBot
    alerts: AlertServer
    log: LogSettings


def load_config(path: str | None = None) -> Config:
    env = Env()
    env.read_env(path)
    return Config(
        bot=TgBot(
            token=env("BOT_TOKEN"),
            admin_id=env.int("ADMIN_CHAT_ID", default=ADMIN_CHAT_ID),
        ),
        alerts=AlertServer(
            host=env("ALERT_HOST", "127.0.0.1"),
            port=env.int("ALERT_PORT", 8081),
        ),
        log=LogSettings(level=env("LOG_LEVEL", "INFO")),
    )
