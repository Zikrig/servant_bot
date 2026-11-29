from __future__ import annotations

import json
import random
from datetime import date, datetime, timezone
from typing import Any

import aiosqlite

from config.i18n import normalize_locale

from src.ads import AD_LANGUAGES, normalize_ad_languages
from src.promo_links import (
    campaign_today,
    gift_end_date,
    parse_iso_date,
    premium_end_after_grant,
    window_is_open,
)
from src.premium_catalog import (
    CATALOG_SETTING_KEY,
    default_catalog_items,
    merge_legacy_prices,
    normalize_catalog,
)
from src.subscription import DEFAULT_LIMITS, DEFAULT_PREMIUM_END, DEFAULT_PRICES


_MISSING = object()


class Storage:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    @staticmethod
    async def _fetchone(conn: aiosqlite.Connection, query: str, params: tuple = ()) -> aiosqlite.Row | None:
        cursor = await conn.execute(query, params)
        return await cursor.fetchone()

    @staticmethod
    async def _fetchall(conn: aiosqlite.Connection, query: str, params: tuple = ()) -> list[aiosqlite.Row]:
        cursor = await conn.execute(query, params)
        return await cursor.fetchall()

    @staticmethod
    def _loads_json(raw: str | None, fallback: Any) -> Any:
        if not raw:
            return fallback
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return fallback

    @staticmethod
    def _scenario_from_row(row: aiosqlite.Row | dict | None) -> dict | None:
        if row is None:
            return None
        item = dict(row)
        item["is_enabled"] = bool(item.get("is_enabled"))
        item["not_answer_twice"] = bool(item.get("not_answer_twice"))
        item["use_weekend_rules"] = bool(item.get("use_weekend_rules"))
        item["use_work_hours"] = bool(item.get("use_work_hours"))
        item["weekend_days"] = Storage._loads_json(item.get("weekend_days"), [])
        item["extra_holidays"] = Storage._loads_json(item.get("extra_holidays"), [])
        return item

    @staticmethod
    def _chat_state_from_row(row: aiosqlite.Row | dict | None, user_id: int) -> dict:
        if row is None:
            return {
                "user_id": user_id,
                "panel_message_id": None,
                "pending_action": None,
                "draft_title": None,
                "delete_candidate_id": None,
                "selected_scenario_id": None,
                "current_view": "main",
                "pending_field": None,
                "draft_data": {},
                "step_stack": [],
                "active_submenu": None,
                "panel_media_ids": [],
                "last_limit_notify_replies_at": None,
            }
        state = dict(row)
        state["draft_data"] = Storage._loads_json(state.get("draft_data"), {})
        state["step_stack"] = Storage._loads_json(state.get("step_stack"), [])
        state["panel_media_ids"] = Storage._loads_json(state.get("panel_media_ids"), [])
        return state

    async def get_or_create_user(self, telegram_user_id: int, *, language: str | None = None) -> dict:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM users WHERE telegram_user_id = ?",
                (telegram_user_id,),
            )
            if row:
                return dict(row)
            stored_language = normalize_locale(language) if language else None
            premium_end = DEFAULT_PREMIUM_END.isoformat()
            cur = await conn.execute(
                "INSERT INTO users (telegram_user_id, is_active, language, premium_end) VALUES (?, 1, ?, ?)",
                (telegram_user_id, stored_language, premium_end),
            )
            await conn.commit()
            return {
                "id": cur.lastrowid,
                "telegram_user_id": telegram_user_id,
                "is_active": 1,
                "language": stored_language,
                "premium_end": premium_end,
            }

    async def update_user_language(self, user_id: int, language: str) -> None:
        locale = normalize_locale(language)
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute("UPDATE users SET language = ? WHERE id = ?", (locale, user_id))
            await conn.commit()

    async def update_user_timezone(self, user_id: int, offset_minutes: int) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                "UPDATE users SET timezone_offset_minutes = ? WHERE id = ?",
                (int(offset_minutes), user_id),
            )
            await conn.commit()

    async def update_user_premium_end(self, user_id: int, premium_end: str) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute("UPDATE users SET premium_end = ? WHERE id = ?", (premium_end, user_id))
            await conn.commit()

    async def get_monthly_reply_count(self, user_id: int, month_key: str) -> int:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(
                conn,
                "SELECT reply_count FROM monthly_reply_usage WHERE user_id = ? AND month_key = ?",
                (user_id, month_key),
            )
            return int(row[0]) if row else 0

    async def increment_monthly_reply_count(self, user_id: int, month_key: str) -> int:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO monthly_reply_usage (user_id, month_key, reply_count)
                VALUES (?, ?, 1)
                ON CONFLICT(user_id, month_key) DO UPDATE SET reply_count = reply_count + 1
                """,
                (user_id, month_key),
            )
            await conn.commit()
        return await self.get_monthly_reply_count(user_id, month_key)

    async def purchase_exists(self, telegram_payment_charge_id: str) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(
                conn,
                "SELECT 1 FROM premium_purchases WHERE telegram_payment_charge_id = ?",
                (telegram_payment_charge_id,),
            )
            return row is not None

    async def record_premium_purchase(
        self,
        *,
        user_id: int,
        telegram_payment_charge_id: str,
        stars_amount: int,
        days_added: int,
        premium_end_after: str,
    ) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            try:
                await conn.execute(
                    """
                    INSERT INTO premium_purchases (
                        user_id, telegram_payment_charge_id, stars_amount, days_added, premium_end_after
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (user_id, telegram_payment_charge_id, stars_amount, days_added, premium_end_after),
                )
                await conn.commit()
                return True
            except aiosqlite.IntegrityError:
                return False

    async def count_premium_purchases(self, user_id: int) -> int:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(
                conn,
                "SELECT COUNT(*) FROM premium_purchases WHERE user_id = ?",
                (user_id,),
            )
            return int(row[0]) if row else 0

    async def list_premium_purchases(self, user_id: int, *, page: int, page_size: int = 10) -> list[dict]:
        offset = max(0, page) * page_size
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(
                conn,
                """
                SELECT * FROM premium_purchases
                WHERE user_id = ?
                ORDER BY purchased_at DESC, id DESC
                LIMIT ? OFFSET ?
                """,
                (user_id, page_size, offset),
            )
            return [dict(row) for row in rows]

    async def get_premium_purchase(self, user_id: int, purchase_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM premium_purchases WHERE id = ? AND user_id = ?",
                (purchase_id, user_id),
            )
            return dict(row) if row else None

    async def get_limits_config(self) -> dict[str, int]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(conn, "SELECT key, value FROM app_settings")
            config = dict(DEFAULT_LIMITS)
            for row in rows:
                key = row["key"]
                if key in config:
                    try:
                        config[key] = int(row["value"])
                    except (TypeError, ValueError):
                        pass
            return config

    async def set_limit_setting(self, key: str, value: int) -> None:
        if key not in DEFAULT_LIMITS:
            raise ValueError(f"Unknown limit key: {key}")
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO app_settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, str(int(value))),
            )
            await conn.commit()

    async def get_prices_config(self) -> dict[str, int]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(conn, "SELECT key, value FROM app_settings")
            config = dict(DEFAULT_PRICES)
            for row in rows:
                key = row["key"]
                if key in config:
                    try:
                        config[key] = int(row["value"])
                    except (TypeError, ValueError):
                        pass
            return config

    async def set_price_setting(self, key: str, value: int) -> None:
        if key not in DEFAULT_PRICES:
            raise ValueError(f"Unknown price key: {key}")
        if int(value) < 1:
            raise ValueError("Price must be at least 1 Star")
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO app_settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (key, str(int(value))),
            )
            await conn.commit()

    async def get_premium_catalog(self) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT value FROM app_settings WHERE key = ?",
                (CATALOG_SETTING_KEY,),
            )
        if row and row["value"]:
            try:
                parsed = json.loads(row["value"])
                if isinstance(parsed, list):
                    return normalize_catalog(parsed)
            except (TypeError, ValueError, json.JSONDecodeError):
                pass
        prices_config = await self.get_prices_config()
        items = merge_legacy_prices(default_catalog_items(), prices_config)
        await self.save_premium_catalog(items)
        return items

    async def save_premium_catalog(self, items: list[dict]) -> None:
        catalog = normalize_catalog(items)
        payload = json.dumps(catalog, ensure_ascii=False)
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO app_settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                """,
                (CATALOG_SETTING_KEY, payload),
            )
            await conn.commit()

    async def get_owner_private_chat_id(self, owner_user_id: int) -> int | None:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(
                conn,
                """
                SELECT owner_private_chat_id FROM business_connections
                WHERE owner_user_id = ? AND owner_private_chat_id IS NOT NULL
                ORDER BY updated_at DESC
                LIMIT 1
                """,
                (owner_user_id,),
            )
            return int(row[0]) if row and row[0] is not None else None

    async def get_last_limit_notify_replies_at(self, user_id: int) -> str | None:
        state = await self.get_chat_state(user_id)
        return state.get("last_limit_notify_replies_at")

    async def set_last_limit_notify_replies_at(self, user_id: int, notified_at: str) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                "UPDATE chat_state SET last_limit_notify_replies_at = ?, updated_at = CURRENT_TIMESTAMP WHERE user_id = ?",
                (notified_at, user_id),
            )
            await conn.commit()

    async def get_user_by_telegram_id(self, telegram_user_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM users WHERE telegram_user_id = ?",
                (telegram_user_id,),
            )
            return dict(row) if row else None

    async def get_user_by_id(self, user_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(conn, "SELECT * FROM users WHERE id = ?", (user_id,))
            return dict(row) if row else None

    async def count_users(self) -> int:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(conn, "SELECT COUNT(*) FROM users")
            return int(row[0])

    @staticmethod
    def _month_keys_utc(now: datetime | None = None) -> tuple[str, str]:
        now = now or datetime.now(timezone.utc)
        current = f"{now.year}-{now.month:02d}"
        if now.month == 1:
            previous = f"{now.year - 1}-12"
        else:
            previous = f"{now.year}-{now.month - 1:02d}"
        return current, previous

    async def get_admin_stats(self) -> dict[str, int | str]:
        today = date.today().isoformat()
        current_month, previous_month = self._month_keys_utc()
        month_start = f"{current_month}-01"

        async with aiosqlite.connect(self.db_path) as conn:
            async def scalar(query: str, params: tuple = ()) -> int:
                row = await self._fetchone(conn, query, params)
                return int(row[0] or 0) if row else 0

            users_total = await scalar("SELECT COUNT(*) FROM users")
            premium_active = await scalar(
                "SELECT COUNT(*) FROM users WHERE premium_end >= ?",
                (today,),
            )
            replies_this_month = await scalar(
                "SELECT COALESCE(SUM(reply_count), 0) FROM monthly_reply_usage WHERE month_key = ?",
                (current_month,),
            )
            replies_prev_month = await scalar(
                "SELECT COALESCE(SUM(reply_count), 0) FROM monthly_reply_usage WHERE month_key = ?",
                (previous_month,),
            )
            purchases_total = await scalar("SELECT COUNT(*) FROM premium_purchases")
            purchases_this_month = await scalar(
                "SELECT COUNT(*) FROM premium_purchases WHERE purchased_at >= ?",
                (month_start,),
            )
            stars_total = await scalar(
                "SELECT COALESCE(SUM(stars_amount), 0) FROM premium_purchases"
            )
            stars_this_month = await scalar(
                "SELECT COALESCE(SUM(stars_amount), 0) FROM premium_purchases WHERE purchased_at >= ?",
                (month_start,),
            )
            scenarios_total = await scalar("SELECT COUNT(*) FROM scenarios")
            scenarios_enabled = await scalar(
                "SELECT COUNT(*) FROM scenarios WHERE is_enabled = 1"
            )
            business_connections = await scalar("SELECT COUNT(*) FROM business_connections")
            ads_active = await scalar("SELECT COUNT(*) FROM ads WHERE is_active = 1")
            ads_sent_total = await scalar(
                "SELECT COALESCE(SUM(sent_count), 0) FROM ads"
            )

        return {
            "users_total": users_total,
            "premium_active": premium_active,
            "replies_this_month": replies_this_month,
            "replies_prev_month": replies_prev_month,
            "purchases_total": purchases_total,
            "purchases_this_month": purchases_this_month,
            "stars_total": stars_total,
            "stars_this_month": stars_this_month,
            "scenarios_total": scenarios_total,
            "scenarios_enabled": scenarios_enabled,
            "business_connections": business_connections,
            "ads_active": ads_active,
            "ads_sent_total": ads_sent_total,
            "month_key": current_month,
            "prev_month_key": previous_month,
        }

    async def get_users_by_telegram_ids(self, telegram_user_ids: list[int]) -> list[dict]:
        if not telegram_user_ids:
            return []
        placeholders = ",".join("?" for _ in telegram_user_ids)
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(
                conn,
                f"SELECT * FROM users WHERE telegram_user_id IN ({placeholders})",
                tuple(telegram_user_ids),
            )
            return [dict(row) for row in rows]

    async def list_scenarios(self, user_id: int) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(
                conn,
                "SELECT * FROM scenarios WHERE user_id = ? ORDER BY created_at, id",
                (user_id,),
            )
            return [self._scenario_from_row(row) for row in rows]

    async def count_scenarios(self, user_id: int) -> int:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(
                conn,
                "SELECT COUNT(*) FROM scenarios WHERE user_id = ?",
                (user_id,),
            )
            return int(row[0])

    async def get_scenario(self, user_id: int, scenario_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM scenarios WHERE user_id = ? AND id = ?",
                (user_id, scenario_id),
            )
            return self._scenario_from_row(row)

    async def create_scenario(self, user_id: int, payload: dict[str, Any]) -> int:
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute(
                """
                INSERT INTO scenarios (
                    user_id,
                    title,
                    system_prompt,
                    reply_text,
                    steel_pause_minutes,
                    not_answer_twice,
                    hot_pause_minutes,
                    use_weekend_rules,
                    weekend_days,
                    extra_holidays,
                    active_day_mode,
                    use_work_hours,
                    work_start,
                    work_end,
                    template_code,
                    is_enabled
                )
                VALUES (?, ?, '', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                """,
                (
                    user_id,
                    payload["title"],
                    payload["reply_text"],
                    payload["steel_pause_minutes"],
                    1 if payload["not_answer_twice"] else 0,
                    payload.get("hot_pause_minutes"),
                    1 if payload["use_weekend_rules"] else 0,
                    json.dumps(payload.get("weekend_days", []), ensure_ascii=False),
                    json.dumps(payload.get("extra_holidays", []), ensure_ascii=False),
                    payload["active_day_mode"],
                    1 if payload["use_work_hours"] else 0,
                    payload.get("work_start"),
                    payload.get("work_end"),
                    payload["template_code"],
                ),
            )
            await conn.commit()
            return int(cur.lastrowid)

    async def update_scenario(self, user_id: int, scenario_id: int, payload: dict[str, Any]) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute(
                """
                UPDATE scenarios
                SET title = ?,
                    reply_text = ?,
                    steel_pause_minutes = ?,
                    not_answer_twice = ?,
                    hot_pause_minutes = ?,
                    use_weekend_rules = ?,
                    weekend_days = ?,
                    extra_holidays = ?,
                    active_day_mode = ?,
                    use_work_hours = ?,
                    work_start = ?,
                    work_end = ?,
                    template_code = ?
                WHERE user_id = ? AND id = ?
                """,
                (
                    payload["title"],
                    payload["reply_text"],
                    payload["steel_pause_minutes"],
                    1 if payload["not_answer_twice"] else 0,
                    payload.get("hot_pause_minutes"),
                    1 if payload["use_weekend_rules"] else 0,
                    json.dumps(payload.get("weekend_days", []), ensure_ascii=False),
                    json.dumps(payload.get("extra_holidays", []), ensure_ascii=False),
                    payload["active_day_mode"],
                    1 if payload["use_work_hours"] else 0,
                    payload.get("work_start"),
                    payload.get("work_end"),
                    payload["template_code"],
                    user_id,
                    scenario_id,
                ),
            )
            await conn.commit()
            return cur.rowcount > 0

    async def delete_scenario(self, user_id: int, scenario_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute(
                "DELETE FROM scenarios WHERE user_id = ? AND id = ?",
                (user_id, scenario_id),
            )
            await conn.commit()
            return cur.rowcount > 0

    async def set_enabled_scenario(self, user_id: int, scenario_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute("BEGIN IMMEDIATE")
            exists = await self._fetchone(
                conn,
                "SELECT id FROM scenarios WHERE user_id = ? AND id = ?",
                (user_id, scenario_id),
            )
            if not exists:
                await conn.rollback()
                return False
            await conn.execute("UPDATE scenarios SET is_enabled = 0 WHERE user_id = ?", (user_id,))
            await conn.execute(
                "UPDATE scenarios SET is_enabled = 1 WHERE user_id = ? AND id = ?",
                (user_id, scenario_id),
            )
            await conn.commit()
            return True

    async def disable_scenario(self, user_id: int, scenario_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute(
                "UPDATE scenarios SET is_enabled = 0 WHERE user_id = ? AND id = ?",
                (user_id, scenario_id),
            )
            await conn.commit()
            return cur.rowcount > 0

    async def get_enabled_scenario(self, user_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM scenarios WHERE user_id = ? AND is_enabled = 1 LIMIT 1",
                (user_id,),
            )
            return self._scenario_from_row(row)

    async def get_enabled_scenario_by_owner_telegram_id(self, owner_telegram_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                """
                SELECT s.*, u.telegram_user_id AS owner_telegram_id
                FROM scenarios s
                JOIN users u ON u.id = s.user_id
                WHERE u.telegram_user_id = ? AND s.is_enabled = 1
                LIMIT 1
                """,
                (owner_telegram_id,),
            )
            return self._scenario_from_row(row)

    async def get_chat_state(self, user_id: int) -> dict:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(conn, "SELECT * FROM chat_state WHERE user_id = ?", (user_id,))
            if row:
                return self._chat_state_from_row(row, user_id)
            await conn.execute(
                """
                INSERT INTO chat_state (
                    user_id,
                    panel_message_id,
                    pending_action,
                    draft_title,
                    delete_candidate_id,
                    selected_scenario_id,
                    current_view,
                    pending_field,
                    draft_data,
                    step_stack,
                    active_submenu
                )
                VALUES (?, NULL, NULL, NULL, NULL, NULL, 'main', NULL, '{}', '[]', NULL)
                """,
                (user_id,),
            )
            await conn.commit()
            return self._chat_state_from_row(None, user_id)

    async def update_chat_state(
        self,
        user_id: int,
        *,
        panel_message_id: int | None | object = _MISSING,
        pending_action: str | None | object = _MISSING,
        draft_title: str | None | object = _MISSING,
        delete_candidate_id: int | None | object = _MISSING,
        selected_scenario_id: int | None | object = _MISSING,
        current_view: str | None | object = _MISSING,
        pending_field: str | None | object = _MISSING,
        draft_data: dict[str, Any] | object = _MISSING,
        step_stack: list[str] | object = _MISSING,
        active_submenu: str | None | object = _MISSING,
        panel_media_ids: list[int] | object = _MISSING,
    ) -> None:
        state = await self.get_chat_state(user_id)
        payload = {
            "panel_message_id": state["panel_message_id"] if panel_message_id is _MISSING else panel_message_id,
            "pending_action": state["pending_action"] if pending_action is _MISSING else pending_action,
            "draft_title": state["draft_title"] if draft_title is _MISSING else draft_title,
            "delete_candidate_id": state["delete_candidate_id"] if delete_candidate_id is _MISSING else delete_candidate_id,
            "selected_scenario_id": state["selected_scenario_id"] if selected_scenario_id is _MISSING else selected_scenario_id,
            "current_view": state["current_view"] if current_view is _MISSING else current_view,
            "pending_field": state["pending_field"] if pending_field is _MISSING else pending_field,
            "draft_data": state["draft_data"] if draft_data is _MISSING else draft_data,
            "step_stack": state["step_stack"] if step_stack is _MISSING else step_stack,
            "active_submenu": state["active_submenu"] if active_submenu is _MISSING else active_submenu,
            "panel_media_ids": state.get("panel_media_ids") or [] if panel_media_ids is _MISSING else panel_media_ids,
        }
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                UPDATE chat_state
                SET panel_message_id = ?,
                    pending_action = ?,
                    draft_title = ?,
                    delete_candidate_id = ?,
                    selected_scenario_id = ?,
                    current_view = ?,
                    pending_field = ?,
                    draft_data = ?,
                    step_stack = ?,
                    active_submenu = ?,
                    panel_media_ids = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                """,
                (
                    payload["panel_message_id"],
                    payload["pending_action"],
                    payload["draft_title"],
                    payload["delete_candidate_id"],
                    payload["selected_scenario_id"],
                    payload["current_view"],
                    payload["pending_field"],
                    json.dumps(payload["draft_data"], ensure_ascii=False),
                    json.dumps(payload["step_stack"], ensure_ascii=False),
                    payload["active_submenu"],
                    json.dumps(payload["panel_media_ids"], ensure_ascii=False),
                    user_id,
                ),
            )
            await conn.commit()

    async def upsert_business_connection(
        self,
        *,
        business_connection_id: str,
        owner_user_id: int,
        owner_telegram_id: int,
        owner_private_chat_id: int | None,
        can_reply: bool,
        can_read_messages: bool,
        raw_rights: dict[str, Any] | None,
    ) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            columns = {
                row[1]
                for row in await (await conn.execute("PRAGMA table_info(business_connections)")).fetchall()
            }
            insert_columns = [
                "business_connection_id",
                "owner_user_id",
                "owner_telegram_id",
                "owner_private_chat_id",
                "can_reply",
                "can_read_messages",
                "raw_rights",
                "updated_at",
            ]
            insert_values: list[Any] = [
                business_connection_id,
                owner_user_id,
                owner_telegram_id,
                owner_private_chat_id,
                1 if can_reply else 0,
                1 if can_read_messages else 0,
                json.dumps(raw_rights or {}, ensure_ascii=False),
                "CURRENT_TIMESTAMP",
            ]
            update_assignments = [
                "owner_user_id = excluded.owner_user_id",
                "owner_telegram_id = excluded.owner_telegram_id",
                "owner_private_chat_id = excluded.owner_private_chat_id",
                "can_reply = excluded.can_reply",
                "can_read_messages = excluded.can_read_messages",
                "raw_rights = excluded.raw_rights",
                "updated_at = CURRENT_TIMESTAMP",
            ]
            if "owner_telegram_user_id" in columns:
                insert_columns.insert(3, "owner_telegram_user_id")
                insert_values.insert(3, owner_telegram_id)
                update_assignments.insert(2, "owner_telegram_user_id = excluded.owner_telegram_user_id")

            placeholders = ", ".join("?" if value != "CURRENT_TIMESTAMP" else "CURRENT_TIMESTAMP" for value in insert_values)
            parameters = tuple(value for value in insert_values if value != "CURRENT_TIMESTAMP")
            await conn.execute(
                f"""
                INSERT INTO business_connections ({", ".join(insert_columns)})
                VALUES ({placeholders})
                ON CONFLICT(business_connection_id) DO UPDATE SET
                    {", ".join(update_assignments)}
                """,
                parameters,
            )
            await conn.commit()

    async def get_business_connection(self, business_connection_id: str) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM business_connections WHERE business_connection_id = ?",
                (business_connection_id,),
            )
            if not row:
                return None
            item = dict(row)
            if item.get("owner_telegram_id") is None and item.get("owner_telegram_user_id") is not None:
                item["owner_telegram_id"] = item["owner_telegram_user_id"]
            item["can_reply"] = bool(item.get("can_reply"))
            item["can_read_messages"] = bool(item.get("can_read_messages"))
            item["raw_rights"] = self._loads_json(item.get("raw_rights"), {})
            return item

    async def get_conversation_state(self, chat_id: int, owner_user_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(
                conn,
                "SELECT * FROM conversation_state WHERE chat_id = ? AND owner_user_id = ?",
                (chat_id, owner_user_id),
            )
            return dict(row) if row else None

    async def schedule_conversation_reply(
        self,
        *,
        chat_id: int,
        owner_user_id: int,
        scenario_id: int,
        business_connection_id: str | None,
        due_at: str,
        message_id: int | None,
        customer_message_at: str,
    ) -> None:
        current = await self.get_conversation_state(chat_id, owner_user_id)
        last_owner_message_at = current.get("last_owner_message_at") if current else None
        last_bot_reply_at = current.get("last_bot_reply_at") if current else None
        last_bot_reply_message_id = current.get("last_bot_reply_message_id") if current else None
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO conversation_state (
                    chat_id,
                    owner_user_id,
                    scenario_id,
                    business_connection_id,
                    waiting_due_at,
                    waiting_from_message_id,
                    last_customer_message_at,
                    last_owner_message_at,
                    last_bot_reply_at,
                    last_bot_reply_message_id,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(chat_id, owner_user_id) DO UPDATE SET
                    scenario_id = excluded.scenario_id,
                    business_connection_id = excluded.business_connection_id,
                    waiting_due_at = excluded.waiting_due_at,
                    waiting_from_message_id = excluded.waiting_from_message_id,
                    last_customer_message_at = excluded.last_customer_message_at,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (
                    chat_id,
                    owner_user_id,
                    scenario_id,
                    business_connection_id,
                    due_at,
                    message_id,
                    customer_message_at,
                    last_owner_message_at,
                    last_bot_reply_at,
                    last_bot_reply_message_id,
                ),
            )
            await conn.commit()

    async def mark_owner_activity(self, *, chat_id: int, owner_user_id: int, owner_message_at: str) -> None:
        current = await self.get_conversation_state(chat_id, owner_user_id)
        scenario_id = current.get("scenario_id") if current else 0
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO conversation_state (
                    chat_id,
                    owner_user_id,
                    scenario_id,
                    business_connection_id,
                    waiting_due_at,
                    last_owner_message_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?, NULL, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(chat_id, owner_user_id) DO UPDATE SET
                    waiting_due_at = NULL,
                    last_owner_message_at = excluded.last_owner_message_at,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (chat_id, owner_user_id, scenario_id, current.get("business_connection_id") if current else None, owner_message_at),
            )
            await conn.commit()

    async def mark_bot_replied(
        self,
        *,
        chat_id: int,
        owner_user_id: int,
        replied_at: str,
        message_id: int | None,
    ) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                UPDATE conversation_state
                SET waiting_due_at = NULL,
                    last_bot_reply_at = ?,
                    last_bot_reply_message_id = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE chat_id = ? AND owner_user_id = ?
                """,
                (replied_at, message_id, chat_id, owner_user_id),
            )
            await conn.commit()

    async def clear_waiting_reply(self, *, chat_id: int, owner_user_id: int) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                UPDATE conversation_state
                SET waiting_due_at = NULL,
                    updated_at = CURRENT_TIMESTAMP
                WHERE chat_id = ? AND owner_user_id = ?
                """,
                (chat_id, owner_user_id),
            )
            await conn.commit()

    async def list_due_conversations(self, now_iso: str) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(
                conn,
                """
                SELECT cs.*, s.title, s.reply_text, s.steel_pause_minutes, s.not_answer_twice,
                       s.hot_pause_minutes, s.use_weekend_rules, s.weekend_days, s.extra_holidays,
                       s.active_day_mode, s.use_work_hours, s.work_start, s.work_end, s.template_code,
                       s.is_enabled, u.telegram_user_id AS owner_telegram_id,
                       u.timezone_offset_minutes, u.premium_end, u.language
                FROM conversation_state cs
                JOIN scenarios s ON s.id = cs.scenario_id
                JOIN users u ON u.id = cs.owner_user_id
                WHERE cs.waiting_due_at IS NOT NULL
                  AND cs.waiting_due_at <= ?
                  AND s.is_enabled = 1
                ORDER BY cs.waiting_due_at ASC
                """,
                (now_iso,),
            )
            result: list[dict] = []
            for row in rows:
                item = dict(row)
                item["not_answer_twice"] = bool(item.get("not_answer_twice"))
                item["use_weekend_rules"] = bool(item.get("use_weekend_rules"))
                item["use_work_hours"] = bool(item.get("use_work_hours"))
                item["is_enabled"] = bool(item.get("is_enabled"))
                item["weekend_days"] = self._loads_json(item.get("weekend_days"), [])
                item["extra_holidays"] = self._loads_json(item.get("extra_holidays"), [])
                result.append(item)
            return result

    @staticmethod
    def _ad_from_row(row: aiosqlite.Row | dict | None) -> dict | None:
        if row is None:
            return None
        item = dict(row)
        item["is_active"] = bool(item.get("is_active"))
        item["languages"] = normalize_ad_languages(Storage._loads_json(item.get("languages"), []))
        return item

    async def list_ads(self) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(
                conn,
                "SELECT * FROM ads ORDER BY id DESC",
            )
            return [self._ad_from_row(row) for row in rows if row]

    async def get_ad(self, ad_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(conn, "SELECT * FROM ads WHERE id = ?", (ad_id,))
            return self._ad_from_row(row)

    async def create_ad(
        self,
        *,
        body_text: str,
        target_sends: int,
        languages: list[str],
        is_active: bool = True,
    ) -> int:
        langs = normalize_ad_languages(languages)
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute(
                """
                INSERT INTO ads (body_text, target_sends, languages, is_active)
                VALUES (?, ?, ?, ?)
                """,
                (
                    body_text.strip(),
                    int(target_sends),
                    json.dumps(langs, ensure_ascii=False),
                    int(is_active),
                ),
            )
            await conn.commit()
            return int(cur.lastrowid)

    async def update_ad(
        self,
        ad_id: int,
        *,
        body_text: str | None = None,
        target_sends: int | None = None,
        languages: list[str] | None = None,
        is_active: bool | None = None,
    ) -> bool:
        ad = await self.get_ad(ad_id)
        if not ad:
            return False
        payload = {
            "body_text": body_text.strip() if body_text is not None else ad["body_text"],
            "target_sends": int(target_sends) if target_sends is not None else ad["target_sends"],
            "languages": json.dumps(
                normalize_ad_languages(languages) if languages is not None else ad["languages"],
                ensure_ascii=False,
            ),
            "is_active": int(is_active) if is_active is not None else int(ad["is_active"]),
        }
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                UPDATE ads
                SET body_text = ?, target_sends = ?, languages = ?, is_active = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (
                    payload["body_text"],
                    payload["target_sends"],
                    payload["languages"],
                    payload["is_active"],
                    ad_id,
                ),
            )
            await conn.commit()
        return True

    async def delete_ad(self, ad_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute("DELETE FROM ads WHERE id = ?", (ad_id,))
            await conn.commit()
            return cur.rowcount > 0

    async def pick_random_ad_for_locale(self, locale: str) -> dict | None:
        code = normalize_locale(locale)
        if code not in AD_LANGUAGES:
            code = "en"
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(
                conn,
                """
                SELECT * FROM ads
                WHERE is_active = 1
                  AND (target_sends <= 0 OR sent_count < target_sends)
                """,
            )
        candidates = []
        for row in rows:
            ad = self._ad_from_row(row)
            if ad and code in ad["languages"]:
                candidates.append(ad)
        if not candidates:
            return None
        return random.choice(candidates)

    async def increment_ad_sent(self, ad_id: int) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                UPDATE ads
                SET sent_count = sent_count + 1, updated_at = CURRENT_TIMESTAMP
                WHERE id = ? AND (target_sends <= 0 OR sent_count < target_sends)
                """,
                (ad_id,),
            )
            await conn.commit()

    async def get_example_file_id(self, asset_path: str, file_mtime: float) -> str | None:
        async with aiosqlite.connect(self.db_path) as conn:
            row = await self._fetchone(
                conn,
                "SELECT file_id FROM example_file_cache WHERE asset_path = ? AND file_mtime = ?",
                (asset_path, file_mtime),
            )
            return str(row[0]) if row else None

    async def set_example_file_id(self, asset_path: str, file_mtime: float, file_id: str) -> None:
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                """
                INSERT INTO example_file_cache (asset_path, file_mtime, file_id, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(asset_path) DO UPDATE SET
                    file_mtime = excluded.file_mtime,
                    file_id = excluded.file_id,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (asset_path, file_mtime, file_id),
            )
            await conn.commit()

    @staticmethod
    def _promo_from_row(row: aiosqlite.Row | dict | None) -> dict | None:
        if row is None:
            return None
        item = dict(row)
        item["is_active"] = bool(item.get("is_active"))
        item["duration_days"] = int(item.get("duration_days") or 0)
        item["redeem_count"] = int(item.get("redeem_count") or 0)
        item["valid_from"] = item.get("valid_from") or None
        item["valid_until"] = item.get("valid_until") or None
        item["keyword"] = str(item.get("keyword") or "")
        item["tier_name"] = str(item.get("tier_name") or "")
        item["greeting"] = str(item.get("greeting") or "")
        return item

    async def list_promo_links(self) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            rows = await self._fetchall(conn, "SELECT * FROM promo_links ORDER BY id DESC")
            result: list[dict] = []
            for row in rows:
                item = self._promo_from_row(row)
                if item:
                    result.append(item)
            return result

    async def get_promo_link(self, promo_id: int) -> dict | None:
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            row = await self._fetchone(conn, "SELECT * FROM promo_links WHERE id = ?", (promo_id,))
            return self._promo_from_row(row)

    async def promo_keyword_taken(self, keyword: str, *, exclude_id: int | None = None) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            if exclude_id is None:
                row = await self._fetchone(
                    conn,
                    "SELECT 1 FROM promo_links WHERE keyword = ?",
                    (keyword,),
                )
            else:
                row = await self._fetchone(
                    conn,
                    "SELECT 1 FROM promo_links WHERE keyword = ? AND id != ?",
                    (keyword, int(exclude_id)),
                )
            return row is not None

    async def save_promo_link(
        self,
        *,
        promo_id: int | None,
        keyword: str,
        valid_from: str | None,
        valid_until: str | None,
        tier_name: str,
        duration_days: int,
        greeting: str,
        is_active: bool,
    ) -> int:
        payload = (
            keyword,
            valid_from,
            valid_until,
            tier_name,
            int(duration_days),
            greeting,
            int(is_active),
        )
        async with aiosqlite.connect(self.db_path) as conn:
            try:
                if promo_id is None:
                    cur = await conn.execute(
                        """
                        INSERT INTO promo_links (
                            keyword, valid_from, valid_until, tier_name, duration_days, greeting, is_active
                        ) VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        payload,
                    )
                    await conn.commit()
                    return int(cur.lastrowid)
                await conn.execute(
                    """
                    UPDATE promo_links
                    SET keyword = ?, valid_from = ?, valid_until = ?, tier_name = ?,
                        duration_days = ?, greeting = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    """,
                    (*payload, int(promo_id)),
                )
                await conn.commit()
                return int(promo_id)
            except aiosqlite.IntegrityError as exc:
                raise ValueError("taken") from exc

    async def delete_promo_link(self, promo_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as conn:
            cur = await conn.execute("DELETE FROM promo_links WHERE id = ?", (promo_id,))
            await conn.commit()
            return cur.rowcount > 0

    async def redeem_promo_keyword(self, user_id: int, keyword: str) -> dict[str, str]:
        """Один подарок на слово и пользователя. Активации прошлой ссылки с тем же словом сохраняются."""
        async with aiosqlite.connect(self.db_path, isolation_level="IMMEDIATE") as conn:
            conn.row_factory = aiosqlite.Row
            promo_row = await self._fetchone(
                conn,
                "SELECT * FROM promo_links WHERE keyword = ?",
                (keyword,),
            )
            promo = self._promo_from_row(promo_row)
            if promo is None:
                await conn.rollback()
                return {"status": "missing"}
            today = campaign_today()
            if not promo["is_active"] or not window_is_open(promo["valid_from"], promo["valid_until"], today):
                await conn.rollback()
                return {"status": "closed"}
            existing = await self._fetchone(
                conn,
                "SELECT 1 FROM promo_redemptions WHERE keyword = ? AND user_id = ?",
                (keyword, user_id),
            )
            if existing:
                await conn.rollback()
                return {"status": "already"}
            user_row = await self._fetchone(conn, "SELECT premium_end FROM users WHERE id = ?", (user_id,))
            if user_row is None:
                await conn.rollback()
                return {"status": "missing"}
            current = parse_iso_date(user_row["premium_end"]) or DEFAULT_PREMIUM_END
            days = int(promo["duration_days"])
            new_end = premium_end_after_grant(current, today, days)
            named_end = gift_end_date(today, days)
            try:
                await conn.execute(
                    "INSERT INTO promo_redemptions (promo_id, keyword, user_id) VALUES (?, ?, ?)",
                    (int(promo["id"]), keyword, user_id),
                )
                await conn.execute(
                    """
                    UPDATE users
                    SET premium_end = ?, promo_tier_name = ?, promo_tier_end = ?
                    WHERE id = ?
                    """,
                    (new_end.isoformat(), promo["tier_name"], named_end.isoformat(), user_id),
                )
                await conn.execute(
                    """
                    UPDATE promo_links
                    SET redeem_count = redeem_count + 1, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                    """,
                    (int(promo["id"]),),
                )
                await conn.commit()
            except aiosqlite.IntegrityError:
                await conn.rollback()
                return {"status": "already"}
            return {"status": "granted", "greeting": promo["greeting"]}

