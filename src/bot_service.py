from __future__ import annotations

import asyncio
import logging
import re
from contextvars import ContextVar
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config.i18n import (
    DEFAULT_TIMEZONE_OFFSET_MINUTES,
    LOCALE_EMOJI,
    SUPPORTED_LOCALES,
    build_bot_deep_link,
    normalize_locale,
    parse_start_language,
)
from src.config import admin_telegram_id_set
from src.example_media import asset_cache_key, list_example_assets
from src.panel_renderer import PanelRenderer
from src.scenario_manager import ScenarioManager
from src.storage import Storage
from src.ads import compose_outgoing_reply
from src.ads_admin import normalize_ad_target_sends
from src.promo_links import (
    bounds_are_ordered,
    campaign_today,
    normalize_duration_days,
    normalize_greeting,
    normalize_promo_keyword,
    normalize_tier_name,
    parse_admin_date,
    preset_to_date,
    start_payload,
)
from src.premium_catalog import (
    find_catalog_item,
    normalize_catalog_item,
    parse_invoice_payload,
    remove_catalog_item,
    upsert_catalog_item,
    validate_new_product_id,
)
from src.subscription import (
    DEFAULT_LIMITS,
    GIFT_PREMIUM_END,
    extend_premium_end,
    invoice_payload,
    is_premium,
    month_key_for_user,
    parse_premium_end,
    tier_limits,
)
from src.telegram_client import TelegramApiError, TelegramClient
from src.telegram_text import html_to_plain, message_to_html

# Message id from the active callback — edit the message the user tapped, not a stale panel.
_callback_panel_message_id: ContextVar[int | None] = ContextVar("_callback_panel_message_id", default=None)

_PROMO_WIZARD_STEPS = (
    "admin_promo:keyword",
    "admin_promo:from",
    "admin_promo:until",
    "admin_promo:name",
    "admin_promo:days",
    "admin_promo:greeting",
)


class BotService:
    TIME_RE = re.compile(r"^(?P<hour>\d{1,3}):(?P<minute>\d{2})$")
    DATE_RE = re.compile(r"^(0[1-9]|[12]\d|3[01])\.(0[1-9]|1[0-2])$")
    DEFAULT_TZ_OFFSET_MINUTES = DEFAULT_TIMEZONE_OFFSET_MINUTES
    WIZARD_EPHEMERAL_USER_DELETE_SECONDS = 1.5
    WIZARD_EPHEMERAL_BOT_DELETE_SECONDS = 3
    WIZARD_BUTTON_ONLY_STEPS = frozenset(
        {"template", "repeat", "weekend_rules", "weekend_days", "active_day_mode", "work_hours", "confirm"}
    )
    DEFAULT_STEEL_PAUSE_MINUTES = 3

    def __init__(
        self,
        *,
        storage: Storage,
        scenarios: ScenarioManager,
        panel: PanelRenderer,
        telegram: TelegramClient,
        bot_username: str | None,
        pics_dir: str | Path = "/app/config/pics",
    ) -> None:
        self.storage = storage
        self.scenarios = scenarios
        self.panel = panel
        self.telegram = telegram
        self.bot_username = bot_username.lstrip("@").lower() if bot_username else ""
        self.pics_dir = Path(pics_dir)
        self.logger = logging.getLogger(__name__)

    def set_bot_username(self, bot_username: str) -> None:
        self.bot_username = bot_username.lstrip("@").lower()

    async def _resolve_bot_username(self) -> str:
        if self.bot_username:
            return self.bot_username
        me = await self.telegram.get_me()
        username = me.get("username")
        if not username:
            raise RuntimeError("Telegram getMe returned no username.")
        self.set_bot_username(username)
        return self.bot_username

    async def _get_cached_example_file_id(self, path: Path) -> str | None:
        if not path.is_file():
            return None
        cache_key = asset_cache_key(path, self.pics_dir)
        mtime = path.stat().st_mtime
        return await self.storage.get_example_file_id(cache_key, mtime)

    async def _cache_example_photo_file_id(self, path: Path, file_id: str) -> None:
        cache_key = asset_cache_key(path, self.pics_dir)
        mtime = path.stat().st_mtime
        await self.storage.set_example_file_id(cache_key, mtime, file_id)

    @staticmethod
    def _photo_group_for_view(current_view: str, state: dict) -> str | None:
        if current_view == "help_basics":
            return "basics"
        if current_view == "help_setup":
            return "setup"
        if current_view == "main":
            return "start"
        return None

    @staticmethod
    def _fit_photo_caption(text: str, parse_mode: str | None) -> tuple[str, str | None]:
        if len(text) <= TelegramClient.CAPTION_LIMIT:
            return text, parse_mode
        plain = html_to_plain(text) if parse_mode == "HTML" else text
        if len(plain) <= TelegramClient.CAPTION_LIMIT:
            return plain, None
        return plain[: TelegramClient.CAPTION_LIMIT - 1] + "…", None

    async def _clear_attached_panel_media(self, chat_id: int, user_id: int, state: dict) -> None:
        for message_id in state.get("panel_media_ids") or []:
            try:
                await self.telegram.delete_message(chat_id, int(message_id))
            except Exception:
                pass
        if state.get("panel_media_ids"):
            await self.storage.update_chat_state(user_id, panel_media_ids=[])

    async def _photo_ref(self, path: Path) -> str:
        cached = await self._get_cached_example_file_id(path)
        return cached or str(path)

    async def _remember_uploaded_photo(self, path: Path, message: dict) -> None:
        file_id = self.telegram._largest_photo_file_id(message)
        if file_id:
            await self._cache_example_photo_file_id(path, file_id)

    async def _delete_panel_message(self, chat_id: int, message_id: int | None) -> None:
        if message_id is None:
            return
        try:
            await self.telegram.delete_message(chat_id, int(message_id))
        except Exception:
            pass

    async def _render_text_panel(
        self,
        chat_id: int,
        user_id: int,
        *,
        text: str,
        markup: dict,
        parse_mode: str | None,
        panel_message_id: int | None,
    ) -> int:
        if panel_message_id:
            try:
                await self.telegram.edit_message_text(
                    chat_id=chat_id,
                    message_id=int(panel_message_id),
                    text=text,
                    reply_markup=markup,
                    parse_mode=parse_mode,
                )
                return int(panel_message_id)
            except TelegramApiError as exc:
                if exc.is_not_modified():
                    return int(panel_message_id)
                self.logger.warning(
                    "Failed to edit panel message %s, sending a new one: %s",
                    panel_message_id,
                    exc.description,
                )
                if not exc.is_message_not_found():
                    await self._delete_panel_message(chat_id, panel_message_id)
            except Exception as exc:  # noqa: BLE001
                self.logger.warning(
                    "Failed to edit panel message %s, sending a new one: %s",
                    panel_message_id,
                    exc,
                )
                await self._delete_panel_message(chat_id, panel_message_id)

        sent = await self.telegram.send_message(chat_id, text, reply_markup=markup, parse_mode=parse_mode)
        return int(sent["message_id"])

    async def _attach_photo_album(
        self,
        chat_id: int,
        *,
        photo_paths: list[Path],
        reply_to_message_id: int,
    ) -> list[int]:
        photos = [await self._photo_ref(path) for path in photo_paths]
        messages = await self.telegram.send_media_group(
            chat_id,
            photos=photos,
            reply_to_message_id=reply_to_message_id,
        )
        for path, message in zip(photo_paths, messages, strict=False):
            await self._remember_uploaded_photo(path, message)
        return [int(message["message_id"]) for message in messages]

    def _sync_locale(self, user: dict | None) -> None:
        self.panel.set_locale(normalize_locale(user.get("language") if user else None))

    @staticmethod
    def _user_has_timezone(user: dict | None) -> bool:
        return user is not None and user.get("timezone_offset_minutes") is not None

    @staticmethod
    def _timezone_offset_minutes(user: dict | None) -> int:
        if user is None or user.get("timezone_offset_minutes") is None:
            return BotService.DEFAULT_TZ_OFFSET_MINUTES
        return int(user["timezone_offset_minutes"])

    def _user_timezone(self, user: dict | None) -> timezone:
        return timezone(timedelta(minutes=self._timezone_offset_minutes(user)))

    @staticmethod
    def _utc_now() -> datetime:
        return datetime.now(timezone.utc)

    @staticmethod
    def _to_iso(dt: datetime) -> str:
        return dt.astimezone(timezone.utc).isoformat(timespec="seconds")

    @staticmethod
    def _from_iso(value: str | None) -> datetime | None:
        if not value:
            return None
        return datetime.fromisoformat(value)

    @staticmethod
    def _message_datetime(message: dict) -> datetime:
        unix_ts = message.get("date")
        if unix_ts is None:
            return BotService._utc_now()
        return datetime.fromtimestamp(int(unix_ts), tz=timezone.utc)

    @staticmethod
    def _reply_text(message: dict) -> str:
        return (message.get("text") or message.get("caption") or "").strip()

    def _parse_wait_time(self, raw: str) -> int:
        t = self.panel.t
        match = BotService.TIME_RE.match(raw.strip())
        if not match:
            raise ValueError(t.ERR_TIME_FORMAT)
        hour = int(match.group("hour"))
        minute = int(match.group("minute"))
        if hour > 100 or minute > 59:
            raise ValueError(t.ERR_TIME_INVALID)
        return hour * 60 + minute

    def _parse_clock_time(self, raw: str) -> str:
        t = self.panel.t
        minutes = self._parse_wait_time(raw)
        hour = minutes // 60
        minute = minutes % 60
        if hour > 23:
            raise ValueError(t.ERR_WORK_HOURS_HOUR_RANGE)
        return f"{hour:02d}:{minute:02d}"

    def _parse_work_time_range(self, raw: str) -> tuple[str, str]:
        t = self.panel.t
        text = raw.strip().replace("–", "-").replace("—", "-")
        parts = [part.strip() for part in text.split("-", 1)]
        if len(parts) != 2 or not parts[0] or not parts[1]:
            raise ValueError(t.ERR_WORK_TIME_RANGE_FORMAT)
        return self._parse_clock_time(parts[0]), self._parse_clock_time(parts[1])

    def _looks_like_work_time_range(self, raw: str) -> bool:
        text = raw.strip().replace("–", "-").replace("—", "-")
        parts = [part.strip() for part in text.split("-", 1)]
        if len(parts) != 2 or not parts[0] or not parts[1]:
            return False
        try:
            self._parse_clock_time(parts[0])
            self._parse_clock_time(parts[1])
        except ValueError:
            return False
        return True

    def _parse_holidays(self, raw: str) -> list[str]:
        t = self.panel.t
        items = [line.strip() for line in raw.splitlines() if line.strip()]
        for item in items:
            if not BotService.DATE_RE.match(item):
                raise ValueError(t.ERR_HOLIDAY_DATE_FORMAT)
        return items

    @staticmethod
    def _new_draft() -> dict:
        return {
            "title": "",
            "reply_text": "",
            "steel_pause_minutes": BotService.DEFAULT_STEEL_PAUSE_MINUTES,
            "not_answer_twice": True,
            "hot_pause_minutes": None,
            "use_weekend_rules": False,
            "weekend_days": [6, 7],
            "extra_holidays": [],
            "active_day_mode": "always",
            "use_work_hours": False,
            "work_start": None,
            "work_end": None,
            "template_code": "custom",
        }

    @staticmethod
    def _scenario_to_draft(scenario: dict) -> dict:
        return {
            "title": scenario["title"],
            "reply_text": scenario["reply_text"],
            "steel_pause_minutes": scenario["steel_pause_minutes"],
            "not_answer_twice": scenario["not_answer_twice"],
            "hot_pause_minutes": scenario.get("hot_pause_minutes"),
            "use_weekend_rules": scenario["use_weekend_rules"],
            "weekend_days": scenario.get("weekend_days") or [6, 7],
            "extra_holidays": scenario.get("extra_holidays") or [],
            "active_day_mode": scenario.get("active_day_mode") or "always",
            "use_work_hours": scenario["use_work_hours"],
            "work_start": scenario.get("work_start"),
            "work_end": scenario.get("work_end"),
            "template_code": scenario.get("template_code") or "custom",
        }

    def _enrich_draft_labels(self, draft: dict) -> dict:
        t = self.panel.t
        result = dict(draft)
        if result.get("use_weekend_rules"):
            result["day_mode_label"] = self.panel.format_day_summary(result)
        else:
            result["day_mode_label"] = t.PLACEHOLDER_DISABLED
        if result.get("use_work_hours") and result.get("work_start") and result.get("work_end"):
            result["work_hours_label"] = self.panel._format_work_hours_range(result)
        else:
            result["work_hours_label"] = t.PLACEHOLDER_DISABLED
        return result

    async def _render_panel(self, chat_id: int, user_id: int, *, new_panel: bool = False) -> None:
        user = await self.storage.get_user_by_id(user_id)
        self._sync_locale(user)
        state = await self.storage.get_chat_state(user_id)
        current_view = state.get("current_view") or "main"
        selected_scenario_id = state.get("selected_scenario_id")
        selected_scenario = await self.storage.get_scenario(user_id, selected_scenario_id) if selected_scenario_id else None
        parse_mode = None
        stored_language = user.get("language") if user else None

        if current_view == "welcome_language":
            text = self.panel.build_welcome_language_text()
            markup = self.panel.build_welcome_language_markup()
        elif current_view == "settings":
            text = self.panel.build_settings_menu_text()
            markup = self.panel.build_settings_menu_markup()
        elif current_view == "about":
            text = self.panel.build_about_text()
            markup = self.panel.build_about_markup()
        elif current_view == "premium_promo":
            limits_config = await self.storage.get_limits_config()
            reason = state.get("active_submenu") or "scenarios"
            text = self.panel.build_premium_promo_text(
                reason=reason,
                limits_config=limits_config,
                user=user,
            )
            markup = self.panel.build_premium_promo_markup(
                show_main_menu=reason == "scenarios",
                show_buy=not is_premium(user),
            )
            parse_mode = "HTML"
        elif current_view == "admin_menu":
            text = self.panel.build_admin_menu_text()
            markup = self.panel.build_admin_menu_markup()
        elif current_view == "admin_stats":
            stats = await self.storage.get_admin_stats()
            text = self.panel.build_admin_stats_text(stats)
            markup = self.panel.build_admin_stats_markup()
        elif current_view == "admin_limits":
            limits_config = await self.storage.get_limits_config()
            text = self.panel.build_admin_limits_text(limits_config)
            markup = self.panel.build_admin_limits_markup(limits_config)
        elif current_view == "admin_limit_edit":
            key = state.get("active_submenu") or ""
            text = self.panel.build_admin_limit_edit_text(key)
            markup = self.panel.build_admin_limit_edit_markup()
        elif current_view == "admin_products":
            catalog = await self.storage.get_premium_catalog()
            text = self.panel.build_admin_products_text(catalog)
            markup = self.panel.build_admin_products_markup(catalog)
        elif current_view == "admin_product_edit":
            draft = self._admin_product_draft(state)
            pending = state.get("pending_field") or ""
            if pending == "admin_prod:id":
                text = self.panel.t.ADM_PRODUCT_PROMPT_ID
            elif pending == "admin_prod:label":
                locale_code = self.panel._panel_locale_code()
                text = self.panel.t.ADM_PRODUCT_PROMPT_LABEL.format(
                    locale=LOCALE_EMOJI.get(locale_code, locale_code),
                )
            elif pending == "admin_prod:days":
                text = self.panel.t.ADM_PRODUCT_PROMPT_DAYS
            elif pending == "admin_prod:stars":
                text = self.panel.t.ADM_PRODUCT_PROMPT_STARS
            else:
                text = self.panel.build_admin_product_edit_text(draft)
            markup = self.panel.build_admin_product_edit_markup(draft)
        elif current_view == "admin_gift_premium":
            text = self.panel.build_admin_gift_premium_text()
            markup = self.panel.build_admin_gift_premium_markup()
        elif current_view == "admin_ads":
            ads = await self.storage.list_ads()
            text = self.panel.build_admin_ads_text(ads)
            markup = self.panel.build_admin_ads_markup(ads)
        elif current_view == "admin_ad_edit":
            draft = self._admin_ad_draft(state)
            pending = state.get("pending_field") or ""
            if pending == "admin_ad:text":
                text = self.panel.t.ADM_AD_PROMPT_TEXT
            elif pending == "admin_ad:target":
                text = self.panel.t.ADM_AD_PROMPT_TARGET
            else:
                text = self.panel.build_admin_ad_edit_text(draft)
            markup = self.panel.build_admin_ad_edit_markup(draft)
        elif current_view == "admin_promos":
            promos = await self.storage.list_promo_links()
            text = self.panel.build_admin_promos_text(promos)
            markup = self.panel.build_admin_promos_markup(promos)
        elif current_view == "admin_promo_edit":
            draft = self._admin_promo_draft(state)
            pending = state.get("pending_field") or ""
            bot_username = await self._resolve_bot_username()
            text = self.panel.build_admin_promo_edit_text(draft, pending=pending, bot_username=bot_username)
            markup = self.panel.build_admin_promo_edit_markup(draft, pending=pending)
        elif current_view == "account":
            limits_config = await self.storage.get_limits_config()
            limits = tier_limits(user, limits_config)
            month_key = month_key_for_user(user)
            used = await self.storage.get_monthly_reply_count(user_id, month_key)
            text = self.panel.build_account_text(user, used=used, limit=limits.max_replies_per_month)
            markup = self.panel.build_account_markup()
        elif current_view == "buy_premium":
            limits_config = await self.storage.get_limits_config()
            catalog = await self.storage.get_premium_catalog()
            text = self.panel.build_buy_premium_text(limits_config=limits_config)
            markup = self.panel.build_buy_premium_markup(catalog=catalog)
            parse_mode = "HTML"
        elif current_view == "purchases":
            page = int(state.get("active_submenu") or "0")
            purchases = await self.storage.list_premium_purchases(user_id, page=page)
            total = await self.storage.count_premium_purchases(user_id)
            text = self.panel.build_purchases_text(purchases, page=page, total_count=total)
            markup = self.panel.build_purchases_markup(purchases, page=page, total_count=total)
        elif current_view == "purchase_detail":
            list_page = int(state.get("active_submenu") or "0")
            purchase_id = int((state.get("draft_data") or {}).get("purchase_id") or 0)
            purchase = await self.storage.get_premium_purchase(user_id, purchase_id)
            if purchase:
                text = self.panel.build_purchase_detail_text(purchase)
                markup = self.panel.build_purchase_detail_markup(list_page=list_page)
            else:
                text = self.panel.build_purchases_text([], page=list_page, total_count=0)
                markup = self.panel.build_purchases_markup([], page=list_page, total_count=0)
        elif current_view == "language":
            text = self.panel.build_language_menu_text(stored_language)
            markup = self.panel.build_language_menu_markup(stored_language)
        elif current_view == "timezone":
            offset = user.get("timezone_offset_minutes") if user else None
            text = self.panel.build_timezone_menu_text(offset, gate=False)
            markup = self.panel.build_timezone_menu_markup(offset, back_callback="menu:settings")
        elif current_view == "timezone_gate":
            offset = user.get("timezone_offset_minutes") if user else None
            text = self.panel.build_timezone_menu_text(offset, gate=True)
            scenario_id = state.get("selected_scenario_id")
            back_callback = f"sc:view:{scenario_id}" if scenario_id else "wiz:back"
            markup = self.panel.build_timezone_menu_markup(offset, back_callback=back_callback)
        elif current_view == "help":
            text = self.panel.build_help_menu_text()
            markup = self.panel.build_help_menu_markup(show_buy_premium=True)
        elif current_view.startswith("help_"):
            topic = current_view.removeprefix("help_")
            limits_config = await self.storage.get_limits_config()
            text = self.panel.build_help_article_text(topic, limits_config=limits_config)
            markup = self.panel.build_help_article_markup(topic, show_buy_premium=True)
            parse_mode = self.panel.panel_parse_mode(current_view)
        elif current_view == "auto_list":
            items = await self.storage.list_scenarios(user_id)
            text = self.panel.build_autoresponders_text(items)
            markup = self.panel.build_autoresponders_markup(items)
        elif current_view == "first_scenario_done":
            text = self.panel.build_first_scenario_done_text()
            markup = self.panel.build_first_scenario_done_markup(
                scenario_id=selected_scenario_id,
            )
        elif current_view == "scenario_card" and selected_scenario:
            text = self.panel.build_scenario_card_text(selected_scenario)
            markup = self.panel.build_scenario_card_markup(selected_scenario)
            parse_mode = self.panel.panel_parse_mode(current_view)
        elif current_view == "scenario_delete" and selected_scenario:
            text, markup = self.panel.build_delete_confirmation(selected_scenario["id"], selected_scenario["title"])
        elif current_view == "weekend_menu" and selected_scenario:
            text = self.panel.build_weekend_menu_text(selected_scenario)
            markup = self.panel.build_weekend_menu_markup(selected_scenario)
        elif current_view == "work_menu" and selected_scenario:
            text = self.panel.build_work_menu_text(selected_scenario)
            markup = self.panel.build_work_menu_markup(selected_scenario)
        elif current_view == "wizard":
            draft = self._enrich_draft_labels(state.get("draft_data") or {})
            step = state.get("pending_field") or "title"
            editing = bool(draft.get("_editing_scenario_id"))
            text = self.panel.build_wizard_text(step, draft, editing=editing)
            markup = self.panel.build_wizard_markup(step, draft, editing=editing)
            parse_mode = self.panel.panel_parse_mode(current_view, step=step, draft=draft, editing=editing)
        else:
            scenarios = await self.storage.list_scenarios(user_id)
            count = len(scenarios)
            single_id = scenarios[0]["id"] if count == 1 else None
            text = self.panel.build_main_menu_text(count)
            markup = self.panel.build_main_menu_markup(count, single_scenario_id=single_id)

        photo_group = self._photo_group_for_view(current_view, state)
        photo_paths = (
            list_example_assets(self.pics_dir, photo_group, user.get("language") if user else None)
            if photo_group
            else []
        )

        await self._clear_attached_panel_media(chat_id, user_id, state)
        state = await self.storage.get_chat_state(user_id)

        panel_message_id = None if new_panel else (_callback_panel_message_id.get() or state.get("panel_message_id"))
        panel_message_id = int(panel_message_id) if panel_message_id else None

        if len(photo_paths) == 1:
            caption, caption_mode = self._fit_photo_caption(text, parse_mode)
            photo_ref = await self._photo_ref(photo_paths[0])
            if panel_message_id:
                try:
                    await self.telegram.edit_message_caption(
                        chat_id=chat_id,
                        message_id=panel_message_id,
                        caption=caption,
                        reply_markup=markup,
                        parse_mode=caption_mode,
                    )
                    await self.storage.update_chat_state(
                        user_id,
                        panel_message_id=panel_message_id,
                        panel_media_ids=[],
                    )
                    return
                except TelegramApiError as exc:
                    if exc.is_not_modified():
                        await self.storage.update_chat_state(user_id, panel_message_id=panel_message_id, panel_media_ids=[])
                        return
                    await self._delete_panel_message(chat_id, panel_message_id)
                except Exception:
                    await self._delete_panel_message(chat_id, panel_message_id)

            try:
                sent = await self.telegram.send_photo(
                    chat_id,
                    photo=photo_ref,
                    caption=caption,
                    reply_markup=markup,
                    parse_mode=caption_mode,
                )
            except TelegramApiError as exc:
                self.logger.warning("Failed to send photo panel: %s", exc.description)
                new_id = await self._render_text_panel(
                    chat_id,
                    user_id,
                    text=text,
                    markup=markup,
                    parse_mode=parse_mode,
                    panel_message_id=None,
                )
                await self.storage.update_chat_state(user_id, panel_message_id=new_id, panel_media_ids=[])
                return

            await self._remember_uploaded_photo(photo_paths[0], sent)
            await self.storage.update_chat_state(
                user_id,
                panel_message_id=int(sent["message_id"]),
                panel_media_ids=[],
            )
            return

        new_id = await self._render_text_panel(
            chat_id,
            user_id,
            text=text,
            markup=markup,
            parse_mode=parse_mode,
            panel_message_id=panel_message_id,
        )

        attached_ids: list[int] = []
        if len(photo_paths) > 1:
            try:
                attached_ids = await self._attach_photo_album(
                    chat_id,
                    photo_paths=photo_paths,
                    reply_to_message_id=new_id,
                )
            except TelegramApiError as exc:
                self.logger.warning("Failed to attach photo album to panel: %s", exc.description)

        await self.storage.update_chat_state(
            user_id,
            panel_message_id=new_id,
            panel_media_ids=attached_ids,
        )

    async def _show_view(
        self,
        chat_id: int,
        user_id: int,
        view: str,
        *,
        new_panel: bool = False,
        **state_updates: object,
    ) -> None:
        await self.storage.update_chat_state(user_id, current_view=view, **state_updates)
        await self._render_panel(chat_id, user_id, new_panel=new_panel)

    async def _can_send_monthly_reply(self, user_id: int, user: dict) -> bool:
        limits_config = await self.storage.get_limits_config()
        limits = tier_limits(user, limits_config)
        month_key = month_key_for_user(user)
        used = await self.storage.get_monthly_reply_count(user_id, month_key)
        return used < limits.max_replies_per_month

    async def _notify_reply_limit_exceeded(self, item: dict) -> None:
        owner_user_id = int(item["owner_user_id"])
        user = await self.storage.get_user_by_id(owner_user_id)
        if not user:
            return
        self._sync_locale(user)
        now_iso = self._to_iso(self._utc_now())
        last_notify = await self.storage.get_last_limit_notify_replies_at(owner_user_id)
        if last_notify:
            last_dt = self._from_iso(last_notify)
            if last_dt and self._utc_now() - last_dt < timedelta(hours=24):
                return
        limits_config = await self.storage.get_limits_config()
        text = self.panel.build_premium_promo_text(
            reason="replies",
            limits_config=limits_config,
            user=user,
        )
        markup = self.panel.build_premium_promo_markup(show_main_menu=False, show_buy=not is_premium(user))
        parse_mode = "HTML"
        chat_id = await self.storage.get_owner_private_chat_id(owner_user_id)
        if chat_id is None:
            chat_id = int(item.get("owner_telegram_id") or user.get("telegram_user_id"))
        try:
            await self.telegram.send_message(chat_id, text, reply_markup=markup, parse_mode=parse_mode)
            await self.storage.set_last_limit_notify_replies_at(owner_user_id, now_iso)
        except Exception as exc:  # noqa: BLE001
            self.logger.warning("Failed to notify owner about reply limit: %s", exc)

    async def _show_premium_promo(self, chat_id: int, user_id: int, *, reason: str) -> None:
        await self._show_view(
            chat_id,
            user_id,
            "premium_promo",
            active_submenu=reason,
            pending_field=None,
        )

    async def _try_start_new_wizard(self, chat_id: int, user_id: int) -> None:
        user = await self.storage.get_user_by_id(user_id)
        if not user:
            return
        self._sync_locale(user)
        limits_config = await self.storage.get_limits_config()
        limits = tier_limits(user, limits_config)
        count = await self.storage.count_scenarios(user_id)
        if count >= limits.max_scenarios:
            await self._show_premium_promo(chat_id, user_id, reason="scenarios")
            return
        await self._start_new_wizard(chat_id, user_id)

    async def _send_premium_invoice(self, chat_id: int, product_id: str) -> None:
        catalog = await self.storage.get_premium_catalog()
        item = find_catalog_item(catalog, product_id)
        if not item or not item.get("active"):
            return
        title, description = self.panel.invoice_texts_for_product(product_id, catalog=catalog)
        await self.telegram.send_invoice(
            chat_id,
            title=title,
            description=description,
            payload=invoice_payload(product_id),
            stars=int(item["stars"]),
        )

    async def handle_pre_checkout_query(self, pre_checkout_query: dict) -> None:
        query_id = pre_checkout_query["id"]
        from_user = pre_checkout_query.get("from", {})
        telegram_user_id = from_user.get("id")
        if telegram_user_id:
            user = await self.storage.get_user_by_telegram_id(int(telegram_user_id))
            if user:
                self._sync_locale(user)
        invoice = pre_checkout_query.get("invoice_payload", "")
        total_amount = int(pre_checkout_query.get("total_amount", 0))
        catalog = await self.storage.get_premium_catalog()
        product_id = parse_invoice_payload(invoice, catalog)
        t = self.panel.t
        ok = False
        error_message = t.ERR_PAYMENT_INVALID
        if product_id and telegram_user_id:
            item = find_catalog_item(catalog, product_id)
            expected_stars = int(item["stars"]) if item and item.get("active") else None
            if expected_stars is not None and total_amount == expected_stars:
                ok = True
            elif item:
                error_message = t.ERR_PAYMENT_AMOUNT
        await self.telegram.answer_pre_checkout_query(query_id, ok=ok, error_message=None if ok else error_message)

    async def handle_successful_payment(self, message: dict) -> None:
        payment = message.get("successful_payment") or {}
        from_user = message.get("from", {})
        telegram_user_id = from_user.get("id")
        chat_id = (message.get("chat") or {}).get("id")
        if telegram_user_id is None:
            return
        user = await self.storage.get_or_create_user(int(telegram_user_id))
        user_id = user["id"]
        charge_id = payment.get("telegram_payment_charge_id")
        if not charge_id:
            return
        if await self.storage.purchase_exists(charge_id):
            return
        catalog = await self.storage.get_premium_catalog()
        product_id = parse_invoice_payload(payment.get("invoice_payload", ""), catalog)
        item = find_catalog_item(catalog, product_id) if product_id else None
        if not item:
            return
        days_added = int(item["days"])
        current_end = parse_premium_end(user.get("premium_end"))
        new_end = extend_premium_end(current_end, days_added)
        new_end_iso = new_end.isoformat()
        recorded = await self.storage.record_premium_purchase(
            user_id=user_id,
            telegram_payment_charge_id=charge_id,
            stars_amount=int(payment.get("total_amount", item["stars"])),
            days_added=days_added,
            premium_end_after=new_end_iso,
        )
        if not recorded:
            return
        await self.storage.update_user_premium_end(user_id, new_end_iso)
        self._sync_locale(await self.storage.get_user_by_id(user_id) or user)
        if chat_id is not None:
            await self.telegram.send_message(
                chat_id,
                self.panel.t.PAYMENT_SUCCESS.format(date=self.panel._format_display_date(new_end_iso)),
            )

    async def _start_new_wizard(self, chat_id: int, user_id: int) -> None:
        user = await self.storage.get_user_by_id(user_id)
        self._sync_locale(user)
        scenarios = await self.storage.list_scenarios(user_id)
        first_scenario = len(scenarios) == 0
        draft = self._new_draft()
        draft["_mode"] = "new"
        draft["_editing_scenario_id"] = None
        if first_scenario:
            draft["title"] = self.panel.t.FIRST_SCENARIO_TITLE
            draft["_first_scenario"] = True
            start_step = "reply_text"
        else:
            start_step = "title"
        await self._show_view(
            chat_id,
            user_id,
            "wizard",
            pending_field=start_step,
            draft_data=draft,
            step_stack=[],
            selected_scenario_id=None,
        )

    async def _start_edit_wizard(self, chat_id: int, user_id: int, scenario: dict, step: str, mode: str, back_target: str) -> None:
        draft = self._scenario_to_draft(scenario)
        draft["_mode"] = mode
        draft["_editing_scenario_id"] = scenario["id"]
        await self._show_view(
            chat_id,
            user_id,
            "wizard",
            pending_field=step,
            draft_data=draft,
            step_stack=[back_target],
            selected_scenario_id=scenario["id"],
        )

    async def _complete_steel_pause_step(self, chat_id: int, user_id: int, draft: dict, mode: str) -> None:
        await self.storage.update_chat_state(user_id, draft_data=draft)
        if mode == "edit_steel":
            await self._save_draft(user_id, draft)
            await self._show_view(chat_id, user_id, "scenario_card", pending_field=None, draft_data={}, step_stack=[])
            return
        if draft.get("template_code") in {"away", "soon"}:
            await self._wizard_next(chat_id, user_id, "weekend_rules")
        else:
            await self._wizard_next(chat_id, user_id, "repeat")

    async def _gate_timezone(
        self,
        chat_id: int,
        user_id: int,
        user: dict,
        *,
        return_action: str,
        **state_updates: object,
    ) -> bool:
        if self._user_has_timezone(user):
            return False
        await self.storage.update_chat_state(user_id, pending_action=return_action, **state_updates)
        await self._show_view(chat_id, user_id, "timezone_gate")
        return True

    async def _open_weekend_menu(self, chat_id: int, user_id: int, user: dict, scenario_id: int) -> None:
        if await self._gate_timezone(
            chat_id,
            user_id,
            user,
            return_action="tz_return:view:weekend_menu",
            selected_scenario_id=scenario_id,
        ):
            return
        await self._show_view(chat_id, user_id, "weekend_menu", selected_scenario_id=scenario_id)

    async def _open_work_menu(self, chat_id: int, user_id: int, user: dict, scenario_id: int) -> None:
        if await self._gate_timezone(
            chat_id,
            user_id,
            user,
            return_action="tz_return:view:work_menu",
            selected_scenario_id=scenario_id,
        ):
            return
        await self._show_view(chat_id, user_id, "work_menu", selected_scenario_id=scenario_id)

    async def _continue_after_timezone(self, chat_id: int, user_id: int, return_action: str | None) -> None:
        state = await self.storage.get_chat_state(user_id)
        scenario_id = state.get("selected_scenario_id")
        if return_action == "tz_return:view:weekend_menu" and scenario_id:
            await self._show_view(chat_id, user_id, "weekend_menu", selected_scenario_id=scenario_id, pending_action=None)
            return
        if return_action == "tz_return:view:work_menu" and scenario_id:
            await self._show_view(chat_id, user_id, "work_menu", selected_scenario_id=scenario_id, pending_action=None)
            return
        if return_action and return_action.startswith("tz_return:wizard:"):
            step = return_action.rsplit(":", 1)[-1]
            stack = list(state.get("step_stack") or [])
            current_step = state.get("pending_field")
            if current_step and current_step != step:
                stack.append(current_step)
            await self.storage.update_chat_state(
                user_id,
                pending_action=None,
                current_view="wizard",
                pending_field=step,
                step_stack=stack,
            )
            await self._render_panel(chat_id, user_id)
            return
        await self._show_view(
            chat_id,
            user_id,
            "main",
            pending_action=None,
            selected_scenario_id=None,
        )

    async def _wizard_next(self, chat_id: int, user_id: int, next_step: str) -> None:
        if next_step in {"weekend_rules", "work_hours"}:
            user = await self.storage.get_user_by_id(user_id)
            if user and await self._gate_timezone(
                chat_id,
                user_id,
                user,
                return_action=f"tz_return:wizard:{next_step}",
            ):
                return
        state = await self.storage.get_chat_state(user_id)
        stack = list(state.get("step_stack") or [])
        current_step = state.get("pending_field")
        if current_step:
            stack.append(current_step)
        await self.storage.update_chat_state(user_id, pending_field=next_step, step_stack=stack)
        await self._render_panel(chat_id, user_id)

    async def _wizard_back(self, chat_id: int, user_id: int) -> None:
        state = await self.storage.get_chat_state(user_id)
        stack = list(state.get("step_stack") or [])
        if not stack:
            draft = dict(state.get("draft_data") or {})
            if draft.get("_first_scenario") and (state.get("pending_field") or "") == "reply_text":
                await self._show_view(chat_id, user_id, "main", pending_field=None, draft_data={}, step_stack=[])
                return
            await self._show_view(chat_id, user_id, "auto_list", pending_field=None, draft_data={}, step_stack=[])
            return
        previous = stack.pop()
        if previous == "return:card":
            await self._show_view(chat_id, user_id, "scenario_card", pending_field=None, draft_data={}, step_stack=[])
            return
        if previous == "return:weekend_menu":
            await self._show_view(chat_id, user_id, "weekend_menu", pending_field=None, draft_data={}, step_stack=[])
            return
        if previous == "return:work_menu":
            await self._show_view(chat_id, user_id, "work_menu", pending_field=None, draft_data={}, step_stack=[])
            return
        await self.storage.update_chat_state(user_id, pending_field=previous, step_stack=stack)
        await self._render_panel(chat_id, user_id)

    async def _save_draft(self, user_id: int, draft: dict) -> int:
        user = await self.storage.get_user_by_id(user_id)
        self._sync_locale(user)
        locale_t = self.panel.t
        scenario_id = draft.get("_editing_scenario_id")
        payload = {key: value for key, value in draft.items() if not key.startswith("_")}
        if scenario_id:
            updated = await self.scenarios.update_scenario(
                user_id,
                int(scenario_id),
                payload,
                locale_t=locale_t,
            )
            if not updated:
                raise ValueError(locale_t.ERR_SCENARIO_NOT_FOUND)
            return int(scenario_id)
        return await self.scenarios.add_scenario(user_id, payload, locale_t=locale_t)

    def _schedule_wizard_input_ack(self, chat_id: int, user_id: int, user_message_id: int) -> None:
        asyncio.create_task(self._acknowledge_wizard_input(chat_id, user_id, user_message_id))

    def _schedule_wizard_validation_error(self, chat_id: int, user_message_id: int, error_text: str) -> None:
        asyncio.create_task(self._wizard_validation_error_flow(chat_id, user_message_id, error_text))

    async def _delete_message_later(self, chat_id: int, message_id: int | None, delay_seconds: float) -> None:
        if message_id is None:
            return
        await asyncio.sleep(delay_seconds)
        try:
            await self.telegram.delete_message(chat_id, int(message_id))
        except Exception:
            self.logger.debug(
                "Could not delete ephemeral wizard message. chat_id=%s message_id=%s",
                chat_id,
                message_id,
                exc_info=True,
            )

    async def _delete_wizard_ephemeral_pair(
        self,
        chat_id: int,
        user_message_id: int | None,
        bot_message_id: int | None,
        *,
        user_delay_seconds: float,
        bot_delay_seconds: float,
    ) -> None:
        await asyncio.gather(
            self._delete_message_later(chat_id, user_message_id, user_delay_seconds),
            self._delete_message_later(chat_id, bot_message_id, bot_delay_seconds),
        )

    async def _acknowledge_wizard_input(self, chat_id: int, user_id: int, user_message_id: int) -> None:
        user = await self.storage.get_user_by_id(user_id)
        self._sync_locale(user)
        try:
            reply = await self.telegram.send_message(chat_id, self.panel.t.WIZARD_INPUT_ACK)
        except Exception:
            self.logger.exception("Failed to send wizard input acknowledgement. chat_id=%s", chat_id)
            return
        await self._delete_wizard_ephemeral_pair(
            chat_id,
            user_message_id,
            reply.get("message_id"),
            user_delay_seconds=self.WIZARD_EPHEMERAL_USER_DELETE_SECONDS,
            bot_delay_seconds=self.WIZARD_EPHEMERAL_BOT_DELETE_SECONDS,
        )

    async def _wizard_validation_error_flow(self, chat_id: int, user_message_id: int, error_text: str) -> None:
        try:
            reply = await self.telegram.send_message(chat_id, error_text)
        except Exception:
            self.logger.exception("Failed to send wizard validation error. chat_id=%s", chat_id)
            return
        await self._delete_wizard_ephemeral_pair(
            chat_id,
            user_message_id,
            reply.get("message_id"),
            user_delay_seconds=self.WIZARD_EPHEMERAL_USER_DELETE_SECONDS,
            bot_delay_seconds=self.WIZARD_EPHEMERAL_BOT_DELETE_SECONDS,
        )

    async def _apply_wizard_text_step(
        self,
        chat_id: int,
        user_id: int,
        *,
        step: str,
        text: str,
        draft: dict,
        mode: str,
        message: dict | None = None,
    ) -> bool:
        if step == "title":
            draft["title"] = text.strip()
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_title":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "scenario_card", pending_field=None, draft_data={}, step_stack=[])
                return True
            await self._wizard_next(chat_id, user_id, "reply_text")
            return True
        if step == "reply_text":
            draft["reply_text"] = message_to_html(message) if message else text.strip()
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_text":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "scenario_card", pending_field=None, draft_data={}, step_stack=[])
                return True
            await self._wizard_next(chat_id, user_id, "template")
            return True
        if step == "steel_pause":
            draft["steel_pause_minutes"] = int(text.strip())
            await self._complete_steel_pause_step(chat_id, user_id, draft, mode)
            return True
        if step == "hot_pause":
            draft["hot_pause_minutes"] = self._parse_wait_time(text)
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_repeat":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "scenario_card", pending_field=None, draft_data={}, step_stack=[])
                return True
            await self._wizard_next(chat_id, user_id, "weekend_rules")
            return True
        if step == "holiday_dates":
            draft["extra_holidays"] = self._parse_holidays(text)
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_holidays":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "weekend_menu", pending_field=None, draft_data={}, step_stack=[])
                return True
            await self._wizard_next(chat_id, user_id, "active_day_mode")
            return True
        if step == "work_time_range":
            draft["work_start"], draft["work_end"] = self._parse_work_time_range(text)
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_work_hours":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "work_menu", pending_field=None, draft_data={}, step_stack=[])
                return True
            await self._wizard_next(chat_id, user_id, "confirm")
            return True
        return False

    async def _apply_work_hours_text_shortcut(
        self,
        chat_id: int,
        user_id: int,
        *,
        step: str,
        text: str,
        draft: dict,
    ) -> bool:
        if step not in {"weekend_rules", "work_hours"}:
            return False
        if not self._looks_like_work_time_range(text):
            return False
        draft["work_start"], draft["work_end"] = self._parse_work_time_range(text)
        draft["use_work_hours"] = True
        if step == "weekend_rules":
            draft["use_weekend_rules"] = True
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "weekend_days")
            return True
        await self.storage.update_chat_state(user_id, draft_data=draft)
        await self._wizard_next(chat_id, user_id, "confirm")
        return True

    async def _handle_wizard_button_only_text(
        self,
        chat_id: int,
        user_id: int,
        *,
        step: str,
        text: str,
        draft: dict,
        user_message_id: int | None,
    ) -> bool:
        try:
            if await self._apply_work_hours_text_shortcut(
                chat_id,
                user_id,
                step=step,
                text=text,
                draft=draft,
            ):
                if user_message_id is not None:
                    self._schedule_wizard_input_ack(chat_id, user_id, user_message_id)
                return True
        except ValueError as exc:
            if user_message_id is not None:
                self._schedule_wizard_validation_error(chat_id, user_message_id, str(exc))
            else:
                await self.telegram.send_message(chat_id, str(exc))
            return True
        press_button = self.panel.t.WIZARD_PRESS_BUTTON
        if user_message_id is not None:
            self._schedule_wizard_validation_error(chat_id, user_message_id, press_button)
        else:
            await self.telegram.send_message(chat_id, press_button)
        return True

    async def _handle_wizard_text_input(
        self,
        chat_id: int,
        user_id: int,
        text: str,
        *,
        user_message_id: int | None = None,
        message: dict | None = None,
    ) -> bool:
        user = await self.storage.get_user_by_id(user_id)
        self._sync_locale(user)
        state = await self.storage.get_chat_state(user_id)
        if state.get("current_view") != "wizard":
            return False
        step = state.get("pending_field")
        draft = dict(state.get("draft_data") or {})
        mode = draft.get("_mode") or "new"
        if not step:
            return False
        if step in self.WIZARD_BUTTON_ONLY_STEPS:
            return await self._handle_wizard_button_only_text(
                chat_id,
                user_id,
                step=step,
                text=text,
                draft=draft,
                user_message_id=user_message_id,
            )
        try:
            applied = await self._apply_wizard_text_step(
                chat_id,
                user_id,
                step=step,
                text=text,
                draft=draft,
                mode=mode,
                message=message,
            )
        except ValueError as exc:
            if user_message_id is not None:
                self._schedule_wizard_validation_error(chat_id, user_message_id, str(exc))
            else:
                await self.telegram.send_message(chat_id, str(exc))
            return True
        if not applied:
            return False
        if user_message_id is not None:
            self._schedule_wizard_input_ack(chat_id, user_id, user_message_id)
        return True

    def _language_display_names(self) -> dict[str, str]:
        t = self.panel.t
        return {
            "ru": t.LANG_NAME_RU,
            "en": t.LANG_NAME_EN,
            "sp": t.LANG_NAME_SP,
        }

    @staticmethod
    def _is_admin(telegram_user_id: int) -> bool:
        return telegram_user_id in admin_telegram_id_set()

    async def _send_admin_language_links(self, chat_id: int, user: dict) -> None:
        self._sync_locale(user)
        t = self.panel.t
        bot_username = await self._resolve_bot_username()
        names = self._language_display_names()
        lines = [t.ADM_LINKS_TITLE, ""]
        for code in ("ru", "en", "sp"):
            url = build_bot_deep_link(bot_username, code)
            lines.append(f"{LOCALE_EMOJI[code]} {names[code]}: {url}")
        await self.telegram.send_message(chat_id, "\n".join(lines))

    @staticmethod
    def _admin_product_draft(state: dict) -> dict:
        draft = dict(state.get("draft_data") or {})
        product = dict(draft.get("_admin_product") or {})
        product.setdefault("labels", {})
        product.setdefault("active", True)
        product.setdefault("days", 1)
        product.setdefault("stars", 1)
        return product

    async def _set_admin_product_draft(self, user_id: int, product_draft: dict) -> None:
        state = await self.storage.get_chat_state(user_id)
        draft = dict(state.get("draft_data") or {})
        draft["_admin_product"] = product_draft
        await self.storage.update_chat_state(user_id, draft_data=draft)

    def _fill_product_labels(self, product_draft: dict) -> None:
        labels = dict(product_draft.get("labels") or {})
        locale = self.panel._panel_locale_code()
        primary = str(labels.get(locale) or "").strip()
        fallback = primary or str(product_draft.get("id") or "")
        for code in SUPPORTED_LOCALES:
            if not str(labels.get(code) or "").strip():
                labels[code] = fallback
        product_draft["labels"] = labels

    async def _show_admin_product_edit(
        self,
        chat_id: int,
        user_id: int,
        product_draft: dict,
        *,
        pending_field: str | None = None,
    ) -> None:
        await self._set_admin_product_draft(user_id, product_draft)
        await self._show_view(
            chat_id,
            user_id,
            "admin_product_edit",
            pending_field=pending_field,
            active_submenu=str(product_draft.get("id") or "new"),
        )

    async def _show_admin_menu(self, chat_id: int, user_id: int, *, new_panel: bool = False) -> None:
        await self._show_view(
            chat_id,
            user_id,
            "admin_menu",
            new_panel=new_panel,
            pending_field=None,
            active_submenu=None,
        )

    @staticmethod
    def _admin_ad_draft(state: dict) -> dict:
        draft = dict(state.get("draft_data") or {})
        ad = dict(draft.get("_admin_ad") or {})
        if "languages" not in ad:
            ad["languages"] = []
        return ad

    async def _set_admin_ad_draft(self, user_id: int, ad_draft: dict) -> None:
        state = await self.storage.get_chat_state(user_id)
        draft = dict(state.get("draft_data") or {})
        draft["_admin_ad"] = ad_draft
        await self.storage.update_chat_state(user_id, draft_data=draft)

    async def _show_admin_ad_edit(self, chat_id: int, user_id: int, ad_draft: dict, *, pending_field: str | None = None) -> None:
        await self._set_admin_ad_draft(user_id, ad_draft)
        await self._show_view(
            chat_id,
            user_id,
            "admin_ad_edit",
            pending_field=pending_field,
            active_submenu=str(ad_draft["id"]) if ad_draft.get("id") else "new",
        )

    @staticmethod
    def _admin_promo_draft(state: dict) -> dict:
        draft = dict(state.get("draft_data") or {})
        promo = dict(draft.get("_admin_promo") or {})
        promo.setdefault("keyword", "")
        promo.setdefault("valid_from", None)
        promo.setdefault("valid_until", None)
        promo.setdefault("tier_name", "")
        promo.setdefault("duration_days", 14)
        promo.setdefault("greeting", "")
        promo.setdefault("is_active", True)
        promo.setdefault("redeem_count", 0)
        promo.setdefault("_wizard", False)
        return promo

    async def _set_admin_promo_draft(self, user_id: int, promo_draft: dict) -> None:
        state = await self.storage.get_chat_state(user_id)
        draft = dict(state.get("draft_data") or {})
        draft["_admin_promo"] = promo_draft
        await self.storage.update_chat_state(user_id, draft_data=draft)

    async def _show_admin_promo_edit(
        self,
        chat_id: int,
        user_id: int,
        promo_draft: dict,
        *,
        pending_field: str | None,
    ) -> None:
        await self._set_admin_promo_draft(user_id, promo_draft)
        await self._show_view(
            chat_id,
            user_id,
            "admin_promo_edit",
            pending_field=pending_field,
        )

    async def _show_admin_promos(self, chat_id: int, user_id: int) -> None:
        await self._show_view(
            chat_id,
            user_id,
            "admin_promos",
            pending_field=None,
            draft_data={},
        )

    def _promo_step_after(self, step: str) -> str | None:
        try:
            index = _PROMO_WIZARD_STEPS.index(step)
        except ValueError:
            return None
        if index + 1 >= len(_PROMO_WIZARD_STEPS):
            return None
        return _PROMO_WIZARD_STEPS[index + 1]

    async def _advance_promo(self, chat_id: int, user_id: int, draft: dict, step: str) -> None:
        if draft.get("_wizard"):
            nxt = self._promo_step_after(step)
            if nxt:
                await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=nxt)
                return
            draft["_wizard"] = False
        await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=None)

    async def _set_promo_bound(
        self,
        chat_id: int,
        user_id: int,
        draft: dict,
        bound: str,
        value: str | None,
    ) -> None:
        updated = dict(draft)
        key = "valid_from" if bound == "from" else "valid_until"
        updated[key] = value
        if not bounds_are_ordered(updated.get("valid_from"), updated.get("valid_until")):
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_BAD_RANGE)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=f"admin_promo:{bound}")
            return
        await self._advance_promo(chat_id, user_id, updated, f"admin_promo:{bound}")

    async def _handle_promo_text(
        self,
        chat_id: int,
        user_id: int,
        text: str,
        field: str,
        state: dict,
    ) -> None:
        draft = self._admin_promo_draft(state)
        if field == "admin_promo:keyword":
            keyword = normalize_promo_keyword(text)
            if not keyword:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_KEYWORD)
                return
            exclude = int(draft["id"]) if draft.get("id") else None
            if await self.storage.promo_keyword_taken(keyword, exclude_id=exclude):
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_KEYWORD_TAKEN)
                return
            draft["keyword"] = keyword
            await self._advance_promo(chat_id, user_id, draft, field)
            return
        if field == "admin_promo:name":
            name = normalize_tier_name(text)
            if not name:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_NEED_NAME)
                return
            draft["tier_name"] = name
            await self._advance_promo(chat_id, user_id, draft, field)
            return
        if field == "admin_promo:greeting":
            greeting = normalize_greeting(text)
            if not greeting:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_NEED_GREETING)
                return
            draft["greeting"] = greeting
            await self._advance_promo(chat_id, user_id, draft, field)
            return
        if field in {"admin_promo:from", "admin_promo:until"}:
            parsed = parse_admin_date(text)
            if parsed is None:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_DATE)
                return
            bound = "until" if field.endswith("until") else "from"
            await self._set_promo_bound(chat_id, user_id, draft, bound, parsed.isoformat())
            return
        if field == "admin_promo:days":
            days = normalize_duration_days(text)
            if days is None:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_DAYS)
                return
            draft["duration_days"] = days
            await self._advance_promo(chat_id, user_id, draft, field)
            return
        if field == "admin_promo:date":
            parsed = parse_admin_date(text)
            if parsed is None:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_DATE)
                return
            bound = draft.get("_date_bound") or "from"
            if bound not in {"from", "until"}:
                bound = "from"
            await self._set_promo_bound(chat_id, user_id, draft, bound, parsed.isoformat())
            return
        if field == "admin_promo:days_text":
            days = normalize_duration_days(text)
            if days is None:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_DAYS)
                return
            draft["duration_days"] = days
            await self._advance_promo(chat_id, user_id, draft, "admin_promo:days")

    async def _save_admin_promo(self, chat_id: int, user_id: int, draft: dict) -> None:
        keyword = normalize_promo_keyword(str(draft.get("keyword") or ""))
        if not keyword:
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_KEYWORD)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:keyword")
            return
        exclude = int(draft["id"]) if draft.get("id") else None
        if await self.storage.promo_keyword_taken(keyword, exclude_id=exclude):
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_KEYWORD_TAKEN)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:keyword")
            return
        name = normalize_tier_name(str(draft.get("tier_name") or ""))
        if not name:
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_NEED_NAME)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:name")
            return
        greeting = normalize_greeting(str(draft.get("greeting") or ""))
        if not greeting:
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_NEED_GREETING)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:greeting")
            return
        days = normalize_duration_days(str(draft.get("duration_days") or ""))
        if days is None:
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_INVALID_DAYS)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:days")
            return
        valid_from = draft.get("valid_from") or None
        valid_until = draft.get("valid_until") or None
        if not bounds_are_ordered(valid_from, valid_until):
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_BAD_RANGE)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=None)
            return
        try:
            promo_id = await self.storage.save_promo_link(
                promo_id=exclude,
                keyword=keyword,
                valid_from=valid_from,
                valid_until=valid_until,
                tier_name=name,
                duration_days=days,
                greeting=greeting,
                is_active=bool(draft.get("is_active", True)),
            )
        except ValueError:
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_KEYWORD_TAKEN)
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:keyword")
            return
        saved = await self.storage.get_promo_link(promo_id)
        if saved:
            saved["_wizard"] = False
            draft = saved
        else:
            draft["id"] = promo_id
            draft["keyword"] = keyword
            draft["tier_name"] = name
            draft["greeting"] = greeting
            draft["duration_days"] = days
            draft["_wizard"] = False
        await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=None)
        await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_SAVED)

    async def _promo_back(self, chat_id: int, user_id: int) -> None:
        state = await self.storage.get_chat_state(user_id)
        draft = self._admin_promo_draft(state)
        pending = state.get("pending_field") or ""
        if pending == "admin_promo:date":
            bound = draft.get("_date_bound") or "from"
            if bound not in {"from", "until"}:
                bound = "from"
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=f"admin_promo:{bound}")
            return
        if pending == "admin_promo:days_text":
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:days")
            return
        if pending in _PROMO_WIZARD_STEPS and draft.get("_wizard"):
            index = _PROMO_WIZARD_STEPS.index(pending)
            if index == 0:
                await self._show_admin_promos(chat_id, user_id)
                return
            await self._show_admin_promo_edit(
                chat_id,
                user_id,
                draft,
                pending_field=_PROMO_WIZARD_STEPS[index - 1],
            )
            return
        if pending:
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=None)
            return
        await self._show_admin_promos(chat_id, user_id)

    async def _handle_promo_callback(self, chat_id: int, user_id: int, data: str) -> None:
        if data == "adm:promos":
            await self._show_admin_promos(chat_id, user_id)
            return
        if data == "adm:promo:new":
            await self._show_admin_promo_edit(
                chat_id,
                user_id,
                {
                    "keyword": "",
                    "valid_from": None,
                    "valid_until": None,
                    "tier_name": "",
                    "duration_days": 14,
                    "greeting": "",
                    "is_active": True,
                    "redeem_count": 0,
                    "_wizard": True,
                },
                pending_field="admin_promo:keyword",
            )
            return
        if data == "adm:promo:back":
            await self._promo_back(chat_id, user_id)
            return
        if data.startswith("adm:promo:edit:"):
            promo_id = int(data.rsplit(":", 1)[-1])
            promo = await self.storage.get_promo_link(promo_id)
            if not promo:
                await self._show_admin_promos(chat_id, user_id)
                return
            promo["_wizard"] = False
            await self._show_admin_promo_edit(chat_id, user_id, promo, pending_field=None)
            return
        if data.startswith("adm:promo:field:"):
            field = data.removeprefix("adm:promo:field:")
            pending = {
                "keyword": "admin_promo:keyword",
                "from": "admin_promo:from",
                "until": "admin_promo:until",
                "name": "admin_promo:name",
                "days": "admin_promo:days",
                "greeting": "admin_promo:greeting",
            }.get(field)
            if not pending:
                return
            draft = self._admin_promo_draft(await self.storage.get_chat_state(user_id))
            draft["_wizard"] = False
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=pending)
            return
        if data.startswith("adm:promo:setdate:"):
            parts = data.split(":")
            if len(parts) != 5:
                return
            bound, preset_key = parts[3], parts[4]
            if bound not in {"from", "until"}:
                return
            draft = self._admin_promo_draft(await self.storage.get_chat_state(user_id))
            if preset_key == "custom":
                draft["_date_bound"] = bound
                await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:date")
                return
            try:
                chosen = preset_to_date(preset_key, campaign_today())
            except KeyError:
                return
            value = chosen.isoformat() if chosen else None
            await self._set_promo_bound(chat_id, user_id, draft, bound, value)
            return
        if data.startswith("adm:promo:setdays:"):
            raw = data.removeprefix("adm:promo:setdays:")
            draft = self._admin_promo_draft(await self.storage.get_chat_state(user_id))
            if raw == "custom":
                await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field="admin_promo:days_text")
                return
            days = normalize_duration_days(raw)
            if days is None:
                return
            draft["duration_days"] = days
            await self._advance_promo(chat_id, user_id, draft, "admin_promo:days")
            return
        if data == "adm:promo:toggle":
            draft = self._admin_promo_draft(await self.storage.get_chat_state(user_id))
            draft["is_active"] = not bool(draft.get("is_active", True))
            await self._show_admin_promo_edit(chat_id, user_id, draft, pending_field=None)
            return
        if data == "adm:promo:save":
            draft = self._admin_promo_draft(await self.storage.get_chat_state(user_id))
            await self._save_admin_promo(chat_id, user_id, draft)
            return
        if data == "adm:promo:del":
            draft = self._admin_promo_draft(await self.storage.get_chat_state(user_id))
            if draft.get("id"):
                await self.storage.delete_promo_link(int(draft["id"]))
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PROMO_DELETED)
            await self._show_admin_promos(chat_id, user_id)

    async def _redeem_start_promo(self, user_id: int, start_text: str) -> dict[str, str] | None:
        keyword = normalize_promo_keyword(start_payload(start_text))
        if not keyword:
            return None
        return await self.storage.redeem_promo_keyword(user_id, keyword)

    async def _notify_start_promo(self, chat_id: int, user: dict, result: dict[str, str] | None) -> None:
        if not result:
            return
        status = result.get("status")
        if status in {None, "missing"}:
            return
        self._sync_locale(user)
        if status == "granted":
            greeting = (result.get("greeting") or "").strip()
            if greeting:
                await self.telegram.send_message(chat_id, greeting)
            return
        if status == "already":
            await self.telegram.send_message(chat_id, self.panel.t.PROMO_ALREADY)
            return
        if status == "closed":
            await self.telegram.send_message(chat_id, self.panel.t.PROMO_CLOSED)

    async def _handle_admin_text_input(
        self,
        chat_id: int,
        user_id: int,
        telegram_user_id: int,
        text: str,
    ) -> bool:
        if not self._is_admin(telegram_user_id):
            return False
        state = await self.storage.get_chat_state(user_id)
        field = state.get("pending_field") or ""
        if field.startswith("admin_promo:"):
            await self._handle_promo_text(chat_id, user_id, text, field, state)
            return True
        if field == "admin_ad:text":
            ad_draft = self._admin_ad_draft(state)
            ad_draft["body_text"] = text.strip()
            await self._show_admin_ad_edit(chat_id, user_id, ad_draft, pending_field=None)
            return True
        if field == "admin_ad:target":
            ad_draft = self._admin_ad_draft(state)
            try:
                target = normalize_ad_target_sends(int(text.strip()))
            except ValueError:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_AD_INVALID_TARGET)
                return True
            ad_draft["target_sends"] = target
            await self._show_admin_ad_edit(chat_id, user_id, ad_draft, pending_field=None)
            return True
        if field == "admin_prod:id":
            catalog = await self.storage.get_premium_catalog()
            product_id = validate_new_product_id(text.strip(), catalog)
            if not product_id:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_INVALID_ID)
                return True
            product_draft = self._admin_product_draft(state)
            product_draft["id"] = product_id
            product_draft["_existing"] = False
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field=None)
            return True
        if field == "admin_prod:label":
            product_draft = self._admin_product_draft(state)
            label = text.strip()
            if not label:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_NEED_LABEL)
                return True
            locale = self.panel._panel_locale_code()
            labels = dict(product_draft.get("labels") or {})
            labels[locale] = label
            product_draft["labels"] = labels
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field=None)
            return True
        if field == "admin_prod:days":
            product_draft = self._admin_product_draft(state)
            try:
                days = int(text.strip())
                if days < 1:
                    raise ValueError
            except ValueError:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_INVALID_DAYS)
                return True
            product_draft["days"] = days
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field=None)
            return True
        if field == "admin_prod:stars":
            product_draft = self._admin_product_draft(state)
            try:
                stars = int(text.strip())
                if stars < 1:
                    raise ValueError
            except ValueError:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_INVALID_STARS)
                return True
            product_draft["stars"] = stars
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field=None)
            return True
        if field == "admin_gift:user_id":
            raw = text.strip()
            try:
                telegram_user_id = int(raw)
                if telegram_user_id <= 0:
                    raise ValueError
            except ValueError:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_GIFT_INVALID_ID)
                return True
            gift_user = await self.storage.get_or_create_user(telegram_user_id)
            premium_end = GIFT_PREMIUM_END.isoformat()
            await self.storage.update_user_premium_end(int(gift_user["id"]), premium_end)
            await self._show_view(
                chat_id,
                user_id,
                "admin_gift_premium",
                pending_field="admin_gift:user_id",
            )
            await self.telegram.send_message(
                chat_id,
                self.panel.t.ADM_GIFT_GRANTED.format(
                    telegram_user_id=telegram_user_id,
                    user_id=gift_user["id"],
                    premium_end=premium_end,
                ),
            )
            return True
        if not field.startswith("admin_limit:"):
            return False
        key = field.removeprefix("admin_limit:")
        try:
            value = int(text.strip())
            if value <= 0:
                raise ValueError
        except ValueError:
            await self.telegram.send_message(chat_id, self.panel.t.ADM_LIMIT_INVALID)
            return True
        await self.storage.set_limit_setting(key, value)
        await self._show_view(
            chat_id,
            user_id,
            "admin_limits",
            pending_field=None,
            active_submenu=None,
        )
        label = self.panel._admin_limit_label(key)
        await self.telegram.send_message(
            chat_id,
            self.panel.t.ADM_LIMIT_SAVED.format(label=label, value=value),
        )
        return True

    def _user_needs_language_pick(self, user: dict) -> bool:
        return user.get("language") is None

    async def _show_language_welcome(self, chat_id: int, user_id: int, *, new_panel: bool = False) -> None:
        await self._show_view(
            chat_id,
            user_id,
            "welcome_language",
            new_panel=new_panel,
            pending_field=None,
            draft_data={},
            step_stack=[],
            selected_scenario_id=None,
        )

    async def handle_start(self, chat_id: int, telegram_user_id: int, *, start_text: str | None = None) -> None:
        locale_from_link = parse_start_language(start_text or "")
        if locale_from_link:
            user = await self.storage.get_or_create_user(telegram_user_id, language=locale_from_link)
            await self.storage.update_user_language(user["id"], locale_from_link)
            user["language"] = locale_from_link
            self._sync_locale(user)
            await self._show_view(
                chat_id,
                user["id"],
                "main",
                new_panel=True,
                pending_field=None,
                draft_data={},
                step_stack=[],
                selected_scenario_id=None,
            )
            return
        user = await self.storage.get_or_create_user(telegram_user_id)
        promo_result = await self._redeem_start_promo(int(user["id"]), start_text or "")
        if self._user_needs_language_pick(user):
            await self._show_language_welcome(chat_id, user["id"], new_panel=True)
        else:
            self._sync_locale(user)
            await self._show_view(
                chat_id,
                user["id"],
                "main",
                new_panel=True,
                pending_field=None,
                draft_data={},
                step_stack=[],
                selected_scenario_id=None,
            )
        await self._notify_start_promo(chat_id, user, promo_result)

    async def handle_message(self, message: dict, *, source: str = "message") -> None:
        chat = message.get("chat", {})
        chat_id = chat.get("id")
        chat_type = (chat.get("type") or "").lower()
        from_user = message.get("from", {})
        if from_user.get("is_bot"):
            return
        telegram_user_id = from_user.get("id")
        if telegram_user_id is None or chat_id is None:
            return
        if chat_type == "private":
            text = self._reply_text(message)
            if text.lower().startswith("/start"):
                await self.handle_start(chat_id, telegram_user_id, start_text=text)
                return
            user = await self.storage.get_or_create_user(telegram_user_id)
            if self._user_needs_language_pick(user):
                await self._show_language_welcome(chat_id, user["id"])
                return
            self._sync_locale(user)
            normalized = text.lower()
            if (
                normalized in {"/adm", "/admin", "adm", "admin"}
                or normalized.startswith("/adm@")
                or normalized.startswith("/admin@")
            ):
                if not self._is_admin(telegram_user_id):
                    await self.telegram.send_message(chat_id, self.panel.t.ADM_ACCESS_DENIED)
                    return
                await self._show_admin_menu(chat_id, user["id"], new_panel=True)
                return
            if await self._handle_admin_text_input(chat_id, user["id"], telegram_user_id, text):
                return
            if normalized in {"/cancel", "cancel"}:
                await self._show_view(
                    chat_id,
                    user["id"],
                    "auto_list",
                    pending_field=None,
                    draft_data={},
                    step_stack=[],
                    selected_scenario_id=None,
                )
                return
            consumed = await self._handle_wizard_text_input(
                chat_id,
                user["id"],
                text,
                user_message_id=message.get("message_id"),
                message=message,
            )
            if consumed:
                return
            await self._show_view(
                chat_id,
                user["id"],
                "main",
                new_panel=True,
                pending_field=None,
                draft_data={},
                step_stack=[],
                selected_scenario_id=None,
            )
            return
        return

    async def handle_business_connection(self, connection: dict) -> None:
        business_connection_id = connection.get("id")
        owner = (connection.get("user") or {}).get("id")
        if not business_connection_id or owner is None:
            return
        user = await self.storage.get_or_create_user(int(owner))
        rights = connection.get("rights") or {}
        await self.storage.upsert_business_connection(
            business_connection_id=business_connection_id,
            owner_user_id=user["id"],
            owner_telegram_id=int(owner),
            owner_private_chat_id=connection.get("user_chat_id"),
            can_reply=bool(rights.get("can_reply")),
            can_read_messages=bool(rights.get("can_read_messages")),
            raw_rights=rights,
        )

    async def _resolve_business_connection(self, business_connection_id: str) -> dict | None:
        cached = await self.storage.get_business_connection(business_connection_id)
        if cached:
            scenario = await self.storage.get_enabled_scenario(cached["owner_user_id"])
            if scenario:
                owner_user = await self.storage.get_user_by_id(cached["owner_user_id"])
                cached["scenario"] = scenario
                if owner_user:
                    cached["timezone_offset_minutes"] = owner_user.get("timezone_offset_minutes")
                return cached
            self.logger.info(
                "Business connection %s resolved from cache, but owner_user_id=%s has no enabled scenario.",
                business_connection_id,
                cached["owner_user_id"],
            )
        try:
            connection = await self.telegram.get_business_connection(business_connection_id)
        except Exception as exc:  # noqa: BLE001
            self.logger.warning("Failed to load business connection %s: %s", business_connection_id, exc)
            return None
        owner_telegram_id = (connection.get("user") or {}).get("id")
        if owner_telegram_id is None:
            self.logger.info("Business connection %s has no owner user in Telegram response.", business_connection_id)
            return None
        user = await self.storage.get_or_create_user(int(owner_telegram_id))
        rights = connection.get("rights") or {}
        await self.storage.upsert_business_connection(
            business_connection_id=business_connection_id,
            owner_user_id=user["id"],
            owner_telegram_id=int(owner_telegram_id),
            owner_private_chat_id=connection.get("user_chat_id"),
            can_reply=bool(rights.get("can_reply")),
            can_read_messages=bool(rights.get("can_read_messages")),
            raw_rights=rights,
        )
        scenario = await self.storage.get_enabled_scenario(user["id"])
        if not scenario:
            self.logger.info(
                "Business connection %s resolved from Telegram, but owner telegram_id=%s user_id=%s has no enabled scenario.",
                business_connection_id,
                owner_telegram_id,
                user["id"],
            )
            return None
        return {
            "business_connection_id": business_connection_id,
            "owner_user_id": user["id"],
            "owner_telegram_id": int(owner_telegram_id),
            "owner_private_chat_id": connection.get("user_chat_id"),
            "can_reply": bool(rights.get("can_reply")),
            "can_read_messages": bool(rights.get("can_read_messages")),
            "raw_rights": rights,
            "scenario": scenario,
            "timezone_offset_minutes": user.get("timezone_offset_minutes"),
        }

    async def handle_business_message(self, message: dict, *, source: str = "business_message") -> None:
        from_user = message.get("from", {})
        if from_user.get("is_bot") or message.get("sender_business_bot"):
            self.logger.info("Ignoring business message from bot sender. source=%s", source)
            return
        business_connection_id = message.get("business_connection_id")
        chat_id = (message.get("chat") or {}).get("id")
        sender_telegram_id = from_user.get("id")
        if not business_connection_id or chat_id is None or sender_telegram_id is None:
            self.logger.info(
                "Ignoring business message with missing fields: source=%s connection=%s chat_id=%s sender_id=%s",
                source,
                business_connection_id,
                chat_id,
                sender_telegram_id,
            )
            return
        owner = await self._resolve_business_connection(business_connection_id)
        if not owner:
            self.logger.info(
                "Skipping business message: no resolved owner/scenario for connection=%s chat_id=%s source=%s",
                business_connection_id,
                chat_id,
                source,
            )
            return
        scenario = owner["scenario"]
        if not (scenario.get("reply_text") or "").strip():
            self.logger.info(
                "Business message skipped because scenario_id=%s has empty reply_text. connection=%s chat_id=%s",
                scenario["id"],
                business_connection_id,
                chat_id,
            )
            return
        message_dt = self._message_datetime(message)
        message_iso = self._to_iso(message_dt)
        if int(sender_telegram_id) == int(owner["owner_telegram_id"]):
            await self.storage.mark_owner_activity(
                chat_id=chat_id,
                owner_user_id=owner["owner_user_id"],
                owner_message_at=message_iso,
            )
            self.logger.info(
                "Business message treated as owner activity; timer cleared. connection=%s chat_id=%s owner=%s",
                business_connection_id,
                chat_id,
                owner["owner_telegram_id"],
            )
            return
        if not owner.get("can_reply"):
            self.logger.info("Business connection %s has no can_reply right.", business_connection_id)
            return
        owner_user = await self.storage.get_user_by_id(owner["owner_user_id"])
        if not self._scenario_allows_time(scenario, message_dt, user=owner_user):
            self.logger.info(
                "Business message blocked by schedule rules. connection=%s chat_id=%s scenario_id=%s",
                business_connection_id,
                chat_id,
                scenario["id"],
            )
            return
        conversation = await self.storage.get_conversation_state(chat_id, owner["owner_user_id"])
        last_bot_reply_at = self._from_iso(conversation.get("last_bot_reply_at")) if conversation else None
        last_owner_message_at = self._from_iso(conversation.get("last_owner_message_at")) if conversation else None
        owner_replied_after_bot = bool(last_bot_reply_at and last_owner_message_at and last_owner_message_at > last_bot_reply_at)
        if last_bot_reply_at and not owner_replied_after_bot and scenario["not_answer_twice"]:
            self.logger.info(
                "Business message skipped because repeated replies are disabled. connection=%s chat_id=%s scenario_id=%s",
                business_connection_id,
                chat_id,
                scenario["id"],
            )
            return
        due_dt = message_dt + timedelta(minutes=int(scenario["steel_pause_minutes"]))
        if last_bot_reply_at and not owner_replied_after_bot and scenario.get("hot_pause_minutes") is not None:
            hot_pause_deadline = last_bot_reply_at + timedelta(minutes=int(scenario["hot_pause_minutes"]))
            if hot_pause_deadline > due_dt:
                due_dt = hot_pause_deadline
        await self.storage.schedule_conversation_reply(
            chat_id=chat_id,
            owner_user_id=owner["owner_user_id"],
            scenario_id=scenario["id"],
            business_connection_id=business_connection_id,
            due_at=self._to_iso(due_dt),
            message_id=message.get("message_id"),
            customer_message_at=message_iso,
        )
        self.logger.info(
            "Scheduled business auto-reply for chat_id=%s owner=%s connection=%s due_at=%s source=%s",
            chat_id,
            owner["owner_telegram_id"],
            business_connection_id,
            self._to_iso(due_dt),
            source,
        )

    def _local_dt_for_day_rules(self, scenario: dict, local_dt: datetime) -> datetime:
        if not scenario.get("use_work_hours"):
            return local_dt
        start_raw = scenario.get("work_start")
        end_raw = scenario.get("work_end")
        if not start_raw or not end_raw:
            return local_dt
        start_minutes = self._parse_wait_time(start_raw)
        end_minutes = self._parse_wait_time(end_raw)
        if start_minutes <= end_minutes:
            return local_dt
        current_minutes = local_dt.hour * 60 + local_dt.minute
        if current_minutes < end_minutes:
            return local_dt - timedelta(days=1)
        return local_dt

    def _scenario_allows_time(self, scenario: dict, now_dt: datetime, *, user: dict | None = None) -> bool:
        local_dt = now_dt.astimezone(self._user_timezone(user))
        day_dt = self._local_dt_for_day_rules(scenario, local_dt)
        if scenario.get("use_weekend_rules"):
            weekend_days = {int(day) for day in scenario.get("weekend_days") or []}
            extra_holidays = set(scenario.get("extra_holidays") or [])
            is_weekend = day_dt.isoweekday() in weekend_days or day_dt.strftime("%d.%m") in extra_holidays
            mode = scenario.get("active_day_mode") or "always"
            if mode == "weekdays" and is_weekend:
                return False
            if mode == "weekends" and not is_weekend:
                return False
        if scenario.get("use_work_hours"):
            start_raw = scenario.get("work_start")
            end_raw = scenario.get("work_end")
            if start_raw and end_raw:
                start_minutes = self._parse_wait_time(start_raw)
                end_minutes = self._parse_wait_time(end_raw)
                current_minutes = local_dt.hour * 60 + local_dt.minute
                if start_minutes != end_minutes:
                    if start_minutes < end_minutes and not (start_minutes <= current_minutes < end_minutes):
                        return False
                    if start_minutes > end_minutes and not (current_minutes >= start_minutes or current_minutes < end_minutes):
                        return False
        return True

    async def _send_scheduled_auto_reply(
        self,
        *,
        chat_id: int,
        text: str,
        business_connection_id: str | None,
    ) -> dict:
        try:
            return await self.telegram.send_message(
                chat_id,
                text,
                business_connection_id=business_connection_id,
                parse_mode="HTML",
            )
        except TelegramApiError as exc:
            if not exc.is_unparseable_entities():
                raise
            self.logger.warning(
                "Scheduled auto-reply HTML parse failed for chat_id=%s, retrying as plain text: %s",
                chat_id,
                exc.description,
            )
            return await self.telegram.send_message(
                chat_id,
                html_to_plain(text),
                business_connection_id=business_connection_id,
            )

    async def _drop_scheduled_auto_reply(self, item: dict, *, reason: str) -> None:
        self.logger.warning(
            "Dropping scheduled auto-reply for chat_id=%s scenario_id=%s connection=%s: %s",
            item.get("chat_id"),
            item.get("scenario_id"),
            item.get("business_connection_id"),
            reason,
        )
        await self.storage.clear_waiting_reply(
            chat_id=item["chat_id"],
            owner_user_id=item["owner_user_id"],
        )

    async def run_scheduler_loop(self, poll_seconds: int) -> None:
        while True:
            now = self._utc_now()
            try:
                due_items = await self.storage.list_due_conversations(self._to_iso(now))
                for item in due_items:
                    try:
                        last_customer = self._from_iso(item.get("last_customer_message_at"))
                        last_owner = self._from_iso(item.get("last_owner_message_at"))
                        if last_customer and last_owner and last_owner >= last_customer:
                            await self.storage.clear_waiting_reply(
                                chat_id=item["chat_id"],
                                owner_user_id=item["owner_user_id"],
                            )
                            continue
                        tz_user = {
                            "timezone_offset_minutes": item.get("timezone_offset_minutes"),
                            "premium_end": item.get("premium_end"),
                        }
                        if not self._scenario_allows_time(item, now, user=tz_user):
                            await self.storage.clear_waiting_reply(
                                chat_id=item["chat_id"],
                                owner_user_id=item["owner_user_id"],
                            )
                            continue
                        if not (item.get("reply_text") or "").strip():
                            self.logger.info(
                                "Dropping scheduled auto-reply because scenario_id=%s has empty reply_text. chat_id=%s connection=%s",
                                item["scenario_id"],
                                item["chat_id"],
                                item.get("business_connection_id"),
                            )
                            await self.storage.clear_waiting_reply(
                                chat_id=item["chat_id"],
                                owner_user_id=item["owner_user_id"],
                            )
                            continue
                        if not await self._can_send_monthly_reply(int(item["owner_user_id"]), tz_user):
                            await self._notify_reply_limit_exceeded(item)
                            await self.storage.clear_waiting_reply(
                                chat_id=item["chat_id"],
                                owner_user_id=item["owner_user_id"],
                            )
                            continue
                        owner_user = {
                            "language": item.get("language"),
                            "premium_end": item.get("premium_end"),
                        }
                        is_first_reply = not bool(item.get("last_bot_reply_at"))
                        outgoing_text, ad_id = await compose_outgoing_reply(
                            self.storage,
                            reply_text=item["reply_text"],
                            owner_user=owner_user,
                            is_first_reply_in_chat=is_first_reply,
                        )
                        sent = await self._send_scheduled_auto_reply(
                            chat_id=item["chat_id"],
                            text=outgoing_text,
                            business_connection_id=item.get("business_connection_id"),
                        )
                        if ad_id is not None:
                            await self.storage.increment_ad_sent(ad_id)
                        await self.storage.increment_monthly_reply_count(
                            int(item["owner_user_id"]),
                            month_key_for_user(tz_user, now=now),
                        )
                        await self.storage.mark_bot_replied(
                            chat_id=item["chat_id"],
                            owner_user_id=item["owner_user_id"],
                            replied_at=self._to_iso(now),
                            message_id=sent.get("message_id"),
                        )
                    except TelegramApiError as exc:
                        await self._drop_scheduled_auto_reply(item, reason=exc.description)
                    except Exception as exc:  # noqa: BLE001
                        self.logger.exception(
                            "Scheduled auto-reply failed for chat_id=%s: %s",
                            item.get("chat_id"),
                            exc,
                        )
            except asyncio.CancelledError:
                raise
            await asyncio.sleep(max(3, poll_seconds))

    async def handle_callback(self, callback_query: dict) -> None:
        callback_id = callback_query["id"]
        data = callback_query.get("data", "")
        message = callback_query.get("message", {})
        chat_id = message.get("chat", {}).get("id")
        from_user = callback_query.get("from", {})
        telegram_user_id = from_user.get("id")
        if chat_id is None or telegram_user_id is None:
            return
        user = await self.storage.get_or_create_user(telegram_user_id)
        user_id = user["id"]
        callback_message_id = message.get("message_id")
        token = (
            _callback_panel_message_id.set(int(callback_message_id))
            if callback_message_id is not None
            else None
        )
        try:
            if self._user_needs_language_pick(user) and not data.startswith("set:lang:"):
                await self.telegram.answer_callback_query(callback_id)
                await self._show_language_welcome(chat_id, user_id)
                return
            self._sync_locale(user)
            t = self.panel.t
            await self.telegram.answer_callback_query(callback_id)
            await self._handle_callback_data(chat_id, user_id, user, data, t)
        finally:
            if token is not None:
                _callback_panel_message_id.reset(token)

    async def _handle_callback_data(
        self,
        chat_id: int,
        user_id: int,
        user: dict,
        data: str,
        t: object,
    ) -> None:
        state = await self.storage.get_chat_state(user_id)
        draft = dict(state.get("draft_data") or {})
        mode = draft.get("_mode") or "new"

        if data == "menu:main":
            await self._show_view(chat_id, user_id, "main", selected_scenario_id=None)
            return
        if data == "menu:account":
            await self._show_view(chat_id, user_id, "account")
            return
        if data == "menu:buy_premium":
            await self._show_view(chat_id, user_id, "buy_premium")
            return
        if data.startswith("menu:purchases:"):
            page = int(data.rsplit(":", 1)[-1])
            await self._show_view(
                chat_id,
                user_id,
                "purchases",
                active_submenu=str(max(0, page)),
                draft_data={},
            )
            return
        if data.startswith("purchase:view:"):
            purchase_id = int(data.rsplit(":", 1)[-1])
            state = await self.storage.get_chat_state(user_id)
            list_page = int(state.get("active_submenu") or "0")
            purchase = await self.storage.get_premium_purchase(user_id, purchase_id)
            if not purchase:
                await self._show_view(
                    chat_id,
                    user_id,
                    "purchases",
                    active_submenu=str(list_page),
                    draft_data={},
                )
                return
            await self._show_view(
                chat_id,
                user_id,
                "purchase_detail",
                active_submenu=str(list_page),
                draft_data={"purchase_id": purchase_id},
            )
            return
        if data.startswith("pay:"):
            product_id = data.rsplit(":", 1)[-1]
            await self._send_premium_invoice(chat_id, product_id)
            return
        if data == "menu:auto":
            await self._show_view(chat_id, user_id, "auto_list", selected_scenario_id=None)
            return
        if data == "menu:help":
            await self._show_view(chat_id, user_id, "help")
            return
        if data == "menu:settings":
            await self._show_view(chat_id, user_id, "settings")
            return
        if data == "menu:about":
            await self._show_view(chat_id, user_id, "about")
            return
        if data == "menu:language":
            await self._show_view(chat_id, user_id, "language")
            return
        if data == "menu:timezone":
            await self._show_view(chat_id, user_id, "timezone", pending_action=None)
            return
        if data.startswith("set:tz:"):
            offset_minutes = int(data.rsplit(":", 1)[-1])
            await self.storage.update_user_timezone(user_id, offset_minutes)
            user["timezone_offset_minutes"] = offset_minutes
            state = await self.storage.get_chat_state(user_id)
            return_action = state.get("pending_action")
            await self._continue_after_timezone(chat_id, user_id, return_action)
            return
        if data.startswith("set:lang:"):
            locale = normalize_locale(data.rsplit(":", 1)[-1])
            await self.storage.update_user_language(user_id, locale)
            user["language"] = locale
            self._sync_locale(user)
            await self._show_view(
                chat_id,
                user_id,
                "main",
                pending_field=None,
                draft_data={},
                step_stack=[],
                selected_scenario_id=None,
            )
            return
        if data.startswith("help:"):
            topic = data.rsplit(":", 1)[-1]
            await self._show_view(chat_id, user_id, f"help_{topic}")
            return
        if data == "auto:add":
            await self._try_start_new_wizard(chat_id, user_id)
            return
        if data == "adm:menu":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_admin_menu(chat_id, user_id)
            return
        if data == "adm:links":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._send_admin_language_links(chat_id, user)
            return
        if data == "adm:gift":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_view(
                chat_id,
                user_id,
                "admin_gift_premium",
                pending_field="admin_gift:user_id",
            )
            return
        if data == "adm:stats":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_view(chat_id, user_id, "admin_stats", pending_field=None)
            return
        if data == "adm:limits":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_view(chat_id, user_id, "admin_limits", pending_field=None)
            return
        if data.startswith("adm:lim:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            key = data.removeprefix("adm:lim:")
            if key not in DEFAULT_LIMITS:
                return
            await self._show_view(
                chat_id,
                user_id,
                "admin_limit_edit",
                pending_field=f"admin_limit:{key}",
                active_submenu=key,
            )
            return
        if data in {"adm:prices", "adm:products"}:
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_view(chat_id, user_id, "admin_products", pending_field=None, draft_data={})
            return
        if data == "adm:prod:new":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_admin_product_edit(
                chat_id,
                user_id,
                {
                    "id": "",
                    "days": 1,
                    "stars": 1,
                    "active": True,
                    "labels": {},
                    "_existing": False,
                },
                pending_field="admin_prod:id",
            )
            return
        if data.startswith("adm:prod:edit:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_id = data.rsplit(":", 1)[-1]
            catalog = await self.storage.get_premium_catalog()
            item = find_catalog_item(catalog, product_id)
            if not item:
                return
            await self._show_admin_product_edit(
                chat_id,
                user_id,
                {
                    "id": item["id"],
                    "days": item["days"],
                    "stars": item["stars"],
                    "active": item.get("active", True),
                    "labels": dict(item.get("labels") or {}),
                    "_existing": True,
                },
            )
            return
        if data == "adm:prod:field:label":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_draft = self._admin_product_draft(await self.storage.get_chat_state(user_id))
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field="admin_prod:label")
            return
        if data == "adm:prod:field:days":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_draft = self._admin_product_draft(await self.storage.get_chat_state(user_id))
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field="admin_prod:days")
            return
        if data == "adm:prod:field:stars":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_draft = self._admin_product_draft(await self.storage.get_chat_state(user_id))
            await self._show_admin_product_edit(chat_id, user_id, product_draft, pending_field="admin_prod:stars")
            return
        if data == "adm:prod:toggle":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_draft = self._admin_product_draft(await self.storage.get_chat_state(user_id))
            if not product_draft.get("id"):
                return
            product_draft["active"] = not bool(product_draft.get("active", True))
            catalog = await self.storage.get_premium_catalog()
            self._fill_product_labels(product_draft)
            normalized = normalize_catalog_item(product_draft)
            if normalized:
                await self.storage.save_premium_catalog(upsert_catalog_item(catalog, normalized))
            await self._show_admin_product_edit(chat_id, user_id, product_draft)
            return
        if data == "adm:prod:save":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_draft = self._admin_product_draft(await self.storage.get_chat_state(user_id))
            if not product_draft.get("id"):
                await self._show_admin_product_edit(
                    chat_id,
                    user_id,
                    product_draft,
                    pending_field="admin_prod:id",
                )
                return
            self._fill_product_labels(product_draft)
            normalized = normalize_catalog_item(product_draft)
            if not normalized:
                await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_NEED_LABEL)
                return
            catalog = await self.storage.get_premium_catalog()
            await self.storage.save_premium_catalog(upsert_catalog_item(catalog, normalized))
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_SAVED)
            await self._show_view(chat_id, user_id, "admin_products", pending_field=None, draft_data={})
            return
        if data.startswith("adm:prod:del:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            product_id = data.rsplit(":", 1)[-1]
            catalog = await self.storage.get_premium_catalog()
            await self.storage.save_premium_catalog(remove_catalog_item(catalog, product_id))
            await self.telegram.send_message(chat_id, self.panel.t.ADM_PRODUCT_DELETED)
            await self._show_view(chat_id, user_id, "admin_products", pending_field=None, draft_data={})
            return
        if data == "adm:ads":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_view(chat_id, user_id, "admin_ads", pending_field=None)
            return
        if data == "adm:ad:new":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._show_admin_ad_edit(
                chat_id,
                user_id,
                {
                    "body_text": "",
                    "target_sends": 0,
                    "sent_count": 0,
                    "languages": [],
                    "is_active": True,
                },
            )
            return
        if data.startswith("adm:ad:edit:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            ad_id = int(data.rsplit(":", 1)[-1])
            ad = await self.storage.get_ad(ad_id)
            if not ad:
                return
            await self._show_admin_ad_edit(
                chat_id,
                user_id,
                {
                    "id": ad["id"],
                    "body_text": ad["body_text"],
                    "target_sends": ad["target_sends"],
                    "sent_count": ad.get("sent_count", 0),
                    "languages": list(ad["languages"]),
                    "is_active": ad.get("is_active", True),
                },
            )
            return
        if data == "adm:ad:toggle":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            ad_draft = self._admin_ad_draft(await self.storage.get_chat_state(user_id))
            ad_draft["is_active"] = not bool(ad_draft.get("is_active", True))
            await self._show_admin_ad_edit(chat_id, user_id, ad_draft)
            return
        if data == "adm:ad:field:text":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            ad_draft = self._admin_ad_draft(await self.storage.get_chat_state(user_id))
            await self._show_admin_ad_edit(chat_id, user_id, ad_draft, pending_field="admin_ad:text")
            return
        if data == "adm:ad:field:target":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            ad_draft = self._admin_ad_draft(await self.storage.get_chat_state(user_id))
            await self._show_admin_ad_edit(chat_id, user_id, ad_draft, pending_field="admin_ad:target")
            return
        if data.startswith("adm:adlang:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            code = data.rsplit(":", 1)[-1]
            state_cs = await self.storage.get_chat_state(user_id)
            ad_draft = self._admin_ad_draft(state_cs)
            langs = set(ad_draft.get("languages") or [])
            if code in langs:
                langs.remove(code)
            else:
                langs.add(code)
            ad_draft["languages"] = sorted(langs)
            await self._show_admin_ad_edit(chat_id, user_id, ad_draft)
            return
        if data == "adm:ad:save":
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            ad_draft = self._admin_ad_draft(await self.storage.get_chat_state(user_id))
            if not (ad_draft.get("body_text") or "").strip():
                await self.telegram.send_message(chat_id, self.panel.t.ERR_REPLY_EMPTY)
                return
            if not ad_draft.get("languages"):
                await self.telegram.send_message(chat_id, self.panel.t.ADM_AD_NEED_LANG)
                return
            target = normalize_ad_target_sends(int(ad_draft.get("target_sends") or 0))
            is_active = bool(ad_draft.get("is_active", True))
            if ad_draft.get("id"):
                await self.storage.update_ad(
                    int(ad_draft["id"]),
                    body_text=ad_draft["body_text"],
                    target_sends=target,
                    languages=ad_draft["languages"],
                    is_active=is_active,
                )
            else:
                await self.storage.create_ad(
                    body_text=ad_draft["body_text"],
                    target_sends=target,
                    languages=ad_draft["languages"],
                    is_active=is_active,
                )
            await self.telegram.send_message(chat_id, self.panel.t.ADM_AD_SAVED)
            await self._show_view(chat_id, user_id, "admin_ads", pending_field=None, draft_data={})
            return
        if data.startswith("adm:ad:del:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            ad_id = int(data.rsplit(":", 1)[-1])
            await self.storage.delete_ad(ad_id)
            await self.telegram.send_message(chat_id, self.panel.t.ADM_AD_DELETED)
            await self._show_view(chat_id, user_id, "admin_ads", pending_field=None, draft_data={})
            return
        if data == "adm:promos" or data.startswith("adm:promo:"):
            if not self._is_admin(int(user.get("telegram_user_id", 0))):
                return
            await self._handle_promo_callback(chat_id, user_id, data)
            return
        if data == "wiz:back":
            await self._wizard_back(chat_id, user_id)
            return

        if data.startswith("sc:view:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            if not await self.storage.get_scenario(user_id, scenario_id):
                await self.telegram.send_message(chat_id, t.ERR_SCENARIO_NOT_FOUND)
                return
            await self._show_view(chat_id, user_id, "scenario_card", selected_scenario_id=scenario_id)
            return
        if data.startswith("sc:toggle:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            if not await self.scenarios.toggle_scenario(user_id, scenario_id):
                await self.telegram.send_message(chat_id, t.ERR_SCENARIO_NOT_FOUND)
                return
            await self._show_view(chat_id, user_id, "scenario_card", selected_scenario_id=scenario_id)
            return
        if data.startswith("sc:delask:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            await self._show_view(chat_id, user_id, "scenario_delete", selected_scenario_id=scenario_id)
            return
        if data.startswith("sc:delete:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            if not await self.scenarios.delete_scenario(user_id, scenario_id):
                await self.telegram.send_message(chat_id, t.ERR_SCENARIO_NOT_FOUND)
                return
            await self._show_view(chat_id, user_id, "auto_list", selected_scenario_id=None)
            return
        if data.startswith("sc:edit:"):
            _, _, field, scenario_id_raw = data.split(":")
            scenario_id = int(scenario_id_raw)
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                await self.telegram.send_message(chat_id, t.ERR_SCENARIO_NOT_FOUND)
                return
            if field == "title":
                await self._start_edit_wizard(chat_id, user_id, scenario, "title", "edit_title", "return:card")
                return
            if field == "text":
                await self._start_edit_wizard(chat_id, user_id, scenario, "reply_text", "edit_text", "return:card")
                return
            if field == "steel":
                await self._start_edit_wizard(chat_id, user_id, scenario, "steel_pause", "edit_steel", "return:card")
                return
            if field == "repeat":
                await self._start_edit_wizard(chat_id, user_id, scenario, "repeat", "edit_repeat", "return:card")
                return
            if field == "weekend":
                await self._open_weekend_menu(chat_id, user_id, user, scenario_id)
                return
            if field == "work":
                await self._open_work_menu(chat_id, user_id, user, scenario_id)
                return

        if data.startswith("we:toggle:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                return
            payload = self._scenario_to_draft(scenario)
            payload["use_weekend_rules"] = not scenario["use_weekend_rules"]
            await self.scenarios.update_scenario(user_id, scenario_id, payload, locale_t=t)
            await self._show_view(chat_id, user_id, "weekend_menu", selected_scenario_id=scenario_id)
            return
        if data.startswith("we:day:"):
            _, _, day_raw, scenario_id_raw = data.split(":")
            scenario_id = int(scenario_id_raw)
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                return
            payload = self._scenario_to_draft(scenario)
            selected = set(payload.get("weekend_days") or [])
            day = int(day_raw)
            if day in selected:
                selected.remove(day)
            else:
                selected.add(day)
            payload["use_weekend_rules"] = True
            payload["weekend_days"] = sorted(selected)
            await self.scenarios.update_scenario(user_id, scenario_id, payload, locale_t=t)
            await self._show_view(chat_id, user_id, "weekend_menu", selected_scenario_id=scenario_id)
            return
        if data.startswith("we:mode:"):
            _, _, mode, scenario_id_raw = data.split(":")
            scenario_id = int(scenario_id_raw)
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                return
            payload = self._scenario_to_draft(scenario)
            payload["use_weekend_rules"] = True
            payload["active_day_mode"] = mode
            await self.scenarios.update_scenario(user_id, scenario_id, payload, locale_t=t)
            await self._show_view(chat_id, user_id, "weekend_menu", selected_scenario_id=scenario_id)
            return
        if data.startswith("we:hol:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                return
            await self._start_edit_wizard(chat_id, user_id, scenario, "holiday_dates", "edit_holidays", "return:weekend_menu")
            return

        if data.startswith("wh:toggle:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                return
            payload = self._scenario_to_draft(scenario)
            payload["use_work_hours"] = not scenario["use_work_hours"]
            if not payload["use_work_hours"]:
                payload["work_start"] = None
                payload["work_end"] = None
            elif not payload.get("work_start"):
                payload["work_start"] = "09:00"
                payload["work_end"] = "18:00"
            await self.scenarios.update_scenario(user_id, scenario_id, payload, locale_t=t)
            await self._show_view(chat_id, user_id, "work_menu", selected_scenario_id=scenario_id)
            return
        if data.startswith("wh:edit:"):
            scenario_id = int(data.rsplit(":", 1)[-1])
            scenario = await self.storage.get_scenario(user_id, scenario_id)
            if not scenario:
                return
            await self._start_edit_wizard(chat_id, user_id, scenario, "work_time_range", "edit_work_hours", "return:work_menu")
            return

        state = await self.storage.get_chat_state(user_id)
        draft = dict(state.get("draft_data") or {})
        mode = draft.get("_mode") or "new"

        if data == "wiz:steel:default":
            if (state.get("pending_field") or "") != "steel_pause":
                return
            draft["steel_pause_minutes"] = self.DEFAULT_STEEL_PAUSE_MINUTES
            await self._complete_steel_pause_step(chat_id, user_id, draft, mode)
            return
        if data.startswith("wiz:template:"):
            template = data.rsplit(":", 1)[-1]
            draft["template_code"] = template
            if template == "away":
                draft["not_answer_twice"] = False
                draft["hot_pause_minutes"] = 10
            elif template == "soon":
                draft["not_answer_twice"] = False
                draft["hot_pause_minutes"] = None
            else:
                draft["not_answer_twice"] = True
                draft["hot_pause_minutes"] = None
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "steel_pause")
            return
        if data == "wiz:repeat:yes":
            draft["not_answer_twice"] = False
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "hot_pause")
            return
        if data == "wiz:repeat:no":
            draft["not_answer_twice"] = True
            draft["hot_pause_minutes"] = None
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_repeat":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "scenario_card", pending_field=None, draft_data={}, step_stack=[])
                return
            await self._wizard_next(chat_id, user_id, "weekend_rules")
            return
        if data == "wiz:weekend:yes":
            draft["use_weekend_rules"] = True
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "weekend_days")
            return
        if data == "wiz:weekend:no":
            draft["use_weekend_rules"] = False
            draft["active_day_mode"] = "always"
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "work_hours")
            return
        if data.startswith("wiz:wday:"):
            day = int(data.rsplit(":", 1)[-1])
            selected = set(draft.get("weekend_days") or [])
            if day in selected:
                selected.remove(day)
            else:
                selected.add(day)
            draft["weekend_days"] = sorted(selected)
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._render_panel(chat_id, user_id)
            return
        if data == "wiz:next:holiday_dates":
            await self._wizard_next(chat_id, user_id, "holiday_dates")
            return
        if data == "wiz:hol:skip":
            draft["extra_holidays"] = []
            await self.storage.update_chat_state(user_id, draft_data=draft)
            if mode == "edit_holidays":
                await self._save_draft(user_id, draft)
                await self._show_view(chat_id, user_id, "weekend_menu", pending_field=None, draft_data={}, step_stack=[])
                return
            await self._wizard_next(chat_id, user_id, "active_day_mode")
            return
        if data == "wiz:next:active_day_mode":
            await self._wizard_next(chat_id, user_id, "active_day_mode")
            return
        if data.startswith("wiz:daymode:"):
            draft["active_day_mode"] = data.rsplit(":", 1)[-1]
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "work_hours")
            return
        if data == "wiz:work:yes":
            draft["use_work_hours"] = True
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "work_time_range")
            return
        if data == "wiz:work:no":
            draft["use_work_hours"] = False
            draft["work_start"] = None
            draft["work_end"] = None
            await self.storage.update_chat_state(user_id, draft_data=draft)
            await self._wizard_next(chat_id, user_id, "confirm")
            return
        if data.startswith("wiz:save:"):
            is_first_scenario = bool(draft.get("_first_scenario"))
            try:
                scenario_id = await self._save_draft(user_id, draft)
            except ValueError as exc:
                await self.telegram.send_message(chat_id, t.ERR_SCENARIO_SAVE_FAILED.format(error=exc))
                return
            if is_first_scenario:
                await self._show_view(
                    chat_id,
                    user_id,
                    "first_scenario_done",
                    selected_scenario_id=scenario_id,
                    pending_field=None,
                    draft_data={},
                    step_stack=[],
                )
            else:
                await self._show_view(
                    chat_id,
                    user_id,
                    "scenario_card",
                    selected_scenario_id=scenario_id,
                    pending_field=None,
                    draft_data={},
                    step_stack=[],
                )
