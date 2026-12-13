# Glasswing Connectivity → Live Browser-Use

**Ek live browser (noVNC) ko browser-use Agent se integrate karna, aur us Agent ko ek standalone Telegram bot se connect karna — Glasswing personality ke saath.**

Ye guide har step deta hai — starting se complete tak — jo maine is box par kiya:

```
Telegram bot (@Xhermes99_bot)
        │
        │  task bhejo (normal chat / browser kaam)
        ▼
browser-use Agent ──► LLM (subq.ai) ──► soch + kaam
        │
        ▼
CDP (Remote Debugging :9222) ──► Chrome (noVNC live, tu dekh sakta hai)
```

## Isme kya hai

| File | Kya |
|---|---|
| `docs/01-novnc-browser.md` | **Step 1** — Live browser (noVNC: Xvfb + Chrome + websockify + funnel) |
| `docs/02-cdp-connect.md` | **Step 2** — Chrome Remote Debugging (CDP) connect |
| `docs/03-browser-use-install.md` | **Step 3** — browser-use install + CDP integration |
| `docs/04-telegram-bot.md` | **Step 4** — Telegram bot (BotFather token) + agent-bot.py |
| `docs/05-glasswing-personality.md` | **Step 5** — Glasswing personality + memory (dual-mode) |
| `docs/06-test-run.md` | **Step 6** — Test run + verification |
| `scripts/` | Working copies (live-verified) |

## Quick start (ek line)

```bash
# bot start
cd /workspace/tg-agent-bot && ./start.sh
```

Phir `@Xhermes99_bot` ko task bhejo. Done.

## Requirements

- Ubuntu/Debian box (root shell)
- Python 3.11+ (pyenv recommended)
- Chrome/Chromium
- Browser-use library (`pip install browser-use`)
- Telegram BotFather token (alag bot)
- Ek LLM API key (subq.ai tested — `temperature=1` required)

## Glasswing personality

Bot **dual-mode** hai:

1. **Normal chat** → Glasswing-style Hinglish jawab (LLM + memory)
2. **Browser kaam** (`khol`, `login`, `form`, `search`, `captcha`) → browser-use Agent noVNC Chrome me

Memory: `memory.json` (per-chat history + facts). `/reset` se clear.

## Security notes

- **Koi secret repo me nahi** — `config.env` gitignore, `config.env.example` placeholder.
- CDP `:9222` loopback only — kabhi public funnel nahi.
- Bot token / LLM key kabhi message me print nahi karte.
- Password clear text me message mat bhejo — agent form me bhar deta hai.

## Verified (this box)

- Browser-use `1.0.12` + CDP Chrome connect ✅
- Agent real page padh ke report karta hai ✅
- Telegram bot independent, Glasswing-style ✅
- Captcha khud padh ke type karta hai ✅
