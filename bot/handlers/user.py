from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from loguru import logger

from lexicon.lexicon import LEXICON_RU
from services.services import build_alert_text, get_sample_alert

user_router = Router()


# Этот хэндлер срабатывает на команду /start
@user_router.message(CommandStart())
async def process_start_command(message: Message, admin_id: int):
    chat_id = message.chat.id
    logger.info("Command /start from chat {}", chat_id)

    status = LEXICON_RU["start_owner"] if chat_id == admin_id else LEXICON_RU["start_guest"]
    await message.answer(text=LEXICON_RU["/start"].format(chat_id=chat_id, status=status))


# Этот хэндлер срабатывает на команду /help
@user_router.message(Command(commands="help"))
async def process_help_command(message: Message):
    await message.answer(text=LEXICON_RU["/help"])


# Этот хэндлер срабатывает на команду /id
@user_router.message(Command(commands="id"))
async def process_id_command(message: Message):
    await message.answer(text=LEXICON_RU["/id"].format(chat_id=message.chat.id))


# Этот хэндлер срабатывает на команду /test и присылает владельцу пример уведомления
@user_router.message(Command(commands="test"))
async def process_test_command(message: Message, admin_id: int):
    if message.chat.id != admin_id:
        logger.warning("Command /test from a stranger, chat {}", message.chat.id)
        await message.answer(text=LEXICON_RU["not_owner"])
        return

    logger.info("Command /test from the owner")
    await message.answer(text=LEXICON_RU["test_note"] + build_alert_text(get_sample_alert()))
