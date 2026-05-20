from __future__ import annotations

import importlib
import types

SUPPORTED_LOCALES = frozenset({"ru", "en", "sp"})
DEFAULT_LOCALE = "ru"

LOCALE_EMOJI = {
    "ru": "🇷🇺",
    "en": "🇬🇧",
    "sp": "🇪🇸",
}

WELCOME_LANGUAGE_PROMPT = "👋\n\nВыберите язык · Choose language · Elige idioma"

# Whole-hour UTC offsets from UTC-12 through UTC+14 (27 zones).
UTC_OFFSET_HOURS = tuple(range(-12, 15))
DEFAULT_TIMEZONE_OFFSET_MINUTES = 180  # UTC+3 if user has not chosen a time zone yet


def format_utc_offset(hours: int) -> str:
    if hours == 0:
        return "UTC"
    return f"UTC{hours:+d}"


def format_utc_offset_minutes(offset_minutes: int | None) -> str:
    if offset_minutes is None:
        return ""
    return format_utc_offset(int(offset_minutes) // 60)


def normalize_locale(code: str | None) -> str:
    if not code:
        return DEFAULT_LOCALE
    normalized = code.strip().lower()
    if normalized == "es":
        return "sp"
    if normalized in SUPPORTED_LOCALES:
        return normalized
    return DEFAULT_LOCALE


def load_locale(code: str | None) -> types.ModuleType:
    locale = normalize_locale(code)
    return importlib.import_module(f"config.{locale}")


def parse_start_language(text: str) -> str | None:
    text = (text or "").strip()
    if not text:
        return None
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        return None
    payload = parts[1].strip().lower()
    for prefix in ("lan_", "lan=", "lan-"):
        if payload.startswith(prefix):
            return normalize_locale(payload[len(prefix) :])
    if payload in SUPPORTED_LOCALES or payload == "es":
        return normalize_locale(payload)
    return None


def deep_link_start_payload(locale: str) -> str:
    return f"lan_{normalize_locale(locale)}"


def build_bot_deep_link(bot_username: str, locale: str) -> str:
    username = bot_username.lstrip("@")
    return f"https://t.me/{username}?start={deep_link_start_payload(locale)}"
