"""Рекламные start-ссылки: окно дат, проверка слова, срок именного тарифа."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Any

from config.i18n import DEFAULT_TIMEZONE_OFFSET_MINUTES

MAX_PROMO_DAYS = 3650
MAX_PROMO_TIER_NAME_LEN = 80
MAX_PROMO_GREETING_LEN = 3500

_KEYWORD_RE = re.compile(r"^[a-z0-9_-]{1,64}$")
_RESERVED_KEYWORDS = frozenset({"ru", "en", "sp", "es"})

_DATE_PRESETS = {
    "always": "always",
    "yday": "yesterday",
    "today": "today",
    "tmrw": "tomorrow",
}


def campaign_today(now: datetime | None = None) -> date:
    """Календарный день акции: UTC+3, как часовой пояс по умолчанию в боте."""
    moment = now or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    else:
        moment = moment.astimezone(timezone.utc)
    local = moment + timedelta(minutes=DEFAULT_TIMEZONE_OFFSET_MINUTES)
    return local.date()


def start_payload(text: str) -> str:
    parts = (text or "").strip().split(maxsplit=1)
    if len(parts) < 2:
        return ""
    return parts[1].strip()


def normalize_promo_keyword(raw: str) -> str | None:
    keyword = (raw or "").strip().lower()
    if not _KEYWORD_RE.fullmatch(keyword):
        return None
    if keyword in _RESERVED_KEYWORDS or keyword.startswith(("lan_", "lan-")):
        return None
    return keyword


def build_promo_deep_link(bot_username: str, keyword: str) -> str:
    username = (bot_username or "").lstrip("@")
    return f"https://t.me/{username}?start={keyword}"


def parse_iso_date(raw: str | None) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(str(raw)[:10])
    except ValueError:
        return None


def parse_admin_date(raw: str) -> date | None:
    text = (raw or "").strip()
    for fmt in ("%d.%m.%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def preset_to_date(preset_key: str, today: date) -> date | None:
    """None means the bound is open («всегда»). Unknown keys raise KeyError."""
    kind = _DATE_PRESETS[preset_key]
    if kind == "always":
        return None
    if kind == "yesterday":
        return today - timedelta(days=1)
    if kind == "today":
        return today
    if kind == "tomorrow":
        return today + timedelta(days=1)
    raise KeyError(preset_key)


def bounds_are_ordered(valid_from: str | None, valid_until: str | None) -> bool:
    start = parse_iso_date(valid_from)
    end = parse_iso_date(valid_until)
    if start is not None and end is not None and start > end:
        return False
    return True


def window_is_open(valid_from: str | None, valid_until: str | None, today: date) -> bool:
    start = parse_iso_date(valid_from)
    end = parse_iso_date(valid_until)
    if start is not None and today < start:
        return False
    if end is not None and today > end:
        return False
    return True


def normalize_tier_name(raw: str) -> str | None:
    name = " ".join((raw or "").split())
    if not name or len(name) > MAX_PROMO_TIER_NAME_LEN:
        return None
    return name


def normalize_greeting(raw: str) -> str | None:
    text = (raw or "").strip()
    if not text or len(text) > MAX_PROMO_GREETING_LEN:
        return None
    return text


def normalize_duration_days(raw: str) -> int | None:
    try:
        days = int(str(raw).strip())
    except ValueError:
        return None
    if days < 1 or days > MAX_PROMO_DAYS:
        return None
    return days


def gift_end_date(today: date, days: int) -> date:
    """Тот же сдвиг, что у оплаченного тарифа на N дней: сегодня + N."""
    return today + timedelta(days=int(days))


def premium_end_after_grant(current_end: date, today: date, days: int) -> date:
    """Именной тариф длится `days` дней и не укорачивает уже оплаченный премиум."""
    gift_end = gift_end_date(today, days)
    if current_end >= today and current_end > gift_end:
        return current_end
    return gift_end


def active_named_tier(user: dict[str, Any], *, today: date | None = None) -> tuple[str, date] | None:
    today = today or campaign_today()
    name = str(user.get("promo_tier_name") or "").strip()
    end = parse_iso_date(user.get("promo_tier_end"))
    if not name or end is None or today > end:
        return None
    return name, end
