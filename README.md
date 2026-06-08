# 📸 Instagram to Telegram Bot

A lightweight Telegram bot that grabs photos, videos, and carousel posts straight from Instagram and forwards them to any Telegram chat — no login required.

🔗 **[GitHub](https://github.com/hamilton-k-dev/instagram_downloader)**

---

## ✨ Features

- 📷 **Instagram Posts** — download single photos and videos from `/p/` links
- 🎬 **Instagram Reels** — download short-form videos from `/reel/` links
- 🎠 **Carousel Support** — fetches every slide in a multi-image post
- 📦 **Batched Delivery** — splits large carousels into groups of 10 (Telegram's media group limit)
- 🔐 **Secure Config** — bot token loaded from environment variable, never hardcoded
- 🪵 **Structured Logging** — timestamped logs via Python's `logging` module

---

## 🧱 Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.8+ |
| Bot framework | python-telegram-bot 13.x |
| Instagram scraper | instaloader 4.9+ |
| Config | Environment variables (`.env`) |

---

## 📁 Project Structure

```
instagram_downloader/
├── main.py           # Bot logic — handlers, media extraction, Telegram delivery
├── requirements.txt  # Python dependencies
├── .env.example      # Environment variable template
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/hamilton-k-dev/instagram_downloader.git
cd instagram_downloader
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

Copy the example env file and fill in your bot token:

```bash
cp .env.example .env
```

```
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

> Get a token by talking to [@BotFather](https://t.me/BotFather) on Telegram.

### 4. Run the bot

```bash
python main.py
```

The bot starts polling and is ready to receive Instagram links.

---

## 🤖 Bot Setup (BotFather)

1. Open Telegram and search for **@BotFather**
2. Send `/newbot` and follow the prompts
3. Copy the token you receive and add it to `.env` as `TELEGRAM_BOT_TOKEN`

---

## 💬 Usage

Send any of the following link formats directly to the bot:

| Link type | Example |
|-----------|---------|
| Post | `https://www.instagram.com/p/ABC123/` |
| Reel | `https://www.instagram.com/reel/ABC123/` |
| Carousel | `https://www.instagram.com/p/ABC123/` (multiple slides) |

The bot replies with a status message while downloading, sends all media, then deletes the status message automatically.

---

## 🗺️ Commands

| Command | Description |
|---------|-------------|
| `/start` | Introduction message with usage instructions |

---

## 📦 Key Scripts

```bash
python main.py                  # Start the bot
pip install -r requirements.txt # Install dependencies
```

---

## 🚢 Production Checklist

- Set `TELEGRAM_BOT_TOKEN` in your production environment (not in `.env`)
- Run inside a process manager (e.g. `systemd`, `supervisor`, or `pm2`)
- Consider running as a non-root user with minimal permissions
- Rotate your bot token immediately if it is ever exposed in version control

---

## 📄 License

MIT
