# Step 3 — Browser-Use Install + CDP Integration

## 3.1 Install (PyPI official)

```bash
pip install browser-use
# ya GitHub se:
# pip install git+https://github.com/browser-use/browser-use
```

Version check:

```bash
python3 -c "import browser_use; print('browser-use', browser_use.__version__)"
# 1.0.12 tested
```

## 3.2 Integration script

`scripts/browser-use-integration.py` — CDP Chrome se connect + verify + agent mode:

```python
from browser_use import Browser, Agent
from browser_use.llm import ChatOpenAI

browser = Browser(cdp_url="http://127.0.0.1:9222")   # CDP -> noVNC Chrome
llm = ChatOpenAI(model="subq-savant-latest", api_key="...", base_url="https://api.subq.ai/v1")
agent = Agent(task="current page batao", llm=llm, browser=browser)
result = await agent.run()
```

## 3.3 Key points

- `Browser(cdp_url=...)` — browser-use **usi noVNC Chrome** me kaam karta hai. WorkBuddy tab untouched.
- `ChatOpenAI`/`ChatAnthropic`/`ChatGoogle` wrappers — LLM ke liye.
- **subq.ai:** `temperature=1` **required** (400 error deta hai warna).
- Browser control free (no API key), par **Agent ko LLM chahiye**.

## 3.4 Verify

```bash
python3 browser-use-integration.py --agent "current page ka title batao"
# Agent real page padh ke report karega = integration OK
```

**NEXT:** `docs/04-telegram-bot.md`
