# RADY Telegram Bot

A simple Khmer-language Telegram bot hosted on Render.

## Features
- `/start`, `/help`, and `/about`
- Khmer reply keyboard and inline menu
- Telegram webhook endpoint
- Health-check endpoint at `/health`

## Deploy on Render
- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Region: Singapore
- Add environment variable `BOT_TOKEN` with your Telegram bot token.
- Optional: set `WEBHOOK_SECRET` to a random string.

The app automatically registers its webhook using Render's `RENDER_EXTERNAL_URL`.
Keep your bot token private. Never commit it to GitHub.
