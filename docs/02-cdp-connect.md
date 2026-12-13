# Step 2 — CDP Connect (Chrome Remote Debugging)

Browser-use agent ko Chrome se jodne ke liye **CDP** (Chrome DevTools Protocol) chahiye.

## 2.1 CDP endpoint

Chrome `--remote-debugging-port=9222` se chala (Step 1). Check:

```bash
curl -s http://127.0.0.1:9222/json/version | python3 -m json.tool
# webSocketDebuggerUrl milega — isi se agent judta hai
```

## 2.2 Tabs list

```bash
curl -s http://127.0.0.1:9222/json | python3 -c "
import sys,json
for t in json.load(sys.stdin):
    print(t['id'][:8], t.get('title','')[:30], t.get('url','')[:60])
"
```

## 2.3 CDPClient (manual navigation — browser-use ke bina)

`cdp_use` library se connect (browser-use isi par chalta hai):

```python
from cdp_use import CDPClient
import asyncio

async def main():
    c = CDPClient("http://127.0.0.1:9222")
    await c.start()
    # target list + navigate
    tabs = await c.get_targets()   # browser-use internal
    # ya websocket se direct
    await c.stop()

asyncio.run(main())
```

**Note:** `CDPClient.connect()` nahi hai — `start()` hai.

## 2.4 Security

- CDP `:9222` **loopback only** (127.0.0.1). Kabhi Funnel/public nahi.
- Koi auth nahi — isliye sirf localhost par hi allowed.

**NEXT:** `docs/03-browser-use-install.md`
