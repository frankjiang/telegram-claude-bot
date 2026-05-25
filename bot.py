#!/usr/bin/env python3
"""Telegram Bot that proxies messages to Claude Code CLI."""

import asyncio
import os
import subprocess
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ChatAction
from telegram.request import HTTPXRequest
from loguru import logger

logger.add("bot.log", rotation="10 MB", retention="7 days", encoding="utf-8")

# --- Configuration ---
BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ALLOWED_USERS = {int(uid) for uid in os.environ.get("ALLOWED_USER_IDS", "").split(",") if uid.strip()}
CLAUDE_BIN = os.environ.get("CLAUDE_BIN", "/opt/homebrew/bin/claude")
WORK_DIR = os.environ.get("CLAUDE_WORK_DIR", os.path.expanduser("~"))
MAX_TIMEOUT = int(os.environ.get("CLAUDE_TIMEOUT", "0")) or None
PROXY_URL = os.environ.get("TELEGRAM_PROXY", "http://127.0.0.1:7890")

def authorized(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if ALLOWED_USERS and user_id not in ALLOWED_USERS:
            logger.warning("未授权访问 | user_id={} username={}", user_id, update.effective_user.username)
            await update.message.reply_text(f"⛔ 未授权。你的 User ID: {user_id}")
            return
        return await func(update, context)
    return wrapper

async def keep_typing(chat, stop_event: asyncio.Event):
    while not stop_event.is_set():
        try:
            await chat.send_action(ChatAction.TYPING)
        except Exception:
            pass
        try:
            await asyncio.wait_for(stop_event.wait(), timeout=5)
        except asyncio.TimeoutError:
            pass

@authorized
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if not text:
        return

    user = update.effective_user
    logger.info("收到消息 | user={}({}) | text={}", user.username, user.id, text)

    work_dir = context.user_data.get("work_dir", WORK_DIR)
    stop_event = asyncio.Event()
    typing_task = asyncio.create_task(keep_typing(update.message.chat, stop_event))

    try:
        proc = await asyncio.to_thread(
            subprocess.run,
            [CLAUDE_BIN, "-p", text],
            capture_output=True,
            text=True,
            timeout=MAX_TIMEOUT,
            cwd=work_dir,
            env={**os.environ, "NO_COLOR": "1"},
        )
        response = proc.stdout.strip() or proc.stderr.strip() or "(空响应)"
    except subprocess.TimeoutExpired:
        response = f"⏰ 超时（{MAX_TIMEOUT}s）。可通过 CLAUDE_TIMEOUT 环境变量调整。"
        logger.warning("Claude 超时 | timeout={}s | text={}", MAX_TIMEOUT, text)
    except Exception as e:
        response = f"❌ 错误: {e}"
        logger.exception("Claude 执行异常")
    finally:
        stop_event.set()
        await typing_task

    logger.info("Claude 回复 | length={} | response={}", len(response), response[:200])
    await send_long_message(update, response)

@authorized
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    logger.info("命令 /start | user={}({})", update.effective_user.username, uid)
    await update.message.reply_text(
        f"👋 Claude Code Bot 已就绪。\n"
        f"直接发消息即可调用 Claude Code。\n\n"
        f"命令:\n"
        f"/cd <路径> — 切换工作目录\n"
        f"/pwd — 查看当前工作目录\n"
        f"/id — 查看你的 User ID\n\n"
        f"你的 User ID: {uid}"
    )

@authorized
async def cmd_cd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("用法: /cd <路径>")
        return
    path = os.path.expanduser(" ".join(context.args))
    if not os.path.isdir(path):
        await update.message.reply_text(f"❌ 目录不存在: {path}")
        return
    context.user_data["work_dir"] = path
    logger.info("命令 /cd | user={} | path={}", update.effective_user.username, path)
    await update.message.reply_text(f"📂 工作目录: {path}")

@authorized
async def cmd_pwd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    work_dir = context.user_data.get("work_dir", WORK_DIR)
    logger.info("命令 /pwd | user={} | path={}", update.effective_user.username, work_dir)
    await update.message.reply_text(f"📂 {work_dir}")

async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    logger.info("命令 /id | user={}({})", update.effective_user.username, uid)
    await update.message.reply_text(f"Your User ID: {uid}")

async def send_long_message(update: Update, text: str):
    max_len = 4000
    chunks = [text[i:i + max_len] for i in range(0, len(text), max_len)]
    for chunk in chunks:
        await update.message.reply_text(chunk)

def main():
    if not BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN 环境变量未设置")
    if not ALLOWED_USERS:
        logger.warning("ALLOWED_USER_IDS 未设置，任何人都能使用此 Bot！")

    builder = Application.builder().token(BOT_TOKEN)
    if PROXY_URL:
        builder = builder.request(HTTPXRequest(proxy=PROXY_URL)).get_updates_request(HTTPXRequest(proxy=PROXY_URL))
    app = builder.build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("cd", cmd_cd))
    app.add_handler(CommandHandler("pwd", cmd_pwd))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot 启动 | 工作目录={} | 代理={} | 授权用户={}", WORK_DIR, PROXY_URL or "无", ALLOWED_USERS or "所有人")
    app.run_polling()

if __name__ == "__main__":
    main()
