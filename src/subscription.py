from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Any


DEFAULT_PREMIUM_END = date(2023, 1, 1)

BASIC_MAX_SCENARIOS = 2
BASIC_MAX_REPLIES_PER_MONTH = 40
PREMIUM_MAX_SCENARIOS = 10
PREMIUM_MAX_REPLIES_PER_MONTH = 1000

LIMIT_SETTING_KEYS: tuple[str, ...] = (
    "basic_max_scenarios",
    "basic_max_replies_per_month",
    "premium_max_scenarios",
    "premium_max_replies_per_month",
)

DEFAULT_LIMITS: dict[str, int] = {
    "basic_max_scenarios": BASIC_MAX_SCENARIOS,
    "basic_max_replies_per_month": BASIC_MAX_REPLIES_PER_MONTH,
    "premium_max_scenarios": PREMIUM_MAX_SCENARIOS,
    "premium_max_replies_per_month": PREMIUM_MAX_REPLIES_PER_MONTH,
}


@dataclass(frozen=True)
class TierLimits:
    max_scenarios: int
    max_replies_per_month: int


@dataclass(frozen=True)
class PremiumProduct:
    product_id: str
    days: int
    stars: int


PREMIUM_PRODUCTS: tuple[PremiumProduct, ...] = (
    PremiumProduct("1d", 1, 1),
    PremiumProduct("14d", 14, 99),
    PremiumProduct("30d", 30, 149),
    PremiumProduct("90d", 90, 299),
    PremiumProduct("365d", 365, 999),
)

PRODUCTS_BY_ID = {p.product_id: p for p in PREMIUM_PRODUCTS}

PRICE_SETTING_KEYS: tuple[str, ...] = tuple(f"price_{p.product_id}" for p in PREMIUM_PRODUCTS)

DEFAULT_PRICES: dict[str, int] = {key: p.stars for key, p in zip(PRICE_SETTING_KEYS, PREMIUM_PRODUCTS, strict=True)}


def premium_products(prices_config: dict[str, int] | None = None) -> tuple[PremiumProduct, ...]:
    cfg = prices_config or DEFAULT_PRICES
    return tuple(
        PremiumProduct(
            p.product_id,
            p.days,
            int(cfg.get(f"price_{p.product_id}", p.stars)),
        )
        for p in PREMIUM_PRODUCTS
    )


def stars_for_product(product_id: str, prices_config: dict[str, int] | None = None) -> int | None:
    if product_id not in PRODUCTS_BY_ID:
        return None
    cfg = prices_config or DEFAULT_PRICES
    return int(cfg.get(f"price_{product_id}", PRODUCTS_BY_ID[product_id].stars))


def parse_premium_end(raw: str | None) -> date:
    if not raw:
        return DEFAULT_PREMIUM_END
    try:
        return date.fromisoformat(str(raw)[:10])
    except ValueError:
        return DEFAULT_PREMIUM_END


def is_premium(user: dict[str, Any]) -> bool:
    return date.today() <= parse_premium_end(user.get("premium_end"))


def tier_limits(user: dict[str, Any], config: dict[str, int] | None = None) -> TierLimits:
    cfg = config or DEFAULT_LIMITS
    if is_premium(user):
        return TierLimits(
            int(cfg["premium_max_scenarios"]),
            int(cfg["premium_max_replies_per_month"]),
        )
    return TierLimits(
        int(cfg["basic_max_scenarios"]),
        int(cfg["basic_max_replies_per_month"]),
    )


def extend_premium_end(current_end: date, days: int) -> date:
    today = date.today()
    base = max(current_end, today) if current_end >= today else today
    return base + timedelta(days=days)


def month_key_for_user(user: dict[str, Any], *, now: datetime | None = None) -> str:
    now = now or datetime.now(timezone.utc)
    offset = user.get("timezone_offset_minutes")
    if offset is None:
        local = now
    else:
        local = now + timedelta(minutes=int(offset))
    return f"{local.year}-{local.month:02d}"


def invoice_payload(product_id: str) -> str:
    return f"premium:{product_id}"


def parse_invoice_payload(payload: str) -> str | None:
    if not payload.startswith("premium:"):
        return None
    product_id = payload.removeprefix("premium:")
    return product_id if product_id in PRODUCTS_BY_ID else None
