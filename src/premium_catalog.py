"""Каталог тарифов премиум (админка + оплата Stars)."""

from __future__ import annotations

import re
from typing import Any

from config.i18n import SUPPORTED_LOCALES, load_locale

from src.subscription import PREMIUM_PRODUCTS, PremiumProduct

CATALOG_SETTING_KEY = "premium_catalog"

PRODUCT_PAY_LABEL_ATTRS: dict[str, str] = {
    "1d": "PAY_LABEL_1D",
    "14d": "PAY_LABEL_14D",
    "30d": "PAY_LABEL_30D",
    "90d": "PAY_LABEL_90D",
    "365d": "PAY_LABEL_365D",
}

_PRODUCT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")


def default_catalog_items() -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for product in PREMIUM_PRODUCTS:
        labels: dict[str, str] = {}
        for locale in SUPPORTED_LOCALES:
            module = load_locale(locale)
            attr = PRODUCT_PAY_LABEL_ATTRS.get(product.product_id)
            labels[locale] = getattr(module, attr, product.product_id) if attr else product.product_id
        items.append(
            {
                "id": product.product_id,
                "days": int(product.days),
                "stars": int(product.stars),
                "active": True,
                "labels": labels,
            }
        )
    return items


def merge_legacy_prices(items: list[dict[str, Any]], prices_config: dict[str, int]) -> list[dict[str, Any]]:
    result = [dict(item, labels=dict(item.get("labels") or {})) for item in items]
    for item in result:
        key = f"price_{item['id']}"
        if key in prices_config:
            item["stars"] = int(prices_config[key])
    return result


def normalize_catalog_item(raw: dict[str, Any]) -> dict[str, Any] | None:
    product_id = str(raw.get("id") or "").strip().lower()
    if not _PRODUCT_ID_RE.match(product_id):
        return None
    try:
        days = int(raw.get("days") or 0)
        stars = int(raw.get("stars") or 0)
    except (TypeError, ValueError):
        return None
    if days < 1 or stars < 1:
        return None
    labels_raw = raw.get("labels") or {}
    labels: dict[str, str] = {}
    if isinstance(labels_raw, dict):
        for locale in SUPPORTED_LOCALES:
            text = str(labels_raw.get(locale) or "").strip()
            if text:
                labels[locale] = text
    if not labels:
        labels["en"] = product_id
    for locale in SUPPORTED_LOCALES:
        labels.setdefault(locale, labels.get("en") or product_id)
    return {
        "id": product_id,
        "days": days,
        "stars": stars,
        "active": bool(raw.get("active", True)),
        "labels": labels,
    }


def normalize_catalog(items: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    if not items:
        return default_catalog_items()
    seen: set[str] = set()
    result: list[dict[str, Any]] = []
    for raw in items:
        item = normalize_catalog_item(raw)
        if not item or item["id"] in seen:
            continue
        seen.add(item["id"])
        result.append(item)
    return result or default_catalog_items()


def catalog_item_label(item: dict[str, Any], locale: str) -> str:
    labels = item.get("labels") or {}
    return str(labels.get(locale) or labels.get("en") or item.get("id") or "")


def active_catalog_items(catalog: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(
        [item for item in catalog if item.get("active")],
        key=lambda row: (int(row.get("days") or 0), row.get("id") or ""),
    )


def catalog_products(catalog: list[dict[str, Any]], locale: str) -> tuple[PremiumProduct, ...]:
    return tuple(
        PremiumProduct(
            str(item["id"]),
            int(item["days"]),
            int(item["stars"]),
        )
        for item in active_catalog_items(catalog)
    )


def find_catalog_item(catalog: list[dict[str, Any]], product_id: str) -> dict[str, Any] | None:
    needle = str(product_id or "").strip().lower()
    for item in catalog:
        if item.get("id") == needle:
            return item
    return None


def stars_for_catalog_item(catalog: list[dict[str, Any]], product_id: str) -> int | None:
    item = find_catalog_item(catalog, product_id)
    if not item or not item.get("active"):
        return None
    return int(item["stars"])


def days_for_catalog_item(catalog: list[dict[str, Any]], product_id: str) -> int | None:
    item = find_catalog_item(catalog, product_id)
    if not item:
        return None
    return int(item["days"])


def active_product_ids(catalog: list[dict[str, Any]]) -> set[str]:
    return {str(item["id"]) for item in catalog if item.get("active")}


def validate_new_product_id(product_id: str, catalog: list[dict[str, Any]]) -> str | None:
    normalized = str(product_id or "").strip().lower()
    if not _PRODUCT_ID_RE.match(normalized):
        return None
    if find_catalog_item(catalog, normalized):
        return None
    return normalized


def upsert_catalog_item(catalog: list[dict[str, Any]], item: dict[str, Any]) -> list[dict[str, Any]]:
    normalized = normalize_catalog_item(item)
    if not normalized:
        return catalog
    result = [row for row in catalog if row.get("id") != normalized["id"]]
    result.append(normalized)
    return normalize_catalog(result)


def remove_catalog_item(catalog: list[dict[str, Any]], product_id: str) -> list[dict[str, Any]]:
    needle = str(product_id or "").strip().lower()
    result = [row for row in catalog if row.get("id") != needle]
    return normalize_catalog(result) if result else default_catalog_items()


def parse_invoice_payload(payload: str, catalog: list[dict[str, Any]]) -> str | None:
    if not payload.startswith("premium:"):
        return None
    product_id = payload.removeprefix("premium:").strip().lower()
    if product_id in active_product_ids(catalog):
        return product_id
    return None
