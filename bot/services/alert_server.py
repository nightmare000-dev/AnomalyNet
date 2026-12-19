from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiohttp import web
from loguru import logger

from config.config import Config
from services.services import build_alert_text


# Сюда сайт присылает данные об атаке, бот оформляет их и отправляет владельцу
async def handle_alert(request: web.Request) -> web.Response:
    bot: Bot = request.app["bot"]
    admin_id: int = request.app["admin_id"]

    # Страницы в браузере не умеют отправлять такой Content-Type на чужой адрес без разрешения
    if request.content_type != "application/json":
        return web.json_response({"error": "expected application/json"}, status=415)

    try:
        data = await request.json()
        text = build_alert_text(data)
    except (ValueError, KeyError, TypeError) as e:
        logger.warning("Bad alert data: {!r}", e)
        return web.json_response({"error": "bad alert data"}, status=400)

    if not admin_id:
        logger.error("ADMIN_CHAT_ID is not set, alert was not sent")
        return web.json_response({"error": "admin chat id is not set"}, status=503)

    try:
        await bot.send_message(chat_id=admin_id, text=text)
    except TelegramAPIError as e:
        logger.error("Telegram did not accept the alert: {}", e)
        return web.json_response({"error": "telegram error"}, status=502)

    logger.info("Alert about file {} was sent to chat {}", data["file_name"], admin_id)
    return web.json_response({"ok": True})


async def start_alert_server(bot: Bot, config: Config) -> web.AppRunner:
    app = web.Application()
    app["bot"] = bot
    app["admin_id"] = config.bot.admin_id
    app.router.add_post("/alert", handle_alert)

    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    site = web.TCPSite(runner, config.alerts.host, config.alerts.port)
    await site.start()

    logger.info("Alert server is listening on http://{}:{}/alert", config.alerts.host, config.alerts.port)
    return runner
