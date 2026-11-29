from __future__ import annotations

import html
from datetime import datetime

from config.i18n import (
    DEFAULT_LOCALE,
    LOCALE_EMOJI,
    UTC_OFFSET_HOURS,
    WELCOME_LANGUAGE_PROMPT,
    format_utc_offset,
    format_utc_offset_minutes,
    load_locale,
    normalize_locale,
)
from config.premium_copy import (
    format_buy_premium_html,
    format_help_premium_html,
    format_premium_promo_html,
)
from src.ads import AD_LANGUAGES
from src.ads_admin import format_ad_target_label
from src.premium_catalog import active_catalog_items, catalog_item_label
from src.promo_links import active_named_tier, build_promo_deep_link, campaign_today, window_is_open
from src.subscription import LIMIT_SETTING_KEYS, is_premium, parse_premium_end

ADMIN_LIMIT_LABEL_ATTRS: dict[str, str] = {
    "basic_max_scenarios": "ADM_LIMIT_LABEL_BASIC_SCENARIOS",
    "basic_max_replies_per_month": "ADM_LIMIT_LABEL_BASIC_REPLIES",
    "premium_max_scenarios": "ADM_LIMIT_LABEL_PREMIUM_SCENARIOS",
    "premium_max_replies_per_month": "ADM_LIMIT_LABEL_PREMIUM_REPLIES",
}



class PanelRenderer:
    DEFAULT_STEEL_PAUSE_MINUTES = 3

    def __init__(self, *, support_email: str = "") -> None:
        self._locale = DEFAULT_LOCALE
        self.t = load_locale(DEFAULT_LOCALE)
        self.support_email = support_email.strip()

    def set_locale(self, locale: str) -> None:
        self._locale = normalize_locale(locale)
        self.t = load_locale(self._locale)

    def _language_name(self, locale: str) -> str:
        names = {
            "ru": self.t.LANG_NAME_RU,
            "en": self.t.LANG_NAME_EN,
            "sp": self.t.LANG_NAME_SP,
        }
        return names.get(locale, self.t.LANG_NAME_RU)

    @staticmethod
    def _indicator(enabled: bool) -> str:
        return "🟢" if enabled else "🔴"

    def _day_label_list(self, days: list[int]) -> str:
        if not days:
            return self.t.PLACEHOLDER_NOT_SELECTED
        return ", ".join(self.t.DAY_LABELS.get(day, str(day)) for day in sorted(days))

    def _weekday_toggle_rows(self, selected: set[int], callback_prefix: str, *, suffix: str = "") -> list[list[dict]]:
        rows: list[list[dict]] = []
        for day in range(1, 8):
            marker = "🟢" if day in selected else "🔴"
            rows.append(
                [
                    {
                        "text": f"{marker} {self.t.DAY_LABELS_LONG[day]}",
                        "callback_data": f"{callback_prefix}{day}{suffix}",
                    }
                ]
            )
        return rows

    def format_repeat_summary(self, scenario: dict) -> str:
        if scenario["not_answer_twice"]:
            return self.t.REPEAT_ONCE_PER_CHAT
        hot_pause = scenario.get("hot_pause_minutes")
        if hot_pause is None:
            return self.t.REPEAT_ALLOWED_NO_HOT
        hours = hot_pause // 60
        minutes = hot_pause % 60
        return self.t.REPEAT_ALLOWED_AFTER.format(time=f"{hours:02d}:{minutes:02d}")

    def format_repeat_confirm_label(self, draft: dict) -> str:
        if draft.get("not_answer_twice", True):
            return self.t.CONFIRM_REPEAT_NO
        hot_pause = draft.get("hot_pause_minutes")
        if hot_pause is None:
            return self.t.CONFIRM_REPEAT_YES_NOW
        return self.t.CONFIRM_REPEAT_YES_AFTER.format(delay=self.t.delay_phrase(int(hot_pause)))

    @staticmethod
    def _format_clock(value: str) -> str:
        hour_str, minute_str = value.split(":", 1)
        return f"{int(hour_str)}:{int(minute_str):02d}"

    def _format_work_hours_range(self, scenario: dict) -> str:
        start = scenario.get("work_start")
        end = scenario.get("work_end")
        if not start or not end:
            return self.t.PLACEHOLDER_NOT_CONFIGURED
        return f"{self._format_clock(start)}-{self._format_clock(end)}"

    def format_day_summary(self, scenario: dict) -> str:
        if not scenario["use_weekend_rules"]:
            return self.t.DAY_SCHEDULE_ANY_DAY
        mode = scenario.get("active_day_mode") or "always"
        if mode == "always":
            return self.t.DAY_SCHEDULE_ANY_DAY
        days_line = self.t.DAY_SCHEDULE_MARKED_DAYS.format(days=self._day_label_list(scenario.get("weekend_days") or []))
        holidays = scenario.get("extra_holidays") or []
        extra = f"\n{self.t.DAY_SCHEDULE_EXTRA_DATES.format(dates=html.escape(', '.join(holidays)))}" if holidays else ""
        if mode == "weekends":
            return (
                f"{self.t.DAY_SCHEDULE_IF_THESE_DAYS}\n"
                f"{days_line}"
                f"{extra}\n"
                f"{self.t.DAY_SCHEDULE_REPLY_IN_DAYS}"
            )
        return f"{days_line}{extra}\n{self.t.DAY_SCHEDULE_SKIP_IN_DAYS}"

    def format_work_summary(self, scenario: dict) -> str:
        if not scenario["use_work_hours"]:
            return self.t.WORK_HOURS_UNLIMITED
        return self._format_work_hours_range(scenario)

    def build_main_menu_text(self, scenario_count: int) -> str:
        if scenario_count == 0:
            return self.t.MAIN_GREETING_EMPTY
        return self.t.MAIN_GREETING

    def build_main_menu_markup(self, scenario_count: int, *, single_scenario_id: int | None = None) -> dict:
        account_row = [{"text": self.t.BTN_MY_ACCOUNT, "callback_data": "menu:account"}]
        if scenario_count == 0:
            return {
                "inline_keyboard": [
                    [{"text": self.t.BTN_START, "callback_data": "auto:add"}],
                    account_row,
                    [{"text": self.t.BTN_SETTINGS, "callback_data": "menu:settings"}],
                ]
            }
        if scenario_count == 1 and single_scenario_id is not None:
            return {
                "inline_keyboard": [
                    [{"text": self.t.BTN_SCENARIO, "callback_data": f"sc:view:{single_scenario_id}"}],
                    [{"text": self.t.BTN_NEW_SCENARIO, "callback_data": "auto:add"}],
                    [{"text": self.t.BTN_HOW_IT_WORKS, "callback_data": "menu:help"}],
                    account_row,
                    [{"text": self.t.BTN_SETTINGS, "callback_data": "menu:settings"}],
                ]
            }
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_AUTORESPONDERS, "callback_data": "menu:auto"}],
                [{"text": self.t.BTN_HOW_IT_WORKS, "callback_data": "menu:help"}],
                account_row,
                [{"text": self.t.BTN_SETTINGS, "callback_data": "menu:settings"}],
            ]
        }

    @staticmethod
    def _format_display_date(value: str) -> str:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return dt.strftime("%d.%m.%Y")
        except ValueError:
            raw = str(value)[:10]
            try:
                return datetime.strptime(raw, "%Y-%m-%d").strftime("%d.%m.%Y")
            except ValueError:
                return raw

    def build_premium_promo_text(
        self,
        *,
        reason: str,
        limits_config: dict[str, int],
        user: dict,
    ) -> str:
        return format_premium_promo_html(
            self.t,
            reason=reason,
            limits_config=limits_config,
            user=user,
        )

    def build_premium_promo_markup(self, *, show_main_menu: bool, show_buy: bool) -> dict:
        rows: list[list[dict]] = []
        if show_buy:
            rows.append([{"text": self.t.BTN_BUY_PREMIUM, "callback_data": "menu:buy_premium"}])
        if show_main_menu:
            rows.append([{"text": self.t.BTN_MAIN_MENU, "callback_data": "menu:main"}])
        return {"inline_keyboard": rows}

    def build_admin_menu_text(self) -> str:
        return self.t.ADM_WELCOME

    def build_admin_menu_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_ADM_LANGUAGE_LINKS, "callback_data": "adm:links"}],
                [{"text": self.t.BTN_ADM_PROMOS, "callback_data": "adm:promos"}],
                [{"text": self.t.BTN_ADM_STATS, "callback_data": "adm:stats"}],
                [{"text": self.t.BTN_ADM_LIMITS, "callback_data": "adm:limits"}],
                [{"text": self.t.BTN_ADM_PRODUCTS, "callback_data": "adm:products"}],
                [{"text": self.t.BTN_ADM_GIFT_PREMIUM, "callback_data": "adm:gift"}],
                [{"text": self.t.BTN_ADM_ADS, "callback_data": "adm:ads"}],
            ]
        }

    def _format_promo_bound(self, value: str | None) -> str:
        if not value:
            return self.t.ADM_PROMO_ALWAYS
        return self._format_display_date(value)

    def _promo_marker(self, promo: dict) -> str:
        if not promo.get("is_active"):
            return "🔴"
        if window_is_open(promo.get("valid_from"), promo.get("valid_until"), campaign_today()):
            return "🟢"
        return "🟡"

    def _promo_value_or_placeholder(self, value: str) -> str:
        text = (value or "").strip()
        return text or self.t.PLACEHOLDER_NOT_SET

    def build_admin_promos_text(self, promos: list[dict]) -> str:
        lines = [self.t.ADM_PROMOS_TITLE, self.t.ADM_PROMOS_HINT, ""]
        if not promos:
            lines.append(self.t.ADM_PROMOS_EMPTY)
        else:
            for promo in promos:
                lines.append(
                    self.t.ADM_PROMO_LINE.format(
                        marker=self._promo_marker(promo),
                        keyword=promo.get("keyword") or "—",
                        tier=promo.get("tier_name") or "—",
                        days=promo.get("duration_days") or "—",
                        count=int(promo.get("redeem_count") or 0),
                    )
                )
        return "\n".join(lines)

    def build_admin_promos_markup(self, promos: list[dict]) -> dict:
        rows: list[list[dict]] = []
        for promo in promos:
            keyword = str(promo.get("keyword") or "")
            label = keyword if len(keyword) <= 28 else keyword[:27] + "…"
            rows.append(
                [
                    {
                        "text": f"{self._promo_marker(promo)} {label} · {int(promo.get('redeem_count') or 0)}",
                        "callback_data": f"adm:promo:edit:{promo['id']}",
                    }
                ]
            )
        rows.append([{"text": self.t.BTN_ADM_PROMO_ADD, "callback_data": "adm:promo:new"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "adm:menu"}])
        return {"inline_keyboard": rows}

    def build_admin_promo_edit_text(self, draft: dict, *, pending: str, bot_username: str) -> str:
        if pending == "admin_promo:keyword":
            return self.t.ADM_PROMO_PROMPT_KEYWORD.format(
                value=self._promo_value_or_placeholder(str(draft.get("keyword") or "")),
            )
        if pending == "admin_promo:from":
            return self.t.ADM_PROMO_PROMPT_FROM.format(value=self._format_promo_bound(draft.get("valid_from")))
        if pending == "admin_promo:until":
            return self.t.ADM_PROMO_PROMPT_UNTIL.format(value=self._format_promo_bound(draft.get("valid_until")))
        if pending == "admin_promo:name":
            return self.t.ADM_PROMO_PROMPT_NAME.format(
                value=self._promo_value_or_placeholder(str(draft.get("tier_name") or "")),
            )
        if pending in {"admin_promo:days", "admin_promo:days_text"}:
            return self.t.ADM_PROMO_PROMPT_DAYS.format(value=draft.get("duration_days") or self.t.PLACEHOLDER_NOT_SET)
        if pending == "admin_promo:greeting":
            return self.t.ADM_PROMO_PROMPT_GREETING.format(
                value=self._ad_preview(str(draft.get("greeting") or ""), max_len=120) or self.t.PLACEHOLDER_NOT_SET,
            )
        if pending == "admin_promo:date":
            return self.t.ADM_PROMO_PROMPT_DATE
        keyword = str(draft.get("keyword") or "").strip()
        title = self.t.ADM_PROMO_CARD_TITLE if keyword else self.t.ADM_PROMO_CARD_NEW
        link = build_promo_deep_link(bot_username, keyword) if keyword else "—"
        active = self.t.ADM_PROMO_ACTIVE_ON if draft.get("is_active", True) else self.t.ADM_PROMO_ACTIVE_OFF
        return "\n".join(
            [
                title,
                "",
                self.t.ADM_PROMO_FIELD_LINK.format(link=link),
                self.t.ADM_PROMO_FIELD_FROM.format(value=self._format_promo_bound(draft.get("valid_from"))),
                self.t.ADM_PROMO_FIELD_UNTIL.format(value=self._format_promo_bound(draft.get("valid_until"))),
                self.t.ADM_PROMO_FIELD_TIER.format(
                    name=self._promo_value_or_placeholder(str(draft.get("tier_name") or "")),
                ),
                self.t.ADM_PROMO_FIELD_DAYS.format(days=draft.get("duration_days") or "—"),
                self.t.ADM_PROMO_FIELD_GREETING.format(
                    preview=self._ad_preview(str(draft.get("greeting") or self.t.PLACEHOLDER_NOT_SET), max_len=120),
                ),
                self.t.ADM_PROMO_FIELD_COUNT.format(count=int(draft.get("redeem_count") or 0)),
                self.t.ADM_PROMO_FIELD_ACTIVE.format(status=active),
            ]
        )

    def _promo_date_markup(self, bound: str) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_ADM_PROMO_ALWAYS, "callback_data": f"adm:promo:setdate:{bound}:always"}],
                [
                    {"text": self.t.BTN_ADM_PROMO_YESTERDAY, "callback_data": f"adm:promo:setdate:{bound}:yday"},
                    {"text": self.t.BTN_ADM_PROMO_TODAY, "callback_data": f"adm:promo:setdate:{bound}:today"},
                    {"text": self.t.BTN_ADM_PROMO_TOMORROW, "callback_data": f"adm:promo:setdate:{bound}:tmrw"},
                ],
                [{"text": self.t.BTN_ADM_PROMO_CUSTOM_DATE, "callback_data": f"adm:promo:setdate:{bound}:custom"}],
                [{"text": self.t.BTN_BACK, "callback_data": "adm:promo:back"}],
            ]
        }

    def _promo_days_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [
                    {"text": "7", "callback_data": "adm:promo:setdays:7"},
                    {"text": "14", "callback_data": "adm:promo:setdays:14"},
                    {"text": "30", "callback_data": "adm:promo:setdays:30"},
                ],
                [{"text": self.t.BTN_ADM_PROMO_CUSTOM_DAYS, "callback_data": "adm:promo:setdays:custom"}],
                [{"text": self.t.BTN_BACK, "callback_data": "adm:promo:back"}],
            ]
        }

    def build_admin_promo_edit_markup(self, draft: dict, *, pending: str) -> dict:
        if pending == "admin_promo:from":
            return self._promo_date_markup("from")
        if pending == "admin_promo:until":
            return self._promo_date_markup("until")
        if pending == "admin_promo:days":
            return self._promo_days_markup()
        if pending:
            return {"inline_keyboard": [[{"text": self.t.BTN_BACK, "callback_data": "adm:promo:back"}]]}
        active_marker = "🟢" if draft.get("is_active", True) else "🔴"
        rows: list[list[dict]] = [
            [{"text": self.t.BTN_ADM_PROMO_EDIT_KEYWORD, "callback_data": "adm:promo:field:keyword"}],
            [{"text": self.t.BTN_ADM_PROMO_EDIT_FROM, "callback_data": "adm:promo:field:from"}],
            [{"text": self.t.BTN_ADM_PROMO_EDIT_UNTIL, "callback_data": "adm:promo:field:until"}],
            [{"text": self.t.BTN_ADM_PROMO_EDIT_NAME, "callback_data": "adm:promo:field:name"}],
            [{"text": self.t.BTN_ADM_PROMO_EDIT_DAYS, "callback_data": "adm:promo:field:days"}],
            [{"text": self.t.BTN_ADM_PROMO_EDIT_GREETING, "callback_data": "adm:promo:field:greeting"}],
            [{"text": f"{active_marker} {self.t.BTN_ADM_PROMO_TOGGLE}", "callback_data": "adm:promo:toggle"}],
            [{"text": self.t.BTN_ADM_PROMO_SAVE, "callback_data": "adm:promo:save"}],
        ]
        if draft.get("id"):
            rows.append([{"text": self.t.BTN_ADM_PROMO_DELETE, "callback_data": "adm:promo:del"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "adm:promos"}])
        return {"inline_keyboard": rows}

    def _ad_lang_flags(self, languages: list[str]) -> str:
        return ", ".join(LOCALE_EMOJI.get(code, code) for code in AD_LANGUAGES if code in languages) or "—"

    def _ad_preview(self, text: str, *, max_len: int = 48) -> str:
        one_line = " ".join((text or "").split())
        if len(one_line) <= max_len:
            return one_line
        return one_line[: max_len - 1] + "…"

    def _format_ad_target(self, target_sends: int) -> str:
        return format_ad_target_label(target_sends, unlimited_label=self.t.ADM_AD_TARGET_UNLIMITED)

    def _format_ad_sent_progress(self, sent_count: int, target_sends: int) -> str:
        return f"{int(sent_count)}/{self._format_ad_target(target_sends)}"

    def _format_ad_active(self, is_active: bool) -> str:
        return self.t.ADM_AD_ACTIVE_ON if is_active else self.t.ADM_AD_ACTIVE_OFF

    def build_admin_ads_text(self, ads: list[dict]) -> str:
        lines = [self.t.ADM_ADS_TITLE, ""]
        if not ads:
            lines.append(self.t.ADM_ADS_EMPTY)
        else:
            for ad in ads:
                lines.append(
                    self.t.ADM_AD_LINE.format(
                        id=ad["id"],
                        sent=ad["sent_count"],
                        target=self._format_ad_target(ad["target_sends"]),
                        langs=self._ad_lang_flags(ad["languages"]),
                        preview=self._ad_preview(ad["body_text"]),
                    )
                )
        return "\n".join(lines)

    def build_admin_ads_markup(self, ads: list[dict]) -> dict:
        rows: list[list[dict]] = []
        for ad in ads:
            active = "🟢" if ad.get("is_active") else "🔴"
            rows.append(
                [
                    {
                        "text": f"{active} #{ad['id']} {ad['sent_count']}/{self._format_ad_target(ad['target_sends'])}",
                        "callback_data": f"adm:ad:edit:{ad['id']}",
                    }
                ]
            )
        rows.append([{"text": self.t.BTN_ADM_AD_ADD, "callback_data": "adm:ad:new"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "adm:menu"}])
        return {"inline_keyboard": rows}

    def build_admin_ad_edit_text(self, draft: dict) -> str:
        ad_id = draft.get("id")
        title = self.t.ADM_AD_EDIT_TITLE.format(id=ad_id) if ad_id else self.t.BTN_ADM_AD_ADD
        preview = self._ad_preview(draft.get("body_text") or self.t.PLACEHOLDER_NOT_SET, max_len=120)
        target_raw = draft.get("target_sends")
        sent_count = int(draft.get("sent_count") or 0)
        if target_raw is None:
            progress = "—"
        else:
            progress = self._format_ad_sent_progress(sent_count, int(target_raw))
        is_active = draft.get("is_active", True)
        return (
            f"{title}\n\n"
            f"{self.t.ADM_AD_FIELD_TEXT.format(preview=preview)}\n"
            f"{self.t.ADM_AD_FIELD_SENT.format(progress=progress)}\n"
            f"{self.t.ADM_AD_FIELD_ACTIVE.format(status=self._format_ad_active(bool(is_active)))}\n\n"
            f"{self.t.ADM_AD_FIELD_LANGS}"
        )

    def build_admin_ad_lang_rows(self, selected: set[str]) -> list[list[dict]]:
        rows: list[list[dict]] = []
        for code in AD_LANGUAGES:
            marker = "🟢" if code in selected else "🔴"
            emoji = LOCALE_EMOJI[code]
            rows.append(
                [
                    {
                        "text": f"{marker} {emoji} {self._language_name(code)}",
                        "callback_data": f"adm:adlang:{code}",
                    }
                ]
            )
        return rows

    def build_admin_ad_edit_markup(self, draft: dict) -> dict:
        selected = set(draft.get("languages") or [])
        rows = self.build_admin_ad_lang_rows(selected)
        active_marker = "🟢" if draft.get("is_active", True) else "🔴"
        rows.extend(
            [
                [{"text": self.t.BTN_ADM_AD_EDIT_TEXT, "callback_data": "adm:ad:field:text"}],
                [{"text": self.t.BTN_ADM_AD_EDIT_TARGET, "callback_data": "adm:ad:field:target"}],
                [{"text": f"{active_marker} {self.t.BTN_ADM_AD_TOGGLE}", "callback_data": "adm:ad:toggle"}],
                [{"text": self.t.BTN_ADM_AD_SAVE, "callback_data": "adm:ad:save"}],
            ]
        )
        if draft.get("id"):
            rows.append([{"text": self.t.BTN_ADM_AD_DELETE, "callback_data": f"adm:ad:del:{draft['id']}"}])
        back = "adm:ads" if draft.get("id") else "adm:menu"
        rows.append([{"text": self.t.BTN_BACK, "callback_data": back}])
        return {"inline_keyboard": rows}

    def _admin_limit_label(self, key: str) -> str:
        attr = ADMIN_LIMIT_LABEL_ATTRS.get(key, key)
        return getattr(self.t, attr, key)

    def build_admin_stats_text(self, stats: dict) -> str:
        return "\n".join(
            [
                self.t.ADM_STATS_TITLE,
                "",
                self.t.ADM_STATS_USERS.format(count=stats["users_total"]),
                self.t.ADM_STATS_PREMIUM.format(count=stats["premium_active"]),
                "",
                self.t.ADM_STATS_REPLIES_MONTH.format(
                    month=stats["month_key"],
                    count=stats["replies_this_month"],
                ),
                self.t.ADM_STATS_REPLIES_PREV_MONTH.format(
                    month=stats["prev_month_key"],
                    count=stats["replies_prev_month"],
                ),
                "",
                self.t.ADM_STATS_PURCHASES_TOTAL.format(count=stats["purchases_total"]),
                self.t.ADM_STATS_PURCHASES_MONTH.format(
                    month=stats["month_key"],
                    count=stats["purchases_this_month"],
                ),
                self.t.ADM_STATS_STARS_TOTAL.format(count=stats["stars_total"]),
                self.t.ADM_STATS_STARS_MONTH.format(
                    month=stats["month_key"],
                    count=stats["stars_this_month"],
                ),
                "",
                self.t.ADM_STATS_SCENARIOS.format(
                    total=stats["scenarios_total"],
                    enabled=stats["scenarios_enabled"],
                ),
                self.t.ADM_STATS_CONNECTIONS.format(count=stats["business_connections"]),
                self.t.ADM_STATS_ADS.format(
                    active=stats["ads_active"],
                    sent=stats["ads_sent_total"],
                ),
            ]
        )

    def build_admin_stats_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_BACK, "callback_data": "adm:menu"}],
            ]
        }

    def build_admin_limits_text(self, limits_config: dict[str, int]) -> str:
        lines = [self.t.ADM_LIMITS_TITLE, ""]
        for key in LIMIT_SETTING_KEYS:
            lines.append(f"{self._admin_limit_label(key)}: {limits_config[key]}")
        return "\n".join(lines)

    def build_admin_limits_markup(self, limits_config: dict[str, int]) -> dict:
        rows: list[list[dict]] = []
        for key in LIMIT_SETTING_KEYS:
            label = self._admin_limit_label(key)
            rows.append(
                [
                    {
                        "text": f"{label}: {limits_config[key]}",
                        "callback_data": f"adm:lim:{key}",
                    }
                ]
            )
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "adm:menu"}])
        return {"inline_keyboard": rows}

    def build_admin_limit_edit_text(self, key: str) -> str:
        return self.t.ADM_LIMIT_EDIT_PROMPT.format(label=self._admin_limit_label(key))

    def build_admin_limit_edit_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_BACK, "callback_data": "adm:limits"}],
            ]
        }

    def build_admin_gift_premium_text(self) -> str:
        return f"{self.t.ADM_GIFT_TITLE}\n\n{self.t.ADM_GIFT_PROMPT}"

    def build_admin_gift_premium_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_BACK, "callback_data": "adm:menu"}],
            ]
        }

    def _panel_locale_code(self) -> str:
        return self._locale

    def build_admin_products_text(self, catalog: list[dict]) -> str:
        lines = [self.t.ADM_PRODUCTS_TITLE, ""]
        if not catalog:
            lines.append(self.t.ADM_PRODUCTS_EMPTY)
        else:
            locale = self._panel_locale_code()
            for item in catalog:
                marker = "🟢" if item.get("active") else "🔴"
                lines.append(
                    self.t.ADM_PRODUCT_LINE.format(
                        marker=marker,
                        label=catalog_item_label(item, locale),
                        days=item["days"],
                        stars=item["stars"],
                    )
                )
        return "\n".join(lines)

    def build_admin_products_markup(self, catalog: list[dict]) -> dict:
        locale = self._panel_locale_code()
        rows: list[list[dict]] = []
        for item in catalog:
            marker = "🟢" if item.get("active") else "🔴"
            label = catalog_item_label(item, locale)
            rows.append(
                [
                    {
                        "text": f"{marker} {label} · {item['days']}d · {item['stars']}⭐",
                        "callback_data": f"adm:prod:edit:{item['id']}",
                    }
                ]
            )
        rows.append([{"text": self.t.BTN_ADM_PRODUCT_ADD, "callback_data": "adm:prod:new"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "adm:menu"}])
        return {"inline_keyboard": rows}

    def build_admin_product_edit_text(self, draft: dict) -> str:
        product_id = draft.get("id") or "—"
        title = (
            self.t.ADM_PRODUCT_EDIT_TITLE.format(id=product_id)
            if draft.get("_existing")
            else self.t.BTN_ADM_PRODUCT_ADD
        )
        locale = self._panel_locale_code()
        labels = draft.get("labels") or {}
        label = str(labels.get(locale) or "").strip() or "—"
        emoji = LOCALE_EMOJI.get(locale, locale)
        return (
            f"{title}\n\n"
            f"{self.t.ADM_PRODUCT_FIELD_ID.format(id=product_id)}\n"
            f"{self.t.ADM_PRODUCT_FIELD_LABEL.format(locale=emoji, label=label)}\n"
            f"{self.t.ADM_PRODUCT_FIELD_DAYS.format(days=draft.get('days') or '—')}\n"
            f"{self.t.ADM_PRODUCT_FIELD_STARS.format(stars=draft.get('stars') or '—')}\n\n"
            f"{self.t.ADM_PRODUCT_FIELD_LANGS}"
        )

    def build_admin_product_edit_markup(self, draft: dict) -> dict:
        active_marker = "🟢" if draft.get("active", True) else "🔴"
        rows: list[list[dict]] = [
            [{"text": self.t.BTN_ADM_PRODUCT_EDIT_LABEL, "callback_data": "adm:prod:field:label"}],
            [{"text": self.t.BTN_ADM_PRODUCT_EDIT_DAYS, "callback_data": "adm:prod:field:days"}],
            [{"text": self.t.BTN_ADM_PRODUCT_EDIT_STARS, "callback_data": "adm:prod:field:stars"}],
            [{"text": f"{active_marker} {self.t.BTN_ADM_PRODUCT_TOGGLE}", "callback_data": "adm:prod:toggle"}],
            [{"text": self.t.BTN_ADM_PRODUCT_SAVE, "callback_data": "adm:prod:save"}],
        ]
        if draft.get("_existing") and draft.get("id"):
            rows.append(
                [{"text": self.t.BTN_ADM_PRODUCT_DELETE, "callback_data": f"adm:prod:del:{draft['id']}"}]
            )
        back = "adm:products" if draft.get("_existing") else "adm:products"
        rows.append([{"text": self.t.BTN_BACK, "callback_data": back}])
        return {"inline_keyboard": rows}

    def _pay_button_label(self, item: dict) -> str:
        locale = self._panel_locale_code()
        label = catalog_item_label(item, locale)
        return f"{label} — {item['stars']} ⭐"

    def build_account_text(self, user: dict, *, used: int, limit: int) -> str:
        premium_end = parse_premium_end(user.get("premium_end"))
        named = active_named_tier(user)
        if named and is_premium(user):
            name, named_end = named
            safe_name = name.replace("{", "{{").replace("}", "}}")
            tier_line = self.t.ACCOUNT_TIER_NAMED.format(
                name=safe_name,
                date=self._format_display_date(named_end.isoformat()),
            )
            if premium_end > named_end:
                tier_line += "\n" + self.t.ACCOUNT_TIER_PREMIUM_REMAINS.format(
                    date=self._format_display_date(premium_end.isoformat()),
                )
        elif is_premium(user):
            tier_line = self.t.ACCOUNT_TIER_PREMIUM.format(date=self._format_display_date(premium_end.isoformat()))
        else:
            tier_line = self.t.ACCOUNT_TIER_BASIC
        usage_line = self.t.ACCOUNT_USAGE.format(used=used, limit=limit)
        return f"{self.t.ACCOUNT_TITLE}\n\n{tier_line}\n{usage_line}"

    def build_account_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_BUY_PREMIUM, "callback_data": "menu:buy_premium"}],
                [{"text": self.t.BTN_PURCHASE_HISTORY, "callback_data": "menu:purchases:0"}],
                [{"text": self.t.BTN_BACK, "callback_data": "menu:main"}],
            ]
        }

    def build_buy_premium_text(self, *, limits_config: dict[str, int]) -> str:
        return format_buy_premium_html(self.t, limits_config=limits_config)

    def build_buy_premium_markup(self, *, catalog: list[dict]) -> dict:
        rows = [
            [
                {
                    "text": self._pay_button_label(item),
                    "callback_data": f"pay:{item['id']}",
                }
            ]
            for item in active_catalog_items(catalog)
        ]
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "menu:account"}])
        return {"inline_keyboard": rows}

    def invoice_texts_for_product(self, product_id: str, *, catalog: list[dict]) -> tuple[str, str]:
        from src.premium_catalog import find_catalog_item

        item = find_catalog_item(catalog, product_id)
        if not item:
            return self.t.BUY_PREMIUM_TITLE, self.t.BUY_PREMIUM_PAYMENT_NOTE
        locale = self._panel_locale_code()
        label = catalog_item_label(item, locale)
        return (
            self.t.INVOICE_PREMIUM_TITLE.format(label=label),
            self.t.INVOICE_PREMIUM_DESC.format(days=item["days"]),
        )

    def build_purchases_text(self, purchases: list[dict], *, page: int, total_count: int, page_size: int = 10) -> str:
        if not total_count:
            return f"{self.t.PURCHASES_TITLE}\n\n{self.t.PURCHASES_EMPTY}"
        max_page = max(0, (total_count - 1) // page_size)
        page_line = self.t.PURCHASES_PAGE.format(
            total=total_count,
            page=page + 1,
            pages=max_page + 1,
        )
        return f"{self.t.PURCHASES_TITLE}\n\n{page_line}\n\n{self.t.PURCHASES_HINT}"

    def build_purchases_markup(
        self,
        purchases: list[dict],
        *,
        page: int,
        total_count: int,
        page_size: int = 10,
    ) -> dict:
        rows: list[list[dict]] = []
        for row in purchases:
            date_label = self._format_display_date(row.get("purchased_at", ""))
            label = self.t.PURCHASE_BTN.format(date=date_label, stars=row.get("stars_amount", 0))
            rows.append([{"text": label, "callback_data": f"purchase:view:{row['id']}"}])
        max_page = max(0, (total_count - 1) // page_size) if total_count else 0
        nav: list[dict] = []
        if page > 0:
            nav.append({"text": "◀", "callback_data": f"menu:purchases:{page - 1}"})
        if page < max_page:
            nav.append({"text": "▶", "callback_data": f"menu:purchases:{page + 1}"})
        if nav:
            rows.append(nav)
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "menu:account"}])
        return {"inline_keyboard": rows}

    def build_purchase_detail_text(self, purchase: dict) -> str:
        date_label = self._format_display_date(purchase.get("purchased_at", ""))
        premium_end = self._format_display_date(purchase.get("premium_end_after", ""))
        return self.t.PURCHASE_DETAIL.format(
            date=date_label,
            stars=purchase.get("stars_amount", 0),
            days=purchase.get("days_added", 0),
            premium_end=premium_end,
        )

    def build_purchase_detail_markup(self, *, list_page: int) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_BACK, "callback_data": f"menu:purchases:{list_page}"}],
            ]
        }

    def build_welcome_language_text(self) -> str:
        return WELCOME_LANGUAGE_PROMPT

    def build_welcome_language_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [
                    {"text": LOCALE_EMOJI["ru"], "callback_data": "set:lang:ru"},
                    {"text": LOCALE_EMOJI["en"], "callback_data": "set:lang:en"},
                    {"text": LOCALE_EMOJI["sp"], "callback_data": "set:lang:sp"},
                ]
            ]
        }

    def build_settings_menu_text(self) -> str:
        return f"{self.t.SETTINGS_MENU_TITLE}\n\n{self.t.SETTINGS_MENU_BODY}"

    def build_settings_menu_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_SETTINGS_LANGUAGE, "callback_data": "menu:language"}],
                [{"text": self.t.BTN_SETTINGS_TIMEZONE, "callback_data": "menu:timezone"}],
                [{"text": self.t.BTN_SETTINGS_ABOUT, "callback_data": "menu:about"}],
                [{"text": self.t.BTN_BACK, "callback_data": "menu:main"}],
            ]
        }

    def _support_email_display(self) -> str:
        return self.support_email or self.t.ABOUT_EMAIL_NOT_SET

    def build_about_text(self) -> str:
        email = self._support_email_display()
        return f"{self.t.ABOUT_TITLE}\n\n{self.t.ABOUT_BODY.format(email=email)}"

    def build_about_markup(self) -> dict:
        return {
            "inline_keyboard": [
                [{"text": self.t.BTN_BACK, "callback_data": "menu:settings"}],
            ]
        }

    def _timezone_current_label(self, offset_minutes: int | None) -> str:
        if offset_minutes is None:
            return self.t.TIMEZONE_NOT_SET
        return format_utc_offset_minutes(offset_minutes)

    def build_timezone_menu_text(self, offset_minutes: int | None, *, gate: bool = False) -> str:
        current = self._timezone_current_label(offset_minutes)
        if gate:
            return self.t.TIMEZONE_GATE_BODY.format(current=current)
        return self.t.TIMEZONE_MENU_BODY.format(current=current)

    def build_timezone_menu_markup(self, offset_minutes: int | None, *, back_callback: str) -> dict:
        rows: list[list[dict]] = []
        row: list[dict] = []
        for hours in UTC_OFFSET_HOURS:
            minutes = hours * 60
            marker = "🟢 " if offset_minutes == minutes else ""
            row.append(
                {
                    "text": f"{marker}{format_utc_offset(hours)}",
                    "callback_data": f"set:tz:{minutes}",
                }
            )
            if len(row) == 4:
                rows.append(row)
                row = []
        if row:
            rows.append(row)
        rows.append([{"text": self.t.BTN_BACK, "callback_data": back_callback}])
        return {"inline_keyboard": rows}

    def build_language_menu_text(self, stored_language: str | None) -> str:
        if stored_language is None:
            current = self.t.LANGUAGE_NOT_SET
        else:
            locale = normalize_locale(stored_language)
            emoji = LOCALE_EMOJI.get(locale, "")
            current = f"{emoji} {self._language_name(locale)}".strip()
        return self.t.LANGUAGE_MENU_BODY.format(current=current)

    def build_language_menu_markup(self, stored_language: str | None) -> dict:
        selected = normalize_locale(stored_language) if stored_language else None
        rows: list[list[dict]] = []
        for code in ("ru", "en", "sp"):
            marker = "🟢 " if code == selected else ""
            emoji = LOCALE_EMOJI[code]
            rows.append(
                [
                    {
                        "text": f"{marker}{emoji} {self._language_name(code)}",
                        "callback_data": f"set:lang:{code}",
                    }
                ]
            )
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "menu:settings"}])
        return {"inline_keyboard": rows}

    def build_help_menu_text(self) -> str:
        return f"{self.t.HELP_MENU_TITLE}\n\n{self.t.HELP_MENU_BODY}"

    def build_help_menu_markup(self, *, show_buy_premium: bool = True) -> dict:
        rows: list[list[dict]] = [
            [{"text": self.t.BTN_HELP_BASICS, "callback_data": "help:basics"}],
            [{"text": self.t.BTN_HELP_SETUP, "callback_data": "help:setup"}],
            [{"text": self.t.BTN_HELP_PAUSE, "callback_data": "help:pause"}],
            [{"text": self.t.BTN_HELP_REPEAT, "callback_data": "help:repeat"}],
            [{"text": self.t.BTN_HELP_DAYS, "callback_data": "help:days"}],
            [{"text": self.t.BTN_HELP_SHIFTS, "callback_data": "help:shifts"}],
            [{"text": self.t.BTN_HELP_MULTIPLE, "callback_data": "help:multiple"}],
            [{"text": self.t.BTN_HELP_PREMIUM, "callback_data": "help:premium"}],
            [{"text": self.t.BTN_HELP_SIGNATURE, "callback_data": "help:signature"}],
        ]
        if show_buy_premium:
            rows.append([{"text": self.t.BTN_BUY_PREMIUM, "callback_data": "menu:buy_premium"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "menu:main"}])
        return {"inline_keyboard": rows}

    def build_help_article_text(self, topic: str, *, limits_config: dict[str, int] | None = None) -> str:
        if topic == "premium" and limits_config is not None:
            return format_help_premium_html(self.t, limits_config=limits_config)
        articles = {
            "basics": self.t.HELP_BASICS,
            "setup": self.t.HELP_SETUP,
            "pause": self.t.HELP_PAUSE,
            "repeat": self.t.HELP_REPEAT,
            "days": self.t.help_days_text(),
            "shifts": self.t.help_shifts_text(),
            "multiple": self.t.HELP_MULTIPLE,
            "signature": self.t.HELP_SIGNATURE,
        }
        return articles.get(topic, self.t.HELP_MENU_TITLE)

    def build_help_article_markup(self, topic: str, *, show_buy_premium: bool = True) -> dict:
        rows: list[list[dict]] = []
        if topic == "premium" and show_buy_premium:
            rows.append([{"text": self.t.BTN_BUY_PREMIUM, "callback_data": "menu:buy_premium"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "menu:help"}])
        return {"inline_keyboard": rows}

    def build_autoresponders_text(self, scenarios: list[dict]) -> str:
        if not scenarios:
            return f"{self.t.AUTO_LIST_TITLE}\n\n{self.t.AUTO_LIST_EMPTY}"
        return f"{self.t.AUTO_LIST_TITLE}\n\n{self.t.AUTO_LIST_BODY}"

    def build_autoresponders_markup(self, scenarios: list[dict]) -> dict:
        rows: list[list[dict]] = []
        for scenario in scenarios:
            rows.append(
                [
                    {
                        "text": f"{self._indicator(scenario['is_enabled'])} {scenario['title']}",
                        "callback_data": f"sc:view:{scenario['id']}",
                    }
                ]
            )
        rows.append([{"text": self.t.BTN_ADD, "callback_data": "auto:add"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": "menu:main"}])
        return {"inline_keyboard": rows}

    def build_scenario_card_text(self, scenario: dict) -> str:
        title = html.escape(scenario["title"])
        reply_text = scenario["reply_text"]
        repeat = html.escape(self.format_repeat_summary(scenario))
        work = html.escape(self.format_work_summary(scenario))
        return (
            f"{self._indicator(scenario['is_enabled'])} {title}\n\n"
            f"<b>{self.t.FIELD_REPLY_TEXT}</b>\n{reply_text}\n\n"
            f"<b>{self.t.FIELD_STEEL_PAUSE}</b> {scenario['steel_pause_minutes']} {self.t.UNIT_MINUTES}\n"
            f"<b>{self.t.FIELD_REPEAT}</b> {repeat}\n"
            f"<b>{self.t.FIELD_DAY_SCHEDULE}</b>\n{self.format_day_summary(scenario)}\n"
            f"<b>{self.t.FIELD_WORK_HOURS}</b> {work}"
        )

    def build_first_scenario_done_text(self) -> str:
        return self.t.FIRST_SCENARIO_DONE

    def build_first_scenario_done_markup(self, *, scenario_id: int | None = None) -> dict:
        rows: list[list[dict]] = [
            [{"text": self.t.BTN_HOW_IT_WORKS, "callback_data": "menu:help"}],
        ]
        if scenario_id is not None:
            rows.append([{"text": self.t.BTN_SCENARIO, "callback_data": f"sc:view:{scenario_id}"}])
        rows.append([{"text": self.t.BTN_MAIN_MENU, "callback_data": "menu:main"}])
        return {"inline_keyboard": rows}

    def build_scenario_card_markup(self, scenario: dict) -> dict:
        enabled_label = self.t.SCENARIO_ENABLED if scenario["is_enabled"] else self.t.SCENARIO_DISABLED
        return {
            "inline_keyboard": [
                [{"text": enabled_label, "callback_data": f"sc:toggle:{scenario['id']}"}],
                [{"text": self.t.BTN_EDIT_TITLE, "callback_data": f"sc:edit:title:{scenario['id']}"}],
                [{"text": self.t.BTN_EDIT_REPLY_TEXT, "callback_data": f"sc:edit:text:{scenario['id']}"}],
                [{"text": self.t.BTN_EDIT_STEEL_PAUSE, "callback_data": f"sc:edit:steel:{scenario['id']}"}],
                [{"text": self.t.BTN_EDIT_REPEAT, "callback_data": f"sc:edit:repeat:{scenario['id']}"}],
                [{"text": self.t.BTN_EDIT_DAY_SCHEDULE, "callback_data": f"sc:edit:weekend:{scenario['id']}"}],
                [{"text": self.t.BTN_EDIT_WORK_HOURS, "callback_data": f"sc:edit:work:{scenario['id']}"}],
                [{"text": self.t.BTN_DELETE, "callback_data": f"sc:delask:{scenario['id']}"}],
                [{"text": self.t.BTN_BACK, "callback_data": "menu:auto"}],
            ]
        }

    def build_delete_confirmation(self, scenario_id: int, title: str) -> tuple[str, dict]:
        text = self.t.DELETE_CONFIRM.format(title=title)
        markup = {
            "inline_keyboard": [
                [{"text": self.t.BTN_DELETE_YES, "callback_data": f"sc:delete:{scenario_id}"}],
                [{"text": self.t.BTN_DELETE_NO, "callback_data": f"sc:view:{scenario_id}"}],
            ]
        }
        return text, markup

    def build_weekend_menu_text(self, scenario: dict) -> str:
        mode_map = {
            "always": self.t.DAY_MODE_ALWAYS,
            "weekdays": self.t.DAY_MODE_WEEKDAYS,
            "weekends": self.t.DAY_MODE_WEEKENDS,
        }
        holidays = scenario.get("extra_holidays") or []
        return (
            f"{self.t.WEEKEND_MENU_TITLE}\n\n"
            f"{self.t.WEEKEND_MENU_INTRO}\n\n"
            f"{self.t.WEEKEND_RULES_INDICATOR.format(indicator=self._indicator(scenario['use_weekend_rules']))}\n"
            f"{self.t.WEEKEND_MARKED_DAYS.format(days=self._day_label_list(scenario.get('weekend_days') or []))}\n"
            f"{self.t.WEEKEND_EXTRA_DATES.format(dates=', '.join(holidays) if holidays else self.t.PLACEHOLDER_NOT_LISTED)}\n"
            f"{self.t.WEEKEND_REPLY_MODE.format(mode=mode_map.get(scenario['active_day_mode'], self.t.DAY_MODE_ALWAYS))}\n\n"
            f"{self.t.SCHEDULE_DAY_NOTE}"
        )

    def build_weekend_menu_markup(self, scenario: dict) -> dict:
        rows = [
            [
                {
                    "text": f"{self._indicator(scenario['use_weekend_rules'])} {self.t.BTN_ENABLE_DAY_SCHEDULE}",
                    "callback_data": f"we:toggle:{scenario['id']}",
                }
            ]
        ]
        selected = set(scenario.get("weekend_days") or [])
        rows.extend(self._weekday_toggle_rows(selected, "we:day:", suffix=f":{scenario['id']}"))
        rows.append([{"text": self.t.BTN_EXTRA_DATES, "callback_data": f"we:hol:{scenario['id']}"}])
        mode = scenario.get("active_day_mode") or "always"
        rows.append(
            [
                {
                    "text": ("🟢 " if mode == "weekends" else "⚪ ") + self.t.BTN_MARKED_DAYS,
                    "callback_data": f"we:mode:weekends:{scenario['id']}",
                },
                {
                    "text": ("🟢 " if mode == "weekdays" else "⚪ ") + self.t.BTN_OTHER_DAYS,
                    "callback_data": f"we:mode:weekdays:{scenario['id']}",
                },
            ]
        )
        rows.append(
            [
                {
                    "text": ("🟢 " if mode == "always" else "⚪ ") + self.t.DAY_MODE_ALWAYS,
                    "callback_data": f"we:mode:always:{scenario['id']}",
                }
            ]
        )
        rows.append([{"text": self.t.BTN_BACK, "callback_data": f"sc:view:{scenario['id']}"}])
        return {"inline_keyboard": rows}

    def build_work_menu_text(self, scenario: dict) -> str:
        hours = self._format_work_hours_range(scenario) if scenario["use_work_hours"] else self.t.PLACEHOLDER_NOT_CONFIGURED
        return (
            f"{self.t.WORK_MENU_TITLE}\n\n"
            f"{self.t.WORK_MENU_INTRO}\n\n"
            f"{self.t.WORK_HOURS_NOTE}\n\n"
            f"{self.t.WORK_LIMIT_INDICATOR.format(indicator=self._indicator(scenario['use_work_hours']))}\n"
            f"{self.t.WORK_HOURS_VALUE.format(hours=hours)}"
        )

    def build_work_menu_markup(self, scenario: dict) -> dict:
        rows: list[list[dict]] = [
            [
                {
                    "text": f"{self._indicator(scenario['use_work_hours'])} {self.t.BTN_LIMIT_BY_TIME}",
                    "callback_data": f"wh:toggle:{scenario['id']}",
                }
            ]
        ]
        if scenario["use_work_hours"]:
            rows.append([{"text": self.t.BTN_CHANGE_TIME, "callback_data": f"wh:edit:{scenario['id']}"}])
        rows.append([{"text": self.t.BTN_BACK, "callback_data": f"sc:view:{scenario['id']}"}])
        return {"inline_keyboard": rows}

    def _wizard_title(self, *, editing: bool) -> str:
        return self.t.WIZARD_TITLE_EDIT if editing else self.t.WIZARD_TITLE_NEW

    def build_wizard_text(self, step: str, draft: dict, *, editing: bool = False) -> str:
        title = self._wizard_title(editing=editing)
        if step == "title":
            return f"{title}\n\n{self.t.WIZARD_STEP_TITLE}"
        if step == "reply_text":
            if draft.get("_first_scenario") and not editing:
                return (
                    f"{title}\n\n"
                    f"{self.t.WIZARD_REPLY_TEXT_PROMPT}\n"
                    f"{self.t.WIZARD_IMAGES_NOT_SUPPORTED}\n\n"
                    f"{self.t.WIZARD_REPLY_TEXT_FIRST_EXAMPLES}"
                )
            return f"{title}\n\n{self.t.WIZARD_REPLY_TEXT_STEP}\n{self.t.WIZARD_IMAGES_NOT_SUPPORTED}"
        if step == "template":
            return (
                f"{title}\n\n{self.t.WIZARD_TEMPLATE_STEP}\n\n"
                f"{self.t.WIZARD_TEMPLATE_AWAY_TITLE}\n"
                f"{self.t.WIZARD_TEMPLATE_AWAY_TEXT}\n\n"
                f"{self.t.WIZARD_TEMPLATE_SOON_TITLE}\n"
                f"{self.t.WIZARD_TEMPLATE_SOON_TEXT}\n\n"
                f"{self.t.WIZARD_TEMPLATE_CUSTOM_TITLE}\n"
                f"{self.t.WIZARD_TEMPLATE_CUSTOM_TEXT}"
            )
        if step == "steel_pause":
            default = self.DEFAULT_STEEL_PAUSE_MINUTES
            return (
                f"{title}\n\n"
                f"{self.t.WIZARD_STEEL_PAUSE_QUESTION}\n\n"
                f"{self.t.WIZARD_STEEL_PAUSE_DEFAULT.format(minutes=default)}"
            )
        if step == "repeat":
            return f"{title}\n\n{self.t.WIZARD_REPEAT_QUESTION}"
        if step == "hot_pause":
            return f"{title}\n\n{self.t.WIZARD_HOT_PAUSE_QUESTION}"
        if step == "weekend_rules":
            return f"{title}\n\n{self.t.WIZARD_WEEKEND_RULES_QUESTION}\n\n{self.t.SCHEDULE_DAY_NOTE}"
        if step == "weekend_days":
            return f"{title}\n\n{self.t.WIZARD_WEEKEND_DAYS_QUESTION}\n\n{self.t.SCHEDULE_DAY_NOTE_SHORT}"
        if step == "holiday_dates":
            holidays = draft.get("extra_holidays") or []
            current = "\n".join(holidays) if holidays else self.t.PLACEHOLDER_NOTHING_YET
            return (
                f"{title}\n\n"
                f"{self.t.WIZARD_HOLIDAY_DATES_QUESTION}\n\n"
                f"{self.t.WIZARD_HOLIDAY_DATES_CURRENT.format(current=current)}"
            )
        if step == "active_day_mode":
            return f"{title}\n\n{self.t.WIZARD_ACTIVE_DAY_MODE_QUESTION}"
        if step == "work_hours":
            return f"{title}\n\n{self.t.WIZARD_WORK_HOURS_QUESTION}\n\n{self.t.WORK_HOURS_NOTE}"
        if step == "work_time_range":
            return f"{title}\n\n{self.t.WIZARD_WORK_TIME_RANGE_QUESTION}\n{self.t.WORK_HOURS_NOTE}"
        if step == "confirm":
            return self.build_wizard_confirm_text(draft, editing=editing)
        return title

    def build_wizard_confirm_text(self, draft: dict, *, editing: bool = False) -> str:
        title = self._wizard_title(editing=editing)
        name = html.escape(draft.get("title") or self.t.PLACEHOLDER_NOT_SET)
        reply_text = draft.get("reply_text") or self.t.PLACEHOLDER_NOT_SET
        steel_pause = draft.get("steel_pause_minutes", self.t.PLACEHOLDER_NOT_SET)
        repeat = html.escape(self.format_repeat_confirm_label(draft))
        day_mode = draft.get("day_mode_label") or self.t.PLACEHOLDER_DISABLED
        work_hours = draft.get("work_hours_label") or self.t.PLACEHOLDER_DISABLED
        if day_mode == self.t.PLACEHOLDER_DISABLED:
            day_block = self.t.CONFIRM_DAY_SCHEDULE_DISABLED
        else:
            day_block = self.t.CONFIRM_DAY_SCHEDULE_ENABLED.format(details=day_mode)
        return (
            f"{title}\n\n"
            f"<b>{self.t.CONFIRM_FIELD_NAME}</b> {name}\n"
            f"<b>{self.t.CONFIRM_FIELD_REPLY}</b>\n{reply_text}\n\n"
            f"<b>{self.t.CONFIRM_FIELD_STEEL_PAUSE}</b> {steel_pause} {self.t.UNIT_MINUTES}\n"
            f"<b>{self.t.CONFIRM_FIELD_REPEAT}</b> {repeat}\n"
            f"{day_block}\n"
            f"<b>{self.t.CONFIRM_FIELD_WORK_HOURS}</b> {html.escape(work_hours)}\n\n"
            f"{self.t.CONFIRM_READY}"
        )

    @staticmethod
    def panel_parse_mode(current_view: str, *, step: str | None = None, draft: dict | None = None, editing: bool = False) -> str | None:
        if current_view in {"scenario_card", "premium_promo", "buy_premium"}:
            return "HTML"
        if current_view.startswith("help_"):
            return "HTML"
        if current_view != "wizard":
            return None
        if step == "confirm":
            return "HTML"
        if step == "steel_pause":
            return "HTML"
        if step == "reply_text":
            return "HTML"
        return None

    def build_wizard_markup(self, step: str, draft: dict, *, editing: bool = False) -> dict:
        rows: list[list[dict]] = []
        if step == "template":
            rows.extend(
                [
                    [{"text": self.t.BTN_TEMPLATE_AWAY, "callback_data": "wiz:template:away"}],
                    [{"text": self.t.BTN_TEMPLATE_SOON, "callback_data": "wiz:template:soon"}],
                    [{"text": self.t.BTN_TEMPLATE_CUSTOM, "callback_data": "wiz:template:custom"}],
                ]
            )
        elif step == "steel_pause":
            rows.append([{"text": self.t.BTN_DEFAULT, "callback_data": "wiz:steel:default"}])
        elif step == "repeat":
            rows.extend(
                [
                    [{"text": self.t.BTN_YES, "callback_data": "wiz:repeat:yes"}],
                    [{"text": self.t.BTN_NO, "callback_data": "wiz:repeat:no"}],
                ]
            )
        elif step == "weekend_rules":
            rows.extend(
                [
                    [{"text": self.t.BTN_YES, "callback_data": "wiz:weekend:yes"}],
                    [{"text": self.t.BTN_NO, "callback_data": "wiz:weekend:no"}],
                ]
            )
        elif step == "weekend_days":
            selected = set(draft.get("weekend_days") or [])
            rows.extend(self._weekday_toggle_rows(selected, "wiz:wday:"))
            rows.append([{"text": self.t.BTN_NEXT, "callback_data": "wiz:next:holiday_dates"}])
        elif step == "holiday_dates":
            rows.extend(
                [
                    [{"text": self.t.BTN_NOT_NOW, "callback_data": "wiz:hol:skip"}],
                    [{"text": self.t.BTN_NEXT, "callback_data": "wiz:next:active_day_mode"}],
                ]
            )
        elif step == "active_day_mode":
            rows.extend(
                [
                    [{"text": self.t.BTN_DAYMODE_WEEKENDS, "callback_data": "wiz:daymode:weekends"}],
                    [{"text": self.t.BTN_DAYMODE_WEEKDAYS, "callback_data": "wiz:daymode:weekdays"}],
                    [{"text": self.t.BTN_DAYMODE_ALWAYS, "callback_data": "wiz:daymode:always"}],
                ]
            )
        elif step == "work_hours":
            rows.extend(
                [
                    [{"text": self.t.BTN_YES, "callback_data": "wiz:work:yes"}],
                    [{"text": self.t.BTN_NO, "callback_data": "wiz:work:no"}],
                ]
            )
        elif step == "confirm":
            save_cb = "wiz:save:edit" if editing else "wiz:save:new"
            rows.extend(
                [
                    [{"text": self.t.BTN_SAVE, "callback_data": save_cb}],
                    [{"text": self.t.BTN_BACK, "callback_data": "wiz:back"}],
                ]
            )
            return {"inline_keyboard": rows}

        rows.append([{"text": self.t.BTN_BACK, "callback_data": "wiz:back"}])
        return {"inline_keyboard": rows}
