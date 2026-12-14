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

## 6.8 OTP / code continuation (flow memory)

Jab login task chalta hai aur OTP aata hai, bot **pichla flow yaad rakhta hai**:

```python
FLOWS[chat_id] = {"task": "...", "state": "active"}   # browser task ke baad set
```

- User `OTP 123456` ya `123456` bhejta hai → bot detect karta hai (`detect_otp`)
- Bot **continuation task** banata hai: "pichla kaam continue karo — OTP field me <code> daalo, verify karo"
- Naya Agent page ka current state dekh ke OTP bhar deta hai (Chrome persistent)

**Fix:** pehle har message par naya Agent banne se pichla context lost hota tha. Ab `FLOWS` memory me save hota hai (restart pe bhi).

## 6.9 Live commentary (Telegram)

Browser-use Agent ke **har step** ko Telegram par mirror karta hai (jaise Glasswing):

- `🔧 step 3: page inspect kar raha hoon...`
- `🔧 step 7: screenshot le raha hoon...`
- `✅ done (15 steps, 58s)`
- `⚠️ gotcha: captcha ...`

**Kaise:** `logging.getLogger("browser_use.agent.loop")` par `TGStepHandler` attach karta hai jo
step logs ko simplify karke `send_text` se bhejta hai (2s throttle). `LIVE["chat_id"]` set hota hai
run_agent ke dauran — isliye sirf active chat ko commentary jati hai.
