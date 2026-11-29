"""All user-facing bot texts (buttons, menus, hints, errors)."""

from __future__ import annotations

# --- Common buttons and labels ---

BTN_BACK = "Back"
BTN_YES = "Yes"
BTN_NO = "No"
BTN_NEXT = "Next"
BTN_SAVE = "Save"
BTN_START = "START"
BTN_ADD = "➕ Add"
BTN_DEFAULT = "Default"
BTN_NOT_NOW = "Not now"
BTN_CHANGE_TIME = "Change time"

LABEL_YES = "Yes"
LABEL_NO = "No"

PLACEHOLDER_NOT_SET = "not set"
PLACEHOLDER_DISABLED = "disabled"
PLACEHOLDER_NOT_CONFIGURED = "not configured"
PLACEHOLDER_NOT_SELECTED = "not selected"
PLACEHOLDER_NOT_LISTED = "not listed"
PLACEHOLDER_NOTHING_YET = "Nothing specified yet."

UNIT_MINUTES = "min."

# --- Main menu ---

MAIN_GREETING_EMPTY = (
    "Hi. This is an auto-reply bot.\n"
    "Telegram now lets bots message you directly in private chats.\n\n"
    "Connect this auto-reply bot and avoid unnecessary distractions.\n"
    "You can configure it quite flexibly.\n"
    "Shall we begin?"
)

MAIN_GREETING = (
    "Hi.\n\n"
    "Here you can set up auto-replies for chats where the bot is added as a manager "
    "via your chat automation settings.\n"
    "First create a scenario, then turn it on. After that the bot will wait for your pause and reply only when the conditions you set are met."
)

BTN_SCENARIO = "Scenario"
BTN_NEW_SCENARIO = "New scenario"
BTN_AUTORESPONDERS = "Auto-replies"
BTN_HOW_IT_WORKS = "How it works"
BTN_SETTINGS = "Settings"
BTN_MY_ACCOUNT = "My account"

# --- Account and premium ---

ACCOUNT_TITLE = "My account"
ACCOUNT_TIER_PREMIUM = "Plan: Premium (until {date})"
ACCOUNT_TIER_NAMED = "Plan: {name} (until {date})"
ACCOUNT_TIER_PREMIUM_REMAINS = "Premium continues until {date}"
ACCOUNT_TIER_BASIC = "Plan: Basic"
PROMO_ALREADY = "This gift is already activated."
PROMO_CLOSED = "This link is not active right now."
ACCOUNT_USAGE = "Auto-replies this month: {used} / {limit}"
BTN_BUY_PREMIUM = "Buy premium"
BTN_PURCHASE_HISTORY = "Purchase history"
BUY_PREMIUM_TITLE = "Buy premium"
BUY_PREMIUM_PAYMENT_NOTE = "Pay with Telegram Stars. Time stacks on your current premium."
HELP_PREMIUM_TITLE = "⭐ Premium ⭐"
HELP_PREMIUM_FIRST_REPLY = "The first reply in a chat is still only your text."
HELP_PREMIUM_BUY_NOTE = "Tap «Buy premium» below."
PAY_1D = "1 day — 1 ⭐"
PAY_14D = "2 weeks — 99 ⭐"
PAY_30D = "1 month — 149 ⭐"
PAY_90D = "3 months — 299 ⭐"
PAY_365D = "1 year — 999 ⭐"
INVOICE_1D_TITLE = "Premium 1 day"
INVOICE_1D_DESC = "Premium for 1 day"
INVOICE_14D_TITLE = "Premium 2 weeks"
INVOICE_14D_DESC = "Premium for 14 days"
INVOICE_30D_TITLE = "Premium 1 month"
INVOICE_30D_DESC = "Premium for 30 days"
INVOICE_90D_TITLE = "Premium 3 months"
INVOICE_90D_DESC = "Premium for 90 days"
INVOICE_365D_TITLE = "Premium 1 year"
INVOICE_365D_DESC = "Premium for 365 days"
PURCHASES_TITLE = "Purchase history"
PURCHASES_EMPTY = "No purchases yet."
PURCHASES_HINT = "Pick a purchase from the list below."
PURCHASES_PAGE = "Orders: {total}. Page {page} of {pages}."
PURCHASE_BTN = "{date} · {stars} ⭐"
PURCHASE_DETAIL = "Purchase on {date}\n{stars} ⭐ · +{days} days\nPremium until {premium_end}"
PAYMENT_SUCCESS = "Premium active until {date}. Thank you!"
PREMIUM_PROMO_SCENARIOS = "Scenario limit reached"
PREMIUM_PROMO_SUBTITLE_SCENARIOS = "Get premium to lift the restrictions."
PREMIUM_PROMO_REPLIES_HIT = (
    "We tried to send an auto-reply to your customer, but the monthly limit of {limit} replies "
    "was already used up. Get Premium and don't miss a single customer!"
)
PREMIUM_PROMO_REPLIES_HIT_PREMIUM = (
    "We tried to send an auto-reply to your customer, but the monthly limit of {limit} replies "
    "was already used up."
)
PREMIUM_PROMO_BASIC_LIMITS = (
    "In basic mode you can use up to {scenarios} scenarios and {replies} auto-replies per month."
)
PREMIUM_PROMO_UPGRADE = (
    "Upgrade to {scenarios} scenarios and {replies} auto-replies per month with Premium — "
    "and don't miss a single customer!"
)
PREMIUM_PROMO_PREMIUM_TIER_LIMITS = (
    "On Premium you get up to {scenarios} scenarios and {replies} auto-replies per month — "
    "this month's limit is used up."
)
PREMIUM_PROMO_PREMIUM_BENEFIT = "Premium removes ads and the signature from replies."
BTN_MAIN_MENU = "Main menu"

ADM_WELCOME = "Welcome, admin! Anything you need?"
BTN_ADM_LANGUAGE_LINKS = "Language links"
BTN_ADM_STATS = "Statistics"
ADM_STATS_TITLE = "Statistics"
ADM_STATS_USERS = "Users: {count}"
ADM_STATS_PREMIUM = "Active premiums: {count}"
ADM_STATS_REPLIES_MONTH = "Auto-replies ({month}): {count}"
ADM_STATS_REPLIES_PREV_MONTH = "Auto-replies ({month}): {count}"
ADM_STATS_PURCHASES_TOTAL = "Purchases total: {count}"
ADM_STATS_PURCHASES_MONTH = "Purchases ({month}): {count}"
ADM_STATS_STARS_TOTAL = "Stars total: {count}"
ADM_STATS_STARS_MONTH = "Stars ({month}): {count}"
ADM_STATS_SCENARIOS = "Scenarios: {total} (enabled {enabled})"
ADM_STATS_CONNECTIONS = "Business connections: {count}"
ADM_STATS_ADS = "Ads: active {active}, sent {sent}"
BTN_ADM_LIMITS = "Limits"
BTN_ADM_GIFT_PREMIUM = "Gift premium"
ADM_GIFT_TITLE = "Gift premium"
ADM_GIFT_PROMPT = (
    "Send the user's Telegram user_id (a number).\n\n"
    "If the user is not in the database yet, they will be created. "
    "Premium will be active until the year 2100."
)
ADM_GIFT_INVALID_ID = "Enter a positive integer — Telegram user_id."
ADM_GIFT_GRANTED = (
    "Gift premium granted.\n"
    "user_id: {telegram_user_id}\n"
    "internal id: {user_id}\n"
    "premium until: {premium_end}"
)
BTN_ADM_ADS = "Ads"
ADM_ADS_TITLE = "Ad campaigns"
ADM_ADS_EMPTY = "No ad campaigns yet."
ADM_AD_LINE = "#{id} · {sent}/{target} · {langs}\n{preview}"
BTN_ADM_AD_ADD = "➕ Add ad"
ADM_AD_EDIT_TITLE = "Ad #{id}"
ADM_AD_FIELD_TEXT = "Text: {preview}"
ADM_AD_FIELD_SENT = "Sent {progress}"
ADM_AD_FIELD_ACTIVE = "Status: {status}"
ADM_AD_TARGET_UNLIMITED = "unlimited"
ADM_AD_ACTIVE_ON = "enabled"
ADM_AD_ACTIVE_OFF = "disabled"
BTN_ADM_AD_TOGGLE = "On / off"
ADM_AD_FIELD_LANGS = "Languages (tap to toggle):"
ADM_AD_PROMPT_TEXT = "Send the ad text (shown after the separator in replies):"
ADM_AD_PROMPT_TARGET = (
    "Enter target number of sends (integer ≥ 0). "
    "0 or less means unlimited."
)
BTN_ADM_AD_SAVE = "Save"
BTN_ADM_AD_DELETE = "Delete"
BTN_ADM_AD_EDIT_TEXT = "Edit text"
BTN_ADM_AD_EDIT_TARGET = "Edit target"
ADM_AD_SAVED = "Ad saved."
ADM_AD_DELETED = "Ad deleted."
ADM_AD_NEED_LANG = "Select at least one language."
ADM_AD_INVALID_TARGET = "Enter an integer (0 = unlimited)."
ADM_LIMITS_TITLE = "Plan limits"
ADM_LIMIT_LABEL_BASIC_SCENARIOS = "Basic: scenarios"
ADM_LIMIT_LABEL_BASIC_REPLIES = "Basic: replies/month"
ADM_LIMIT_LABEL_PREMIUM_SCENARIOS = "Premium: scenarios"
ADM_LIMIT_LABEL_PREMIUM_REPLIES = "Premium: replies/month"
ADM_LIMIT_EDIT_PROMPT = "Enter a new value for «{label}» (integer > 0):"
ADM_LIMIT_SAVED = "Saved: {label} = {value}"
ADM_LIMIT_INVALID = "Enter an integer greater than 0."
BTN_ADM_PRODUCTS = "Premium plans"
ADM_PRODUCTS_TITLE = "Premium plans (Buy premium menu)"
ADM_PRODUCTS_EMPTY = "No plans yet. Add the first one."
ADM_PRODUCT_LINE = "{marker} {label} · {days} d · {stars} ⭐"
BTN_ADM_PRODUCT_ADD = "➕ Add plan"
ADM_PRODUCT_EDIT_TITLE = "Plan #{id}"
ADM_PRODUCT_FIELD_ID = "Code: {id}"
ADM_PRODUCT_FIELD_LABEL = "Label ({locale}): {label}"
ADM_PRODUCT_FIELD_DAYS = "Duration: {days} days"
ADM_PRODUCT_FIELD_STARS = "Price: {stars} ⭐"
ADM_PRODUCT_FIELD_LANGS = "Other languages are filled on save if empty."
ADM_PRODUCT_PROMPT_ID = "Enter plan code (latin letters, digits, _, -, up to 32 chars):"
ADM_PRODUCT_PROMPT_LABEL = "Enter button label for {locale}:"
ADM_PRODUCT_PROMPT_DAYS = "Enter duration in days (integer ≥ 1):"
ADM_PRODUCT_PROMPT_STARS = "Enter price in Stars (integer ≥ 1):"
BTN_ADM_PRODUCT_EDIT_LABEL = "Edit label"
BTN_ADM_PRODUCT_EDIT_DAYS = "Edit duration"
BTN_ADM_PRODUCT_EDIT_STARS = "Edit price"
BTN_ADM_PRODUCT_TOGGLE = "On / off"
BTN_ADM_PRODUCT_DELETE = "Delete plan"
BTN_ADM_PRODUCT_SAVE = "Save"
ADM_PRODUCT_SAVED = "Plan saved."
ADM_PRODUCT_DELETED = "Plan deleted."
ADM_PRODUCT_INVALID_ID = "Code taken or invalid format."
ADM_PRODUCT_INVALID_DAYS = "Enter days as an integer ≥ 1."
ADM_PRODUCT_INVALID_STARS = "Enter Stars as an integer ≥ 1."
ADM_PRODUCT_NEED_LABEL = "Enter a button label."
INVOICE_PREMIUM_TITLE = "{label}"
INVOICE_PREMIUM_DESC = "Premium for {days} days"
PAY_LABEL_1D = "1 day"
PAY_LABEL_14D = "2 weeks"
PAY_LABEL_30D = "1 month"
PAY_LABEL_90D = "3 months"
PAY_LABEL_365D = "1 year"
ERR_PAYMENT_INVALID = "Invalid payment."
ERR_PAYMENT_AMOUNT = "Payment amount does not match the plan."

# --- Settings and language ---

SETTINGS_MENU_TITLE = "Settings"
SETTINGS_MENU_BODY = "Choose a section:"
BTN_SETTINGS_LANGUAGE = "🌐 Language"
BTN_SETTINGS_TIMEZONE = "🕐 Time zone"
BTN_SETTINGS_ABOUT = "ℹ️ About the bot"

ABOUT_TITLE = "About the bot"
ABOUT_BODY = (
    "This bot is a personal project for auto-replies in Telegram Business chats.\n\n"
    "For any questions, contact: {email}"
)
ABOUT_EMAIL_NOT_SET = "not configured"

TIMEZONE_NOT_SET = "not set"
TIMEZONE_MENU_BODY = "Current time zone: {current}\n\nChoose a UTC offset:"
TIMEZONE_GATE_BODY = (
    "To configure day and hour schedules, set your time zone.\n\n"
    "Current: {current}\n\n"
    "Choose a UTC offset:"
)

LANGUAGE_MENU_TITLE = "Language"
LANGUAGE_NOT_SET = "not selected"
LANGUAGE_MENU_BODY = "Current language: {current}\n\nChoose interface language:"
LANG_NAME_RU = "Русский"
LANG_NAME_EN = "English"
LANG_NAME_SP = "Español"

ADM_LINKS_TITLE = "Sign-in links by language"
ADM_ACCESS_DENIED = "This command is available to administrators only."

BTN_ADM_PROMOS = "Promo links"
ADM_PROMOS_TITLE = "Promo links"
ADM_PROMOS_HINT = "🟢 open now, 🟡 on but outside the dates, 🔴 off."
ADM_PROMOS_EMPTY = "No links yet. Create the first one."
ADM_PROMO_LINE = "{marker} {keyword} · {tier} · {days} d · activations {count}"
BTN_ADM_PROMO_ADD = "➕ New link"
ADM_PROMO_PROMPT_KEYWORD = (
    "Keyword for a link t.me/bot?start=keyword\n"
    "Latin letters, digits, _ and -, up to 64 characters.\n"
    "Do not use ru, en, sp or a lan_ prefix.\n\n"
    "Now: {value}"
)
ADM_PROMO_PROMPT_FROM = (
    "From which day does the link work?\n"
    "Calendar is UTC+3.\n\n"
    "Now: {value}"
)
ADM_PROMO_PROMPT_UNTIL = (
    "Through which day does the link work? That day is included.\n"
    "Calendar is UTC+3.\n\n"
    "Now: {value}"
)
ADM_PROMO_PROMPT_NAME = (
    "Plan name the user will see. For example: New Year\n"
    "Up to 80 characters.\n\n"
    "Now: {value}"
)
ADM_PROMO_PROMPT_DAYS = (
    "How many days the plan lasts, with every premium capability.\n\n"
    "Now: {value}"
)
ADM_PROMO_PROMPT_GREETING = (
    "Greeting. The user who opens the bot from this link on a valid day will receive it.\n"
    "Up to 3500 characters.\n\n"
    "Now: {value}"
)
ADM_PROMO_PROMPT_DATE = "Enter a date: DD.MM.YYYY"
BTN_ADM_PROMO_ALWAYS = "Always"
BTN_ADM_PROMO_YESTERDAY = "Yesterday"
BTN_ADM_PROMO_TODAY = "Today"
BTN_ADM_PROMO_TOMORROW = "Tomorrow"
BTN_ADM_PROMO_CUSTOM_DATE = "Enter a date"
BTN_ADM_PROMO_CUSTOM_DAYS = "Custom number"
ADM_PROMO_CARD_NEW = "New promo link"
ADM_PROMO_CARD_TITLE = "Promo link"
ADM_PROMO_FIELD_LINK = "Link:\n{link}"
ADM_PROMO_FIELD_FROM = "From: {value}"
ADM_PROMO_FIELD_UNTIL = "Through: {value}"
ADM_PROMO_FIELD_TIER = "Plan: {name}"
ADM_PROMO_FIELD_DAYS = "Duration: {days} days"
ADM_PROMO_FIELD_GREETING = "Text: {preview}"
ADM_PROMO_FIELD_COUNT = "Activations: {count}"
ADM_PROMO_FIELD_ACTIVE = "Status: {status}"
ADM_PROMO_ALWAYS = "always"
BTN_ADM_PROMO_EDIT_KEYWORD = "Edit keyword"
BTN_ADM_PROMO_EDIT_FROM = "Edit start"
BTN_ADM_PROMO_EDIT_UNTIL = "Edit end"
BTN_ADM_PROMO_EDIT_NAME = "Edit name"
BTN_ADM_PROMO_EDIT_DAYS = "Edit duration"
BTN_ADM_PROMO_EDIT_GREETING = "Edit text"
BTN_ADM_PROMO_TOGGLE = "On / off"
BTN_ADM_PROMO_SAVE = "Save"
BTN_ADM_PROMO_DELETE = "Delete"
ADM_PROMO_SAVED = "Link saved."
ADM_PROMO_DELETED = "Link deleted."
ADM_PROMO_INVALID_KEYWORD = "Use one word: latin letters, digits, _ or -. Not ru, en, sp, and not lan_…"
ADM_PROMO_KEYWORD_TAKEN = "This keyword is already used."
ADM_PROMO_NEED_NAME = "Enter a plan name (up to 80 characters)."
ADM_PROMO_NEED_GREETING = "Enter a greeting (up to 3500 characters)."
ADM_PROMO_INVALID_DAYS = "Enter a whole number of days from 1 to 3650."
ADM_PROMO_INVALID_DATE = "Could not read the date. Format: DD.MM.YYYY"
ADM_PROMO_BAD_RANGE = "The start date is after the end date."
ADM_PROMO_ACTIVE_ON = "enabled"
ADM_PROMO_ACTIVE_OFF = "disabled"

# --- Help ---

HELP_MENU_TITLE = "How it works"
HELP_MENU_BODY = (
    "Short guides on setting up auto-replies are collected here. "
    "Pick a topic below.\n\n"
    "Premium gives you more scenarios and monthly auto-replies, with no ads or service signature in replies. "
    "Tap «Buy premium» below to subscribe."
)

BTN_HELP_BASICS = "Basics"
BTN_HELP_SETUP = "How to set up the bot"
BTN_HELP_PAUSE = "Pause"
BTN_HELP_REPEAT = "Repeat replies"
BTN_HELP_DAYS = "Day schedule"
BTN_HELP_SHIFTS = "Time shifts"
BTN_HELP_MULTIPLE = "Multiple scenarios"
BTN_HELP_PREMIUM = "⭐ Premium ⭐"
BTN_HELP_SIGNATURE = "Bot signature"

HELP_BASICS = (
    "<b>What this bot is</b>\n\n"
    "This is an auto-reply bot for your Telegram account.\n\n"
    "It backs you up in client conversations when you're busy, "
    "asleep, or simply can't reply right away. The bot sends a prepared reply on its own "
    "if a client wrote and you've been silent longer than the time you set.\n\n"
    "<b>You decide:</b>\n\n"
    "- how many minutes before the bot may reply;\n"
    "- whether it can reply again;\n"
    "- which days it runs;\n"
    "- which hours the bot may activate.\n\n"
    "<b>Why you need it</b>\n\n"
    "The bot helps you:\n\n"
    "- not lose clients while you're busy;\n"
    "- give a clear answer right away;\n"
    "- explain when you'll be back;\n"
    "- work on a schedule instead of watching every chat manually.\n\n"
    "<b>Example reply texts</b>\n\n"
    "<i>Good afternoon! One moment...</i>\n\n"
    "<i>Thanks for your message. I'm available on weekdays from 9:00 to 18:00 — please write during business hours.</i>"
)

HELP_SETUP = (
    "<b>How to set up the bot</b>\n\n"
    "To set up the bot, follow these steps:\n\n"
    "1. Open Settings → My Account → Chat automation.\n"
    "2. Select the bot <b>@chibi_answering_bot</b>.\n"
    "3. Choose which chats it should act in: all, specific ones, or all except some.\n"
    "4. Go to the permissions section at the bottom.\n"
    "5. Tap message management and make sure all checkboxes are enabled. "
    "<b>IMPORTANT:</b> set the bot's message access levels here <b>before</b> you tap Add. "
    "Because of a Telegram bug, these permission levels cannot be changed after the bot is connected. "
    "If they are wrong, tap Remove bot at the bottom and set it up again.\n"
    "6. Tap Add at the top.\n"
    "7. Close the automation window.\n"
    "8. Check that everything is set up correctly in one of the chats. In a chat the bot manages, "
    "you'll see a notice at the top saying \"The bot manages this chat\". "
    "If it says \"The bot has access to this chat\", permissions are not configured correctly. "
    "Go to Settings, remove the bot, and start over. "
    "If nothing is shown, go through all the steps again.\n\n"
    "<i>Note: if you don't want the bot to reply to a user, tap STOP in that chat. "
    "While the bot is active, it will reply unless you reply yourself first.</i>"
)

HELP_PAUSE = (
    "Pause\n\n"
    "The pause before replying is how long the bot waits after the client's last message.\n\n"
    "Example:\n"
    "- 5-minute pause;\n"
    "- client wrote at 10:00;\n"
    "- if there were no new messages and you didn't reply yourself, the bot replies after 10:05.\n\n"
    "If the client writes again before the reply, the timer starts over."
)

HELP_REPEAT = (
    "Repeat replies\n\n"
    "Here you decide whether the bot can reply more than once in the same conversation.\n\n"
    "Options:\n"
    "- no — only one reply per conversation;\n"
    "- yes, immediately — the bot may reply again on the next suitable occasion;\n"
    "- yes, after a delay — e.g. after 6 hours.\n\n"
    "Useful if you don't want too many auto-replies in one chat."
)

HELP_DAYS = (
    "Day schedule\n\n"
    "You can enable a day-based schedule and choose when the scenario runs.\n\n"
    "Options:\n"
    "- reply only on marked days;\n"
    "- do not reply on marked days;\n"
    "- no day restrictions.\n\n"
    "You can mark weekdays and add specific dates in DD.MM format.\n\n"
    "{schedule_day_note}"
)

HELP_SHIFTS = (
    "Time shifts\n\n"
    "Bot working hours limit the times when the scenario can trigger at all.\n\n"
    "Examples:\n"
    "- 9:00-18:00 — typical day shift;\n"
    "- 21:00-8:00 — night shift across midnight.\n\n"
    "{work_hours_note}"
)

HELP_MULTIPLE = (
    "Multiple scenarios\n\n"
    "You can create many scenarios with different texts and settings.\n\n"
    "For example:\n"
    "- one for weekends;\n"
    "- another for the night shift;\n"
    "- a third with different text and a different pause.\n\n"
    "Only one scenario can be enabled at a time so rules don't conflict."
)

HELP_SIGNATURE = (
    "<b>Bot signature</b>\n\n"
    "Sometimes the end of an auto-reply (after a <code>-----------</code> line) may include "
    "a short service signature — one line from the bot.\n\n"
    "It is not part of your scenario text: the client sees your reply first, then the separator, "
    "then the signature.\n\n"
    "The <b>first</b> automatic reply in a chat is always sent <b>without</b> a signature — "
    "only your text.\n\n"
    "Premium accounts do not get a signature in replies."
)


# --- Auto-reply list ---

AUTO_LIST_TITLE = "Auto-replies"
AUTO_LIST_EMPTY = (
    "You don't have any scenarios yet. Create the first one and turn it on so the bot starts replying in automated chats."
)
AUTO_LIST_BODY = (
    "Tap a scenario to open its card and change settings.\n"
    "The green indicator shows an enabled scenario."
)

# --- Scenario card ---

SCENARIO_ENABLED = "🟢 Enabled"
SCENARIO_DISABLED = "🔴 Disabled"

FIELD_REPLY_TEXT = "Reply text:"
FIELD_STEEL_PAUSE = "Pause before reply:"
FIELD_REPEAT = "Repeat replies:"
FIELD_DAY_SCHEDULE = "Day schedule:"
FIELD_WORK_HOURS = "Bot working hours:"

BTN_EDIT_TITLE = "Title"
BTN_EDIT_REPLY_TEXT = "Reply text"
BTN_EDIT_STEEL_PAUSE = "Pause before reply"
BTN_EDIT_REPEAT = "Repeat replies"
BTN_EDIT_DAY_SCHEDULE = "Day schedule"
BTN_EDIT_WORK_HOURS = "Working hours"
BTN_DELETE = "Delete"

REPEAT_ONCE_PER_CHAT = "only once per conversation"
REPEAT_ALLOWED_NO_HOT = "allowed, immediately"
REPEAT_ALLOWED_AFTER = "allowed, not again before {time}"

CONFIRM_REPEAT_NO = "no"
CONFIRM_REPEAT_YES_NOW = "yes, immediately"
CONFIRM_REPEAT_YES_AFTER = "yes, {delay}"

WORK_HOURS_UNLIMITED = "no time limit"
DAY_SCHEDULE_ANY_DAY = "Ignoring schedule for now — replying on any day."
DAY_SCHEDULE_IF_THESE_DAYS = "If replying on these days:"
DAY_SCHEDULE_MARKED_DAYS = "<b>Marked days:</b> {days}"
DAY_SCHEDULE_EXTRA_DATES = "<b>Extra dates:</b> {dates}"
DAY_SCHEDULE_REPLY_IN_DAYS = "<i>Reply on these days</i>"
DAY_SCHEDULE_SKIP_IN_DAYS = "<i>Do NOT reply on these days</i>"

# --- Deletion ---

DELETE_CONFIRM = "Delete auto-reply «{title}»?"
BTN_DELETE_YES = "Yes, delete"
BTN_DELETE_NO = "No, back"

# --- Day schedule (menu) ---

WEEKEND_MENU_TITLE = "Day schedule"
WEEKEND_MENU_INTRO = (
    "Here you set which weekdays the bot may trigger for this scenario. "
    "For example, mark Saturday and Sunday if the bot should reply only on your days off."
)
WEEKEND_RULES_INDICATOR = "Rules indicator: {indicator}"
WEEKEND_MARKED_DAYS = "Marked days: {days}"
WEEKEND_EXTRA_DATES = "Additional dates: {dates}"
WEEKEND_REPLY_MODE = "Reply mode: {mode}"

DAY_MODE_ALWAYS = "Always reply"
DAY_MODE_WEEKDAYS = "Reply only on other days"
DAY_MODE_WEEKENDS = "Reply only on marked days"

BTN_ENABLE_DAY_SCHEDULE = "Enable day schedule"
BTN_EXTRA_DATES = "Extra dates"
BTN_MARKED_DAYS = "Marked days"
BTN_OTHER_DAYS = "Other days"

# --- Working hours (menu) ---

WORK_MENU_TITLE = "Working hours"
WORK_MENU_INTRO = "This setting limits the hours when the bot can trigger at all."
WORK_LIMIT_INDICATOR = "Limit indicator: {indicator}"
WORK_HOURS_VALUE = "Bot working hours: {hours}"
BTN_LIMIT_BY_TIME = "Limit by time"

# --- Wizard ---

WIZARD_TITLE_NEW = "New auto-reply"
WIZARD_TITLE_EDIT = "Edit auto-reply"

WIZARD_STEP_TITLE = "Step 1. Enter a scenario title."
WIZARD_REPLY_TEXT_PROMPT = "Send the text the bot should reply with."
WIZARD_REPLY_TEXT_STEP = "Step 2. Send the text the bot should reply with."
WIZARD_IMAGES_NOT_SUPPORTED = "Images are not supported yet."
WIZARD_REPLY_TEXT_FIRST_EXAMPLES = (
    "For example:\n"
    "<i>I'll reply in a minute. What's your question?</i>\n"
    "or:\n"
    "<i>Good afternoon! Please message me during business hours — weekdays 9:00 to 18:00.</i>\n\n"
    "Note that you can configure the auto-reply quite flexibly — "
    "for example, only on your days off or after a shift."
)

WIZARD_TEMPLATE_STEP = "Step 3. Choose a template."
WIZARD_TEMPLATE_AWAY_TITLE = "«Away» scenario"
WIZARD_TEMPLATE_AWAY_TEXT = "«Please contact me only during business hours — Tuesdays 4:00 to 4:15»"
WIZARD_TEMPLATE_SOON_TITLE = "«Back in a minute» scenario"
WIZARD_TEMPLATE_SOON_TEXT = "«Yes, of course we need you dear client, I'm washing my hands, please don't look elsewhere, I'm right here»"
WIZARD_TEMPLATE_CUSTOM_TITLE = "Custom scenario"
WIZARD_TEMPLATE_CUSTOM_TEXT = "Full manual setup of all parameters."

BTN_TEMPLATE_AWAY = "«Away» scenario"
BTN_TEMPLATE_SOON = "«Back in a minute» scenario"
BTN_TEMPLATE_CUSTOM = "Custom scenario"

WIZARD_STEEL_PAUSE_QUESTION = (
    "How many minutes should the bot wait before replying if the owner is silent?\n"
    "If the client writes again before the reply, the timer starts over."
)
WIZARD_STEEL_PAUSE_DEFAULT = "<i>Default: {minutes} minutes</i>"

WIZARD_REPEAT_QUESTION = "Can the bot reply again in the same conversation?"
WIZARD_HOT_PAUSE_QUESTION = (
    "How long until it can reply again?\n"
    "Enter time as hh:mm. You can specify up to 100 hours."
)

WIZARD_WEEKEND_RULES_QUESTION = (
    "Should this scenario be limited by weekdays?\n"
    "For example, the bot might reply only on your days off."
)
WIZARD_WEEKEND_DAYS_QUESTION = (
    "Mark the days when the bot should run for this scenario.\n"
    "You can toggle buttons as many times as you like. When done, tap «Next»."
)
WIZARD_HOLIDAY_DATES_QUESTION = (
    "Send additional dates in DD.MM format, one per line.\n"
    "You can change this later."
)
WIZARD_HOLIDAY_DATES_CURRENT = "Current:\n{current}"
WIZARD_ACTIVE_DAY_MODE_QUESTION = (
    "When should this scenario reply?\n\n"
    "On marked days, or on all other days except the marked ones?"
)
WIZARD_WORK_HOURS_QUESTION = "Should this scenario be limited by bot working hours?"
WIZARD_WORK_TIME_RANGE_QUESTION = (
    "Enter bot working hours as hh:mm-hh:mm, e.g. 9:00-20:00 or 21:00-8:00."
)

BTN_DAYMODE_WEEKENDS = "Reply only on marked days"
BTN_DAYMODE_WEEKDAYS = "Reply only on other days"
BTN_DAYMODE_ALWAYS = "Always reply"

CONFIRM_FIELD_NAME = "Title:"
CONFIRM_FIELD_REPLY = "Reply text:"
CONFIRM_FIELD_STEEL_PAUSE = "Pause before reply:"
CONFIRM_FIELD_REPEAT = "Repeat replies:"
CONFIRM_FIELD_DAY_SCHEDULE = "Day schedule:"
CONFIRM_FIELD_WORK_HOURS = "Bot working hours:"
CONFIRM_DAY_SCHEDULE_DISABLED = "<b>Day schedule:</b> disabled"
CONFIRM_DAY_SCHEDULE_ENABLED = "<b>Day schedule:</b>\n{details}"
CONFIRM_READY = "All set?"

# --- Schedule notes ---

SCHEDULE_DAY_NOTE_SHORT = "Weekday is determined by the calendar date at the time of the message and when the reply is sent."

SCHEDULE_DAY_NOTE = (
    f"{SCHEDULE_DAY_NOTE_SHORT} "
    "If bot working hours cross midnight (19:00–08:00), until the end of the morning part of working hours "
    "the day when they started is kept: Tuesday 22:00 and Wednesday 07:00 count as the same Tuesday."
)

WORK_HOURS_NOTE = (
    "If the end is earlier than the start (e.g. 19:00–08:00), working hours run through midnight into the morning. "
    "In that morning part, the day schedule does not switch to the new calendar day."
)

# --- Weekdays ---

DAY_LABELS = {
    1: "Mon",
    2: "Tue",
    3: "Wed",
    4: "Thu",
    5: "Fri",
    6: "Sat",
    7: "Sun",
}

DAY_LABELS_LONG = {
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
    7: "Sunday",
}

# --- Bot messages (bot_service) ---

WIZARD_INPUT_ACK = "Thanks for your reply!"
WIZARD_PRESS_BUTTON = "Please tap a button"

FIRST_SCENARIO_TITLE = "😊"
FIRST_SCENARIO_DONE = (
    "Great! You've created your first scenario.\n\n"
    "Now set up the bot to work in your chats — step-by-step guide under How it works."
)

ERR_TIME_FORMAT = "Enter time as hh:mm."
ERR_TIME_INVALID = "Invalid time."
ERR_WORK_HOURS_HOUR_RANGE = "For working hours use hours from 00 to 23."
ERR_WORK_TIME_RANGE_FORMAT = "Enter an interval as hh:mm-hh:mm, e.g. 9:00-20:00."
ERR_HOLIDAY_DATE_FORMAT = "Additional dates must be in DD.MM format, one date per line."
ERR_SCENARIO_NOT_FOUND = "Scenario not found."
ERR_SCENARIO_SAVE_FAILED = "Could not save scenario: {error}"

# --- Validation (scenario_manager) ---

ERR_TITLE_EMPTY = "Scenario title cannot be empty."
ERR_TITLE_TOO_LONG = "Title is too long (max. {max_len})."
ERR_REPLY_EMPTY = "Auto-reply text cannot be empty."
ERR_REPLY_TOO_LONG = "Auto-reply text is too long (max. {max_len})."
ERR_STEEL_PAUSE_RANGE = "Wait pause must be between 1 and {max_minutes} minutes."
ERR_HOT_PAUSE_RANGE = "Pause before repeat reply must be between 0 and {max_minutes} minutes."
ERR_DAY_MODE_INVALID = "Invalid day mode."
ERR_WORK_HOURS_REQUIRED = "For a time limit, specify bot working hours (start and end)."
ERR_SCENARIO_LIMIT = "Scenario limit reached ({limit})."


def delay_phrase(minutes: int) -> str:
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"after {hours} h {mins} min."
    if hours:
        hour_word = "hour" if hours == 1 else "hours"
        return f"after {hours} {hour_word}"
    minute_word = "minute" if mins == 1 else "minutes"
    return f"after {mins} {minute_word}"


def help_days_text() -> str:
    return HELP_DAYS.format(schedule_day_note=SCHEDULE_DAY_NOTE)


def help_shifts_text() -> str:
    return HELP_SHIFTS.format(work_hours_note=WORK_HOURS_NOTE)
