"""Все пользовательские тексты бота (кнопки, меню, подсказки, ошибки)."""

from __future__ import annotations

# --- Общие кнопки и подписи ---

BTN_BACK = "Назад"
BTN_YES = "Да"
BTN_NO = "Нет"
BTN_NEXT = "Дальше"
BTN_SAVE = "Сохранить"
BTN_START = "НАЧАТЬ"
BTN_ADD = "➕ Добавить"
BTN_DEFAULT = "По умолчанию"
BTN_NOT_NOW = "Не сейчас"
BTN_CHANGE_TIME = "Изменить время"

LABEL_YES = "Да"
LABEL_NO = "Нет"

PLACEHOLDER_NOT_SET = "не указано"
PLACEHOLDER_DISABLED = "отключено"
PLACEHOLDER_NOT_CONFIGURED = "не задано"
PLACEHOLDER_NOT_SELECTED = "не выбраны"
PLACEHOLDER_NOT_LISTED = "не указаны"
PLACEHOLDER_NOTHING_YET = "Пока ничего не указано."

UNIT_MINUTES = "мин."

# --- Главное меню ---

MAIN_GREETING_EMPTY = (
    "Привет. Это бот-автоответчик.\n"
    "Теперь телеграм позволяет ботам писать непосредственно в личных сообщениях.\n\n"
    "Подключите себе бота-автоответчик и не отвлекайтесь лишний раз.\n"
    "Вы можете настроить бота довольно гибко.\n"
    "Начнем?"
)

MAIN_GREETING = (
    "Привет.\n\n"
    "Здесь можно настроить автоответчики для чатов, где бот установлен менеджером "
    "через ваши настройки автоматизации чатов.\n"
    "Сначала создайте сценарий, затем включите его. После этого бот будет ждать вашу паузу и отвечать только по заданным условиям."
)

BTN_SCENARIO = "Сценарий"
BTN_NEW_SCENARIO = "Новый сценарий"
BTN_AUTORESPONDERS = "Автоответчики"
BTN_HOW_IT_WORKS = "Как это работает"
BTN_SETTINGS = "Настройки"
BTN_MY_ACCOUNT = "Мой аккаунт"

# --- Аккаунт и премиум ---

ACCOUNT_TITLE = "Мой аккаунт"
ACCOUNT_TIER_PREMIUM = "Тариф: Премиум (до {date})"
ACCOUNT_TIER_NAMED = "Тариф: {name} (до {date})"
ACCOUNT_TIER_PREMIUM_REMAINS = "Дальше премиум до {date}"
ACCOUNT_TIER_BASIC = "Тариф: Базовый"
PROMO_ALREADY = "Этот подарок уже активирован."
PROMO_CLOSED = "Эта ссылка сейчас не действует."
ACCOUNT_USAGE = "Автоответов в этом месяце: {used} / {limit}"
BTN_BUY_PREMIUM = "Купить премиум"
BTN_PURCHASE_HISTORY = "История покупок"
BUY_PREMIUM_TITLE = "Купить премиум"
BUY_PREMIUM_PAYMENT_NOTE = "Оплата Telegram Stars. Срок суммируется с текущим премиумом."
HELP_PREMIUM_TITLE = "⭐ Премиум ⭐"
HELP_PREMIUM_FIRST_REPLY = "Первый ответ в чате по-прежнему только ваш текст."
HELP_PREMIUM_BUY_NOTE = "Оформите премиум кнопкой «Купить премиум» ниже."
PAY_1D = "1 день — 1 ⭐"
PAY_14D = "2 недели — 99 ⭐"
PAY_30D = "1 месяц — 149 ⭐"
PAY_90D = "3 месяца — 299 ⭐"
PAY_365D = "1 год — 999 ⭐"
INVOICE_1D_TITLE = "Премиум 1 день"
INVOICE_1D_DESC = "Премиум на 1 день"
INVOICE_14D_TITLE = "Премиум 2 недели"
INVOICE_14D_DESC = "Премиум на 14 дней"
INVOICE_30D_TITLE = "Премиум 1 месяц"
INVOICE_30D_DESC = "Премиум на 30 дней"
INVOICE_90D_TITLE = "Премиум 3 месяца"
INVOICE_90D_DESC = "Премиум на 90 дней"
INVOICE_365D_TITLE = "Премиум 1 год"
INVOICE_365D_DESC = "Премиум на 365 дней"
PURCHASES_TITLE = "История покупок"
PURCHASES_EMPTY = "Покупок пока нет."
PURCHASES_HINT = "Выберите покупку в списке ниже."
PURCHASES_PAGE = "Заказов: {total}. Страница {page} из {pages}."
PURCHASE_BTN = "{date} · {stars} ⭐"
PURCHASE_DETAIL = "Покупка от {date}\n{stars} ⭐ · срок +{days} дн.\nПремиум активен до {premium_end}"
PAYMENT_SUCCESS = "Премиум активен до {date}. Спасибо за оплату!"
PREMIUM_PROMO_SCENARIOS = "Достигнут лимит сценариев"
PREMIUM_PROMO_SUBTITLE_SCENARIOS = "Приобретите премиум, чтобы снять ограничения."
PREMIUM_PROMO_REPLIES_HIT = (
    "Мы попытались отправить автоответ клиенту, но месячные лимиты в {limit} ответов "
    "уже были исчерпаны. Подключите премиум и не теряйте ни одного клиента!"
)
PREMIUM_PROMO_REPLIES_HIT_PREMIUM = (
    "Мы попытались отправить автоответ клиенту, но месячные лимиты в {limit} ответов "
    "уже были исчерпаны."
)
PREMIUM_PROMO_BASIC_LIMITS = (
    "В базовом режиме вам доступно {scenarios} сценариев и {replies} автоответов в месяц."
)
PREMIUM_PROMO_UPGRADE = (
    "Расширьте возможности до {scenarios} сценариев и {replies} автоответов в месяц с премиумом — "
    "и не теряйте ни одного клиента!"
)
PREMIUM_PROMO_PREMIUM_TIER_LIMITS = (
    "На премиуме доступно {scenarios} сценариев и {replies} автоответов в месяц — "
    "лимит на этот месяц исчерпан."
)
PREMIUM_PROMO_PREMIUM_BENEFIT = "В премиуме — без рекламы и без подписи в ответах."
BTN_MAIN_MENU = "Главное меню"

ADM_WELCOME = "Добро пожаловать, админ! Что угодно?"
BTN_ADM_LANGUAGE_LINKS = "Языковые ссылки"
BTN_ADM_STATS = "Статистика"
ADM_STATS_TITLE = "Статистика"
ADM_STATS_USERS = "Пользователей: {count}"
ADM_STATS_PREMIUM = "Активных премиумов: {count}"
ADM_STATS_REPLIES_MONTH = "Автосообщения ({month}): {count}"
ADM_STATS_REPLIES_PREV_MONTH = "Автосообщения ({month}): {count}"
ADM_STATS_PURCHASES_TOTAL = "Покупок всего: {count}"
ADM_STATS_PURCHASES_MONTH = "Покупок ({month}): {count}"
ADM_STATS_STARS_TOTAL = "Stars всего: {count}"
ADM_STATS_STARS_MONTH = "Stars ({month}): {count}"
ADM_STATS_SCENARIOS = "Сценарии: {total} (вкл. {enabled})"
ADM_STATS_CONNECTIONS = "Business-подключений: {count}"
ADM_STATS_ADS = "Реклама: активных {active}, отправок {sent}"
BTN_ADM_LIMITS = "Лимиты"
BTN_ADM_GIFT_PREMIUM = "Подарочные премиумы"
ADM_GIFT_TITLE = "Подарочные премиумы"
ADM_GIFT_PROMPT = (
    "Отправьте Telegram user_id пользователя (число).\n\n"
    "Если пользователя ещё нет в базе, он будет создан. "
    "Премиум будет активен до 2100 года."
)
ADM_GIFT_INVALID_ID = "Введите целое положительное число — Telegram user_id."
ADM_GIFT_GRANTED = (
    "Подарочный премиум выдан.\n"
    "user_id: {telegram_user_id}\n"
    "внутренний id: {user_id}\n"
    "премиум до: {premium_end}"
)
BTN_ADM_ADS = "Реклама"
ADM_ADS_TITLE = "Рекламные предложения"
ADM_ADS_EMPTY = "Пока нет рекламных предложений."
ADM_AD_LINE = "#{id} · {sent}/{target} · {langs}\n{preview}"
BTN_ADM_AD_ADD = "➕ Добавить рекламу"
ADM_AD_EDIT_TITLE = "Реклама #{id}"
ADM_AD_FIELD_TEXT = "Текст: {preview}"
ADM_AD_FIELD_SENT = "Отправлено {progress}"
ADM_AD_FIELD_ACTIVE = "Статус: {status}"
ADM_AD_TARGET_UNLIMITED = "безлимит"
ADM_AD_ACTIVE_ON = "включена"
ADM_AD_ACTIVE_OFF = "выключена"
BTN_ADM_AD_TOGGLE = "Вкл / выкл"
ADM_AD_FIELD_LANGS = "Языки (нажмите, чтобы переключить):"
ADM_AD_PROMPT_TEXT = "Отправьте текст рекламы (будет после разделителя в ответе):"
ADM_AD_PROMPT_TARGET = (
    "Введите целевое число отправлений (целое ≥ 0). "
    "0 или меньше — безлимит."
)
BTN_ADM_AD_SAVE = "Сохранить"
BTN_ADM_AD_DELETE = "Удалить"
BTN_ADM_AD_EDIT_TEXT = "Изменить текст"
BTN_ADM_AD_EDIT_TARGET = "Изменить лимит"
ADM_AD_SAVED = "Реклама сохранена."
ADM_AD_DELETED = "Реклама удалена."
ADM_AD_NEED_LANG = "Выберите хотя бы один язык."
ADM_AD_INVALID_TARGET = "Введите целое число (0 — безлимит)."
ADM_LIMITS_TITLE = "Лимиты тарифов"
ADM_LIMIT_LABEL_BASIC_SCENARIOS = "Базовый: сценарии"
ADM_LIMIT_LABEL_BASIC_REPLIES = "Базовый: автоответы/мес"
ADM_LIMIT_LABEL_PREMIUM_SCENARIOS = "Премиум: сценарии"
ADM_LIMIT_LABEL_PREMIUM_REPLIES = "Премиум: автоответы/мес"
ADM_LIMIT_EDIT_PROMPT = "Введите новое значение для «{label}» (целое число > 0):"
ADM_LIMIT_SAVED = "Сохранено: {label} = {value}"
ADM_LIMIT_INVALID = "Введите целое число больше 0."
BTN_ADM_PRODUCTS = "Тарифы премиум"
ADM_PRODUCTS_TITLE = "Тарифы премиума (меню «Купить премиум»)"
ADM_PRODUCTS_EMPTY = "Нет тарифов. Добавьте первый."
ADM_PRODUCT_LINE = "{marker} {label} · {days} дн. · {stars} ⭐"
BTN_ADM_PRODUCT_ADD = "➕ Добавить тариф"
ADM_PRODUCT_EDIT_TITLE = "Тариф #{id}"
ADM_PRODUCT_FIELD_ID = "Код: {id}"
ADM_PRODUCT_FIELD_LABEL = "Название ({locale}): {label}"
ADM_PRODUCT_FIELD_DAYS = "Срок: {days} дн."
ADM_PRODUCT_FIELD_STARS = "Цена: {stars} ⭐"
ADM_PRODUCT_FIELD_LANGS = "Названия на других языках подставляются при сохранении, если пустые."
ADM_PRODUCT_PROMPT_ID = "Введите код тарифа (латиница, цифры, _, -, до 32 символов):"
ADM_PRODUCT_PROMPT_LABEL = "Введите название кнопки для языка {locale}:"
ADM_PRODUCT_PROMPT_DAYS = "Введите срок в днях (целое ≥ 1):"
ADM_PRODUCT_PROMPT_STARS = "Введите цену в Stars (целое ≥ 1):"
BTN_ADM_PRODUCT_EDIT_LABEL = "Изменить название"
BTN_ADM_PRODUCT_EDIT_DAYS = "Изменить срок"
BTN_ADM_PRODUCT_EDIT_STARS = "Изменить цену"
BTN_ADM_PRODUCT_TOGGLE = "Вкл / выкл"
BTN_ADM_PRODUCT_DELETE = "Удалить тариф"
BTN_ADM_PRODUCT_SAVE = "Сохранить"
ADM_PRODUCT_SAVED = "Тариф сохранён."
ADM_PRODUCT_DELETED = "Тариф удалён."
ADM_PRODUCT_INVALID_ID = "Код занят или неверный формат."
ADM_PRODUCT_INVALID_DAYS = "Введите целое число дней от 1."
ADM_PRODUCT_INVALID_STARS = "Введите целое число Stars от 1."
ADM_PRODUCT_NEED_LABEL = "Укажите название кнопки."
INVOICE_PREMIUM_TITLE = "{label}"
INVOICE_PREMIUM_DESC = "Премиум на {days} дн."
PAY_LABEL_1D = "1 день"
PAY_LABEL_14D = "2 недели"
PAY_LABEL_30D = "1 месяц"
PAY_LABEL_90D = "3 месяца"
PAY_LABEL_365D = "1 год"
ERR_PAYMENT_INVALID = "Некорректный платёж."
ERR_PAYMENT_AMOUNT = "Сумма платежа не совпадает с тарифом."

# --- Настройки и язык ---

SETTINGS_MENU_TITLE = "Настройки"
SETTINGS_MENU_BODY = "Выберите раздел:"
BTN_SETTINGS_LANGUAGE = "🌐 Язык"
BTN_SETTINGS_TIMEZONE = "🕐 Часовой пояс"
BTN_SETTINGS_ABOUT = "ℹ️ О боте"

ABOUT_TITLE = "О боте"
ABOUT_BODY = (
    "Этот бот — личный проект для автоответов в чатах Telegram Business.\n\n"
    "По любым вопросам обращайтесь: {email}"
)
ABOUT_EMAIL_NOT_SET = "не указана"

TIMEZONE_NOT_SET = "не указан"
TIMEZONE_MENU_BODY = "Текущий часовой пояс: {current}\n\nВыберите смещение от UTC:"
TIMEZONE_GATE_BODY = (
    "Для настройки расписания по дням и часам укажите ваш часовой пояс.\n\n"
    "Текущий: {current}\n\n"
    "Выберите смещение от UTC:"
)

LANGUAGE_MENU_TITLE = "Язык"
LANGUAGE_NOT_SET = "не выбран"
LANGUAGE_MENU_BODY = "Текущий язык: {current}\n\nВыберите язык интерфейса:"
LANG_NAME_RU = "Русский"
LANG_NAME_EN = "English"
LANG_NAME_SP = "Español"

ADM_LINKS_TITLE = "Ссылки для входа по языкам"
ADM_ACCESS_DENIED = "Команда доступна только администраторам."

BTN_ADM_PROMOS = "Рекламные ссылки"
ADM_PROMOS_TITLE = "Рекламные ссылки"
ADM_PROMOS_HINT = "🟢 сейчас действует, 🟡 включена вне дат, 🔴 выключена."
ADM_PROMOS_EMPTY = "Пока нет ссылок. Создайте первую."
ADM_PROMO_LINE = "{marker} {keyword} · {tier} · {days} дн. · активаций {count}"
BTN_ADM_PROMO_ADD = "➕ Новая ссылка"
ADM_PROMO_PROMPT_KEYWORD = (
    "Ключевое слово для ссылки t.me/бот?start=слово\n"
    "Латиница, цифры, _ и -, до 64 символов.\n"
    "Не используйте ru, en, sp и слова с префиксом lan_.\n\n"
    "Сейчас: {value}"
)
ADM_PROMO_PROMPT_FROM = (
    "С какого дня ссылка работает?\n"
    "Календарь UTC+3.\n\n"
    "Сейчас: {value}"
)
ADM_PROMO_PROMPT_UNTIL = (
    "По какой день ссылка работает? Этот день включительно.\n"
    "Календарь UTC+3.\n\n"
    "Сейчас: {value}"
)
ADM_PROMO_PROMPT_NAME = (
    "Название тарифа, которое увидит пользователь. Например: Новогодний\n"
    "До 80 символов.\n\n"
    "Сейчас: {value}"
)
ADM_PROMO_PROMPT_DAYS = (
    "Сколько дней действует тариф со всеми возможностями премиума.\n\n"
    "Сейчас: {value}"
)
ADM_PROMO_PROMPT_GREETING = (
    "Поздравление. Его получит пользователь, который пришёл по ссылке в нужные дни.\n"
    "До 3500 символов.\n\n"
    "Сейчас: {value}"
)
ADM_PROMO_PROMPT_DATE = "Введите дату: ДД.ММ.ГГГГ"
BTN_ADM_PROMO_ALWAYS = "Всегда"
BTN_ADM_PROMO_YESTERDAY = "Вчера"
BTN_ADM_PROMO_TODAY = "Сегодня"
BTN_ADM_PROMO_TOMORROW = "Завтра"
BTN_ADM_PROMO_CUSTOM_DATE = "Указать дату"
BTN_ADM_PROMO_CUSTOM_DAYS = "Своё число"
ADM_PROMO_CARD_NEW = "Новая рекламная ссылка"
ADM_PROMO_CARD_TITLE = "Рекламная ссылка"
ADM_PROMO_FIELD_LINK = "Ссылка:\n{link}"
ADM_PROMO_FIELD_FROM = "С: {value}"
ADM_PROMO_FIELD_UNTIL = "По: {value}"
ADM_PROMO_FIELD_TIER = "Тариф: {name}"
ADM_PROMO_FIELD_DAYS = "Срок: {days} дн."
ADM_PROMO_FIELD_GREETING = "Текст: {preview}"
ADM_PROMO_FIELD_COUNT = "Активаций: {count}"
ADM_PROMO_FIELD_ACTIVE = "Статус: {status}"
ADM_PROMO_ALWAYS = "всегда"
BTN_ADM_PROMO_EDIT_KEYWORD = "Изменить слово"
BTN_ADM_PROMO_EDIT_FROM = "Изменить «с»"
BTN_ADM_PROMO_EDIT_UNTIL = "Изменить «по»"
BTN_ADM_PROMO_EDIT_NAME = "Изменить название"
BTN_ADM_PROMO_EDIT_DAYS = "Изменить срок"
BTN_ADM_PROMO_EDIT_GREETING = "Изменить текст"
BTN_ADM_PROMO_TOGGLE = "Вкл / выкл"
BTN_ADM_PROMO_SAVE = "Сохранить"
BTN_ADM_PROMO_DELETE = "Удалить"
ADM_PROMO_SAVED = "Ссылка сохранена."
ADM_PROMO_DELETED = "Ссылка удалена."
ADM_PROMO_INVALID_KEYWORD = "Нужно одно слово: латиница, цифры, _ или -. Не ru, en, sp и не lan_…"
ADM_PROMO_KEYWORD_TAKEN = "Такое слово уже занято."
ADM_PROMO_NEED_NAME = "Укажите название тарифа (до 80 символов)."
ADM_PROMO_NEED_GREETING = "Укажите поздравительный текст (до 3500 символов)."
ADM_PROMO_INVALID_DAYS = "Введите целое число дней от 1 до 3650."
ADM_PROMO_INVALID_DATE = "Дата не распознана. Формат: ДД.ММ.ГГГГ"
ADM_PROMO_BAD_RANGE = "Дата «с» позже даты «по»."
ADM_PROMO_ACTIVE_ON = "включена"
ADM_PROMO_ACTIVE_OFF = "выключена"

# --- Справка ---

HELP_MENU_TITLE = "Как это работает"
HELP_MENU_BODY = (
    "Здесь собраны короткие статьи по настройке автоответчика. "
    "Выберите тему ниже.\n\n"
    "Премиум даёт больше сценариев и автоответов в месяц, без рекламы и служебной подписи в ответах. "
    "Оформить можно кнопкой «Купить премиум» ниже."
)

BTN_HELP_BASICS = "Основы"
BTN_HELP_SETUP = "Как настроить бота"
BTN_HELP_PAUSE = "Пауза"
BTN_HELP_REPEAT = "Повторные ответы"
BTN_HELP_DAYS = "Настройка дней"
BTN_HELP_SHIFTS = "Временные смены"
BTN_HELP_MULTIPLE = "Множественные сценарии"
BTN_HELP_PREMIUM = "⭐ Премиум ⭐"
BTN_HELP_SIGNATURE = "Подпись бота"

HELP_BASICS = (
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

HELP_SETUP = (
    "<b>Как настроить бота</b>\n\n"
    "Для настройки бота сделайте следующее:\n\n"
    "1. Откройте настройки → мой аккаунт → автоматизация чатов.\n"
    "2. Выберите бота <b>@chibi_answering_bot</b>.\n"
    "3. Укажите переписки, где он должен действовать: все, конкретные или все кроме некоторых.\n"
    "4. Перейдите снизу в раздел разрешения.\n"
    "5. Кликните на управление сообщениями и убедитесь, что все галочки отмечены. "
    "<b>ОБЯЗАТЕЛЬНО</b> настройте допуски бота к сообщениям здесь <b>прежде</b>, чем нажать «Добавить». "
    "Из-за бага Telegram сейчас нельзя изменить эти уровни допуска после подключения. "
    "Если они выставлены неправильно, внизу нажмите «Удалить бота» и подключите заново.\n"
    "6. Нажмите «Добавить» наверху.\n"
    "7. Закройте окошко автоматизации.\n"
    "8. Проверьте, что всё правильно настроено в одном из чатов. В чате, которым бот управляет, "
    "сверху есть пометка об этом и надпись «Бот управляет этим чатом». "
    "Если написано «бот имеет доступ к этому чату», значит разрешения не настроены. "
    "Перейдите в настройки, удалите бота и начните сначала. "
    "Если ничего не написано, пройдитесь по всем шагам ещё раз.\n\n"
    "<i>Примечание: если вы не хотите, чтобы бот ответил пользователю, нажмите в чате кнопку СТОП. "
    "Пока бот активен, он будет отвечать, если только вы не ответите сами.</i>"
)

HELP_PAUSE = (
    "Пауза\n\n"
    "Пауза перед ответом показывает, сколько бот ждет после последнего сообщения клиента.\n\n"
    "Пример:\n"
    "- пауза 5 минут;\n"
    "- клиент написал в 10:00;\n"
    "- если новых сообщений не было и вы не ответили сами, бот ответит после 10:05.\n\n"
    "Если клиент пишет повторно до ответа, таймер начинается заново."
)

HELP_REPEAT = (
    "Повторные ответы\n\n"
    "Здесь вы решаете, может ли бот отвечать в одной и той же переписке больше одного раза.\n\n"
    "Варианты:\n"
    "- нет — только один ответ за переписку;\n"
    "- да, сразу — бот может ответить снова при следующем подходящем случае;\n"
    "- да, через время — например, через 6 часов.\n\n"
    "Это удобно, если вы не хотите слишком частых автоответов в одном чате."
)

HELP_DAYS = (
    "Настройка дней\n\n"
    "Можно включить расписание по дням и выбрать, когда сценарий работает.\n\n"
    "Варианты:\n"
    "- отвечать только в отмеченные дни;\n"
    "- не отвечать в отмеченные дни;\n"
    "- не ограничивать по дням.\n\n"
    "Можно отметить дни недели и добавить отдельные даты в формате ДД.ММ.\n\n"
    "{schedule_day_note}"
)

HELP_SHIFTS = (
    "Временные смены\n\n"
    "Рабочее время бота ограничивает часы, когда сценарий вообще может сработать.\n\n"
    "Примеры:\n"
    "- 9:00-18:00 — обычная дневная смена;\n"
    "- 21:00-8:00 — ночная смена через полночь.\n\n"
    "{work_hours_note}"
)

HELP_MULTIPLE = (
    "Множественные сценарии\n\n"
    "Вы можете создать много сценариев с разными текстами и настройками.\n\n"
    "Например:\n"
    "- один сценарий для выходных;\n"
    "- второй для ночной смены;\n"
    "- третий с другим текстом и другой паузой.\n\n"
    "Но одновременно включен может быть только один сценарий, чтобы правила не конфликтовали."
)

HELP_SIGNATURE = (
    "<b>Подпись бота</b>\n\n"
    "Иногда в конце автоответа (после линии <code>-----------</code>) может появляться "
    "короткая служебная подпись — одна строка от бота.\n\n"
    "Это не часть вашего текста сценария: клиент видит сначала ваш ответ, затем разделитель, "
    "затем подпись.\n\n"
    "<b>Первый</b> автоматический ответ в переписке всегда отправляется <b>без</b> подписи — "
    "только ваш текст.\n\n"
    "В премиум-аккаунте подпись в ответах не добавляется."
)


# --- Список автоответчиков ---

AUTO_LIST_TITLE = "Автоответчики"
AUTO_LIST_EMPTY = (
    "У вас пока нет сценариев. Создайте первый и включите его, чтобы бот начал отвечать в чатах с автоматизацией."
)
AUTO_LIST_BODY = (
    "Нажмите на сценарий, чтобы открыть карточку и поменять параметры.\n"
    "Зеленый индикатор показывает включенный сценарий."
)

# --- Карточка сценария ---

SCENARIO_ENABLED = "🟢 Включен"
SCENARIO_DISABLED = "🔴 Выключен"

FIELD_REPLY_TEXT = "Текст ответа:"
FIELD_STEEL_PAUSE = "Пауза перед ответом:"
FIELD_REPEAT = "Повторные ответы:"
FIELD_DAY_SCHEDULE = "Расписание по дням:"
FIELD_WORK_HOURS = "Рабочее время бота:"

BTN_EDIT_TITLE = "Название"
BTN_EDIT_REPLY_TEXT = "Текст ответа"
BTN_EDIT_STEEL_PAUSE = "Пауза перед ответом"
BTN_EDIT_REPEAT = "Повторные ответы"
BTN_EDIT_DAY_SCHEDULE = "Расписание по дням"
BTN_EDIT_WORK_HOURS = "Рабочее время"
BTN_DELETE = "Удалить"

REPEAT_ONCE_PER_CHAT = "только один раз за переписку"
REPEAT_ALLOWED_NO_HOT = "разрешено, сразу"
REPEAT_ALLOWED_AFTER = "разрешено, повторно не раньше чем через {time}"

CONFIRM_REPEAT_NO = "нет"
CONFIRM_REPEAT_YES_NOW = "да, сразу"
CONFIRM_REPEAT_YES_AFTER = "да, {delay}"

WORK_HOURS_UNLIMITED = "без ограничения по времени"
DAY_SCHEDULE_ANY_DAY = "Пока игнорируем и отвечаем в любой день."
DAY_SCHEDULE_IF_THESE_DAYS = "Если отвечать в эти дни, то:"
DAY_SCHEDULE_MARKED_DAYS = "<b>Отмеченные дни:</b> {days}"
DAY_SCHEDULE_EXTRA_DATES = "<b>Доп. даты:</b> {dates}"
DAY_SCHEDULE_REPLY_IN_DAYS = "<i>Отвечаем в эти дни</i>"
DAY_SCHEDULE_SKIP_IN_DAYS = "<i>НЕ отвечаем в эти дни</i>"

# --- Удаление ---

DELETE_CONFIRM = "Удалить автоответчик «{title}»?"
BTN_DELETE_YES = "Да, удалить"
BTN_DELETE_NO = "Нет, назад"

# --- Расписание по дням (меню) ---

WEEKEND_MENU_TITLE = "Расписание по дням"
WEEKEND_MENU_INTRO = (
    "Здесь настраиваете, в какие дни недели бот может срабатывать по этому сценарию. "
    "Например, отметьте субботу и воскресенье, если бот должен отвечать только когда у вас выходные."
)
WEEKEND_RULES_INDICATOR = "Индикатор правил: {indicator}"
WEEKEND_MARKED_DAYS = "Отмеченные дни: {days}"
WEEKEND_EXTRA_DATES = "Дополнительные даты: {dates}"
WEEKEND_REPLY_MODE = "Режим ответа: {mode}"

DAY_MODE_ALWAYS = "Всегда отвечать"
DAY_MODE_WEEKDAYS = "Отвечать только в остальные дни"
DAY_MODE_WEEKENDS = "Отвечать только в отмеченные дни"

BTN_ENABLE_DAY_SCHEDULE = "Включить расписание по дням"
BTN_EXTRA_DATES = "Доп. даты"
BTN_MARKED_DAYS = "Отмеченные дни"
BTN_OTHER_DAYS = "Остальные дни"

# --- Рабочее время (меню) ---

WORK_MENU_TITLE = "Рабочее время"
WORK_MENU_INTRO = "Этот параметр ограничивает часы, в которые бот вообще может сработать."
WORK_LIMIT_INDICATOR = "Индикатор ограничения: {indicator}"
WORK_HOURS_VALUE = "Рабочее время бота: {hours}"
BTN_LIMIT_BY_TIME = "Ограничить по времени"

# --- Мастер ---

WIZARD_TITLE_NEW = "Новый автоответчик"
WIZARD_TITLE_EDIT = "Редактирование автоответчика"

WIZARD_STEP_TITLE = "Шаг 1. Введите название сценария."
WIZARD_REPLY_TEXT_PROMPT = "Отправьте текст, которым бот должен отвечать."
WIZARD_REPLY_TEXT_STEP = "Шаг 2. Отправьте текст, которым бот должен отвечать."
WIZARD_IMAGES_NOT_SUPPORTED = "Картинки пока не поддерживаются."
WIZARD_REPLY_TEXT_FIRST_EXAMPLES = (
    "Например:\n"
    "<i>Я отвечу через минуту. Что у вас за вопрос?</i>\n"
    "или же:\n"
    "<i>Добрый день! Прошу писать в мои рабочие часы - по будням с 9:00 до 18:00.</i>\n\n"
    "Обратите внимание, что вы можете настроить автоответчик довольно гибко — "
    "например, чтобы он работал только в ваши выходные или после смены."
)

WIZARD_TEMPLATE_STEP = "Шаг 3. Выберите заготовку."
WIZARD_TEMPLATE_AWAY_TITLE = "Сценарий «Меня нет»"
WIZARD_TEMPLATE_AWAY_TEXT = "«Прошу беспокоить только в рабочее время - по вторникам с 4:00 до 4:15»"
WIZARD_TEMPLATE_SOON_TITLE = "Сценарий «Буду через минуту»"
WIZARD_TEMPLATE_SOON_TEXT = "«Да, конечно вы нам нужны дорогой клиент, я мою руки, умоляю не ищите другие варианты, яужетут»"
WIZARD_TEMPLATE_CUSTOM_TITLE = "Свой сценарий"
WIZARD_TEMPLATE_CUSTOM_TEXT = "Полная настройка всех параметров вручную."

BTN_TEMPLATE_AWAY = "Сценарий «Меня нет»"
BTN_TEMPLATE_SOON = "Сценарий «Буду через минуту»"
BTN_TEMPLATE_CUSTOM = "Свой сценарий"

WIZARD_STEEL_PAUSE_QUESTION = (
    "Через сколько минут бот должен ответить, если владелец молчит?\n"
    "Если клиент пишет повторно до ответа, таймер начнется заново."
)
WIZARD_STEEL_PAUSE_DEFAULT = "<i>По умолчанию: {minutes} минуты</i>"

WIZARD_REPEAT_QUESTION = "Можно ли боту отвечать повторно в одной переписке?"
WIZARD_HOT_PAUSE_QUESTION = (
    "Через сколько времени можно отвечать повторно?\n"
    "Введите время в формате чч:мм. Можно указывать до 100 часов."
)

WIZARD_WEEKEND_RULES_QUESTION = (
    "Нужно ли ограничивать сценарий по дням недели?\n"
    "Например, бот может отвечать только когда у вас выходные."
)
WIZARD_WEEKEND_DAYS_QUESTION = (
    "Отметьте дни, когда бот должен работать по этому сценарию.\n"
    "Кнопки можно переключать сколько угодно. Когда закончите, нажмите «Дальше»."
)
WIZARD_HOLIDAY_DATES_QUESTION = (
    "Отправьте дополнительные даты в формате ДД.ММ, по одной в строке.\n"
    "Это можно будет изменить позже."
)
WIZARD_HOLIDAY_DATES_CURRENT = "Сейчас:\n{current}"
WIZARD_ACTIVE_DAY_MODE_QUESTION = (
    "Когда этот сценарий должен отвечать?\n\n"
    "В отмеченные дни или наоборот, во все остальные дни кроме отмеченных?"
)
WIZARD_WORK_HOURS_QUESTION = "Нужно ли ограничить сценарий по рабочему времени бота?"
WIZARD_WORK_TIME_RANGE_QUESTION = (
    "Введите интервал рабочего времени бота в формате чч:мм-чч:мм, например 9:00-20:00 или 21:00-8:00."
)

BTN_DAYMODE_WEEKENDS = "Отвечать только в отмеченные дни"
BTN_DAYMODE_WEEKDAYS = "Отвечать только в остальные дни"
BTN_DAYMODE_ALWAYS = "Всегда отвечать"

CONFIRM_FIELD_NAME = "Название:"
CONFIRM_FIELD_REPLY = "Текст ответа:"
CONFIRM_FIELD_STEEL_PAUSE = "Пауза перед ответом:"
CONFIRM_FIELD_REPEAT = "Повторные ответы:"
CONFIRM_FIELD_DAY_SCHEDULE = "Расписание по дням:"
CONFIRM_FIELD_WORK_HOURS = "Рабочее время бота:"
CONFIRM_DAY_SCHEDULE_DISABLED = "<b>Расписание по дням:</b> отключено"
CONFIRM_DAY_SCHEDULE_ENABLED = "<b>Расписание по дням:</b>\n{details}"
CONFIRM_READY = "Все готово?"

# --- Подсказки расписания ---

SCHEDULE_DAY_NOTE_SHORT = "День недели — по календарной дате в момент сообщения и отправки ответа."

SCHEDULE_DAY_NOTE = (
    f"{SCHEDULE_DAY_NOTE_SHORT} "
    "Если рабочее время бота через полночь (19:00–08:00), до конца утренней части рабочего времени бота "
    "сохраняется день, с которого оно началось: вторник 22:00 и среда 07:00 считаются одним вторником."
)

WORK_HOURS_NOTE = (
    "Если конец раньше начала (например 19:00–08:00), рабочее время бота идёт через полночь до утра. "
    "В этой утренней части расписание по дням не переключается на новый календарный день."
)

# --- Дни недели ---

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

# --- Сообщения бота (bot_service) ---

WIZARD_INPUT_ACK = "Спасибо за ответ!"
WIZARD_PRESS_BUTTON = "Пожалуйста, нажмите на кнопку"

FIRST_SCENARIO_TITLE = "😊"
FIRST_SCENARIO_DONE = (
    "Отлично! Вы создали первый сценарий.\n\n"
    "Теперь нужно настроить бота для работы в чате — пошаговая инструкция в разделе «Как это работает»."
)

ERR_TIME_FORMAT = "Введите время в формате чч:мм."
ERR_TIME_INVALID = "Время указано некорректно."
ERR_WORK_HOURS_HOUR_RANGE = "Для рабочего времени используйте часы от 00 до 23."
ERR_WORK_TIME_RANGE_FORMAT = "Введите интервал в формате чч:мм-чч:мм, например 9:00-20:00."
ERR_HOLIDAY_DATE_FORMAT = "Дополнительные даты вводятся в формате ДД.ММ, по одной дате в строке."
ERR_SCENARIO_NOT_FOUND = "Сценарий не найден."
ERR_SCENARIO_SAVE_FAILED = "Не удалось сохранить сценарий: {error}"

# --- Валидация (scenario_manager) ---

ERR_TITLE_EMPTY = "Название сценария не может быть пустым."
ERR_TITLE_TOO_LONG = "Название слишком длинное (макс. {max_len})."
ERR_REPLY_EMPTY = "Текст автоответа не может быть пустым."
ERR_REPLY_TOO_LONG = "Текст автоответа слишком длинный (макс. {max_len})."
ERR_STEEL_PAUSE_RANGE = "Пауза ожидания должна быть от 1 до {max_minutes} минут."
ERR_HOT_PAUSE_RANGE = "Пауза перед повторным ответом должна быть от 0 до {max_minutes} минут."
ERR_DAY_MODE_INVALID = "Некорректный режим дней."
ERR_WORK_HOURS_REQUIRED = "Для ограничения по времени укажите рабочее время бота (начало и конец)."
ERR_SCENARIO_LIMIT = "Достигнут лимит сценариев ({limit})."


def delay_phrase(minutes: int) -> str:
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"через {hours} ч. {mins} мин."
    if hours:
        hour_word = "час" if hours == 1 else "часа" if 2 <= hours <= 4 else "часов"
        return f"через {hours} {hour_word}"
    minute_word = "минуту" if mins == 1 else "минуты" if 2 <= mins <= 4 else "минут"
    return f"через {mins} {minute_word}"


def help_days_text() -> str:
    return HELP_DAYS.format(schedule_day_note=SCHEDULE_DAY_NOTE)


def help_shifts_text() -> str:
    return HELP_SHIFTS.format(work_hours_note=WORK_HOURS_NOTE)
