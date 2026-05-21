from __future__ import annotations

import html
import random
from typing import Any

from config.i18n import DEFAULT_LOCALE, normalize_locale

from src.subscription import is_premium

AD_SUFFIX_SEPARATOR = "\n\n-----------\n"

AD_LANGUAGES = ("ru", "en", "sp")


def normalize_ad_languages(raw: list[str] | None) -> list[str]:
    if not raw:
        return []
    result: list[str] = []
    for item in raw:
        code = normalize_locale(str(item))
        if code in AD_LANGUAGES and code not in result:
            result.append(code)
    return result


def owner_locale(user: dict[str, Any]) -> str:
    stored = user.get("language")
    if stored is None:
        return DEFAULT_LOCALE
    return normalize_locale(stored)


async def compose_outgoing_reply(
    storage: Any,
    *,
    reply_text: str,
    owner_user: dict[str, Any],
    is_first_reply_in_chat: bool,
) -> tuple[str, int | None]:
    """Return final HTML text and ad_id if an ad was attached."""
    if is_premium(owner_user) or is_first_reply_in_chat:
        return reply_text, None
    locale = owner_locale(owner_user)
    ad = await storage.pick_random_ad_for_locale(locale)
    if not ad:
        return reply_text, None
    body = html.escape(ad["body_text"])
    return f"{reply_text}{AD_SUFFIX_SEPARATOR}{body}", int(ad["id"])
