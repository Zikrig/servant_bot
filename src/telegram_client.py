from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx


class TelegramApiError(RuntimeError):
    def __init__(self, method: str, body: dict[str, Any]) -> None:
        self.method = method
        self.body = body
        self.description = str(body.get("description", ""))
        super().__init__(f"Telegram API error for {method}: {body}")

    def is_not_modified(self) -> bool:
        text = self.description.lower()
        return "message is not modified" in text

    def is_message_not_found(self) -> bool:
        text = self.description.lower()
        return "message to edit not found" in text or "message can't be edited" in text

    def is_unparseable_entities(self) -> bool:
        text = self.description.lower()
        return (
            "can't parse entities" in text
            or "unsupported start tag" in text
            or "can't find end tag" in text
            or "entity" in text and "parse" in text
        )


class TelegramClient:
    def __init__(self, *, api_base: str, bot_token: str) -> None:
        self.api_base = api_base.rstrip("/")
        self.bot_token = bot_token
        self.base_url = f"{self.api_base}/bot{self.bot_token}"

    async def call(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(f"{self.base_url}/{method}", json=payload)
            try:
                body = response.json()
            except ValueError:
                response.raise_for_status()
                raise
        if not body.get("ok"):
            raise TelegramApiError(method, body)
        return body["result"]

    async def send_text_document(
        self,
        *,
        chat_id: int,
        filename: str,
        text: str,
        caption: str | None = None,
    ) -> dict[str, Any]:
        data: dict[str, Any] = {"chat_id": str(chat_id)}
        if caption:
            data["caption"] = caption
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                f"{self.base_url}/sendDocument",
                data=data,
                files={"document": (filename, text.encode("utf-8"), "text/plain")},
            )
            try:
                body = response.json()
            except ValueError:
                response.raise_for_status()
                raise
        if not body.get("ok"):
            raise TelegramApiError("sendDocument", body)
        return body["result"]

    async def delete_message(self, chat_id: int, message_id: int) -> None:
        await self.call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

    async def send_message(
        self,
        chat_id: int,
        text: str,
        reply_markup: dict | None = None,
        *,
        business_connection_id: str | None = None,
        parse_mode: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"chat_id": chat_id, "text": text}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        if business_connection_id:
            payload["business_connection_id"] = business_connection_id
        if parse_mode:
            payload["parse_mode"] = parse_mode
        return await self.call("sendMessage", payload)

    @staticmethod
    def _largest_photo_file_id(message: dict[str, Any]) -> str | None:
        photos = message.get("photo") or []
        if not photos:
            return None
        return str(photos[-1]["file_id"])

    async def send_photo(
        self,
        chat_id: int,
        *,
        photo: str,
        caption: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"chat_id": chat_id}
        if photo.startswith("/") or "\\" in photo or Path(photo).exists():
            async with httpx.AsyncClient(timeout=60) as client:
                with open(photo, "rb") as handle:
                    data: dict[str, Any] = {"chat_id": str(chat_id)}
                    if caption:
                        data["caption"] = caption
                    response = await client.post(
                        f"{self.base_url}/sendPhoto",
                        data=data,
                        files={"photo": handle},
                    )
                try:
                    body = response.json()
                except ValueError:
                    response.raise_for_status()
                    raise
            if not body.get("ok"):
                raise TelegramApiError("sendPhoto", body)
            return body["result"]

        payload["photo"] = photo
        if caption:
            payload["caption"] = caption
        return await self.call("sendPhoto", payload)

    async def send_media_group(
        self,
        chat_id: int,
        *,
        photo_file_ids: list[str],
    ) -> list[dict[str, Any]]:
        if not photo_file_ids:
            return []
        payload = {
            "chat_id": chat_id,
            "media": [{"type": "photo", "media": file_id} for file_id in photo_file_ids],
        }
        result = await self.call("sendMediaGroup", payload)
        return list(result)

    async def edit_message_text(
        self,
        *,
        chat_id: int,
        message_id: int,
        text: str,
        reply_markup: dict | None = None,
        business_connection_id: str | None = None,
        parse_mode: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "chat_id": chat_id,
            "message_id": message_id,
            "text": text,
        }
        if reply_markup is not None:
            payload["reply_markup"] = reply_markup
        if business_connection_id:
            payload["business_connection_id"] = business_connection_id
        if parse_mode:
            payload["parse_mode"] = parse_mode
        else:
            # Drop HTML/Markdown from a previous panel when switching to plain text.
            payload["parse_mode"] = ""
        return await self.call("editMessageText", payload)

    async def answer_callback_query(self, callback_query_id: str, text: str | None = None, show_alert: bool = False) -> None:
        payload: dict[str, Any] = {"callback_query_id": callback_query_id, "show_alert": show_alert}
        if text:
            payload["text"] = text
        await self.call("answerCallbackQuery", payload)

    async def answer_guest_query(
        self,
        *,
        guest_query_id: str,
        text: str,
        parse_mode: str | None = None,
    ) -> dict[str, Any]:
        input_message_content: dict[str, Any] = {"message_text": text}
        if parse_mode:
            input_message_content["parse_mode"] = parse_mode
        payload = {
            "guest_query_id": guest_query_id,
            "result": {
                "type": "article",
                "id": f"guest-{guest_query_id}"[:64],
                "title": "Reply",
                "input_message_content": input_message_content,
            },
        }
        return await self.call("answerGuestQuery", payload)

    async def set_webhook(
        self,
        url: str,
        secret_token: str | None = None,
        *,
        allowed_updates: list[str] | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"url": url}
        if secret_token:
            payload["secret_token"] = secret_token
        if allowed_updates is not None:
            payload["allowed_updates"] = allowed_updates
        return await self.call("setWebhook", payload)

    async def get_me(self) -> dict[str, Any]:
        return await self.call("getMe", {})

    async def get_chat_administrators(self, chat_id: int) -> list[dict[str, Any]]:
        return await self.call("getChatAdministrators", {"chat_id": chat_id})

    async def get_business_connection(self, business_connection_id: str) -> dict[str, Any]:
        return await self.call("getBusinessConnection", {"business_connection_id": business_connection_id})

    async def send_invoice(
        self,
        chat_id: int,
        *,
        title: str,
        description: str,
        payload: str,
        stars: int,
    ) -> dict[str, Any]:
        return await self.call(
            "sendInvoice",
            {
                "chat_id": chat_id,
                "title": title,
                "description": description,
                "payload": payload,
                "currency": "XTR",
                "prices": [{"label": title, "amount": int(stars)}],
                "provider_token": "",
            },
        )

    async def answer_pre_checkout_query(
        self,
        pre_checkout_query_id: str,
        *,
        ok: bool,
        error_message: str | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "pre_checkout_query_id": pre_checkout_query_id,
            "ok": ok,
        }
        if not ok and error_message:
            payload["error_message"] = error_message
        await self.call("answerPreCheckoutQuery", payload)
