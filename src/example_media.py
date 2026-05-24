from __future__ import annotations

import re
from pathlib import Path

from config.i18n import SUPPORTED_LOCALES, normalize_locale

IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".webp", ".gif"})
EX_BASE_RE = re.compile(r"^ex_(\d+)$", re.IGNORECASE)
STEP_BASE_RE = re.compile(r"^step_(\d+)$", re.IGNORECASE)


def _locale_from_stem(stem: str) -> tuple[str, str] | None:
    for locale in sorted(SUPPORTED_LOCALES, key=len, reverse=True):
        suffix = f"_{locale}"
        if stem.endswith(suffix):
            return stem[: -len(suffix)], locale
    return None


def _image_files(directory: Path) -> list[Path]:
    if not directory.is_dir():
        return []
    return [
        path
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    ]


def _match_group_files(files: list[Path], group: str, locale: str) -> list[Path]:
    matched: list[tuple[int, str, Path]] = []
    for path in files:
        parsed = _locale_from_stem(path.stem)
        if not parsed:
            continue
        base, file_locale = parsed
        if file_locale != locale:
            continue

        order: int | None = None
        if group in {"start", "basics"}:
            ex_match = EX_BASE_RE.match(base)
            if ex_match:
                order = int(ex_match.group(1))
        elif group == "setup":
            step_match = STEP_BASE_RE.match(base)
            if step_match:
                order = int(step_match.group(1))

        if order is not None:
            matched.append((order, base, path))

    matched.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in matched]


def list_example_assets(pics_dir: Path, group: str, locale: str | None) -> list[Path]:
    """Return example images for a group and locale (fallback to en).

    Layout under pics_dir:
      examples/ex_1_ru.png  — START button and help «Basics»
      steps/step_1_ru.jpg   — help «How to set up the bot», in order
    """
    if not pics_dir.is_dir():
        return []

    if group in {"start", "basics"}:
        search_dir = pics_dir / "examples"
    elif group == "setup":
        search_dir = pics_dir / "steps"
    else:
        return []

    files = _image_files(search_dir)
    normalized = normalize_locale(locale)
    locales = [normalized]
    if normalized != "en":
        locales.append("en")

    for try_locale in locales:
        matched = _match_group_files(files, group, try_locale)
        if matched:
            return matched
    return []


def asset_cache_key(path: Path, pics_dir: Path) -> str:
    try:
        rel = path.resolve().relative_to(pics_dir.resolve())
    except ValueError:
        rel = path.name
    return str(rel).replace("\\", "/")
