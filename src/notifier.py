import json
import os
import urllib.error
import urllib.request

from loguru import logger

# Адрес, на котором бот принимает данные (см. ALERT_HOST и ALERT_PORT в настройках бота)
BOT_ALERT_URL = os.getenv("BOT_ALERT_URL", "http://127.0.0.1:8081/alert")
TIMEOUT = 5  # секунд

# Запросы к локальному боту не должны идти через системный прокси
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


# Отправляет боту данные об атаке. Если бот недоступен, сайт продолжает работать
def send_attack_alert(payload: dict) -> None:
    request = urllib.request.Request(
        BOT_ALERT_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with _opener.open(request, timeout=TIMEOUT) as response:
            logger.info("Bot accepted the alert (HTTP {})", response.status)
    except urllib.error.HTTPError as e:
        logger.error("Bot rejected the alert: HTTP {}", e.code)
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        logger.warning("Bot is not available, alert was not sent: {}", e)
