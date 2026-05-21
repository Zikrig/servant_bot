from __future__ import annotations

import html
import re


def _utf16_units(char: str) -> int:
    return 2 if ord(char) > 0xFFFF else 1


def _index_from_utf16(text: str, utf16_offset: int) -> int:
    units = 0
    for index, char in enumerate(text):
        if units >= utf16_offset:
            return index
        units += _utf16_units(char)
    return len(text)


def _entity_tags(entity: dict) -> tuple[str, str]:
    entity_type = entity.get("type") or ""
    if entity_type == "bold":
        return "<b>", "</b>"
    if entity_type == "italic":
        return "<i>", "</i>"
    if entity_type == "underline":
        return "<u>", "</u>"
    if entity_type == "strikethrough":
        return "<s>", "</s>"
    if entity_type == "spoiler":
        return "<tg-spoiler>", "</tg-spoiler>"
    if entity_type == "code":
        return "<code>", "</code>"
    if entity_type == "pre":
        language = entity.get("language")
        if language:
            safe_lang = html.escape(language, quote=True)
            return f'<pre><code class="language-{safe_lang}">', "</code></pre>"
        return "<pre>", "</pre>"
    if entity_type == "text_link":
        url = html.escape(entity.get("url") or "", quote=True)
        return f'<a href="{url}">', "</a>"
    if entity_type == "text_mention":
        user = entity.get("user") or {}
        user_id = user.get("id")
        if user_id is None:
            return "", ""
        return f'<a href="tg://user?id={user_id}">', "</a>"
    if entity_type == "blockquote":
        return "<blockquote>", "</blockquote>"
    if entity_type == "expandable_blockquote":
        return '<blockquote expandable="expandable">', "</blockquote>"
    if entity_type in {"url", "email"}:
        return "", ""
    return "", ""


def entities_to_html(text: str, entities: list[dict]) -> str:
    if not text:
        return ""
    if not entities:
        return html.escape(text)

    events: list[tuple[int, int, int, str]] = []
    for entity in entities:
        offset = int(entity.get("offset") or 0)
        length = int(entity.get("length") or 0)
        open_tag, close_tag = _entity_tags(entity)
        if not open_tag and not close_tag:
            continue
        events.append((offset, 1, -length, open_tag))
        events.append((offset + length, 0, 0, close_tag))

    events.sort(key=lambda item: (item[0], item[1], item[2]))

    parts: list[str] = []
    utf16_pos = 0
    event_index = 0
    for char in text:
        while event_index < len(events) and events[event_index][0] == utf16_pos:
            parts.append(events[event_index][3])
            event_index += 1
        parts.append(html.escape(char))
        utf16_pos += _utf16_units(char)

    while event_index < len(events):
        parts.append(events[event_index][3])
        event_index += 1

    return "".join(parts)


def html_to_plain(text: str) -> str:
    if not text:
        return ""
    plain = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    plain = re.sub(r"<[^>]+>", "", plain)
    return html.unescape(plain)


def message_to_html(message: dict) -> str:
    text = (message.get("text") or message.get("caption") or "").strip()
    if not text:
        return ""
    entities = message.get("entities") or message.get("caption_entities") or []
    if not entities:
        return html.escape(text)
    return entities_to_html(text, entities)
