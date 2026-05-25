# Telegram Claude Code Bot

[中文文档](README_zh.md)

A Telegram bot that proxies messages to [Claude Code](https://claude.ai/code) CLI, giving you remote access to Claude Code's full capabilities (file I/O, shell commands, code analysis) from your phone or any device with Telegram.

## How It Works

```
You (Telegram) → Bot → claude -p "your message" → Response → Bot → You (Telegram)
```

Each message is executed via `claude -p` (non-interactive print mode) in a configurable working directory on your machine. The bot maintains a "typing..." indicator while Claude is processing.

## Features

- Full Claude Code tool access (file read/write, shell execution, code search, etc.)
- Proxy support (HTTP/SOCKS5) for regions where Telegram API is blocked
- User whitelist — restrict access to your Telegram account only
- Switchable working directory via `/cd`
- Typing indicator heartbeat (every 5s) so you know it's still alive
- Structured logging via [loguru](https://github.com/Delgan/loguru) (console + rotating file)
- No timeout by default — let Claude finish complex tasks naturally

## Prerequisites

- macOS/Linux machine running continuously (this is where Claude Code executes)
- [Claude Code CLI](https://claude.ai/code) installed and authenticated
- Python 3.10+
- A Telegram Bot Token (get one from [@BotFather](https://t.me/BotFather))

## Installation

```bash
git clone git@gitlab.alibaba-inc.com:amap-aigc/telegram-claude-bot.git
cd telegram-claude-bot
pip install -r requirements.txt
```

## Configuration

All configuration is via environment variables:

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | Yes | — | Bot token from @BotFather |
| `ALLOWED_USER_IDS` | Recommended | (empty = allow all) | Comma-separated Telegram user IDs |
| `TELEGRAM_PROXY` | No | `http://127.0.0.1:7890` | HTTP or SOCKS5 proxy URL |
| `CLAUDE_BIN` | No | `/opt/homebrew/bin/claude` | Path to Claude Code binary |
| `CLAUDE_WORK_DIR` | No | `~` | Default working directory |
| `CLAUDE_TIMEOUT` | No | `0` (unlimited) | Max seconds per request (0 = no limit) |

## Usage

### Quick Start

```bash
export TELEGRAM_BOT_TOKEN="your-token-here"
export ALLOWED_USER_IDS="your-telegram-id"
python3 bot.py
```

Or edit and use the provided script:

```bash
chmod +x run.sh
./run.sh
```

### Getting Your Telegram User ID

1. Start the bot without `ALLOWED_USER_IDS`
2. Send `/id` to the bot
3. Add the returned ID to `ALLOWED_USER_IDS` and restart

### Bot Commands

| Command | Description |
|---------|-------------|
| `/start` | Show help and your user ID |
| `/cd <path>` | Change Claude's working directory |
| `/pwd` | Show current working directory |
| `/id` | Show your Telegram user ID |

Any other text message is forwarded directly to Claude Code.

### Running in Background

```bash
nohup ./run.sh > /dev/null 2>&1 &
```

Or create a launchd plist (macOS) / systemd service (Linux) for auto-start on boot.

## Proxy

If Telegram API is blocked in your region, set `TELEGRAM_PROXY`:

```bash
# HTTP proxy (Clash default)
export TELEGRAM_PROXY="http://127.0.0.1:7890"

# SOCKS5
export TELEGRAM_PROXY="socks5://127.0.0.1:7891"

# No proxy
export TELEGRAM_PROXY=""
```

## Logging

Logs are written to both stderr (with color) and `bot.log` (rotating, 10 MB max, 7-day retention). Logged events include:

- All incoming messages and commands
- Claude responses (first 200 chars)
- Unauthorized access attempts
- Timeouts and errors

## Limitations

- **No conversation continuity** — each message is an independent `claude -p` call with no memory of previous messages
- **Single user at a time** — concurrent requests queue up since Claude Code is single-threaded
- **Machine must stay online** — the bot runs on your local machine

## Security

- Always set `ALLOWED_USER_IDS` in production — without it, anyone who discovers your bot can execute Claude Code on your machine
- The bot token and user IDs are sensitive; do not commit them to version control
- Claude Code runs with your system user's full permissions

## License

Apache-2.0
