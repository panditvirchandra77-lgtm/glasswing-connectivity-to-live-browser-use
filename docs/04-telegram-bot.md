# Step 4 — Telegram Bot (alag bot, Glasswing se separate)

Agent ko **apna bot** do — jo main assistant se bilkul alag ho.

## 4.1 BotFather se token

1. Telegram par `@BotFather` → `/newbot`
2. Naam do (e.g. `Xhermes99_bot`)
3. Token milega: `<bot_id>:<hash>` — **kabhi public mat karo**

## 4.2 Config

`scripts/config.env.example` copy karo:

```bash
cd /workspace/tg-agent-bot
cp config.env.example config.env
# config.env me daalo:
TG_TOKEN=8762482632:AAEm...        # BotFather token
TG_ALLOW=8647466603                 # tera chat id (allowed)
CDP_URL=http://127.0.0.1:9222       # CDP (noVNC Chrome)
LLM_API_KEY=sk-proj-...             # subq.ai key
LLM_BASE_URL=https://api.subq.ai/v1
LLM_MODEL=subq-savant-latest
```

## 4.3 Agent bot script

`scripts/agent-bot.py` — Telegram long-poll:

```python
# getUpdates -> task -> browser-use Agent (CDP) -> sendMessage
```

- **ALLOWED chats** — sirf `TG_ALLOW` wala chat hi bot use kar sakta hai.
- Har bot ka **apna poller** (do `getUpdates` = 409 Conflict).
- Detached start: `scripts/start.sh` (`setsid nohup` + pid file).

## 4.4 Start

```bash
cd /workspace/tg-agent-bot && ./start.sh
tail -f agent-bot.log
# log: "agent-bot starting | bot=@Xhermes99_bot allow=[...]"
```

## 4.5 Verify token

```bash
curl -s "https://api.telegram.org/bot$TOKEN/getMe" | python3 -m json.tool
# ok:true, username:"Xhermes99_bot"
```

**NEXT:** `docs/05-glasswing-personality.md`
