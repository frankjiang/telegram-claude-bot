#!/bin/bash
# 启动 Telegram Claude Bot
# 用法: ./run.sh

export TELEGRAM_BOT_TOKEN=""
export ALLOWED_USER_IDS=""  # 多个用逗号分隔
export CLAUDE_WORK_DIR="$HOME"
export CLAUDE_TIMEOUT=300

# 取消注释来使用本地代理，比如 ClashX
# export TELEGRAM_PROXY="socks5://127.0.0.1:7890"

cd "$(dirname "$0")"
python3 bot.py
