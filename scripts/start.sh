#!/bin/bash
# browser-use agent bot start (detached, keepalive-safe)
cd "$(dirname "$0")"
exec >/workspace/tg-agent-bot/agent-bot.log 2>&1
setsid nohup /root/.pyenv/versions/3.11.1/bin/python3 /workspace/tg-agent-bot/agent-bot.py </dev/null 9>&- &
echo $! > /workspace/tg-agent-bot/agent-bot.pid
echo "agent-bot started (pid $(cat /workspace/tg-agent-bot/agent-bot.pid))"
