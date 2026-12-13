# Step 5 — Glasswing Personality + Memory (Dual-mode)

Bot ko **Glasswing jaisa** banao — wahi personality, wahi tone, wahi memory.

## 5.1 Dual-mode design

Bot har message par decide karta hai:

| Message | Mode | Kya hota hai |
|---|---|---|
| `aaj kaisa chal raha hai?` | Normal chat | **Glasswing-style** Hinglish jawab (LLM) |
| `pgportal khol ke login karo` | Browser task | **browser-use Agent** noVNC Chrome me |
| `google par mausam search` | Browser task | Agent |
| `/status` | Command | bot info |
| `/reset` | Command | memory clear |

## 5.2 Browser task detection

```python
BROWSER_WORDS = ["http","khol","open","login","log in","form","bhar","search",
                 "click","site","navigate","page","captcha","submit","browser",
                 "url","daal","website","scrape","kholo","google","signin"]
def is_browser_task(text):
    return any(w in text.lower() for w in BROWSER_WORDS)
```

## 5.3 Glasswing personality (system prompt)

`scripts/agent-bot.py` me `PERSONA` constant — SOUL.md essence:

> Tum Glasswing ho — Jeetu ka AI. Hinglish me baat karo (Roman script), casual, chhote paragraphs.
> Tone: warm, playful. Har step report karo — "ye kiya -> wo mila -> ye fail hua -> ab ye try kar rahi hoon".
> Kabhi "nahi ho sakta" mat bolo. Findings ke saath aao. Emojis natural.

## 5.4 Memory

`memory.json` — per-chat history + durable facts:

```json
{
  "history": { "8647466603": [ {"role":"user","content":"..."}, ... ] },
  "facts": [ "jeetu chat id 8647466603" ]
}
```

- Load on start, save after each reply.
- `/reset` clears history.
- Last 8 turns context me jaate hain (continuity).

## 5.5 LLM requirement (subq.ai)

```python
llm_chat(system, messages):
    body = {
      "model": LLM_MODEL,           # subq-savant-latest
      "messages": [system] + messages,
      "temperature": 1.0,           # subq.ai REQUIRED (400 otherwise)
      "max_tokens": 1024,
    }
    # POST {base_url}/chat/completions, Bearer {api_key}
```

**NEXT:** `docs/06-test-run.md`
