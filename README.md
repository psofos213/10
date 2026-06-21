# StickerShop Discord Bot v2.0

## ⚠️ First: rotate your bot token
If you ever shared this bot's token (in code, a screenshot, or an upload), reset it now at
https://discord.com/developers/applications → your app → Bot → Reset Token.

## Setup
```bash
pip install -r requirements.txt
cp .env.example .env
# edit .env: DISCORD_BOT_TOKEN and all channel/role/owner IDs
python main.py
```

## Migrating old data (optional, one-time)
If you have a legacy `orders.json`:
```bash
python migrate_legacy_data.py /path/to/old_orders.json
```
This skips any record containing test/garbage slur content rather than copying it in —
check the printed summary for skip counts.

## Project structure
```
main.py                 entry point
config/                 .env loader + non-secret product catalog
database/                schema, models, repositories, unified Store facade (SQLite)
commands/                 slash commands, grouped by domain
views/                     persistent buttons/dropdowns
modals/                     Discord forms (order intake, payment, shipping, reviews)
embeds/                      embed builders, grouped by domain
events/                       on_ready, error handling, persistent view registration, backup loop
utils/                         logger, aiohttp session, permissions, backups
```

## Permission tiers
- **Owner** — single Discord user ID (`OWNER_ID`), full control
- **Admin** — Discord's built-in Administrator permission
- **Support** — a configured role (`SUPPORT_ROLE_ID`), can view orders/stats but not delete

## Notable behavior changes from the original bot
- Stock now decreases only for the shipped package, not every panel (bug fix)
- All secrets/IDs come from `.env`; `config/packages.json` is non-secret product catalog
- JSON file storage replaced with SQLite (`data/stickershop.db`)
