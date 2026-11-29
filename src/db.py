import aiosqlite


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telegram_user_id INTEGER NOT NULL UNIQUE,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    system_prompt TEXT NOT NULL,
    reply_text TEXT NOT NULL DEFAULT '',
    steel_pause_minutes INTEGER NOT NULL DEFAULT 5,
    not_answer_twice INTEGER NOT NULL DEFAULT 1,
    hot_pause_minutes INTEGER,
    use_weekend_rules INTEGER NOT NULL DEFAULT 0,
    weekend_days TEXT NOT NULL DEFAULT '[]',
    extra_holidays TEXT NOT NULL DEFAULT '[]',
    active_day_mode TEXT NOT NULL DEFAULT 'always',
    use_work_hours INTEGER NOT NULL DEFAULT 0,
    work_start TEXT,
    work_end TEXT,
    template_code TEXT NOT NULL DEFAULT 'custom',
    is_enabled INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_one_enabled_scenario_per_user
ON scenarios(user_id)
WHERE is_enabled = 1;

CREATE TABLE IF NOT EXISTS chat_state (
    user_id INTEGER PRIMARY KEY,
    panel_message_id INTEGER,
    pending_action TEXT,
    draft_title TEXT,
    delete_candidate_id INTEGER,
    selected_scenario_id INTEGER,
    current_view TEXT NOT NULL DEFAULT 'main',
    pending_field TEXT,
    draft_data TEXT NOT NULL DEFAULT '{}',
    step_stack TEXT NOT NULL DEFAULT '[]',
    active_submenu TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS business_connections (
    business_connection_id TEXT PRIMARY KEY,
    owner_user_id INTEGER NOT NULL,
    owner_telegram_id INTEGER NOT NULL,
    owner_private_chat_id INTEGER,
    can_reply INTEGER NOT NULL DEFAULT 0,
    can_read_messages INTEGER NOT NULL DEFAULT 0,
    raw_rights TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS conversation_state (
    chat_id INTEGER NOT NULL,
    owner_user_id INTEGER NOT NULL,
    scenario_id INTEGER NOT NULL,
    business_connection_id TEXT,
    waiting_due_at TEXT,
    waiting_from_message_id INTEGER,
    last_customer_message_at TEXT,
    last_owner_message_at TEXT,
    last_bot_reply_at TEXT,
    last_bot_reply_message_id INTEGER,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (chat_id, owner_user_id),
    FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (scenario_id) REFERENCES scenarios(id) ON DELETE CASCADE
);
"""


async def _migrate_users_language_schema(conn: aiosqlite.Connection) -> None:
    rows = await (await conn.execute("PRAGMA table_info(users)")).fetchall()
    columns = {row[1]: row for row in rows}
    tables = {
        row[0]
        for row in await (await conn.execute("SELECT name FROM sqlite_master WHERE type='table'")).fetchall()
    }
    if "users" not in tables:
        return
    language_row = columns.get("language")
    needs_rebuild = "language_chosen" in columns
    if language_row is not None and language_row[3]:
        needs_rebuild = True
    if not needs_rebuild:
        return

    tz_column = "timezone_offset_minutes" if "timezone_offset_minutes" in columns else "NULL"
    if "language_chosen" in columns:
        language_expr = "CASE WHEN language_chosen = 0 THEN NULL ELSE language END"
    else:
        language_expr = "language"

    await conn.execute(
        f"""
        CREATE TABLE users__lang_migrate (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_user_id INTEGER NOT NULL UNIQUE,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            language TEXT,
            timezone_offset_minutes INTEGER
        )
        """
    )
    await conn.execute(
        f"""
        INSERT INTO users__lang_migrate (id, telegram_user_id, is_active, created_at, language, timezone_offset_minutes)
        SELECT id, telegram_user_id, is_active, created_at, {language_expr}, {tz_column}
        FROM users
        """
    )
    await conn.execute("DROP TABLE users")
    await conn.execute("ALTER TABLE users__lang_migrate RENAME TO users")


async def init_db(db_path: str) -> None:
    async with aiosqlite.connect(db_path) as conn:
        await conn.executescript(SCHEMA_SQL)

        async def ensure_column(table: str, column: str, ddl: str) -> None:
            columns = {
                row[1]
                for row in await (await conn.execute(f"PRAGMA table_info({table})")).fetchall()
            }
            if column not in columns:
                await conn.execute(f"ALTER TABLE {table} ADD COLUMN {ddl}")

        await ensure_column("chat_state", "selected_scenario_id", "selected_scenario_id INTEGER")
        await ensure_column("chat_state", "current_view", "current_view TEXT NOT NULL DEFAULT 'main'")
        await ensure_column("chat_state", "pending_field", "pending_field TEXT")
        await ensure_column("chat_state", "draft_data", "draft_data TEXT NOT NULL DEFAULT '{}'")
        await ensure_column("chat_state", "step_stack", "step_stack TEXT NOT NULL DEFAULT '[]'")
        await ensure_column("chat_state", "active_submenu", "active_submenu TEXT")
        await ensure_column("chat_state", "panel_media_ids", "panel_media_ids TEXT NOT NULL DEFAULT '[]'")

        await ensure_column("scenarios", "reply_text", "reply_text TEXT NOT NULL DEFAULT ''")
        await ensure_column("scenarios", "steel_pause_minutes", "steel_pause_minutes INTEGER NOT NULL DEFAULT 5")
        await ensure_column("scenarios", "not_answer_twice", "not_answer_twice INTEGER NOT NULL DEFAULT 1")
        await ensure_column("scenarios", "hot_pause_minutes", "hot_pause_minutes INTEGER")
        await ensure_column("scenarios", "use_weekend_rules", "use_weekend_rules INTEGER NOT NULL DEFAULT 0")
        await ensure_column("scenarios", "weekend_days", "weekend_days TEXT NOT NULL DEFAULT '[]'")
        await ensure_column("scenarios", "extra_holidays", "extra_holidays TEXT NOT NULL DEFAULT '[]'")
        await ensure_column("scenarios", "active_day_mode", "active_day_mode TEXT NOT NULL DEFAULT 'always'")
        await ensure_column("scenarios", "use_work_hours", "use_work_hours INTEGER NOT NULL DEFAULT 0")
        await ensure_column("scenarios", "work_start", "work_start TEXT")
        await ensure_column("scenarios", "work_end", "work_end TEXT")
        await ensure_column("scenarios", "template_code", "template_code TEXT NOT NULL DEFAULT 'custom'")

        await ensure_column("business_connections", "owner_user_id", "owner_user_id INTEGER")
        await ensure_column("business_connections", "owner_telegram_id", "owner_telegram_id INTEGER")
        await ensure_column("business_connections", "owner_private_chat_id", "owner_private_chat_id INTEGER")
        await ensure_column("business_connections", "can_reply", "can_reply INTEGER NOT NULL DEFAULT 0")
        await ensure_column("business_connections", "can_read_messages", "can_read_messages INTEGER NOT NULL DEFAULT 0")
        await ensure_column("business_connections", "raw_rights", "raw_rights TEXT NOT NULL DEFAULT '{}'")
        await ensure_column("business_connections", "created_at", "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP")
        await ensure_column("business_connections", "updated_at", "updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP")

        await ensure_column("conversation_state", "business_connection_id", "business_connection_id TEXT")

        await _migrate_users_language_schema(conn)
        await ensure_column("users", "language", "language TEXT")
        await ensure_column("users", "timezone_offset_minutes", "timezone_offset_minutes INTEGER")
        await ensure_column("users", "premium_end", "premium_end TEXT NOT NULL DEFAULT '2023-01-01'")
        await conn.execute(
            "UPDATE users SET premium_end = '2023-01-01' WHERE premium_end IS NULL OR premium_end = ''"
        )
        await ensure_column("users", "promo_tier_name", "promo_tier_name TEXT")
        await ensure_column("users", "promo_tier_end", "promo_tier_end TEXT")

        await ensure_column("chat_state", "last_limit_notify_replies_at", "last_limit_notify_replies_at TEXT")

        await conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS app_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS monthly_reply_usage (
                user_id INTEGER NOT NULL,
                month_key TEXT NOT NULL,
                reply_count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (user_id, month_key),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS ads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                body_text TEXT NOT NULL,
                target_sends INTEGER NOT NULL,
                sent_count INTEGER NOT NULL DEFAULT 0,
                languages TEXT NOT NULL DEFAULT '[]',
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS premium_purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                telegram_payment_charge_id TEXT NOT NULL UNIQUE,
                stars_amount INTEGER NOT NULL,
                days_added INTEGER NOT NULL,
                purchased_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                premium_end_after TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS example_file_cache (
                asset_path TEXT PRIMARY KEY,
                file_mtime REAL NOT NULL,
                file_id TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS promo_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL UNIQUE,
                valid_from TEXT,
                valid_until TEXT,
                tier_name TEXT NOT NULL,
                duration_days INTEGER NOT NULL,
                greeting TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                redeem_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS promo_redemptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                promo_id INTEGER,
                keyword TEXT NOT NULL,
                user_id INTEGER NOT NULL,
                redeemed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (keyword, user_id)
            );
            """
        )

        for key, value in (
            ("basic_max_scenarios", "2"),
            ("basic_max_replies_per_month", "40"),
            ("premium_max_scenarios", "10"),
            ("premium_max_replies_per_month", "1000"),
            ("price_1d", "1"),
            ("price_14d", "99"),
            ("price_30d", "149"),
            ("price_90d", "299"),
            ("price_365d", "999"),
        ):
            await conn.execute(
                "INSERT OR IGNORE INTO app_settings (key, value) VALUES (?, ?)",
                (key, value),
            )

        await conn.execute("DROP TABLE IF EXISTS chat_messages")
        await conn.execute("DROP TABLE IF EXISTS managed_chats")

        await conn.commit()
