#!/usr/bin/env python3
"""
browser-use + noVNC Chrome integration
======================================
Ye script browser-use ko tere noVNC wale Chrome (CDP :9222) se jodta hai.
Jab browser-use ka agent kuch karta hai, wo USI visible Chrome me hota hai
jo tu noVNC me dekh raha hai. Existing WorkBuddy session untouched rehta hai.

Usage:
  python3 browser-use-integration.py            # sirf connect + verify
  python3 browser-use-integration.py --agent "task text here"   # agent chalao
"""

import asyncio
import sys
import argparse

from browser_use import Browser, Agent


# noVNC wale Chrome ka CDP endpoint (loopback only)
CDP_URL = "http://127.0.0.1:9222"


# --- LLM: yahan apna OpenAI-compatible endpoint daal (LLM key) ---
# Agar tuze apni key hai, yahan set kar. Warna browser-use Cloud ya koi bhi
# ChatOpenAI/ChatAnthropic/ChatGoogle wrapper use kar.
def make_llm():
    """OpenAI-compatible LLM (browser-use Agent ke liye)."""
    from browser_use.llm import ChatOpenAI
    import os
    api_key = os.environ.get("LLM_API_KEY", "")
    base_url = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
    model = os.environ.get("LLM_MODEL", "gpt-4o-mini")
    return ChatOpenAI(model=model, api_key=api_key, base_url=base_url)


async def verify_connect():
    """Sirf connect + browser info verify."""
    print(f"[*] Connecting to noVNC Chrome via CDP: {CDP_URL}")
    browser = Browser(cdp_url=CDP_URL)
    await browser.start()
    print("[+] Connected ✅  browser-use → noVNC Chrome (CDP)")
    print("[+] Chrome session attached. Existing tabs untouched.")
    await browser.close()
    print("[+] Done. (Browser connection verified)")


async def run_agent(task_text):
    """Agent ko noVNC Chrome me chalao."""
    print(f"[*] Agent task: {task_text}")
    llm = make_llm()
    browser = Browser(cdp_url=CDP_URL)
    agent = Agent(task=task_text, llm=llm, browser=browser)
    result = await agent.run()
    print("[+] Agent result:", result)
    await browser.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent", help="Agent task text")
    args = parser.parse_args()

    if args.agent:
        asyncio.run(run_agent(args.agent))
    else:
        asyncio.run(verify_connect())


if __name__ == "__main__":
    main()
