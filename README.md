
# Cleaner Fembot

A fast, modern Telegram bot to keep chats clean. Built with **python-telegram-bot v21** (async).

## Features
- Friendly DM `/start` with welcome, **Add me to group** button.
- In groups: commands `/help`, `/start`, `/clean`, `/cleanall`.
- Permission-aware: asks for required admin rights if missing.
- `/clean` (reply or link): deletes from the **replied message** up to recent messages (configurable count).
- `/cleanall`: asks confirmation via inline buttons. Only the confirming **admin with delete rights** is obeyed.
- Designed for speed: fully async, concurrent deletes with backoff & rate-limit safety.

> ⚠️ Telegram API limitations: bots can delete messages only if they have the **Delete messages** right in the chat. Some older messages might be undeletable (e.g., beyond certain server-side windows). This bot performs a best‑effort cleanup bounded by configurable limits.

## Quick start

1. **Python 3.10+** recommended.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure environment:
   - Copy `.env.example` to `.env` and set `BOT_TOKEN`.
   - Optionally adjust limits in `config.py`.
4. Run the bot:
   ```bash
   python -m cleaner_fembot.main
   ```

### Deploy (systemd example)
Create a systemd unit (Linux) like:
```
[Unit]
Description=Cleaner Fembot
After=network.target

[Service]
WorkingDirectory=/opt/cleaner_fembot
ExecStart=/usr/bin/python -m cleaner_fembot.main
Environment=BOT_TOKEN=REPLACE_WITH_YOUR_TOKEN
Restart=always
User=botuser

[Install]
WantedBy=multi-user.target
```

## Commands (group)
- `/help` — Show all commands and usage.
- `/start` — Bot is alive + short how-to.
- `/clean` — **Reply** to a message, or send a message link with the command. Deletes from that message forward (bounded).
- `/cleanall` — Ask for confirmation and, on **Clean**, wipe a large recent window (bounded). Only the requesting admin is obeyed.

## Notes
- Add the bot as **Admin** with: *Delete messages* (required). Read messages isn't required; but without delete right, the bot will request permissions.
- Message links supported:
  - Supergroups: `https://t.me/c/<internal_id>/<message_id>`
  - Public groups: `https://t.me/<username>/<message_id>`

---

Made with ❤️ for speed and practicality.
