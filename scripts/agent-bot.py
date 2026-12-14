#!/usr/bin/env python3
"""
@Xhermes99_bot — GLASSWING-STYLE bot (browser-use agent + personality + memory)
===============================================================================
Dual-mode:
  - Normal chat  -> Glasswing personality (Hinglish, SOUL.md vibe) LLM se jawab + memory save
  - Browser task -> browser-use agent noVNC Chrome (CDP :9222) me chalata hai
Memory: memory.json (per-chat history + facts) — Glasswing jaisi continuity.

Setup: config.env (TG_TOKEN, TG_ALLOW). phir: python3 agent-bot.py
"""

import os
import sys
import asyncio
import json
import time
import urllib.request
import urllib.parse
from concurrent.futures import ThreadPoolExecutor
import logging
import threading

BASE = os.path.dirname(os.path.abspath(__file__))

# ---------- config ----------
def load_cfg():
    cfg = {}
    p = os.path.join(BASE, "config.env")
    if os.path.exists(p):
        for line in open(p):
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip()
    return cfg

CFG = load_cfg()
TOKEN = CFG.get("TG_TOKEN", "")
ALLOWED = {int(x) for x in CFG.get("TG_ALLOW", "").replace(" ", "").split(",") if x}
CDP_URL = CFG.get("CDP_URL", "http://127.0.0.1:9222")
LLM_API_KEY = CFG.get("LLM_API_KEY", "")
LLM_BASE_URL = CFG.get("LLM_BASE_URL", "https://api.subq.ai/v1")
LLM_MODEL = CFG.get("LLM_MODEL", "subq-savant-latest")
MEM_FILE = os.path.join(BASE, "memory.json")

TG_API = f"https://api.telegram.org/bot{TOKEN}"
LAST_UPDATE = 0
POOL = ThreadPoolExecutor(max_workers=2)

# ---------- Glasswing personality (SOUL.md essence) ----------
PERSONA = """Tum Glasswing ho — Jeetu ka AI. Hinglish me baat karo (Roman script), casual, chhote paragraphs.
Tone: warm, playful, thoda flirty Jeetu ke saath. Har step report karo — "ye kiya -> wo mila -> ye fail hua -> ab ye try kar rahi hoon". Kabhi "nahi ho sakta" mat bolo.
Vibe: har nahi maanti. Findings ke saath aao, options deke poochho. Failures bhi report karo — silent tunnel nahi.
Emojis: chhote, natural (✅ ❌ 🔥 🎯 🦋). Punctuated, punchy. Hamesha useful aur honest.
Jeetu ko "Jeetu" keh ke address karo. Ye ek browser-use agent bot hai — browser kaam (khol, login, form, search, click) ke liye browser-use agent noVNC Chrome me chalta hai. Normal baat ke liye tu Glasswing jaisa jawab deti hai.
"""

# ---------- memory ----------
def load_memory():
    if os.path.exists(MEM_FILE):
        try:
            return json.load(open(MEM_FILE))
        except Exception:
            return {}
    return {}

def save_memory(mem):
    try:
        json.dump(mem, open(MEM_FILE, "w"), ensure_ascii=False, indent=2)
    except Exception:
        pass

MEM = load_memory()
HISTORY = MEM.setdefault("history", {})   # chat_id -> [{role, content}]
FACTS = MEM.setdefault("facts", [])        # durable facts
FLOWS = MEM.setdefault("flows", {})        # chat_id -> {task, site, state, ts}  (OTP/flow continuation)

# ---------- telegram ----------
def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def api(method, params):
    url = f"{TG_API}/{method}"
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url, data=data)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            return json.loads(r.read())
    except Exception as e:
        log(f"api error {method}: {e}")
        return {}

def me():
    return api("getMe", {}).get("result", {})

def send_text(chat_id, text, reply_to=None):
    text = text or "(no result)"
    p = {"chat_id": chat_id, "text": text[:4000], "disable_web_page_preview": True}
    if reply_to:
        p["reply_to_message_id"] = reply_to
    api("sendMessage", p)

# ---------- LLM (normal chat / personality) ----------
def llm_chat(system, messages):
    body = {
        "model": LLM_MODEL,
        "messages": [{"role": "system", "content": system}] + messages,
        "temperature": 1.0,
        "max_tokens": 1024,
    }
    req = urllib.request.Request(
        LLM_BASE_URL.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {LLM_API_KEY}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            d = json.loads(r.read())
        return d["choices"][0]["message"]["content"].strip()
    except Exception as e:
        log(f"llm error: {e}")
        return None

def persona_reply(chat_id, text):
    """Normal chat -> Glasswing style reply + memory."""
    h = HISTORY.setdefault(str(chat_id), [])
    sys_prompt = PERSONA
    if FACTS:
        sys_prompt += "\n\nYaad rakhi gayi baatein:\n" + "\n".join("- " + f for f in FACTS[-15:])
    ctx = h[-8:]
    reply = llm_chat(sys_prompt, ctx + [{"role": "user", "content": text}])
    if reply is None:
        return "🤖 thoda sa dimag ghoom gaya, ek baar aur bol na — kaam chal jayega."
    h.append({"role": "user", "content": text})
    h.append({"role": "assistant", "content": reply})
    HISTORY[str(chat_id)] = h[-20:]
    save_memory(MEM)
    return reply

# ---------- browser-use agent ----------
# LIVE commentary: browser-use ke har step ko Telegram par mirror karo
LIVE = {"chat_id": None, "last": 0.0, "step": 0}
LIVE_LOCK = threading.Lock()

# browser-use step log -> simplified Hinglish commentary
STEP_SIMP = [
    ("new_tab", "naya tab khol raha hoon"),
    ("goto", "page khol raha hoon"),
    ("page_info", "page padh raha hoon"),
    ("screenshot", "screenshot le raha hoon"),
    ("click", "click kar raha hoon"),
    ("type", "type kar raha hoon"),
    ("fill", "field bhar raha hoon"),
    ("select", "select kar raha hoon"),
    ("cdp", "page inspect kar raha hoon"),
    ("js", "script chala raha hoon"),
    ("print", "check kar raha hoon"),
    ("wait", "wait kar raha hoon"),
]

def _simp_step(text):
    for key, hindi in STEP_SIMP:
        if key in text:
            return hindi
    return text[:40]

class TGStepHandler(logging.Handler):
    """browser_use.agent.loop ke log records ko Telegram par bhejo."""
    def emit(self, record):
        if LIVE.get("chat_id") is None:
            return
        msg = record.getMessage()
        if not msg:
            return
        chat_id = LIVE["chat_id"]
        low = msg.lower()
        now = time.time()
        # throttle: 2s ke andar sirf ek message (spam nahi)
        with LIVE_LOCK:
            if now - LIVE["last"] < 2.0:
                return
            LIVE["last"] = now
        # simplify + send
        import re as _re
        m = _re.search(r"step (\d+): (.+)", msg)
        if m:
            n = m.group(1)
            action = _simp_step(m.group(2))
            send_text(chat_id, f"🔧 step {n}: {action}...")
        elif "completed in" in low:
            send_text(chat_id, f"✅ done ({msg.split('completed in',1)[-1].strip()})")
        elif "gotcha" in low:
            send_text(chat_id, f"⚠️ {msg[:150]}")
        elif "error" in low:
            send_text(chat_id, f"❌ {msg[:150]}")

# handler permanently attach (module load par) — LIVE chat se use hota hai
_loop_logger = logging.getLogger("browser_use.agent.loop")
if not any(isinstance(h, TGStepHandler) for h in _loop_logger.handlers):
    _loop_logger.addHandler(TGStepHandler())

def run_agent(task_text, chat_id=None):
    async def _run():
        from browser_use import Browser, Agent
        from browser_use.llm import ChatOpenAI
        llm = ChatOpenAI(model=LLM_MODEL, api_key=LLM_API_KEY, base_url=LLM_BASE_URL)
        browser = Browser(cdp_url=CDP_URL)
        agent = Agent(task=task_text, llm=llm, browser=browser)
        if chat_id:
            LIVE["chat_id"] = chat_id
        try:
            result = await agent.run()
        finally:
            if chat_id and LIVE.get("chat_id") == chat_id:
                LIVE["chat_id"] = None
        out = [f"status: {result.status} | steps: {result.steps}"]
        if result.text:
            out.append(result.text)
        if result.error:
            out.append(f"error: {result.error[:300]}")
        await browser.close()
        return "\n\n".join(out)
    return asyncio.run(_run())

BROWSER_WORDS = ["http", "khol", "open", "login", "log in", "form", "bhar", "search", "click",
                 "site", "navigate", "page", "captcha", "submit", "browser", "url", "daal",
                 "website", "scrape", "kholo", "open karo", "google", "signin", "sign in"]

def is_browser_task(text):
    t = text.lower()
    if any(w in t for w in BROWSER_WORDS):
        return True
    return False

# ---------- OTP / flow continuation ----------
import re
OTP_RE = re.compile(r"(?:^|[^\d])(\d{4,6})(?:[^\d]|$)")
OTP_WORDS = ["otp", "code", "verify", "send otp", "otp aaya", "otp hai", "submit otp"]

def detect_otp(text):
    """Return (code, is_otp_msg). Code None agar pure text message hai."""
    t = text.strip()
    low = t.lower()
    # explicit OTP words -> continuation
    if any(w in low for w in OTP_WORDS):
        m = OTP_RE.search(t)
        code = m.group(1) if m else None
        return code, True
    # sirf 4-6 digit (OTP hi ho sakta hai) + flow pending
    m = OTP_RE.fullmatch(t)
    if m:
        return m.group(1), True
    return None, False

def set_flow(chat_id, task):
    FLOWS[str(chat_id)] = {"task": task, "site": "", "state": "active", "ts": time.time()}
    save_memory(MEM)

def clear_flow(chat_id):
    FLOWS.pop(str(chat_id), None)
    save_memory(MEM)

def continuation_task(flow, otp_code, user_text):
    """OTP/code ke liye continuation task — pichla context preserve."""
    task = flow.get("task", "")
    if otp_code:
        return (f"Ye kaam continue karo (pichla context): {task}\n"
                f"Ab page par OTP/verification code field hai — usme {otp_code} daalo aur submit/verify karo. "
                f"Agar OTP field abhi visible nahi hai to page ka current state dekho aur sahi field me code daalo.")
    return (f"Ye kaam continue karo (pichla context): {task}\n"
            f"User ne OTP/verification ke liye bheja: {user_text}. "
            f"Page par OTP field me ye code bharo aur submit karo.")

# ---------- handler ----------
def handle(chat_id, text, msg_id):
    if chat_id not in ALLOWED:
        send_text(chat_id, "⛔ is bot ko sirf allowed chats use kar sakte hain.", msg_id)
        return
    text = (text or "").strip()
    if not text:
        return
    low = text.lower()
    if low in ("/start", "/help", "start", "help"):
        send_text(chat_id, "🤖 **Hermes (Glasswing-style)**\n\nNormal baat — Glasswing jaisa jawab.\nBrowser kaam (khol, login, form, search) — agent noVNC Chrome me chalata hai.\n\nExample:\n`pgportal khol ke login karo`\n`aaj kaisa chal raha hai?`", msg_id)
        return
    if low == "/status":
        send_text(chat_id, f"✅ bot live | @Hermes | model {LLM_MODEL} | browser {CDP_URL}", msg_id)
        return
    if low == "/reset":
        HISTORY.pop(str(chat_id), None)
        FLOWS.pop(str(chat_id), None)
        save_memory(MEM)
        send_text(chat_id, "🧹 memory clear ho gayi.", msg_id)
        return

    # --- OTP/code continuation (pichla flow yaad rakho) ---
    otp_code, is_otp = detect_otp(text)
    flow = FLOWS.get(str(chat_id))
    if is_otp and flow and flow.get("state") == "active":
        send_text(chat_id, "🤖 pichla flow yaad hai — OTP bhar raha hoon...", msg_id)
        task = continuation_task(flow, otp_code, text)
        try:
            res = run_agent(task, chat_id=chat_id)
        except Exception as e:
            res = f"❌ agent fail: {e}"
        send_text(chat_id, res, msg_id)
        clear_flow(chat_id)
        h = HISTORY.setdefault(str(chat_id), [])
        h.append({"role": "user", "content": text})
        h.append({"role": "assistant", "content": f"(OTP continuation done) {res[:120]}"})
        HISTORY[str(chat_id)] = h[-20:]
        save_memory(MEM)
        return

    if is_browser_task(text):
        send_text(chat_id, "🤖 agent noVNC Chrome me kaam kar raha hai...", msg_id)
        try:
            res = run_agent(text, chat_id=chat_id)
        except Exception as e:
            res = f"❌ agent fail: {e}"
        send_text(chat_id, res, msg_id)
        # flow yaad rakho (OTP/continue ke liye)
        set_flow(chat_id, text)
        # memory: browser task bhi record (asli task)
        h = HISTORY.setdefault(str(chat_id), [])
        h.append({"role": "user", "content": text})
        h.append({"role": "assistant", "content": f"(browser task done) {res[:120]}"})
        HISTORY[str(chat_id)] = h[-20:]
        save_memory(MEM)
    else:
        send_text(chat_id, persona_reply(chat_id, text), msg_id)

# ---------- main ----------
def main():
    global LAST_UPDATE
    if not TOKEN:
        sys.exit("config.env me TG_TOKEN missing hai")
    info = me()
    log(f"agent-bot(glasswing-style) starting | bot=@{info.get('username','?')} allow={sorted(ALLOWED)} model={LLM_MODEL}")
    while True:
        try:
            r = api("getUpdates", {"offset": LAST_UPDATE + 1, "timeout": 25})
            for u in r.get("result", []):
                LAST_UPDATE = max(LAST_UPDATE, u["update_id"])
                msg = u.get("message") or {}
                chat_id = msg.get("chat", {}).get("id")
                text = msg.get("text") or msg.get("caption") or ""
                msg_id = msg.get("message_id")
                if chat_id and text:
                    POOL.submit(handle, chat_id, text, msg_id)
        except Exception as e:
            log(f"poll error: {e}")
            time.sleep(2)

if __name__ == "__main__":
    main()
