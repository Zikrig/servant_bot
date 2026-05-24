from __future__ import annotations

import re
from pathlib import Path

from config.i18n import SUPPORTED_LOCALES, normalize_locale

IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif"})
STEP_BASE_RE = re.compile(r"^step_?(\d+)$", re.IGNORECASE)


def _locale_from_stem(stem: str) -> tuple[str, str] | None:
    for locale in sorted(SUPPORTED_LOCALES, key=len, reverse=True):
        suffix = f"_{locale}"
        if stem.endswith(suffix):
            return stem[: -len(suffix)], locale
    return None


def _basics_order(base: str) -> int:
    if base == "basics":
        return 0
    if base.startswith("basics_"):
        tail = base.removeprefix("basics_")
        if tail.isdigit():
            return int(tail)
    return 999


def _step_order(base: str) -> int | None:
    match = STEP_BASE_RE.match(base)
    if match:
        return int(match.group(1))
    return None


def list_example_assets(examples_dir: Path, group: str, locale: str | None) -> list[Path]:
    """Return example images for a logical group and locale (fallback to en)."""
    if not examples_dir.is_dir():
        return []

    normalized = normalize_locale(locale)
    locales = [normalized]
    if normalized != "en":
        locales.append("en")

    files = [
        path
        for path in examples_dir.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]

    for try_locale in locales:
        matched: list[tuple[int, str, Path]] = []
        for path in files:
            parsed = _locale_from_stem(path.stem)
            if not parsed:
                continue
            base, file_locale = parsed
            if file_locale != try_locale:
                continue

            if group == "start" and base == "start":
                matched.append((0, base, path))
            elif group == "basics" and (base == "basics" or base.startswith("basics_")):
                matched.append((_basics_order(base), base, path))
            elif group == "setup":
                step_no = _step_order(base)
                if step_no is not None:
                    matched.append((step_no, base, path))

        if matched:
            matched.sort(key=lambda item: (item[0], item[1]))
            return [item[2] for item in matched]

    return []


def asset_cache_key(path: Path, examples_dir: Path) -> str:
    try:
        rel = path.resolve().relative_to(examples_dir.resolve())
    except ValueError:
        rel = path.name
    return str(rel).replace("\\", "/")
