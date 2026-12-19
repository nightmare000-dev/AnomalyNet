import html
import re
from datetime import datetime

from lexicon.lexicon import ATTACK_NAMES_RU, LEXICON_RU

BAR_WIDTH = 10  # Длина полоски у каждого типа атаки
MAX_TYPES = 5  # Сколько типов атак показывать в сообщении


# Число от 0 до 1 -> "31,0 %"
def _percent(value: float) -> str:
    return f"{value * 100:.1f}".replace(".", ",") + " %"


# В исходном датасете у веб-атак в названии битый символ, заменяем его на дефис
def _clean_label(label: str) -> str:
    return str(label).replace("\ufffd", "-").strip()


# "Web Attack - XSS" -> "web attack xss": по такому ключу ищем описание атаки
def _normalize_label(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", label.lower()).strip()


# Полоска вида "██████░░░░": самый частый тип атаки заполняет её целиком
def _bar(share: float) -> str:
    filled = min(BAR_WIDTH, max(1, round(share * BAR_WIDTH)))
    return "█" * filled + "░" * (BAR_WIDTH - filled)


# Собирает текст уведомления из данных, которые прислал сайт
def build_alert_text(data: dict) -> str:
    flows = int(data["flows"])
    attack_flows = int(data["attack_flows"])
    attack_share = float(data["attack_share"])
    confidence = float(data["confidence"])
    start, end = data["attack_span"]
    attack_types = data.get("attack_types") or {}

    lines = [
        LEXICON_RU["alert_title"],
        "",
        LEXICON_RU["alert_file"].format(name=html.escape(str(data["file_name"]))),
        LEXICON_RU["alert_time"].format(time=datetime.now().strftime("%d.%m.%Y %H:%M:%S")),
        "",
        LEXICON_RU["alert_summary"],
        LEXICON_RU["alert_flows"].format(flows=flows),
        LEXICON_RU["alert_attack_flows"].format(count=attack_flows, share=_percent(attack_share)),
        LEXICON_RU["alert_confidence"].format(value=_percent(confidence)),
        LEXICON_RU["alert_span"].format(start=int(start), end=int(end)),
    ]

    if attack_types:
        lines += ["", LEXICON_RU["alert_types"]]
        biggest = max(attack_types.values())
        for label, count in list(attack_types.items())[:MAX_TYPES]:
            name = _clean_label(label)
            description = ATTACK_NAMES_RU.get(_normalize_label(name))
            share = int(count) / attack_flows if attack_flows else 0

            title = f"<b>{html.escape(name)}</b>"
            if description:
                title += f" — {description}"
            lines.append(title)
            lines.append(f"<code>{_bar(int(count) / biggest)} {int(count)} ({_percent(share)})</code>")

        hidden = len(attack_types) - MAX_TYPES
        if hidden > 0:
            lines.append(LEXICON_RU["alert_more_types"].format(count=hidden))

    return "\n".join(lines)


# Вымышленные данные для команды /test
def get_sample_alert() -> dict:
    return {
        "file_name": "test_alert.csv",
        "flows": 600,
        "attack_flows": 186,
        "attack_share": 0.31,
        "confidence": 0.942,
        "attack_span": [37, 80],
        "attack_types": {"DDoS": 120, "PortScan": 66},
    }
