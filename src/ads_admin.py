"""Правила лимита и отображения рекламных кампаний."""

from __future__ import annotations


def normalize_ad_target_sends(raw: int) -> int:
    """0 и меньше — безлимит (храним как 0)."""
    return max(0, int(raw))


def ad_target_is_unlimited(target_sends: int) -> bool:
    return int(target_sends) <= 0


def format_ad_target_label(target_sends: int, *, unlimited_label: str) -> str:
    if ad_target_is_unlimited(target_sends):
        return unlimited_label
    return str(int(target_sends))
