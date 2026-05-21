"""Единый источник текста про лимиты и премиум (промо, справка, покупка)."""

from __future__ import annotations

import html
import types
from typing import Any

from src.subscription import is_premium, tier_limits


def premium_pitch_body(
    t: types.ModuleType,
    *,
    basic_scenarios: int,
    basic_replies: int,
    premium_scenarios: int,
    premium_replies: int,
    premium_user_exhausted: bool = False,
) -> str:
    """Основной текст: лимиты базового тарифа, призыв к премиуму, выгоды (или исчерпан премиум)."""
    if premium_user_exhausted:
        return t.PREMIUM_PROMO_PREMIUM_TIER_LIMITS.format(
            scenarios=premium_scenarios,
            replies=premium_replies,
        )
    return (
        f"{t.PREMIUM_PROMO_BASIC_LIMITS.format(scenarios=basic_scenarios, replies=basic_replies)}\n\n"
        f"{t.PREMIUM_PROMO_UPGRADE.format(scenarios=premium_scenarios, replies=premium_replies)}\n\n"
        f"{t.PREMIUM_PROMO_PREMIUM_BENEFIT}"
    )


def _limits_from_config(limits_config: dict[str, int]) -> tuple[int, int, int, int]:
    return (
        limits_config["basic_max_scenarios"],
        limits_config["basic_max_replies_per_month"],
        limits_config["premium_max_scenarios"],
        limits_config["premium_max_replies_per_month"],
    )


def format_premium_promo_html(
    t: types.ModuleType,
    *,
    reason: str,
    limits_config: dict[str, int],
    user: dict[str, Any],
) -> str:
    basic_s, basic_r, prem_s, prem_r = _limits_from_config(limits_config)
    if reason == "scenarios":
        title = t.PREMIUM_PROMO_SCENARIOS
        subtitle = t.PREMIUM_PROMO_SUBTITLE_SCENARIOS
        exhausted = False
        body = premium_pitch_body(
            t,
            basic_scenarios=basic_s,
            basic_replies=basic_r,
            premium_scenarios=prem_s,
            premium_replies=prem_r,
            premium_user_exhausted=exhausted,
        )
        parts = [f"<b>{html.escape(title)}</b>", html.escape(subtitle), html.escape(body)]
        return "\n\n".join(parts)

    reply_limit = tier_limits(user, limits_config).max_replies_per_month
    if is_premium(user):
        intro = t.PREMIUM_PROMO_REPLIES_HIT_PREMIUM.format(limit=reply_limit)
        exhausted = True
    else:
        intro = t.PREMIUM_PROMO_REPLIES_HIT.format(limit=reply_limit)
        exhausted = False
    body = premium_pitch_body(
        t,
        basic_scenarios=basic_s,
        basic_replies=basic_r,
        premium_scenarios=prem_s,
        premium_replies=prem_r,
        premium_user_exhausted=exhausted,
    )
    return f"{html.escape(intro)}\n\n{html.escape(body)}"


def format_help_premium_html(t: types.ModuleType, *, limits_config: dict[str, int]) -> str:
    basic_s, basic_r, prem_s, prem_r = _limits_from_config(limits_config)
    body = premium_pitch_body(
        t,
        basic_scenarios=basic_s,
        basic_replies=basic_r,
        premium_scenarios=prem_s,
        premium_replies=prem_r,
        premium_user_exhausted=False,
    )
    return (
        f"<b>{html.escape(t.HELP_PREMIUM_TITLE)}</b>\n\n"
        f"{html.escape(body)}\n\n"
        f"{html.escape(t.HELP_PREMIUM_FIRST_REPLY)}\n\n"
        f"{html.escape(t.HELP_PREMIUM_BUY_NOTE)}"
    )


def format_buy_premium_html(t: types.ModuleType, *, limits_config: dict[str, int]) -> str:
    basic_s, basic_r, prem_s, prem_r = _limits_from_config(limits_config)
    body = premium_pitch_body(
        t,
        basic_scenarios=basic_s,
        basic_replies=basic_r,
        premium_scenarios=prem_s,
        premium_replies=prem_r,
        premium_user_exhausted=False,
    )
    return (
        f"<b>{html.escape(t.BUY_PREMIUM_TITLE)}</b>\n\n"
        f"{html.escape(body)}\n\n"
        f"{html.escape(t.BUY_PREMIUM_PAYMENT_NOTE)}"
    )
