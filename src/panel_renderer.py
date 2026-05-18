from __future__ import annotations

import html


class PanelRenderer:
    DEFAULT_STEEL_PAUSE_MINUTES = 3

    _SCHEDULE_DAY_NOTE_SHORT = (
        "День недели — по календарной дате в момент сообщения и отправки ответа."
    )
    _SCHEDULE_DAY_NOTE = (
        f"{_SCHEDULE_DAY_NOTE_SHORT} "
        "Если рабочее время бота через полночь (19:00–08:00), до конца утренней части рабочего времени бота "
        "сохраняется день, с которого оно началось: вторник 22:00 и среда 07:00 считаются одним вторником."
    )
    _WORK_HOURS_NOTE = (
        "Если конец раньше начала (например 19:00–08:00), рабочее время бота идёт через полночь до утра. "
        "В этой утренней части расписание по дням не переключается на новый календарный день."
    )

    DAY_LABELS = {
        1: "Пн",
        2: "Вт",
        3: "Ср",
        4: "Чт",
        5: "Пт",
        6: "Сб",
        7: "Вс",
    }
    DAY_LABELS_LONG = {
        1: "Понедельник",
        2: "Вторник",
        3: "Среда",
        4: "Четверг",
        5: "Пятница",
        6: "Суббота",
        7: "Воскресенье",
    }

    @staticmethod
    def _indicator(enabled: bool) -> str:
        return "🟢" if enabled else "🔴"

    def _day_label_list(self, days: list[int]) -> str:
        if not days:
            return "не выбраны"
        return ", ".join(self.DAY_LABELS.get(day, str(day)) for day in sorted(days))

    def _weekday_toggle_rows(self, selected: set[int], callback_prefix: str, *, suffix: str = "") -> list[list[dict]]:
        rows: list[list[dict]] = []
        for day in range(1, 8):
            marker = "🟢" if day in selected else "🔴"
            rows.append(
                [
                    {
                        "text": f"{marker} {self.DAY_LABELS_LONG[day]}",
                        "callback_data": f"{callback_prefix}{day}{suffix}",
                    }
                ]
            )
        return rows

    @staticmethod
    def _bool_label(value: bool, yes: str = "Да", no: str = "Нет") -> str:
        return yes if value else no

    def format_repeat_summary(self, scenario: dict) -> str:
        if scenario["not_answer_twice"]:
            return "только один раз за переписку"
        hot_pause = scenario.get("hot_pause_minutes")
        if hot_pause is None:
            return "разрешено, без дополнительной горячей паузы"
        hours = hot_pause // 60
        minutes = hot_pause % 60
        return f"разрешено, повторно не раньше чем через {hours:02d}:{minutes:02d}"

    @staticmethod
    def format_repeat_confirm_label(draft: dict) -> str:
        if draft.get("not_answer_twice", True):
            return "нет"
        hot_pause = draft.get("hot_pause_minutes")
        if hot_pause is None:
            return "да, сразу"
        return f"да, {PanelRenderer.format_delay_phrase(int(hot_pause))}"

    @staticmethod
    def format_delay_phrase(minutes: int) -> str:
        hours, mins = divmod(minutes, 60)
        if hours and mins:
            return f"через {hours} ч. {mins} мин."
        if hours:
            return f"через {hours} {'час' if hours == 1 else 'часа' if 2 <= hours <= 4 else 'часов'}"
        return f"через {mins} {'минуту' if mins == 1 else 'минуты' if 2 <= mins <= 4 else 'минут'}"

    @staticmethod
    def _format_clock(value: str) -> str:
        hour_str, minute_str = value.split(":", 1)
        return f"{int(hour_str)}:{int(minute_str):02d}"

    def _format_work_hours_range(self, scenario: dict) -> str:
        start = scenario.get("work_start")
        end = scenario.get("work_end")
        if not start or not end:
            return "не задано"
        return f"{self._format_clock(start)}-{self._format_clock(end)}"

    def format_day_summary(self, scenario: dict) -> str:
        if not scenario["use_weekend_rules"]:
            return "Пока игнорируем и отвечаем в любой день."
        mode = scenario.get("active_day_mode") or "always"
        if mode == "always":
            return "Пока игнорируем и отвечаем в любой день."
        days_line = f"<b>Отмеченные дни:</b> {self._day_label_list(scenario.get('weekend_days') or [])}"
        holidays = scenario.get("extra_holidays") or []
        extra = f"\n<b>Доп. даты:</b> {html.escape(', '.join(holidays))}" if holidays else ""
        if mode == "weekends":
            return (
                "Если отвечать в эти дни, то:\n"
                f"{days_line}"
                f"{extra}\n"
                "<i>Отвечаем в эти дни</i>"
            )
        return f"{days_line}{extra}\n<i>НЕ отвечаем в эти дни</i>"

    def format_work_summary(self, scenario: dict) -> str:
        if not scenario["use_work_hours"]:
            return "без ограничения по времени"
        return self._format_work_hours_range(scenario)

    def build_main_menu_text(self, scenario_count: int) -> str:
        if scenario_count == 0:
            return (
                "Привет. Это бот-автоответчик.\n"
                "Теперь телеграм позволяет ботам писать непосредственно в личных сообщениях.\n\n"
                "Подключите себе бота-автоответчик и не отвлекайтесь лишний раз.\n"
                "Вы можете настроить бота довольно гибко.\n"
                "Начнем?"
            )
        return (
            "Привет.\n\n"
            "Здесь можно настроить автоответчики для чатов, где вы управляете перепиской и добавили бота администратором.\n"
            "Сначала создайте сценарий, затем включите его. После этого бот будет ждать вашу паузу и отвечать только по заданным условиям."
        )

    def build_main_menu_markup(self, scenario_count: int, *, single_scenario_id: int | None = None) -> dict:
        if scenario_count == 0:
            return {"inline_keyboard": [[{"text": "НАЧАТЬ", "callback_data": "auto:add"}]]}
        if scenario_count == 1 and single_scenario_id is not None:
            return {
                "inline_keyboard": [
                    [{"text": "Сценарий", "callback_data": f"sc:view:{single_scenario_id}"}],
                    [{"text": "Новый сценарий", "callback_data": "auto:add"}],
                    [{"text": "Как это работает", "callback_data": "menu:help"}],
                ]
            }
        return {
            "inline_keyboard": [
                [{"text": "Автоответчики", "callback_data": "menu:auto"}],
                [{"text": "Как это работает", "callback_data": "menu:help"}],
            ]
        }

    def build_help_menu_text(self) -> str:
        return (
            "Как это работает\n\n"
            "Здесь собраны короткие статьи по настройке автоответчика. "
            "Выберите тему ниже."
        )

    @staticmethod
    def build_help_menu_markup() -> dict:
        return {
            "inline_keyboard": [
                [{"text": "Основы", "callback_data": "help:basics"}],
                [{"text": "Как настроить бота", "callback_data": "help:setup"}],
                [{"text": "Пауза", "callback_data": "help:pause"}],
                [{"text": "Повторные ответы", "callback_data": "help:repeat"}],
                [{"text": "Настройка дней", "callback_data": "help:days"}],
                [{"text": "Временные смены", "callback_data": "help:shifts"}],
                [{"text": "Множественные сценарии", "callback_data": "help:multiple"}],
                [{"text": "Назад", "callback_data": "menu:main"}],
            ]
        }

    def build_help_article_text(self, topic: str) -> str:
        if topic == "basics":
            return (
                "<b>Что это за бот</b>\n\n"
                "Это бот-автоответчик для вашего телеграм-аккаунта.\n\n"
                "Он нужен, чтобы подстраховать вас в переписке с клиентами, когда вы заняты, "
                "спите или просто не можете ответить сразу. Бот сам отправит заранее подготовленный ответ, "
                "если клиент написал, а вы молчите дольше заданного времени.\n\n"
                "<b>Вы сами решаете:</b>\n\n"
                "- через сколько минут бот может ответить;\n"
                "- можно ли отвечать повторно;\n"
                "- в какие дни это работает;\n"
                "- в какие часы бот может включаться.\n\n"
                "<b>Зачем он нужен</b>\n\n"
                "Бот помогает:\n\n"
                "- не терять клиентов, пока вы заняты;\n"
                "- сразу дать человеку понятный ответ;\n"
                "- объяснить, когда вы вернетесь;\n"
                "- работать по расписанию, а не вручную следить за каждым чатом.\n\n"
                "<b>Примеры текстов ответа</b>\n\n"
                "<i>Добрый день! Минуточку...</i>\n\n"
                "<i>Спасибо за сообщение. Я на связи по будням с 9:00 до 18:00, пожалуйста, пишите в рабочее время.</i>"
            )
        if topic == "setup":
            return (
                "Как настроить бота\n\n"
                "1. Откройте настройки -> мой аккаунт -> автоматизация чатов.\n"
                "2. Выберите этого бота.\n"
                "3. Укажите переписки, где он должен действовать: все, конкретные или все кроме некоторых.\n"
                "4. Перейдите снизу в раздел разрешения.\n"
                "5. Кликните на управление сообщениями и убедитесь, что все галочки отмечены.\n"
                "6. Закройте окошко автоматизации."
            )
        if topic == "pause":
            return (
                "Пауза\n\n"
                "Пауза перед ответом показывает, сколько бот ждет после последнего сообщения клиента.\n\n"
                "Пример:\n"
                "- пауза 5 минут;\n"
                "- клиент написал в 10:00;\n"
                "- если новых сообщений не было и вы не ответили сами, бот ответит после 10:05.\n\n"
                "Если клиент пишет повторно до ответа, таймер начинается заново."
            )
        if topic == "repeat":
            return (
                "Повторные ответы\n\n"
                "Здесь вы решаете, может ли бот отвечать в одной и той же переписке больше одного раза.\n\n"
                "Варианты:\n"
                "- нет — только один ответ за переписку;\n"
                "- да, сразу — бот может ответить снова при следующем подходящем случае;\n"
                "- да, через время — например, через 6 часов.\n\n"
                "Это удобно, если вы не хотите слишком частых автоответов в одном чате."
            )
        if topic == "days":
            return (
                "Настройка дней\n\n"
                "Можно включить расписание по дням и выбрать, когда сценарий работает.\n\n"
                "Варианты:\n"
                "- отвечать только в отмеченные дни;\n"
                "- не отвечать в отмеченные дни;\n"
                "- не ограничивать по дням.\n\n"
                "Можно отметить дни недели и добавить отдельные даты в формате ДД.ММ.\n\n"
                f"{self._SCHEDULE_DAY_NOTE}"
            )
        if topic == "shifts":
            return (
                "Временные смены\n\n"
                "Рабочее время бота ограничивает часы, когда сценарий вообще может сработать.\n\n"
                "Примеры:\n"
                "- 9:00-18:00 — обычная дневная смена;\n"
                "- 21:00-8:00 — ночная смена через полночь.\n\n"
                f"{self._WORK_HOURS_NOTE}"
            )
        if topic == "multiple":
            return (
                "Множественные сценарии\n\n"
                "Вы можете создать много сценариев с разными текстами и настройками.\n\n"
                "Например:\n"
                "- один сценарий для выходных;\n"
                "- второй для ночной смены;\n"
                "- третий с другим текстом и другой паузой.\n\n"
                "Но одновременно включен может быть только один сценарий, чтобы правила не конфликтовали."
            )
        return "Как это работает"

    @staticmethod
    def build_help_article_markup() -> dict:
        return {"inline_keyboard": [[{"text": "Назад", "callback_data": "menu:help"}]]}

    def build_autoresponders_text(self, scenarios: list[dict]) -> str:
        if not scenarios:
            return (
                "Автоответчики\n\n"
                "У вас пока нет сценариев. Создайте первый и включите его, чтобы бот начал отвечать в управляемых чатах."
            )
        return (
            "Автоответчики\n\n"
            "Нажмите на сценарий, чтобы открыть карточку и поменять параметры.\n"
            "Зеленый индикатор показывает включенный сценарий."
        )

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
        rows.append([{"text": "➕ Добавить", "callback_data": "auto:add"}])
        rows.append([{"text": "Назад", "callback_data": "menu:main"}])
        return {"inline_keyboard": rows}

    def build_scenario_card_text(self, scenario: dict) -> str:
        title = html.escape(scenario["title"])
        reply_text = scenario["reply_text"]
        repeat = html.escape(self.format_repeat_summary(scenario))
        work = html.escape(self.format_work_summary(scenario))
        return (
            f"{self._indicator(scenario['is_enabled'])} {title}\n\n"
            f"<b>Текст ответа:</b>\n{reply_text}\n\n"
            f"<b>Пауза перед ответом:</b> {scenario['steel_pause_minutes']} мин.\n"
            f"<b>Повторные ответы:</b> {repeat}\n"
            f"<b>Расписание по дням:</b>\n{self.format_day_summary(scenario)}\n"
            f"<b>Рабочее время бота:</b> {work}"
        )

    def build_scenario_card_markup(self, scenario: dict) -> dict:
        enabled_label = "🟢 Включен" if scenario["is_enabled"] else "🔴 Выключен"
        return {
            "inline_keyboard": [
                [{"text": enabled_label, "callback_data": f"sc:toggle:{scenario['id']}"}],
                [{"text": "Название", "callback_data": f"sc:edit:title:{scenario['id']}"}],
                [{"text": "Текст ответа", "callback_data": f"sc:edit:text:{scenario['id']}"}],
                [{"text": "Пауза перед ответом", "callback_data": f"sc:edit:steel:{scenario['id']}"}],
                [{"text": "Повторные ответы", "callback_data": f"sc:edit:repeat:{scenario['id']}"}],
                [{"text": "Расписание по дням", "callback_data": f"sc:edit:weekend:{scenario['id']}"}],
                [{"text": "Рабочее время", "callback_data": f"sc:edit:work:{scenario['id']}"}],
                [{"text": "Удалить", "callback_data": f"sc:delask:{scenario['id']}"}],
                [{"text": "Назад", "callback_data": "menu:auto"}],
            ]
        }

    def build_delete_confirmation(self, scenario_id: int, title: str) -> tuple[str, dict]:
        text = f"Удалить автоответчик «{title}»?"
        markup = {
            "inline_keyboard": [
                [{"text": "Да, удалить", "callback_data": f"sc:delete:{scenario_id}"}],
                [{"text": "Нет, назад", "callback_data": f"sc:view:{scenario_id}"}],
            ]
        }
        return text, markup

    def build_weekend_menu_text(self, scenario: dict) -> str:
        mode_map = {
            "always": "Всегда отвечать",
            "weekdays": "Отвечать только в остальные дни",
            "weekends": "Отвечать только в отмеченные дни",
        }
        holidays = scenario.get("extra_holidays") or []
        return (
            "Расписание по дням\n\n"
            "Здесь настраиваете, в какие дни недели бот может срабатывать по этому сценарию. "
            "Например, отметьте субботу и воскресенье, если бот должен отвечать только когда у вас выходные.\n\n"
            f"Индикатор правил: {self._indicator(scenario['use_weekend_rules'])}\n"
            f"Отмеченные дни: {self._day_label_list(scenario.get('weekend_days') or [])}\n"
            f"Дополнительные даты: {', '.join(holidays) if holidays else 'не указаны'}\n"
            f"Режим ответа: {mode_map.get(scenario['active_day_mode'], 'Всегда отвечать')}\n\n"
            f"{self._SCHEDULE_DAY_NOTE}"
        )

    def build_weekend_menu_markup(self, scenario: dict) -> dict:
        rows = [
            [
                {
                    "text": f"{self._indicator(scenario['use_weekend_rules'])} Включить расписание по дням",
                    "callback_data": f"we:toggle:{scenario['id']}",
                }
            ]
        ]
        selected = set(scenario.get("weekend_days") or [])
        rows.extend(self._weekday_toggle_rows(selected, "we:day:", suffix=f":{scenario['id']}"))
        rows.append([{"text": "Доп. даты", "callback_data": f"we:hol:{scenario['id']}"}])
        mode = scenario.get("active_day_mode") or "always"
        rows.append(
            [
                {"text": ("🟢 " if mode == "weekends" else "⚪ ") + "Отмеченные дни", "callback_data": f"we:mode:weekends:{scenario['id']}"},
                {"text": ("🟢 " if mode == "weekdays" else "⚪ ") + "Остальные дни", "callback_data": f"we:mode:weekdays:{scenario['id']}"},
            ]
        )
        rows.append([{"text": ("🟢 " if mode == "always" else "⚪ ") + "Всегда отвечать", "callback_data": f"we:mode:always:{scenario['id']}"}])
        rows.append([{"text": "Назад", "callback_data": f"sc:view:{scenario['id']}"}])
        return {"inline_keyboard": rows}

    def build_work_menu_text(self, scenario: dict) -> str:
        if scenario["use_work_hours"]:
            hours = self._format_work_hours_range(scenario)
        else:
            hours = "не задано"
        return (
            "Рабочее время\n\n"
            "Этот параметр ограничивает часы, в которые бот вообще может сработать.\n\n"
            f"{self._WORK_HOURS_NOTE}\n\n"
            f"Индикатор ограничения: {self._indicator(scenario['use_work_hours'])}\n"
            f"Рабочее время бота: {hours}"
        )

    def build_work_menu_markup(self, scenario: dict) -> dict:
        rows: list[list[dict]] = [
            [{"text": f"{self._indicator(scenario['use_work_hours'])} Ограничить по времени", "callback_data": f"wh:toggle:{scenario['id']}"}],
        ]
        if scenario["use_work_hours"]:
            rows.append([{"text": "Изменить время", "callback_data": f"wh:edit:{scenario['id']}"}])
        rows.append([{"text": "Назад", "callback_data": f"sc:view:{scenario['id']}"}])
        return {"inline_keyboard": rows}

    def build_wizard_text(self, step: str, draft: dict, *, editing: bool = False) -> str:
        title = "Редактирование автоответчика" if editing else "Новый автоответчик"
        if step == "title":
            return f"{title}\n\nШаг 1. Введите название сценария."
        if step == "reply_text":
            if draft.get("_first_scenario") and not editing:
                return (
                    f"{title}\n\n"
                    "Отправьте текст, которым бот должен отвечать.\n"
                    "Картинки пока не поддерживаются.\n\n"
                    "Например:\n"
                    "<i>Я отвечу через минуту. Что у вас за вопрос?</i>\n"
                    "или же:\n"
                    "<i>Добрый день! Прошу писать в мои рабочие часы - по будням с 9:00 до 18:00.</i>\n\n"
                    "Обратите внимание, что вы можете настроить автоответчик довольно гибко — "
                    "например, чтобы он работал только в ваши выходные или после смены."
                )
            return (
                f"{title}\n\nШаг 2. Отправьте текст, которым бот должен отвечать.\n"
                "Картинки пока не поддерживаются."
            )
        if step == "template":
            return (
                f"{title}\n\nШаг 3. Выберите заготовку.\n\n"
                "Сценарий «Меня нет»\n"
                "«Прошу беспокоить только в рабочее время - по вторникам с 4:00 до 4:15»\n\n"
                "Сценарий «Буду через минуту»\n"
                "«Да, конечно вы нам нужны дорогой клиент, я мою руки, умоляю не ищите другие варианты, яужетут»\n\n"
                "Свой сценарий\n"
                "Полная настройка всех параметров вручную."
            )
        if step == "steel_pause":
            default = self.DEFAULT_STEEL_PAUSE_MINUTES
            return (
                f"{title}\n\n"
                "Через сколько минут бот должен ответить, если владелец молчит?\n"
                "Если клиент пишет повторно до ответа, таймер начнется заново.\n\n"
                f"<i>По умолчанию: {default} минуты</i>"
            )
        if step == "repeat":
            return f"{title}\n\nМожно ли боту отвечать повторно в одной переписке?"
        if step == "hot_pause":
            return (
                f"{title}\n\n"
                "Через сколько времени можно отвечать повторно?\n"
                "Введите время в формате чч:мм. Можно указывать до 100 часов."
            )
        if step == "weekend_rules":
            return (
                f"{title}\n\n"
                "Нужно ли ограничивать сценарий по дням недели?\n"
                "Например, бот может отвечать только когда у вас выходные.\n\n"
                f"{self._SCHEDULE_DAY_NOTE}"
            )
        if step == "weekend_days":
            return (
                f"{title}\n\n"
                "Отметьте дни, когда бот должен работать по этому сценарию.\n"
                "Кнопки можно переключать сколько угодно. Когда закончите, нажмите «Дальше».\n\n"
                f"{self._SCHEDULE_DAY_NOTE_SHORT}"
            )
        if step == "holiday_dates":
            holidays = draft.get("extra_holidays") or []
            current = "\n".join(holidays) if holidays else "Пока ничего не указано."
            return (
                f"{title}\n\n"
                "Отправьте дополнительные даты в формате ДД.ММ, по одной в строке.\n"
                "Это можно будет изменить позже.\n\n"
                f"Сейчас:\n{current}"
            )
        if step == "active_day_mode":
            return (
                f"{title}\n\n"
                "Когда этот сценарий должен отвечать?\n\n"
                "В отмеченные дни или наоборот, во все остальные дни кроме отмеченных?"
            )
        if step == "work_hours":
            return (
                f"{title}\n\n"
                "Нужно ли ограничить сценарий по рабочему времени бота?\n\n"
                f"{self._WORK_HOURS_NOTE}"
            )
        if step == "work_time_range":
            return (
                f"{title}\n\n"
                "Введите интервал рабочего времени бота в формате чч:мм-чч:мм, например 9:00-20:00 или 21:00-8:00.\n"
                f"{self._WORK_HOURS_NOTE}"
            )
        if step == "confirm":
            return self.build_wizard_confirm_text(draft, editing=editing)
        return title

    def build_wizard_confirm_text(self, draft: dict, *, editing: bool = False) -> str:
        title = "Редактирование автоответчика" if editing else "Новый автоответчик"
        name = html.escape(draft.get("title") or "не указано")
        reply_text = draft.get("reply_text") or "не указано"
        steel_pause = draft.get("steel_pause_minutes", "не указано")
        repeat = html.escape(self.format_repeat_confirm_label(draft))
        day_mode = draft.get("day_mode_label") or "отключено"
        work_hours = draft.get("work_hours_label") or "отключено"
        if day_mode == "отключено":
            day_block = f"<b>Расписание по дням:</b> отключено"
        else:
            day_block = f"<b>Расписание по дням:</b>\n{day_mode}"
        return (
            f"{title}\n\n"
            f"<b>Название:</b> {name}\n"
            f"<b>Текст ответа:</b>\n{reply_text}\n\n"
            f"<b>Пауза перед ответом:</b> {steel_pause} мин.\n"
            f"<b>Повторные ответы:</b> {repeat}\n"
            f"{day_block}\n"
            f"<b>Рабочее время бота:</b> {html.escape(work_hours)}\n\n"
            "Все готово?"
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
                    [{"text": "Сценарий «Меня нет»", "callback_data": "wiz:template:away"}],
                    [{"text": "Сценарий «Буду через минуту»", "callback_data": "wiz:template:soon"}],
                    [{"text": "Свой сценарий", "callback_data": "wiz:template:custom"}],
                ]
            )
        elif step == "steel_pause":
            rows.append(
                [
                    {
                        "text": "По умолчанию",
                        "callback_data": "wiz:steel:default",
                    }
                ]
            )
        elif step == "repeat":
            rows.extend(
                [
                    [{"text": "Да", "callback_data": "wiz:repeat:yes"}],
                    [{"text": "Нет", "callback_data": "wiz:repeat:no"}],
                ]
            )
        elif step == "weekend_rules":
            rows.extend(
                [
                    [{"text": "Да", "callback_data": "wiz:weekend:yes"}],
                    [{"text": "Нет", "callback_data": "wiz:weekend:no"}],
                ]
            )
        elif step == "weekend_days":
            selected = set(draft.get("weekend_days") or [])
            rows.extend(self._weekday_toggle_rows(selected, "wiz:wday:"))
            rows.append([{"text": "Дальше", "callback_data": "wiz:next:holiday_dates"}])
        elif step == "holiday_dates":
            rows.extend(
                [
                    [{"text": "Не сейчас", "callback_data": "wiz:hol:skip"}],
                    [{"text": "Дальше", "callback_data": "wiz:next:active_day_mode"}],
                ]
            )
        elif step == "active_day_mode":
            rows.extend(
                [
                    [{"text": "Отвечать только в отмеченные дни", "callback_data": "wiz:daymode:weekends"}],
                    [{"text": "Отвечать только в остальные дни", "callback_data": "wiz:daymode:weekdays"}],
                    [{"text": "Всегда отвечать", "callback_data": "wiz:daymode:always"}],
                ]
            )
        elif step == "work_hours":
            rows.extend(
                [
                    [{"text": "Да", "callback_data": "wiz:work:yes"}],
                    [{"text": "Нет", "callback_data": "wiz:work:no"}],
                ]
            )
        elif step == "confirm":
            save_cb = "wiz:save:edit" if editing else "wiz:save:new"
            rows.extend(
                [
                    [{"text": "Сохранить", "callback_data": save_cb}],
                    [{"text": "Назад", "callback_data": "wiz:back"}],
                ]
            )
            return {"inline_keyboard": rows}

        rows.append([{"text": "Назад", "callback_data": "wiz:back"}])
        return {"inline_keyboard": rows}
