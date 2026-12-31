"""Capture crisp 1440x900 desktop screenshots of the live KURAL app via Chrome DevTools Protocol."""
from __future__ import annotations

import asyncio
import base64
import json
from pathlib import Path
import subprocess
import tempfile
import time
import urllib.request

import websockets

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
BASE_URL = "http://127.0.0.1:5173"
OUT_DIRS = [
    Path(r"D:\KURAL-OpenVerse-26\OpenVerse_26_Final_Submission\Project_Screenshots"),
    Path(r"D:\KURAL-OpenVerse-26\docs\screenshots"),
]


class CDP:
    def __init__(self, ws_url: str):
        self.ws_url = ws_url
        self.ws = None
        self.msg_id = 0

    async def __aenter__(self):
        self.ws = await websockets.connect(self.ws_url, max_size=50 * 1024 * 1024)
        await self.call("Page.enable")
        await self.call("Runtime.enable")
        await self.call("Emulation.setDeviceMetricsOverride", {
            "width": 1440, "height": 900, "deviceScaleFactor": 1, "mobile": False
        })
        return self

    async def __aexit__(self, *args):
        if self.ws:
            await self.ws.close()

    async def call(self, method: str, params: dict | None = None):
        self.msg_id += 1
        mid = self.msg_id
        await self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            raw = await self.ws.recv()
            msg = json.loads(raw)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"CDP error in {method}: {msg['error']}")
                return msg.get("result", {})

    async def goto(self, url: str, wait: float = 2.0):
        await self.call("Page.navigate", {"url": url})
        await asyncio.sleep(wait)

    async def js(self, expr: str):
        res = await self.call("Runtime.evaluate", {"expression": expr, "returnByValue": True, "awaitPromise": True})
        return res.get("result", {}).get("value")

    async def shot(self, filename: str, scroll_y: int | None = None):
        if scroll_y is not None:
            await self.js(f"window.scrollTo(0, {scroll_y});")
            await asyncio.sleep(0.6)
        res = await self.call("Page.captureScreenshot", {"format": "png"})
        data = base64.b64decode(res["data"])
        for d in OUT_DIRS:
            d.mkdir(parents=True, exist_ok=True)
            (d / filename).write_bytes(data)
        print(f"Captured {filename} ({len(data)} bytes)")

    async def click_scenario(self, title_substr: str, timeout: float = 90.0):
        clicked = await self.js(f"""
        (() => {{
          const btns = Array.from(document.querySelectorAll('button'));
          const b = btns.find(el => el.innerText.includes({json.dumps(title_substr)}));
          if (b) {{ b.click(); return true; }}
          return false;
        }})()
        """)
        if not clicked:
            print(f"WARN: button not found for {title_substr}")
            return False
        t0 = time.time()
        await asyncio.sleep(1.5)
        while time.time() - t0 < timeout:
            txt = await self.js("document.body.innerText")
            if ("Running live RoBERTa-large inference" not in txt
                and "Running scenario" not in txt
                and "KURAL response" in txt):
                await asyncio.sleep(1.2)
                return True
            await asyncio.sleep(1.0)
        print(f"WARN: timed out waiting for {title_substr}")
        return False

    async def scroll_to_heading(self, text_substr: str, offset: int = -110):
        await self.js(f"""
        (() => {{
          const els = Array.from(document.querySelectorAll('h1, h2, h3, div, p'));
          const el = els.find(e => e.children.length === 0 && e.innerText && e.innerText.includes({json.dumps(text_substr)}));
          if (el) {{
            const y = el.getBoundingClientRect().top + window.scrollY + ({offset});
            window.scrollTo(0, Math.max(0, y));
            return y;
          }}
          return -1;
        }})()
        """)
        await asyncio.sleep(0.8)


async def run():
    tmp = tempfile.mkdtemp(prefix="kural_cdp_")
    port = 9229
    proc = subprocess.Popen([
        CHROME,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={tmp}",
        f"--remote-debugging-port={port}",
        "--window-size=1440,900",
        "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        ws_url = None
        for _ in range(30):
            try:
                tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=2).read())
                if tabs:
                    ws_url = tabs[0]["webSocketDebuggerUrl"]
                    break
            except Exception:
                await asyncio.sleep(0.3)
        if not ws_url:
            raise RuntimeError("Could not connect to Chrome DevTools")

        # Clean old small screenshots first? Keep overwrite clean by saving exact set below.
        async with CDP(ws_url) as cdp:
            # 1. Landing page
            await cdp.goto(f"{BASE_URL}/", 2.0)
            await cdp.shot("01_landing.png", 0)

            # 2. Demo overview
            await cdp.goto(f"{BASE_URL}/demo", 2.5)
            await cdp.shot("02_demo_home.png", 0)

            # 3. Scenario 1: Exam Stress (live RoBERTa)
            ok1 = await cdp.click_scenario("Scenario 1")
            if ok1:
                await cdp.scroll_to_heading("Student message", -110)
                await cdp.shot("03_exam_stress_results.png")
                await cdp.scroll_to_heading("Seven-dimensional profile", -110)
                await cdp.shot("04_7d_radar_probs.png")
                await cdp.scroll_to_heading("Why this insight?", -110)
                await cdp.shot("05_explainability_recommendations.png")

            # 4. Scenario 2: Progressive Academic Exhaustion (TEDA, ESI, ABRE, Emotional Journey)
            await cdp.js("window.scrollTo(0, 0);")
            await asyncio.sleep(0.4)
            ok2 = await cdp.click_scenario("Scenario 2")
            if ok2:
                await cdp.scroll_to_heading("ABRE Burnout Risk", -160)
                await cdp.shot("06_exhaustion_burnout_teda_esi_abre.png")
                await cdp.scroll_to_heading("Emotional journey across sessions", -110)
                await cdp.shot("07_emotional_journey_exhaustion.png")

            # 5. Scenario 3: Emotional Recovery
            await cdp.js("window.scrollTo(0, 0);")
            await asyncio.sleep(0.4)
            ok3 = await cdp.click_scenario("Scenario 3")
            if ok3:
                await cdp.scroll_to_heading("Student message", -110)
                await cdp.shot("08_emotional_recovery.png")
                await cdp.scroll_to_heading("Emotional journey across sessions", -110)
                await cdp.shot("09_emotional_journey_recovery.png")

            # 6. AI Transparency & About (Team ThinkInnov)
            await cdp.goto(f"{BASE_URL}/ai-transparency", 1.8)
            await cdp.shot("10_ai_transparency.png", 0)

            await cdp.goto(f"{BASE_URL}/about", 1.8)
            await cdp.scroll_to_heading("Team ThinkInnov", -140)
            await cdp.shot("11_about_team.png")

            # 7. Chat interface (login via API in browser localStorage if demo user works)
            await cdp.goto(f"{BASE_URL}/login", 1.5)
            logged = await cdp.js("""
            (async () => {
              try {
                const r = await fetch('/api/auth/login', {
                  method: 'POST',
                  headers: {'Content-Type': 'application/json'},
                  body: JSON.stringify({email: 'student@kural.ai', password: 'student123'})
                });
                if (!r.ok) return false;
                const d = await r.json();
                localStorage.setItem('kural_token', d.access_token);
                localStorage.setItem('kural_user', JSON.stringify(d.user));
                return true;
              } catch { return false; }
            })()
            """)
            if logged:
                await cdp.goto(f"{BASE_URL}/chat", 2.0)
                await cdp.shot("12_chat_interface.png", 0)
            else:
                await cdp.shot("12_login_page.png", 0)

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    asyncio.run(run())
