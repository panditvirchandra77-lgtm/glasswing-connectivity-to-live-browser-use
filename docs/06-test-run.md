# Step 6 — Test Run + Verification

## 6.1 Bot live check

```bash
ps aux | grep agent-bot.py | grep -v grep   # pid dikhna chahiye
tail -5 /workspace/tg-agent-bot/agent-bot.log
# "agent-bot starting | bot=@Xhermes99_bot allow=[8647466603]"
```

## 6.2 Normal chat (Glasswing personality)

Bot ko bhejo: `kaise ho?`

Aana chahiye (Hinglish, warm):
> Badhiya hoon, thanks! Kaise madad kar sakta hoon aapki?

**Proof:** log me `llm error` nahi, reply aa gaya.

## 6.3 Browser task (agent)

Bot ko bhejo: `pgportal khol ke login form bharo`

- Log: `Task: ...` + steps (`browser_use.agent.loop`)
- Complete: `completed in N steps, Ns` + `Judge: success`
- noVNC Chrome me page live dikhega
- Captcha: agent khud padh ke type karta hai (image-based)

## 6.4 Captcha test (real)

Log pattern:
```
gotcha: requires an image-based security code (captcha) ...
```

Agent ne khud captcha read + type kiya = **fully autonomous**.

## 6.5 Speed

| Task | Time |
|---|---|
| simple (`good job`) | ~3s |
| browser inspect (1-2 steps) | ~4s |
| login + captcha (15 steps) | ~58s |

## 6.6 Troubleshooting

| Symptom | Fix |
|---|---|
| `temperature` 400 | LLM body me `temperature: 1.0` (subq.ai) |
| `409 Conflict` | Do `getUpdates` = duplicate poller. Ek bot = ek process. |
| `CDPClient has no attribute connect` | `start()` use karo, `connect()` nahi |
| Agent fail / page nahi | `curl http://127.0.0.1:9222/json/version` — CDP live? |
| Bot no reply | `tail -f agent-bot.log` + `/status` bhejo |

## 6.7 Done

Bot fully independent — Glasswing-style, browser-use Agent live noVNC Chrome me.
