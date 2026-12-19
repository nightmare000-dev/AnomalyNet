import asyncio

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from loguru import logger

from config.config import Config, load_config
from config.log import setup_logger
from handlers.other import other_router
from handlers.user import user_router
from services.alert_server import start_alert_server


# Функция конфигурирования и запуска бота
async def main():
    # Загружаем конфиг в переменную config
    config: Config = load_config()

    # Настраиваем loguru: консоль + файл logs/bot.log
    setup_logger(config.log.level)

    # Выводим в консоль информацию о начале запуска бота
    logger.info("Starting bot")
    if not config.bot.admin_id:
        logger.warning(
            "ADMIN_CHAT_ID is not set: send /start to the bot, "
            "put your chat id into config.py or .env and restart"
        )

    # Инициализируем бот и диспетчер (admin_id попадёт в хэндлеры как аргумент)
    bot = Bot(
        token=config.bot.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(admin_id=config.bot.admin_id)

    # Регистриуем роутеры в диспетчере
    dp.include_router(user_router)
    dp.include_router(other_router)

    # Запускаем сервер, на который сайт присылает данные об атаках
    runner = await start_alert_server(bot, config)

    # Пропускаем накопившиеся апдейты и запускаем polling
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped")
