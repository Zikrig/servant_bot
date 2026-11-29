# Servant Bot

Telegram-бот для автоответчиков в Telegram Business чатах.

## Что реализовано

- Личное меню с приветствием, разделом автоответчиков и экраном `Как это работает`.
- Пошаговый мастер создания сценария: название, текст ответа, шаблон, паузы, расписание по дням и рабочее время.
- Карточка сценария с отдельными подменю для расписания по дням и рабочего времени.
- Расписание: при дежурстве через полночь (19:00–08:00) день недели до конца утренней части дежурства не меняется (вторник 22:00 и среда 07:00 — оба вторник, если отмечен только вторник).
- Ограничение на уровне БД: одновременно включен только один сценарий на пользователя.
- Админ (`/adm`): рекламные ссылки `https://t.me/<bot>?start=<слово>`. Окно дат, название тарифа, срок и поздравление. Кто открыл бота по ссылке в эти дни, один раз получает возможности премиума на заданный срок; в аккаунте тариф показывается под указанным названием.
- Отложенные автоответы по таймеру: если владелец не ответил сам, бот отправляет заготовленный текст в чат подключенного бизнес-аккаунта.
- Webhook-режим Telegram.
- Docker-окружение и конфигурация через `.env`.

## Telegram API: практические ограничения (май 2026)

- Для инлайн-кнопок используется `callback_query`.
- После нажатия кнопки обязательно вызывать `answerCallbackQuery`, иначе клиент показывает бесконечный прогресс.
- Поле `callback_data` ограничено 1-64 байтами: поэтому используются короткие префиксы (`sc:view:123`, `we:day:6:123`).
- Обновление панели выполняется через `editMessageText`, чтобы не спамить новыми сообщениями.
- Состояние пользователя и незавершенный мастер сценария хранятся в SQLite.
- Для автоответов используются `business_message` и `business_connection_id`.

## Переменные окружения

Скопируйте `.env.example` в `.env` и заполните значения:

- `TELEGRAM_BOT_TOKEN`
- `TELEGRAM_BOT_USERNAME` (необязательно, на старте бот все равно уточняет username через `getMe`)
- `WEBHOOK_PUBLIC_URL`
- `WEBHOOK_SECRET_TOKEN`
- `DB_PATH`
- `SCHEDULER_POLL_SECONDS`

## Запуск в Docker

```bash
docker compose up --build
```

Сервис поднимется на `APP_PORT` (по умолчанию `8080`), healthcheck: `/healthz`.

На старте бот автоматически запрашивает свой username через `getMe`, вручную задавать его в `.env` необязательно.
Отложенные ответы отправляются фоновым циклом внутри приложения. Частота проверки задается через `SCHEDULER_POLL_SECONDS`.
Для реальной работы бот должен быть подключен к бизнес-аккаунту Telegram и получать `business_connection` / `business_message` апдейты.
Базовый URL Telegram API захардкожен в `src/config.py` и не задается через `.env`.

## Nginx reverse proxy (HTTPS)

На сервере поднимаем только приложение:

```bash
docker compose up -d --build
```

Далее внешний `nginx` проксирует webhook в контейнер:

```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.example;

    ssl_certificate /etc/letsencrypt/live/your-domain.example/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.example/privkey.pem;

    location /telegram/webhook {
        proxy_pass http://127.0.0.1:8080/telegram/webhook;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /healthz {
        proxy_pass http://127.0.0.1:8080/healthz;
    }
}
```

Важно: `WEBHOOK_PUBLIC_URL` должен совпадать с публичным HTTPS-доменом, который обслуживает `nginx`.

## Просмотр и правка базы данных (sqlite-web)

Для SQLite удобен веб-интерфейс [sqlite-web](https://github.com/coleifer/sqlite-web): таблицы, SQL-запросы, редактирование строк.

1. В `.env` задайте `DB_ADMIN_PASSWORD` (обязательно сложный пароль).
2. Запустите как обычно — админка поднимется вместе с ботом:

```bash
docker compose up --build -d
```

3. Локально на сервере: `http://127.0.0.1:8099` (или порт из `DB_ADMIN_PORT`). Пароль для входа в sqlite-web — значение `DB_ADMIN_PASSWORD` из `.env` (передаётся как `SQLITE_WEB_PASSWORD`).

Порт по умолчанию привязан только к `127.0.0.1`, чтобы база не светилась в интернет без прокси. Для доступа снаружи добавьте в `nginx` отдельный location (лучше с дополнительным basic auth):

```nginx
location /db/ {
    auth_basic "Database admin";
    auth_basic_user_file /etc/nginx/.htpasswd_db;

    proxy_pass http://127.0.0.1:8099/db/;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

Важно: в `docker-compose` для db-admin задан `-u /db` (префикс URL), иначе после входа редирект уйдёт на `/login/` вместо `/db/login/` и nginx вернёт 404.

Создать пароль для nginx: `htpasswd -c /etc/nginx/.htpasswd_db your_login`.

Альтернативы: [Adminer](https://www.adminer.org/) (универсальный, один PHP-файл), [Datasette](https://datasette.io/) (удобен для аналитики и публикации данных). Для этого проекта достаточно sqlite-web — тот же том `sqlite_data`, что и у бота.

## UX-флоу для пользователя

- `/start` в личном чате — показать приветствие и главное меню. Параметр `?start=<слово>` может активировать рекламную ссылку, если админ её создал и сегодня попадает в её окно (календарь UTC+3).
- `/adm` — меню администратора, в том числе «Рекламные ссылки».
- `Автоответчики` — открыть список сценариев.
- `➕ Добавить` — запустить мастер создания сценария.
- Нажатие на сценарий — открыть карточку и редактирование параметров.
- Включенный сценарий применяется в business-чатах владельца, который подключил бота к своему бизнес-аккаунту.
