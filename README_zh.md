# Telegram Claude Code Bot

[English](README.md)

一个将 Telegram 消息转发到 [Claude Code](https://claude.ai/code) CLI 的 Bot，让你通过手机或任何装有 Telegram 的设备远程使用 Claude Code 的全部能力（文件读写、Shell 命令、代码分析等）。

## 工作原理

```
你 (Telegram) → Bot → claude -p "你的消息" → 响应 → Bot → 你 (Telegram)
```

每条消息通过 `claude -p`（非交互打印模式）在你机器上的指定工作目录中执行。处理期间 Bot 会持续显示"正在输入…"状态。

## 功能

- 完整的 Claude Code 工具能力（文件读写、Shell 执行、代码搜索等）
- 代理支持（HTTP/SOCKS5），适用于无法直连 Telegram API 的网络环境
- 用户白名单 — 仅允许指定的 Telegram 账号使用
- 通过 `/cd` 命令切换工作目录
- Typing 心跳指示器（每 5 秒刷新），让你知道 Claude 仍在处理
- 基于 [loguru](https://github.com/Delgan/loguru) 的结构化日志（终端 + 滚动日志文件）
- 默认不限时 — 让 Claude 自然完成复杂任务

## 前置条件

- 一台持续运行的 macOS/Linux 机器（Claude Code 在此执行）
- 已安装并认证的 [Claude Code CLI](https://claude.ai/code)
- Python 3.10+
- 一个 Telegram Bot Token（通过 [@BotFather](https://t.me/BotFather) 获取）

## 安装

```bash
git clone git@gitlab.alibaba-inc.com:amap-aigc/telegram-claude-bot.git
cd telegram-claude-bot
pip install -r requirements.txt
```

## 配置

所有配置通过环境变量完成：

| 变量 | 必填 | 默认值 | 说明 |
|------|------|--------|------|
| `TELEGRAM_BOT_TOKEN` | 是 | — | @BotFather 提供的 Bot Token |
| `ALLOWED_USER_IDS` | 建议设置 | (空 = 允许所有人) | 逗号分隔的 Telegram 用户 ID |
| `TELEGRAM_PROXY` | 否 | `http://127.0.0.1:7890` | HTTP 或 SOCKS5 代理地址 |
| `CLAUDE_BIN` | 否 | `/opt/homebrew/bin/claude` | Claude Code 二进制文件路径 |
| `CLAUDE_WORK_DIR` | 否 | `~` | 默认工作目录 |
| `CLAUDE_TIMEOUT` | 否 | `0`（不限时） | 单次请求最大秒数（0 = 不限制） |

## 使用

### 快速开始

```bash
export TELEGRAM_BOT_TOKEN="你的Token"
export ALLOWED_USER_IDS="你的Telegram数字ID"
python3 bot.py
```

或编辑并使用提供的启动脚本：

```bash
chmod +x run.sh
./run.sh
```

### 获取你的 Telegram User ID

1. 不设置 `ALLOWED_USER_IDS`，先启动 Bot
2. 在 Telegram 中给 Bot 发送 `/id`
3. 将返回的 ID 填入 `ALLOWED_USER_IDS`，重启 Bot

### Bot 命令

| 命令 | 说明 |
|------|------|
| `/start` | 显示帮助信息和你的 User ID |
| `/cd <路径>` | 切换 Claude 的工作目录 |
| `/pwd` | 查看当前工作目录 |
| `/id` | 查看你的 Telegram User ID |

其他任何文本消息都会直接转发给 Claude Code 处理。

### 后台运行

```bash
nohup ./run.sh > /dev/null 2>&1 &
```

也可以配置 launchd plist (macOS) 或 systemd service (Linux) 实现开机自启。

## 代理设置

如果你的网络无法直连 Telegram API，设置 `TELEGRAM_PROXY`：

```bash
# HTTP 代理（Clash 默认端口）
export TELEGRAM_PROXY="http://127.0.0.1:7890"

# SOCKS5 代理
export TELEGRAM_PROXY="socks5://127.0.0.1:7891"

# 不使用代理
export TELEGRAM_PROXY=""
```

## 日志

日志同时输出到终端（带颜色）和 `bot.log` 文件（自动轮转，单文件最大 10 MB，保留 7 天）。记录的事件包括：

- 所有收到的消息和命令
- Claude 的回复（截取前 200 字符）
- 未授权的访问尝试
- 超时和错误

## 已知限制

- **无对话连续性** — 每条消息是独立的 `claude -p` 调用，不保留上下文记忆
- **单用户串行** — 并发请求会排队，因为 Claude Code 是单线程的
- **机器须在线** — Bot 运行在你的本地机器上

## 安全提示

- 生产环境务必设置 `ALLOWED_USER_IDS` — 否则任何发现你 Bot 的人都能在你机器上执行 Claude Code
- Bot Token 和用户 ID 是敏感信息，不要提交到版本控制
- Claude Code 以你的系统用户权限运行，拥有完整的文件和命令访问权限

## 许可证

Apache-2.0
