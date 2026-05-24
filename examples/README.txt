Example screenshots for the bot (locale suffix before extension).

Naming:
  start_ru.jpg          — main menu, START button (no scenarios yet)
  basics_ru.jpg         — help article "Basics" (basics_2_ru.jpg for more)
  step_1_ru.jpg … step_8_ru.jpg — help "How to set up the bot", in order

Locales: _ru, _en, _sp. If a locale is missing, _en is used when present.

After the first send, Telegram file_id is stored in SQLite (example_file_cache)
so images are not re-uploaded from disk on every request.
