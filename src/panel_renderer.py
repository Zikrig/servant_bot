from __future__ import annotations

import html

from config import ru as t


class PanelRenderer:
    DEFAULT_STEEL_PAUSE_MINUTES = 3

    @staticmethod
    def _indicator(enabled: bool) -> str:
        return "🟢" if enabled else "🔴"

    def _day_label_list(self, days: list[int]) -> str:
        if not days:
            return t.PLACEHOLDER_NOT_SELECTED
        return ", ".join(t.DAY_LABELS.get(day, str(day)) for day in sorted(days))

    def _weekday_toggle_rows(self, selected: set[int], callback_prefix: str, *, suffix: str = "") -> list[list[dict]]:
        rows: list[list[dict]] = []
        for day in range(1, 8):
            marker = "🟢" if day in selected else "🔴"
            rows.append(
                [
                    {
                        "text": f"{marker} {t.DAY_LABELS_LONG[day]}",
                        "callback_data": f"{callback_prefix}{day}{suffix}",
                    }
                ]
            )
        return rows

    def format_repeat_summary(self, scenario: dict) -> str:
        if scenario["not_answer_twice"]:
            return t.REPEAT_ONCE_PER_CHAT
        hot_pause = scenario.get("hot_pause_minutes")
        if hot_pause is None:
            return t.REPEAT_ALLOWED_NO_HOT
        hours = hot_pause // 60
        minutes = hot_pause % 60
        return t.REPEAT_ALLOWED_AFTER.format(time=f"{hours:02d}:{minutes:02d}")

    @staticmethod
    def format_repeat_confirm_label(draft: dict) -> str:
        if draft.get("not_answer_twice", True):
            return t.CONFIRM_REPEAT_NO
        hot_pause = draft.get("hot_pause_minutes")
        if hot_pause is None:
            return t.CONFIRM_REPEAT_YES_NOW
        return t.CONFIRM_REPEAT_YES_AFTER.format(delay=t.delay_phrase(int(hot_pause)))

    @staticmethod
    def _format_clock(value: str) -> str:
        hour_str, minute_str = value.split(":", 1)
        return f"{int(hour_str)}:{int(minute_str):02d}"

    def _format_work_hours_range(self, scenario: dict) -> str:
        start = scenario.get("work_start")
        end = scenario.get("work_end")
        if not start or not end:
            return t.PLACEHOLDER_NOT_CONFIGURED
        return f"{self._format_clock(start)}-{self._format_clock(end)}"

    def format_day_summary(self, scenario: dict) -> str:
        if not scenario["use_weekend_rules"]:
            return t.DAY_SCHEDULE_ANY_DAY
        mode = scenario.get("active_day_mode") or "always"
        if mode == "always":
            return t.DAY_SCHEDULE_ANY_DAY
        days_line = t.DAY_SCHEDULE_MARKED_DAYS.format(days=self._day_label_list(scenario.get("weekend_days") or []))
        holidays = scenario.get("extra_holidays") or []
        extra = f"\n{t.DAY_SCHEDULE_EXTRA_DATES.format(dates=html.escape(', '.join(holidays)))}" if holidays else ""
        if mode == "weekends":
            return (
                f"{t.DAY_SCHEDULE_IF_THESE_DAYS}\n"
                f"{days_line}"
                f"{extra}\n"
                f"{t.DAY_SCHEDULE_REPLY_IN_DAYS}"
            )
        return f"{days_line}{extra}\n{t.DAY_SCHEDULE_SKIP_IN_DAYS}"

    def format_work_summary(self, scenario: dict) -> str:
        if not scenario["use_work_hours"]:
            return t.WORK_HOURS_UNLIMITED
        return self._format_work_hours_range(scenario)

    def build_main_menu_text(self, scenario_count: int) -> str:
        if scenario_count == 0:
            return t.MAIN_GREETING_EMPTY
        return t.MAIN_GREETING

    def build_main_menu_markup(self, scenario_count: int, *, single_scenario_id: int | None = None) -> dict:
        if scenario_count == 0:
            return {"inline_keyboard": [[{"text": t.BTN_START, "callback_data": "auto:add"}]]}
        if scenario_count == 1 and single_scenario_id is not None:
            return {
                "inline_keyboard": [
                    [{"text": t.BTN_SCENARIO, "callback_data": f"sc:view:{single_scenario_id}"}],
                    [{"text": t.BTN_NEW_SCENARIO, "callback_data": "auto:add"}],
                    [{"text": t.BTN_HOW_IT_WORKS, "callback_data": "menu:help"}],
                ]
            }
        return {
            "inline_keyboard": [
                [{"text": t.BTN_AUTORESPONDERS, "callback_data": "menu:auto"}],
                [{"text": t.BTN_HOW_IT_WORKS, "callback_data": "menu:help"}],
            ]
        }

    def build_help_menu_text(self) -> str:
        return f"{t.HELP_MENU_TITLE}\n\n{t.HELP_MENU_BODY}"

    @staticmethod
    def build_help_menu_markup() -> dict:
        return {
            "inline_keyboard": [
                [{"text": t.BTN_HELP_BASICS, "callback_data": "help:basics"}],
                [{"text": t.BTN_HELP_SETUP, "callback_data": "help:setup"}],
                [{"text": t.BTN_HELP_PAUSE, "callback_data": "help:pause"}],
                [{"text": t.BTN_HELP_REPEAT, "callback_data": "help:repeat"}],
                [{"text": t.BTN_HELP_DAYS, "callback_data": "help:days"}],
                [{"text": t.BTN_HELP_SHIFTS, "callback_data": "help:shifts"}],
                [{"text": t.BTN_HELP_MULTIPLE, "callback_data": "help:multiple"}],
                [{"text": t.BTN_BACK, "callback_data": "menu:main"}],
            ]
        }

    def build_help_article_text(self, topic: str) -> str:
        articles = {
            "basics": t.HELP_BASICS,
            "setup": t.HELP_SETUP,
            "pause": t.HELP_PAUSE,
            "repeat": t.HELP_REPEAT,
            "days": t.help_days_text(),
            "shifts": t.help_shifts_text(),
            "multiple": t.HELP_MULTIPLE,
        }
        return articles.get(topic, t.HELP_MENU_TITLE)

    @staticmethod
    def build_help_article_markup() -> dict:
        return {"inline_keyboard": [[{"text": t.BTN_BACK, "callback_data": "menu:help"}]]}

    def build_autoresponders_text(self, scenarios: list[dict]) -> str:
        if not scenarios:
            return f"{t.AUTO_LIST_TITLE}\n\n{t.AUTO_LIST_EMPTY}"
        return f"{t.AUTO_LIST_TITLE}\n\n{t.AUTO_LIST_BODY}"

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
        rows.append([{"text": t.BTN_ADD, "callback_data": "auto:add"}])
        rows.append([{"text": t.BTN_BACK, "callback_data": "menu:main"}])
        return {"inline_keyboard": rows}

    def build_scenario_card_text(self, scenario: dict) -> str:
        title = html.escape(scenario["title"])
        reply_text = scenario["reply_text"]
        repeat = html.escape(self.format_repeat_summary(scenario))
        work = html.escape(self.format_work_summary(scenario))
        return (
            f"{self._indicator(scenario['is_enabled'])} {title}\n\n"
            f"<b>{t.FIELD_REPLY_TEXT}</b>\n{reply_text}\n\n"
            f"<b>{t.FIELD_STEEL_PAUSE}</b> {scenario['steel_pause_minutes']} {t.UNIT_MINUTES}\n"
            f"<b>{t.FIELD_REPEAT}</b> {repeat}\n"
            f"<b>{t.FIELD_DAY_SCHEDULE}</b>\n{self.format_day_summary(scenario)}\n"
            f"<b>{t.FIELD_WORK_HOURS}</b> {work}"
        )

    def build_scenario_card_markup(self, scenario: dict) -> dict:
        enabled_label = t.SCENARIO_ENABLED if scenario["is_enabled"] else t.SCENARIO_DISABLED
        return {
            "inline_keyboard": [
                [{"text": enabled_label, "callback_data": f"sc:toggle:{scenario['id']}"}],
                [{"text": t.BTN_EDIT_TITLE, "callback_data": f"sc:edit:title:{scenario['id']}"}],
                [{"text": t.BTN_EDIT_REPLY_TEXT, "callback_data": f"sc:edit:text:{scenario['id']}"}],
                [{"text": t.BTN_EDIT_STEEL_PAUSE, "callback_data": f"sc:edit:steel:{scenario['id']}"}],
                [{"text": t.BTN_EDIT_REPEAT, "callback_data": f"sc:edit:repeat:{scenario['id']}"}],
                [{"text": t.BTN_EDIT_DAY_SCHEDULE, "callback_data": f"sc:edit:weekend:{scenario['id']}"}],
                [{"text": t.BTN_EDIT_WORK_HOURS, "callback_data": f"sc:edit:work:{scenario['id']}"}],
                [{"text": t.BTN_DELETE, "callback_data": f"sc:delask:{scenario['id']}"}],
                [{"text": t.BTN_BACK, "callback_data": "menu:auto"}],
            ]
        }

    def build_delete_confirmation(self, scenario_id: int, title: str) -> tuple[str, dict]:
        text = t.DELETE_CONFIRM.format(title=title)
        markup = {
            "inline_keyboard": [
                [{"text": t.BTN_DELETE_YES, "callback_data": f"sc:delete:{scenario_id}"}],
                [{"text": t.BTN_DELETE_NO, "callback_data": f"sc:view:{scenario_id}"}],
            ]
        }
        return text, markup

    def build_weekend_menu_text(self, scenario: dict) -> str:
        mode_map = {
            "always": t.DAY_MODE_ALWAYS,
            "weekdays": t.DAY_MODE_WEEKDAYS,
            "weekends": t.DAY_MODE_WEEKENDS,
        }
        holidays = scenario.get("extra_holidays") or []
        return (
            f"{t.WEEKEND_MENU_TITLE}\n\n"
            f"{t.WEEKEND_MENU_INTRO}\n\n"
            f"{t.WEEKEND_RULES_INDICATOR.format(indicator=self._indicator(scenario['use_weekend_rules']))}\n"
            f"{t.WEEKEND_MARKED_DAYS.format(days=self._day_label_list(scenario.get('weekend_days') or []))}\n"
            f"{t.WEEKEND_EXTRA_DATES.format(dates=', '.join(holidays) if holidays else t.PLACEHOLDER_NOT_LISTED)}\n"
            f"{t.WEEKEND_REPLY_MODE.format(mode=mode_map.get(scenario['active_day_mode'], t.DAY_MODE_ALWAYS))}\n\n"
            f"{t.SCHEDULE_DAY_NOTE}"
        )

    def build_weekend_menu_markup(self, scenario: dict) -> dict:
        rows = [
            [
                {
                    "text": f"{self._indicator(scenario['use_weekend_rules'])} {t.BTN_ENABLE_DAY_SCHEDULE}",
                    "callback_data": f"we:toggle:{scenario['id']}",
                }
            ]
        ]
        selected = set(scenario.get("weekend_days") or [])
        rows.extend(self._weekday_toggle_rows(selected, "we:day:", suffix=f":{scenario['id']}"))
        rows.append([{"text": t.BTN_EXTRA_DATES, "callback_data": f"we:hol:{scenario['id']}"}])
        mode = scenario.get("active_day_mode") or "always"
        rows.append(
            [
                {
                    "text": ("🟢 " if mode == "weekends" else "⚪ ") + t.BTN_MARKED_DAYS,
                    "callback_data": f"we:mode:weekends:{scenario['id']}",
                },
                {
                    "text": ("🟢 " if mode == "weekdays" else "⚪ ") + t.BTN_OTHER_DAYS,
                    "callback_data": f"we:mode:weekdays:{scenario['id']}",
                },
            ]
        )
        rows.append(
            [
                {
                    "text": ("🟢 " if mode == "always" else "⚪ ") + t.DAY_MODE_ALWAYS,
                    "callback_data": f"we:mode:always:{scenario['id']}",
                }
            ]
        )
        rows.append([{"text": t.BTN_BACK, "callback_data": f"sc:view:{scenario['id']}"}])
        return {"inline_keyboard": rows}

    def build_work_menu_text(self, scenario: dict) -> str:
        hours = self._format_work_hours_range(scenario) if scenario["use_work_hours"] else t.PLACEHOLDER_NOT_CONFIGURED
        return (
            f"{t.WORK_MENU_TITLE}\n\n"
            f"{t.WORK_MENU_INTRO}\n\n"
            f"{t.WORK_HOURS_NOTE}\n\n"
            f"{t.WORK_LIMIT_INDICATOR.format(indicator=self._indicator(scenario['use_work_hours']))}\n"
            f"{t.WORK_HOURS_VALUE.format(hours=hours)}"
        )

    def build_work_menu_markup(self, scenario: dict) -> dict:
        rows: list[list[dict]] = [
            [
                {
                    "text": f"{self._indicator(scenario['use_work_hours'])} {t.BTN_LIMIT_BY_TIME}",
                    "callback_data": f"wh:toggle:{scenario['id']}",
                }
            ]
        ]
        if scenario["use_work_hours"]:
            rows.append([{"text": t.BTN_CHANGE_TIME, "callback_data": f"wh:edit:{scenario['id']}"}])
        rows.append([{"text": t.BTN_BACK, "callback_data": f"sc:view:{scenario['id']}"}])
        return {"inline_keyboard": rows}

    def _wizard_title(self, *, editing: bool) -> str:
        return t.WIZARD_TITLE_EDIT if editing else t.WIZARD_TITLE_NEW

    def build_wizard_text(self, step: str, draft: dict, *, editing: bool = False) -> str:
        title = self._wizard_title(editing=editing)
        if step == "title":
            return f"{title}\n\n{t.WIZARD_STEP_TITLE}"
        if step == "reply_text":
            if draft.get("_first_scenario") and not editing:
                return (
                    f"{title}\n\n"
                    f"{t.WIZARD_REPLY_TEXT_PROMPT}\n"
                    f"{t.WIZARD_IMAGES_NOT_SUPPORTED}\n\n"
                    f"{t.WIZARD_REPLY_TEXT_FIRST_EXAMPLES}"
                )
            return f"{title}\n\n{t.WIZARD_REPLY_TEXT_STEP}\n{t.WIZARD_IMAGES_NOT_SUPPORTED}"
        if step == "template":
            return (
                f"{title}\n\n{t.WIZARD_TEMPLATE_STEP}\n\n"
                f"{t.WIZARD_TEMPLATE_AWAY_TITLE}\n"
                f"{t.WIZARD_TEMPLATE_AWAY_TEXT}\n\n"
                f"{t.WIZARD_TEMPLATE_SOON_TITLE}\n"
                f"{t.WIZARD_TEMPLATE_SOON_TEXT}\n\n"
                f"{t.WIZARD_TEMPLATE_CUSTOM_TITLE}\n"
                f"{t.WIZARD_TEMPLATE_CUSTOM_TEXT}"
            )
        if step == "steel_pause":
            default = self.DEFAULT_STEEL_PAUSE_MINUTES
            return (
                f"{title}\n\n"
                f"{t.WIZARD_STEEL_PAUSE_QUESTION}\n\n"
                f"{t.WIZARD_STEEL_PAUSE_DEFAULT.format(minutes=default)}"
            )
        if step == "repeat":
            return f"{title}\n\n{t.WIZARD_REPEAT_QUESTION}"
        if step == "hot_pause":
            return f"{title}\n\n{t.WIZARD_HOT_PAUSE_QUESTION}"
        if step == "weekend_rules":
            return f"{title}\n\n{t.WIZARD_WEEKEND_RULES_QUESTION}\n\n{t.SCHEDULE_DAY_NOTE}"
        if step == "weekend_days":
            return f"{title}\n\n{t.WIZARD_WEEKEND_DAYS_QUESTION}\n\n{t.SCHEDULE_DAY_NOTE_SHORT}"
        if step == "holiday_dates":
            holidays = draft.get("extra_holidays") or []
            current = "\n".join(holidays) if holidays else t.PLACEHOLDER_NOTHING_YET
            return (
                f"{title}\n\n"
                f"{t.WIZARD_HOLIDAY_DATES_QUESTION}\n\n"
                f"{t.WIZARD_HOLIDAY_DATES_CURRENT.format(current=current)}"
            )
        if step == "active_day_mode":
            return f"{title}\n\n{t.WIZARD_ACTIVE_DAY_MODE_QUESTION}"
        if step == "work_hours":
            return f"{title}\n\n{t.WIZARD_WORK_HOURS_QUESTION}\n\n{t.WORK_HOURS_NOTE}"
        if step == "work_time_range":
            return f"{title}\n\n{t.WIZARD_WORK_TIME_RANGE_QUESTION}\n{t.WORK_HOURS_NOTE}"
        if step == "confirm":
            return self.build_wizard_confirm_text(draft, editing=editing)
        return title

    def build_wizard_confirm_text(self, draft: dict, *, editing: bool = False) -> str:
        title = self._wizard_title(editing=editing)
        name = html.escape(draft.get("title") or t.PLACEHOLDER_NOT_SET)
        reply_text = draft.get("reply_text") or t.PLACEHOLDER_NOT_SET
        steel_pause = draft.get("steel_pause_minutes", t.PLACEHOLDER_NOT_SET)
        repeat = html.escape(self.format_repeat_confirm_label(draft))
        day_mode = draft.get("day_mode_label") or t.PLACEHOLDER_DISABLED
        work_hours = draft.get("work_hours_label") or t.PLACEHOLDER_DISABLED
        if day_mode == t.PLACEHOLDER_DISABLED:
            day_block = t.CONFIRM_DAY_SCHEDULE_DISABLED
        else:
            day_block = t.CONFIRM_DAY_SCHEDULE_ENABLED.format(details=day_mode)
        return (
            f"{title}\n\n"
            f"<b>{t.CONFIRM_FIELD_NAME}</b> {name}\n"
            f"<b>{t.CONFIRM_FIELD_REPLY}</b>\n{reply_text}\n\n"
            f"<b>{t.CONFIRM_FIELD_STEEL_PAUSE}</b> {steel_pause} {t.UNIT_MINUTES}\n"
            f"<b>{t.CONFIRM_FIELD_REPEAT}</b> {repeat}\n"
            f"{day_block}\n"
            f"<b>{t.CONFIRM_FIELD_WORK_HOURS}</b> {html.escape(work_hours)}\n\n"
            f"{t.CONFIRM_READY}"
        )

    @staticmethod
    def panel_parse_mode(current_view: str, *, step: str | None = None, draft: dict | None = None, editing: bool = False) -> str | None:
        if current_view == "scenario_card":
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
                    [{"text": t.BTN_TEMPLATE_AWAY, "callback_data": "wiz:template:away"}],
                    [{"text": t.BTN_TEMPLATE_SOON, "callback_data": "wiz:template:soon"}],
                    [{"text": t.BTN_TEMPLATE_CUSTOM, "callback_data": "wiz:template:custom"}],
                ]
            )
        elif step == "steel_pause":
            rows.append([{"text": t.BTN_DEFAULT, "callback_data": "wiz:steel:default"}])
        elif step == "repeat":
            rows.extend(
                [
                    [{"text": t.BTN_YES, "callback_data": "wiz:repeat:yes"}],
                    [{"text": t.BTN_NO, "callback_data": "wiz:repeat:no"}],
                ]
            )
        elif step == "weekend_rules":
            rows.extend(
                [
                    [{"text": t.BTN_YES, "callback_data": "wiz:weekend:yes"}],
                    [{"text": t.BTN_NO, "callback_data": "wiz:weekend:no"}],
                ]
            )
        elif step == "weekend_days":
            selected = set(draft.get("weekend_days") or [])
            rows.extend(self._weekday_toggle_rows(selected, "wiz:wday:"))
            rows.append([{"text": t.BTN_NEXT, "callback_data": "wiz:next:holiday_dates"}])
        elif step == "holiday_dates":
            rows.extend(
                [
                    [{"text": t.BTN_NOT_NOW, "callback_data": "wiz:hol:skip"}],
                    [{"text": t.BTN_NEXT, "callback_data": "wiz:next:active_day_mode"}],
                ]
            )
        elif step == "active_day_mode":
            rows.extend(
                [
                    [{"text": t.BTN_DAYMODE_WEEKENDS, "callback_data": "wiz:daymode:weekends"}],
                    [{"text": t.BTN_DAYMODE_WEEKDAYS, "callback_data": "wiz:daymode:weekdays"}],
                    [{"text": t.BTN_DAYMODE_ALWAYS, "callback_data": "wiz:daymode:always"}],
                ]
            )
        elif step == "work_hours":
            rows.extend(
                [
                    [{"text": t.BTN_YES, "callback_data": "wiz:work:yes"}],
                    [{"text": t.BTN_NO, "callback_data": "wiz:work:no"}],
                ]
            )
        elif step == "confirm":
            save_cb = "wiz:save:edit" if editing else "wiz:save:new"
            rows.extend(
                [
                    [{"text": t.BTN_SAVE, "callback_data": save_cb}],
                    [{"text": t.BTN_BACK, "callback_data": "wiz:back"}],
                ]
            )
            return {"inline_keyboard": rows}

        rows.append([{"text": t.BTN_BACK, "callback_data": "wiz:back"}])
        return {"inline_keyboard": rows}
