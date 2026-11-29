"""Todos los textos visibles para el usuario del bot (botones, menús, ayuda, errores)."""

from __future__ import annotations

# --- Botones y etiquetas generales ---

BTN_BACK = "Atrás"
BTN_YES = "Sí"
BTN_NO = "No"
BTN_NEXT = "Siguiente"
BTN_SAVE = "Guardar"
BTN_START = "EMPEZAR"
BTN_ADD = "➕ Añadir"
BTN_DEFAULT = "Por defecto"
BTN_NOT_NOW = "Ahora no"
BTN_CHANGE_TIME = "Cambiar hora"

LABEL_YES = "Sí"
LABEL_NO = "No"

PLACEHOLDER_NOT_SET = "sin especificar"
PLACEHOLDER_DISABLED = "desactivado"
PLACEHOLDER_NOT_CONFIGURED = "sin configurar"
PLACEHOLDER_NOT_SELECTED = "sin seleccionar"
PLACEHOLDER_NOT_LISTED = "sin indicar"
PLACEHOLDER_NOTHING_YET = "Aún no se ha indicado nada."

UNIT_MINUTES = "min."

# --- Menú principal ---

MAIN_GREETING_EMPTY = (
    "Hola. Este es un bot de autorespuesta.\n"
    "Ahora Telegram permite que los bots escriban directamente en los mensajes privados.\n\n"
    "Conecta tu bot de autorespuesta y evita distracciones innecesarias.\n"
    "Puedes configurar el bot con bastante flexibilidad.\n"
    "¿Empezamos?"
)

MAIN_GREETING = (
    "Hola.\n\n"
    "Aquí puedes configurar autorespuestas para los chats en los que el bot está como gestor "
    "desde la configuración de automatización de chats.\n"
    "Primero crea un escenario y luego actívalo. Después, el bot esperará tu pausa y responderá "
    "solo según las condiciones que definas."
)

BTN_SCENARIO = "Escenario"
BTN_NEW_SCENARIO = "Nuevo escenario"
BTN_AUTORESPONDERS = "Autorespuestas"
BTN_HOW_IT_WORKS = "Cómo funciona"
BTN_SETTINGS = "Ajustes"
BTN_MY_ACCOUNT = "Mi cuenta"

# --- Cuenta y premium ---

ACCOUNT_TITLE = "Mi cuenta"
ACCOUNT_TIER_PREMIUM = "Plan: Premium (hasta {date})"
ACCOUNT_TIER_NAMED = "Plan: {name} (hasta {date})"
ACCOUNT_TIER_PREMIUM_REMAINS = "Premium sigue hasta {date}"
ACCOUNT_TIER_BASIC = "Plan: Básico"
PROMO_ALREADY = "Este regalo ya está activado."
PROMO_CLOSED = "Este enlace no está activo ahora."
ACCOUNT_USAGE = "Autorespuestas este mes: {used} / {limit}"
BTN_BUY_PREMIUM = "Comprar premium"
BTN_PURCHASE_HISTORY = "Historial de compras"
BUY_PREMIUM_TITLE = "Comprar premium"
BUY_PREMIUM_PAYMENT_NOTE = "Pago con Telegram Stars. El plazo se suma al premium actual."
HELP_PREMIUM_TITLE = "⭐ Premium ⭐"
HELP_PREMIUM_FIRST_REPLY = "La primera respuesta en el chat sigue siendo solo su texto."
HELP_PREMIUM_BUY_NOTE = "Pulse «Comprar premium» abajo."
PAY_1D = "1 día — 1 ⭐"
PAY_14D = "2 semanas — 99 ⭐"
PAY_30D = "1 mes — 149 ⭐"
PAY_90D = "3 meses — 299 ⭐"
PAY_365D = "1 año — 999 ⭐"
INVOICE_1D_TITLE = "Premium 1 día"
INVOICE_1D_DESC = "Premium por 1 día"
INVOICE_14D_TITLE = "Premium 2 semanas"
INVOICE_14D_DESC = "Premium por 14 días"
INVOICE_30D_TITLE = "Premium 1 mes"
INVOICE_30D_DESC = "Premium por 30 días"
INVOICE_90D_TITLE = "Premium 3 meses"
INVOICE_90D_DESC = "Premium por 90 días"
INVOICE_365D_TITLE = "Premium 1 año"
INVOICE_365D_DESC = "Premium por 365 días"
PURCHASES_TITLE = "Historial de compras"
PURCHASES_EMPTY = "Aún no hay compras."
PURCHASES_HINT = "Elija una compra de la lista."
PURCHASES_PAGE = "Pedidos: {total}. Página {page} de {pages}."
PURCHASE_BTN = "{date} · {stars} ⭐"
PURCHASE_DETAIL = "Compra del {date}\n{stars} ⭐ · +{days} días\nPremium hasta {premium_end}"
PAYMENT_SUCCESS = "Premium activo hasta {date}. ¡Gracias!"
PREMIUM_PROMO_SCENARIOS = "Límite de escenarios alcanzado"
PREMIUM_PROMO_SUBTITLE_SCENARIOS = "Obtenga premium para quitar las restricciones."
PREMIUM_PROMO_REPLIES_HIT = (
    "Intentamos enviar una autorespuesta al cliente, pero el límite mensual de {limit} respuestas "
    "ya estaba agotado. ¡Active Premium y no pierda ni un solo cliente!"
)
PREMIUM_PROMO_REPLIES_HIT_PREMIUM = (
    "Intentamos enviar una autorespuesta al cliente, pero el límite mensual de {limit} respuestas "
    "ya estaba agotado."
)
PREMIUM_PROMO_BASIC_LIMITS = (
    "En el plan básico tiene {scenarios} escenarios y {replies} autorespuestas al mes."
)
PREMIUM_PROMO_UPGRADE = (
    "Amplíe hasta {scenarios} escenarios y {replies} autorespuestas al mes con Premium — "
    "¡y no pierda ni un solo cliente!"
)
PREMIUM_PROMO_PREMIUM_TIER_LIMITS = (
    "En Premium tiene {scenarios} escenarios y {replies} autorespuestas al mes — "
    "el límite de este mes está agotado."
)
PREMIUM_PROMO_PREMIUM_BENEFIT = "Premium: sin publicidad ni firma en las respuestas."
BTN_MAIN_MENU = "Menú principal"

ADM_WELCOME = "¡Bienvenido, admin! ¿Qué necesita?"
BTN_ADM_LANGUAGE_LINKS = "Enlaces de idiomas"
BTN_ADM_STATS = "Estadísticas"
ADM_STATS_TITLE = "Estadísticas"
ADM_STATS_USERS = "Usuarios: {count}"
ADM_STATS_PREMIUM = "Premium activos: {count}"
ADM_STATS_REPLIES_MONTH = "Autorrespuestas ({month}): {count}"
ADM_STATS_REPLIES_PREV_MONTH = "Autorrespuestas ({month}): {count}"
ADM_STATS_PURCHASES_TOTAL = "Compras totales: {count}"
ADM_STATS_PURCHASES_MONTH = "Compras ({month}): {count}"
ADM_STATS_STARS_TOTAL = "Stars totales: {count}"
ADM_STATS_STARS_MONTH = "Stars ({month}): {count}"
ADM_STATS_SCENARIOS = "Escenarios: {total} (activos {enabled})"
ADM_STATS_CONNECTIONS = "Conexiones Business: {count}"
ADM_STATS_ADS = "Anuncios: activos {active}, enviados {sent}"
BTN_ADM_LIMITS = "Límites"
BTN_ADM_GIFT_PREMIUM = "Premium de regalo"
ADM_GIFT_TITLE = "Premium de regalo"
ADM_GIFT_PROMPT = (
    "Envíe el user_id de Telegram del usuario (un número).\n\n"
    "Si el usuario aún no está en la base, se creará. "
    "El premium estará activo hasta el año 2100."
)
ADM_GIFT_INVALID_ID = "Introduzca un entero positivo — user_id de Telegram."
ADM_GIFT_GRANTED = (
    "Premium de regalo concedido.\n"
    "user_id: {telegram_user_id}\n"
    "id interno: {user_id}\n"
    "premium hasta: {premium_end}"
)
BTN_ADM_ADS = "Publicidad"
ADM_ADS_TITLE = "Campañas publicitarias"
ADM_ADS_EMPTY = "Aún no hay campañas."
ADM_AD_LINE = "#{id} · {sent}/{target} · {langs}\n{preview}"
BTN_ADM_AD_ADD = "➕ Añadir anuncio"
ADM_AD_EDIT_TITLE = "Anuncio #{id}"
ADM_AD_FIELD_TEXT = "Texto: {preview}"
ADM_AD_FIELD_SENT = "Enviados {progress}"
ADM_AD_FIELD_ACTIVE = "Estado: {status}"
ADM_AD_TARGET_UNLIMITED = "sin límite"
ADM_AD_ACTIVE_ON = "activa"
ADM_AD_ACTIVE_OFF = "inactiva"
BTN_ADM_AD_TOGGLE = "Activar / desactivar"
ADM_AD_FIELD_LANGS = "Idiomas (pulse para cambiar):"
ADM_AD_PROMPT_TEXT = "Envíe el texto del anuncio (después del separador en la respuesta):"
ADM_AD_PROMPT_TARGET = (
    "Introduzca el número de envíos (entero ≥ 0). "
    "0 o menos — sin límite."
)
BTN_ADM_AD_SAVE = "Guardar"
BTN_ADM_AD_DELETE = "Eliminar"
BTN_ADM_AD_EDIT_TEXT = "Cambiar texto"
BTN_ADM_AD_EDIT_TARGET = "Cambiar límite"
ADM_AD_SAVED = "Anuncio guardado."
ADM_AD_DELETED = "Anuncio eliminado."
ADM_AD_NEED_LANG = "Seleccione al menos un idioma."
ADM_AD_INVALID_TARGET = "Introduzca un entero (0 = sin límite)."
ADM_LIMITS_TITLE = "Límites de planes"
ADM_LIMIT_LABEL_BASIC_SCENARIOS = "Básico: escenarios"
ADM_LIMIT_LABEL_BASIC_REPLIES = "Básico: respuestas/mes"
ADM_LIMIT_LABEL_PREMIUM_SCENARIOS = "Premium: escenarios"
ADM_LIMIT_LABEL_PREMIUM_REPLIES = "Premium: respuestas/mes"
ADM_LIMIT_EDIT_PROMPT = "Introduzca un valor nuevo para «{label}» (entero > 0):"
ADM_LIMIT_SAVED = "Guardado: {label} = {value}"
ADM_LIMIT_INVALID = "Introduzca un entero mayor que 0."
BTN_ADM_PRODUCTS = "Planes premium"
ADM_PRODUCTS_TITLE = "Planes premium (menú Comprar premium)"
ADM_PRODUCTS_EMPTY = "Aún no hay planes. Añada el primero."
ADM_PRODUCT_LINE = "{marker} {label} · {days} d · {stars} ⭐"
BTN_ADM_PRODUCT_ADD = "➕ Añadir plan"
ADM_PRODUCT_EDIT_TITLE = "Plan #{id}"
ADM_PRODUCT_FIELD_ID = "Código: {id}"
ADM_PRODUCT_FIELD_LABEL = "Nombre ({locale}): {label}"
ADM_PRODUCT_FIELD_DAYS = "Duración: {days} días"
ADM_PRODUCT_FIELD_STARS = "Precio: {stars} ⭐"
ADM_PRODUCT_FIELD_LANGS = "Otros idiomas se rellenan al guardar si están vacíos."
ADM_PRODUCT_PROMPT_ID = "Introduzca código (letras latinas, dígitos, _, -, hasta 32):"
ADM_PRODUCT_PROMPT_LABEL = "Introduzca el texto del botón para {locale}:"
ADM_PRODUCT_PROMPT_DAYS = "Introduzca días (entero ≥ 1):"
ADM_PRODUCT_PROMPT_STARS = "Introduzca precio en Stars (entero ≥ 1):"
BTN_ADM_PRODUCT_EDIT_LABEL = "Cambiar nombre"
BTN_ADM_PRODUCT_EDIT_DAYS = "Cambiar duración"
BTN_ADM_PRODUCT_EDIT_STARS = "Cambiar precio"
BTN_ADM_PRODUCT_TOGGLE = "On / off"
BTN_ADM_PRODUCT_DELETE = "Eliminar plan"
BTN_ADM_PRODUCT_SAVE = "Guardar"
ADM_PRODUCT_SAVED = "Plan guardado."
ADM_PRODUCT_DELETED = "Plan eliminado."
ADM_PRODUCT_INVALID_ID = "Código ocupado o formato inválido."
ADM_PRODUCT_INVALID_DAYS = "Introduzca días enteros ≥ 1."
ADM_PRODUCT_INVALID_STARS = "Introduzca Stars enteros ≥ 1."
ADM_PRODUCT_NEED_LABEL = "Indique el nombre del botón."
INVOICE_PREMIUM_TITLE = "{label}"
INVOICE_PREMIUM_DESC = "Premium por {days} días"
PAY_LABEL_1D = "1 día"
PAY_LABEL_14D = "2 semanas"
PAY_LABEL_30D = "1 mes"
PAY_LABEL_90D = "3 meses"
PAY_LABEL_365D = "1 año"
ERR_PAYMENT_INVALID = "Pago no válido."
ERR_PAYMENT_AMOUNT = "El importe no coincide con el plan."

# --- Ajustes e idioma ---

SETTINGS_MENU_TITLE = "Ajustes"
SETTINGS_MENU_BODY = "Elija una sección:"
BTN_SETTINGS_LANGUAGE = "🌐 Idioma"
BTN_SETTINGS_TIMEZONE = "🕐 Zona horaria"
BTN_SETTINGS_ABOUT = "ℹ️ Sobre el bot"

ABOUT_TITLE = "Sobre el bot"
ABOUT_BODY = (
    "Este bot es un proyecto personal para respuestas automáticas en chats de Telegram Business.\n\n"
    "Para cualquier consulta, escriba a: {email}"
)
ABOUT_EMAIL_NOT_SET = "no indicado"

TIMEZONE_NOT_SET = "no indicada"
TIMEZONE_MENU_BODY = "Zona horaria actual: {current}\n\nElija el desplazamiento UTC:"
TIMEZONE_GATE_BODY = (
    "Para configurar días y horarios, indique su zona horaria.\n\n"
    "Actual: {current}\n\n"
    "Elija el desplazamiento UTC:"
)

LANGUAGE_MENU_TITLE = "Idioma"
LANGUAGE_NOT_SET = "no seleccionado"
LANGUAGE_MENU_BODY = "Idioma actual: {current}\n\nElija el idioma de la interfaz:"
LANG_NAME_RU = "Русский"
LANG_NAME_EN = "English"
LANG_NAME_SP = "Español"

ADM_LINKS_TITLE = "Enlaces de acceso por idioma"
ADM_ACCESS_DENIED = "Este comando solo está disponible para administradores."

BTN_ADM_PROMOS = "Enlaces promocionales"
ADM_PROMOS_TITLE = "Enlaces promocionales"
ADM_PROMOS_HINT = "🟢 activo ahora, 🟡 activo fuera de fechas, 🔴 apagado."
ADM_PROMOS_EMPTY = "Aún no hay enlaces. Cree el primero."
ADM_PROMO_LINE = "{marker} {keyword} · {tier} · {days} d · activaciones {count}"
BTN_ADM_PROMO_ADD = "➕ Nuevo enlace"
ADM_PROMO_PROMPT_KEYWORD = (
    "Palabra clave para el enlace t.me/bot?start=palabra\n"
    "Letras latinas, dígitos, _ y -, hasta 64 caracteres.\n"
    "No use ru, en, sp ni el prefijo lan_.\n\n"
    "Ahora: {value}"
)
ADM_PROMO_PROMPT_FROM = (
    "¿Desde qué día funciona el enlace?\n"
    "Calendario UTC+3.\n\n"
    "Ahora: {value}"
)
ADM_PROMO_PROMPT_UNTIL = (
    "¿Hasta qué día funciona el enlace? Ese día está incluido.\n"
    "Calendario UTC+3.\n\n"
    "Ahora: {value}"
)
ADM_PROMO_PROMPT_NAME = (
    "Nombre del plan que verá el usuario. Por ejemplo: Navideño\n"
    "Hasta 80 caracteres.\n\n"
    "Ahora: {value}"
)
ADM_PROMO_PROMPT_DAYS = (
    "Cuántos días dura el plan, con todas las funciones premium.\n\n"
    "Ahora: {value}"
)
ADM_PROMO_PROMPT_GREETING = (
    "Felicitación. La recibe quien abre el bot por el enlace en los días válidos.\n"
    "Hasta 3500 caracteres.\n\n"
    "Ahora: {value}"
)
ADM_PROMO_PROMPT_DATE = "Introduzca la fecha: DD.MM.AAAA"
BTN_ADM_PROMO_ALWAYS = "Siempre"
BTN_ADM_PROMO_YESTERDAY = "Ayer"
BTN_ADM_PROMO_TODAY = "Hoy"
BTN_ADM_PROMO_TOMORROW = "Mañana"
BTN_ADM_PROMO_CUSTOM_DATE = "Indicar fecha"
BTN_ADM_PROMO_CUSTOM_DAYS = "Otro número"
ADM_PROMO_CARD_NEW = "Nuevo enlace promocional"
ADM_PROMO_CARD_TITLE = "Enlace promocional"
ADM_PROMO_FIELD_LINK = "Enlace:\n{link}"
ADM_PROMO_FIELD_FROM = "Desde: {value}"
ADM_PROMO_FIELD_UNTIL = "Hasta: {value}"
ADM_PROMO_FIELD_TIER = "Plan: {name}"
ADM_PROMO_FIELD_DAYS = "Duración: {days} días"
ADM_PROMO_FIELD_GREETING = "Texto: {preview}"
ADM_PROMO_FIELD_COUNT = "Activaciones: {count}"
ADM_PROMO_FIELD_ACTIVE = "Estado: {status}"
ADM_PROMO_ALWAYS = "siempre"
BTN_ADM_PROMO_EDIT_KEYWORD = "Cambiar palabra"
BTN_ADM_PROMO_EDIT_FROM = "Cambiar inicio"
BTN_ADM_PROMO_EDIT_UNTIL = "Cambiar fin"
BTN_ADM_PROMO_EDIT_NAME = "Cambiar nombre"
BTN_ADM_PROMO_EDIT_DAYS = "Cambiar duración"
BTN_ADM_PROMO_EDIT_GREETING = "Cambiar texto"
BTN_ADM_PROMO_TOGGLE = "Activar / desactivar"
BTN_ADM_PROMO_SAVE = "Guardar"
BTN_ADM_PROMO_DELETE = "Eliminar"
ADM_PROMO_SAVED = "Enlace guardado."
ADM_PROMO_DELETED = "Enlace eliminado."
ADM_PROMO_INVALID_KEYWORD = "Hace falta una palabra: letras latinas, dígitos, _ o -. No ru, en, sp ni lan_…"
ADM_PROMO_KEYWORD_TAKEN = "Esa palabra ya está ocupada."
ADM_PROMO_NEED_NAME = "Indique el nombre del plan (hasta 80 caracteres)."
ADM_PROMO_NEED_GREETING = "Indique el texto de felicitación (hasta 3500 caracteres)."
ADM_PROMO_INVALID_DAYS = "Introduzca un número entero de días del 1 al 3650."
ADM_PROMO_INVALID_DATE = "No se reconoce la fecha. Formato: DD.MM.AAAA"
ADM_PROMO_BAD_RANGE = "La fecha «desde» es posterior a la fecha «hasta»."
ADM_PROMO_ACTIVE_ON = "activo"
ADM_PROMO_ACTIVE_OFF = "apagado"

# --- Ayuda ---

HELP_MENU_TITLE = "Cómo funciona"
HELP_MENU_BODY = (
    "Aquí encontrará artículos breves sobre la configuración del autorespondedor. "
    "Elija un tema abajo.\n\n"
    "Premium ofrece más escenarios y autorespuestas al mes, sin publicidad ni firma del bot en las respuestas. "
    "Pulse «Comprar premium» abajo."
)

BTN_HELP_BASICS = "Conceptos básicos"
BTN_HELP_SETUP = "Cómo configurar el bot"
BTN_HELP_PAUSE = "Pausa"
BTN_HELP_REPEAT = "Respuestas repetidas"
BTN_HELP_DAYS = "Configuración de días"
BTN_HELP_SHIFTS = "Turnos horarios"
BTN_HELP_MULTIPLE = "Varios escenarios"
BTN_HELP_PREMIUM = "⭐ Premium ⭐"
BTN_HELP_SIGNATURE = "Firma del bot"

HELP_BASICS = (
    "<b>Qué es este bot</b>\n\n"
    "Es un bot de autorespuesta para su cuenta de Telegram.\n\n"
    "Sirve para cubrirle en las conversaciones con clientes cuando está ocupado, "
    "duerme o simplemente no puede responder de inmediato. El bot enviará por sí solo una respuesta "
    "preparada de antemano si el cliente escribió y usted lleva en silencio más tiempo del configurado.\n\n"
    "<b>Usted decide:</b>\n\n"
    "- tras cuántos minutos puede responder el bot;\n"
    "- si puede responder de nuevo;\n"
    "- en qué días funciona;\n"
    "- en qué horas puede activarse el bot.\n\n"
    "<b>Para qué sirve</b>\n\n"
    "El bot ayuda a:\n\n"
    "- no perder clientes mientras está ocupado;\n"
    "- dar de inmediato una respuesta clara;\n"
    "- explicar cuándo volverá;\n"
    "- trabajar según un horario, sin vigilar cada chat a mano.\n\n"
    "<b>Ejemplos de textos de respuesta</b>\n\n"
    "<i>¡Buenos días! Un momento...</i>\n\n"
    "<i>Gracias por su mensaje. Estoy disponible de lunes a viernes de 9:00 a 18:00; "
    "por favor, escriba en horario laboral.</i>"
)

HELP_SETUP = (
    "<b>Cómo configurar el bot</b>\n\n"
    "Para configurar el bot, siga estos pasos:\n\n"
    "1. Abra Ajustes → Mi cuenta → Automatización de chats.\n"
    "2. Elija el bot <b>@chibi_answering_bot</b>.\n"
    "3. Indique en qué conversaciones debe actuar: todas, concretas o todas excepto algunas.\n"
    "4. Vaya abajo a la sección de permisos.\n"
    "5. Pulse en gestión de mensajes y compruebe que todas las casillas estén marcadas. "
    "<b>OBLIGATORIO:</b> configure aquí los permisos del bot para mensajes <b>antes</b> de pulsar «Añadir». "
    "Por un fallo de Telegram, ahora no se pueden cambiar esos niveles de acceso después de conectarlo. "
    "Si están mal, pulse «Eliminar bot» abajo y vuelva a empezar.\n"
    "6. Pulse «Añadir» arriba.\n"
    "7. Cierre la ventana de automatización.\n"
    "8. Compruebe que todo está bien configurado en uno de los chats. En un chat que el bot gestiona, "
    "arriba verá un aviso con el texto «El bot gestiona este chat». "
    "Si dice «el bot tiene acceso a este chat», los permisos no están configurados. "
    "Vaya a Ajustes, elimine el bot y empiece de nuevo. "
    "Si no aparece nada, repita todos los pasos.\n\n"
    "<i>Nota: si no quiere que el bot responda a un usuario, pulse STOP en ese chat. "
    "Mientras el bot esté activo, responderá salvo que usted responda primero.</i>"
)

HELP_PAUSE = (
    "Pausa\n\n"
    "La pausa antes de responder indica cuánto espera el bot tras el último mensaje del cliente.\n\n"
    "Ejemplo:\n"
    "- pausa de 5 minutos;\n"
    "- el cliente escribió a las 10:00;\n"
    "- si no hubo mensajes nuevos y usted no respondió, el bot responderá después de las 10:05.\n\n"
    "Si el cliente escribe de nuevo antes de la respuesta, el temporizador se reinicia."
)

HELP_REPEAT = (
    "Respuestas repetidas\n\n"
    "Aquí decide si el bot puede responder más de una vez en la misma conversación.\n\n"
    "Opciones:\n"
    "- no — solo una respuesta por conversación;\n"
    "- sí, de inmediato — el bot puede volver a responder en el siguiente caso adecuado;\n"
    "- sí, tras un tiempo — por ejemplo, tras 6 horas.\n\n"
    "Es útil si no quiere autorespuestas demasiado frecuentes en un mismo chat."
)

HELP_DAYS = (
    "Configuración de días\n\n"
    "Puede activar un horario por días y elegir cuándo funciona el escenario.\n\n"
    "Opciones:\n"
    "- responder solo en los días marcados;\n"
    "- no responder en los días marcados;\n"
    "- sin restricción por días.\n\n"
    "Puede marcar días de la semana y añadir fechas concretas en formato DD.MM.\n\n"
    "{schedule_day_note}"
)

HELP_SHIFTS = (
    "Turnos horarios\n\n"
    "El horario laboral del bot limita las horas en las que el escenario puede activarse.\n\n"
    "Ejemplos:\n"
    "- 9:00-18:00 — turno diurno habitual;\n"
    "- 21:00-8:00 — turno nocturno que cruza la medianoche.\n\n"
    "{work_hours_note}"
)

HELP_MULTIPLE = (
    "Varios escenarios\n\n"
    "Puede crear muchos escenarios con distintos textos y ajustes.\n\n"
    "Por ejemplo:\n"
    "- un escenario para fines de semana;\n"
    "- otro para el turno nocturno;\n"
    "- un tercero con otro texto y otra pausa.\n\n"
    "Pero solo puede estar activo un escenario a la vez, para que las reglas no entren en conflicto."
)

HELP_SIGNATURE = (
    "<b>Firma del bot</b>\n\n"
    "A veces al final de una autorespuesta (después de la línea <code>-----------</code>) puede aparecer "
    "una firma de servicio breve: una línea del bot.\n\n"
    "No forma parte del texto de su escenario: el cliente ve primero su respuesta, luego el separador "
    "y después la firma.\n\n"
    "La <b>primera</b> respuesta automática en un chat se envía siempre <b>sin</b> firma — "
    "solo su texto.\n\n"
    "En la cuenta premium no se añade firma en las respuestas."
)


# --- Lista de autorespuestas ---

AUTO_LIST_TITLE = "Autorespuestas"
AUTO_LIST_EMPTY = (
    "Aún no tiene escenarios. Cree el primero y actívelo para que el bot empiece a responder "
    "en los chats que gestiona."
)
AUTO_LIST_BODY = (
    "Pulse un escenario para abrir la ficha y cambiar los parámetros.\n"
    "El indicador verde muestra el escenario activado."
)

# --- Ficha del escenario ---

SCENARIO_ENABLED = "🟢 Activado"
SCENARIO_DISABLED = "🔴 Desactivado"

FIELD_REPLY_TEXT = "Texto de respuesta:"
FIELD_STEEL_PAUSE = "Pausa antes de responder:"
FIELD_REPEAT = "Respuestas repetidas:"
FIELD_DAY_SCHEDULE = "Horario por días:"
FIELD_WORK_HOURS = "Horario laboral del bot:"

BTN_EDIT_TITLE = "Nombre"
BTN_EDIT_REPLY_TEXT = "Texto de respuesta"
BTN_EDIT_STEEL_PAUSE = "Pausa antes de responder"
BTN_EDIT_REPEAT = "Respuestas repetidas"
BTN_EDIT_DAY_SCHEDULE = "Horario por días"
BTN_EDIT_WORK_HOURS = "Horario laboral"
BTN_DELETE = "Eliminar"

REPEAT_ONCE_PER_CHAT = "solo una vez por conversación"
REPEAT_ALLOWED_NO_HOT = "permitido, de inmediato"
REPEAT_ALLOWED_AFTER = "permitido, de nuevo no antes de {time}"

CONFIRM_REPEAT_NO = "no"
CONFIRM_REPEAT_YES_NOW = "sí, de inmediato"
CONFIRM_REPEAT_YES_AFTER = "sí, {delay}"

WORK_HOURS_UNLIMITED = "sin límite horario"
DAY_SCHEDULE_ANY_DAY = "Por ahora se ignora y se responde cualquier día."
DAY_SCHEDULE_IF_THESE_DAYS = "Si se responde en estos días, entonces:"
DAY_SCHEDULE_MARKED_DAYS = "<b>Días marcados:</b> {days}"
DAY_SCHEDULE_EXTRA_DATES = "<b>Fechas adicionales:</b> {dates}"
DAY_SCHEDULE_REPLY_IN_DAYS = "<i>Respondemos en estos días</i>"
DAY_SCHEDULE_SKIP_IN_DAYS = "<i>NO respondemos en estos días</i>"

# --- Eliminación ---

DELETE_CONFIRM = "¿Eliminar el autorespondedor «{title}»?"
BTN_DELETE_YES = "Sí, eliminar"
BTN_DELETE_NO = "No, volver"

# --- Horario por días (menú) ---

WEEKEND_MENU_TITLE = "Horario por días"
WEEKEND_MENU_INTRO = (
    "Aquí configura en qué días de la semana puede activarse el bot con este escenario. "
    "Por ejemplo, marque sábado y domingo si el bot debe responder solo en su fin de semana."
)
WEEKEND_RULES_INDICATOR = "Indicador de reglas: {indicator}"
WEEKEND_MARKED_DAYS = "Días marcados: {days}"
WEEKEND_EXTRA_DATES = "Fechas adicionales: {dates}"
WEEKEND_REPLY_MODE = "Modo de respuesta: {mode}"

DAY_MODE_ALWAYS = "Responder siempre"
DAY_MODE_WEEKDAYS = "Responder solo en los demás días"
DAY_MODE_WEEKENDS = "Responder solo en los días marcados"

BTN_ENABLE_DAY_SCHEDULE = "Activar horario por días"
BTN_EXTRA_DATES = "Fechas adic."
BTN_MARKED_DAYS = "Días marcados"
BTN_OTHER_DAYS = "Demás días"

# --- Horario laboral (menú) ---

WORK_MENU_TITLE = "Horario laboral"
WORK_MENU_INTRO = "Este parámetro limita las horas en las que el bot puede activarse."
WORK_LIMIT_INDICATOR = "Indicador de límite: {indicator}"
WORK_HOURS_VALUE = "Horario laboral del bot: {hours}"
BTN_LIMIT_BY_TIME = "Limitar por horario"

# --- Asistente ---

WIZARD_TITLE_NEW = "Nuevo autorespondedor"
WIZARD_TITLE_EDIT = "Editar autorespondedor"

WIZARD_STEP_TITLE = "Paso 1. Introduzca el nombre del escenario."
WIZARD_REPLY_TEXT_PROMPT = "Envíe el texto con el que debe responder el bot."
WIZARD_REPLY_TEXT_STEP = "Paso 2. Envíe el texto con el que debe responder el bot."
WIZARD_IMAGES_NOT_SUPPORTED = "Las imágenes aún no están soportadas."
WIZARD_REPLY_TEXT_FIRST_EXAMPLES = (
    "Por ejemplo:\n"
    "<i>Responderé en un minuto. ¿En qué puedo ayudarle?</i>\n"
    "o bien:\n"
    "<i>¡Buenos días! Por favor, escriba en mi horario laboral: de lunes a viernes de 9:00 a 18:00.</i>\n\n"
    "Tenga en cuenta que puede configurar el autorespondedor con bastante flexibilidad — "
    "por ejemplo, para que funcione solo en sus fines de semana o después del turno."
)

WIZARD_TEMPLATE_STEP = "Paso 3. Elija una plantilla."
WIZARD_TEMPLATE_AWAY_TITLE = "Escenario «No estoy»"
WIZARD_TEMPLATE_AWAY_TEXT = "«Por favor, contacte solo en horario laboral: los martes de 4:00 a 4:15»"
WIZARD_TEMPLATE_SOON_TITLE = "Escenario «Vuelvo en un minuto»"
WIZARD_TEMPLATE_SOON_TEXT = "«Sí, claro que le necesitamos, estimado cliente; me lavo las manos, le ruego que no busque otras opciones, ya estoy aquí»"
WIZARD_TEMPLATE_CUSTOM_TITLE = "Escenario propio"
WIZARD_TEMPLATE_CUSTOM_TEXT = "Configuración completa de todos los parámetros a mano."

BTN_TEMPLATE_AWAY = "Escenario «No estoy»"
BTN_TEMPLATE_SOON = "Escenario «Vuelvo en un minuto»"
BTN_TEMPLATE_CUSTOM = "Escenario propio"

WIZARD_STEEL_PAUSE_QUESTION = (
    "¿Tras cuántos minutos debe responder el bot si el propietario guarda silencio?\n"
    "Si el cliente escribe de nuevo antes de la respuesta, el temporizador se reinicia."
)
WIZARD_STEEL_PAUSE_DEFAULT = "<i>Por defecto: {minutes} minutos</i>"

WIZARD_REPEAT_QUESTION = "¿Puede el bot responder de nuevo en la misma conversación?"
WIZARD_HOT_PAUSE_QUESTION = (
    "¿Tras cuánto tiempo puede volver a responder?\n"
    "Introduzca la hora en formato hh:mm. Puede indicar hasta 100 horas."
)

WIZARD_WEEKEND_RULES_QUESTION = (
    "¿Debe limitarse el escenario por días de la semana?\n"
    "Por ejemplo, el bot puede responder solo cuando usted tiene fin de semana."
)
WIZARD_WEEKEND_DAYS_QUESTION = (
    "Marque los días en los que el bot debe funcionar con este escenario.\n"
    "Puede alternar los botones las veces que quiera. Cuando termine, pulse «Siguiente»."
)
WIZARD_HOLIDAY_DATES_QUESTION = (
    "Envíe fechas adicionales en formato DD.MM, una por línea.\n"
    "Podrá cambiarlas más adelante."
)
WIZARD_HOLIDAY_DATES_CURRENT = "Ahora:\n{current}"
WIZARD_ACTIVE_DAY_MODE_QUESTION = (
    "¿Cuándo debe responder este escenario?\n\n"
    "¿En los días marcados o, al contrario, en todos los demás días excepto los marcados?"
)
WIZARD_WORK_HOURS_QUESTION = "¿Debe limitarse el escenario por el horario laboral del bot?"
WIZARD_WORK_TIME_RANGE_QUESTION = (
    "Introduzca el intervalo del horario laboral del bot en formato hh:mm-hh:mm, "
    "por ejemplo 9:00-20:00 o 21:00-8:00."
)

BTN_DAYMODE_WEEKENDS = "Responder solo en los días marcados"
BTN_DAYMODE_WEEKDAYS = "Responder solo en los demás días"
BTN_DAYMODE_ALWAYS = "Responder siempre"

CONFIRM_FIELD_NAME = "Nombre:"
CONFIRM_FIELD_REPLY = "Texto de respuesta:"
CONFIRM_FIELD_STEEL_PAUSE = "Pausa antes de responder:"
CONFIRM_FIELD_REPEAT = "Respuestas repetidas:"
CONFIRM_FIELD_DAY_SCHEDULE = "Horario por días:"
CONFIRM_FIELD_WORK_HOURS = "Horario laboral del bot:"
CONFIRM_DAY_SCHEDULE_DISABLED = "<b>Horario por días:</b> desactivado"
CONFIRM_DAY_SCHEDULE_ENABLED = "<b>Horario por días:</b>\n{details}"
CONFIRM_READY = "¿Todo listo?"

# --- Notas de horario ---

SCHEDULE_DAY_NOTE_SHORT = "El día de la semana se toma de la fecha del calendario en el momento del mensaje y del envío de la respuesta."

SCHEDULE_DAY_NOTE = (
    f"{SCHEDULE_DAY_NOTE_SHORT} "
    "Si el horario laboral del bot cruza la medianoche (19:00–08:00), hasta el final de la parte matutina "
    "del horario laboral se mantiene el día en que empezó: el martes a las 22:00 y el miércoles a las 07:00 "
    "cuentan como un solo martes."
)

WORK_HOURS_NOTE = (
    "Si el final es anterior al inicio (por ejemplo 19:00–08:00), el horario laboral del bot continúa "
    "tras la medianoche hasta la mañana. En esa parte matutina, el horario por días no pasa al nuevo día del calendario."
)

# --- Días de la semana ---

DAY_LABELS = {
    1: "Lun",
    2: "Mar",
    3: "Mié",
    4: "Jue",
    5: "Vie",
    6: "Sáb",
    7: "Dom",
}

DAY_LABELS_LONG = {
    1: "Lunes",
    2: "Martes",
    3: "Miércoles",
    4: "Jueves",
    5: "Viernes",
    6: "Sábado",
    7: "Domingo",
}

# --- Mensajes del bot (bot_service) ---

WIZARD_INPUT_ACK = "¡Gracias por su respuesta!"
WIZARD_PRESS_BUTTON = "Por favor, pulse un botón"

FIRST_SCENARIO_TITLE = "😊"
FIRST_SCENARIO_DONE = (
    "¡Excelente! Ha creado su primer escenario.\n\n"
    "Ahora configure el bot para trabajar en el chat — guía paso a paso en «Cómo funciona»."
)

ERR_TIME_FORMAT = "Introduzca la hora en formato hh:mm."
ERR_TIME_INVALID = "La hora indicada no es válida."
ERR_WORK_HOURS_HOUR_RANGE = "Para el horario laboral use horas de 00 a 23."
ERR_WORK_TIME_RANGE_FORMAT = "Introduzca el intervalo en formato hh:mm-hh:mm, por ejemplo 9:00-20:00."
ERR_HOLIDAY_DATE_FORMAT = "Las fechas adicionales se introducen en formato DD.MM, una fecha por línea."
ERR_SCENARIO_NOT_FOUND = "Escenario no encontrado."
ERR_SCENARIO_SAVE_FAILED = "No se pudo guardar el escenario: {error}"

# --- Validación (scenario_manager) ---

ERR_TITLE_EMPTY = "El nombre del escenario no puede estar vacío."
ERR_TITLE_TOO_LONG = "El nombre es demasiado largo (máx. {max_len})."
ERR_REPLY_EMPTY = "El texto de autorespuesta no puede estar vacío."
ERR_REPLY_TOO_LONG = "El texto de autorespuesta es demasiado largo (máx. {max_len})."
ERR_STEEL_PAUSE_RANGE = "La pausa de espera debe ser de 1 a {max_minutes} minutos."
ERR_HOT_PAUSE_RANGE = "La pausa antes de responder de nuevo debe ser de 0 a {max_minutes} minutos."
ERR_DAY_MODE_INVALID = "Modo de días no válido."
ERR_WORK_HOURS_REQUIRED = "Para limitar por horario, indique el horario laboral del bot (inicio y fin)."
ERR_SCENARIO_LIMIT = "Se alcanzó el límite de escenarios ({limit})."


def delay_phrase(minutes: int) -> str:
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"en {hours} h {mins} min."
    if hours:
        hour_word = "hora" if hours == 1 else "horas"
        return f"en {hours} {hour_word}"
    minute_word = "minuto" if mins == 1 else "minutos"
    return f"en {mins} {minute_word}"


def help_days_text() -> str:
    return HELP_DAYS.format(schedule_day_note=SCHEDULE_DAY_NOTE)


def help_shifts_text() -> str:
    return HELP_SHIFTS.format(work_hours_note=WORK_HOURS_NOTE)
