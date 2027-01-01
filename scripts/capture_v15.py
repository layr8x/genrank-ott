#!/usr/bin/env python3
"""v15 — 라이브 빌드 화면 캡처 (docs/screenshots/v15-*.png)

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭으로 찍는다.
  v15-first-1440.png · v15-first-390.png       첫 화면 폴드(영수증 주인공 무회귀)
  v15-battle-round.png                         ⚔️ 10초 배틀 — 포스터 2장 크게 · 1탭 UX
  v15-battle-result.png                        일치율% + 오늘의 1편 + [이거 봤어요] 누른 뒤
  v15-breakeven-1440.png · v15-breakeven-390.png  ⏱ 본전 타이머 — [봤어요]로 편당 단가 하락
  v15-savings-1440.png                         💰 누적 절약 + 주간 내 기록 리포트 + 🔥 연속 배지
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import pathlib
import socketserver
import threading

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.local/chromium-deps/usr/lib/x86_64-linux-gnu:/workspace/work/ct_audit/libs/usr/lib/x86_64-linux-gnu")

from playwright.sync_api import sync_playwright  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "docs/screenshots"
BASE = "http://127.0.0.1:{port}/index.html"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    socketserver.TCPServer.allow_reuse_address = True

    class T(socketserver.ThreadingMixIn, socketserver.TCPServer):
        daemon_threads = True

    httpd = T(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def open_page(ctx, url):
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_selector("#play [data-play-card='a']", timeout=15000)
    pg.wait_for_timeout(400)
    return pg


def settle(pg, ms=900):
    pg.wait_for_timeout(ms)
    # 화면 안에 걸친 포스터만 디코드 완료까지 (lazy 이미지 무한 대기 방지)
    pg.evaluate("() => Promise.all(Array.from(document.images).filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight + 200 && r.bottom > -200 && !i.complete; }).map(i => new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 1500); })))")
    pg.wait_for_timeout(300)


def at_play(pg):
    pg.eval_on_selector("#play", "e => e.scrollIntoView({block:'start'})")
    pg.wait_for_timeout(500)


def main():
    httpd, port = serve()
    url = BASE.format(port=port)
    with sync_playwright() as p:
        br = p.chromium.launch()
        # 1) 첫 화면 (1440 · 390) — 무클릭
        for w, h, name in ((1440, 900, "v15-first-1440.png"), (390, 844, "v15-first-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            settle(pg)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # 2) 배틀 라운드 · 결과 (1440)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        at_play(pg)
        settle(pg, 1200)
        pg.screenshot(path=str(OUT / "v15-battle-round.png"))
        for sd in ("a", "b", "a"):
            pg.click(f'[data-play-card="{sd}"]')
            pg.wait_for_timeout(260)
        pg.wait_for_timeout(400)
        pg.click("[data-play-seen]")
        pg.wait_for_timeout(500)
        at_play(pg)
        settle(pg, 900)
        pg.screenshot(path=str(OUT / "v15-battle-result.png"))
        ctx.close()

        # 3) 본전 타이머 1440 — [봤어요] 3편
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(300)
        at_play(pg)
        ids = pg.evaluate("() => Array.from(document.querySelectorAll('[data-play-wrow]')).map(e => e.dataset.playWrow)")
        for wid in ids[:3]:
            pg.click(f'[data-play-watch="{wid}"]')
            pg.wait_for_timeout(260)
        at_play(pg)
        settle(pg, 900)
        pg.screenshot(path=str(OUT / "v15-breakeven-1440.png"))
        ctx.close()

        # 4) 본전 타이머 390 — [봤어요] 2편
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", device_scale_factor=1)
        pg = open_page(ctx, url)
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(300)
        at_play(pg)
        ids = pg.evaluate("() => Array.from(document.querySelectorAll('[data-play-wrow]')).map(e => e.dataset.playWrow)")
        for wid in ids[:2]:
            pg.click(f'[data-play-watch="{wid}"]')
            pg.wait_for_timeout(260)
        at_play(pg)
        settle(pg, 900)
        pg.screenshot(path=str(OUT / "v15-breakeven-390.png"))
        ctx.close()

        # 5) 누적 절약 1440 — 해지 확정(₩84,000) + WoW 내 찜 변동 2편 + 퀴즈 완료 🔥 1주 연속
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        batt = {"v": 1, "sets": 2, "rounds": 6, "matched": 4, "comparable": 6, "avg": 67, "last": None, "favorites": ["earth-arcade", "frieren"]}
        ctx.add_init_script("try { if (!localStorage.getItem('gr-ott:battle_v1')) localStorage.setItem('gr-ott:battle_v1', " + json.dumps(json.dumps(batt)) + "); } catch (e) {}")
        pg = open_page(ctx, url)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        pg.click('[data-play-cancel="disneyplus"]')
        pg.wait_for_timeout(350)
        # 부록 퀴즈 3문항 답 보기 → 🔥 1주 연속
        pg.click("[data-play-quizgo]")
        pg.wait_for_timeout(800)
        for i in (0, 1, 2):
            pg.click(f'#quiz [data-quiz-tab="{i}"]')
            pg.wait_for_timeout(180)
            pg.click("#quiz [data-quiz-reveal]")
            pg.wait_for_timeout(200)
        pg.wait_for_timeout(400)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        # 부록은 다시 접어 놀이 섹션만 깔끔하게 (사용자가 접은 상태 그대로)
        if pg.evaluate("() => { const b = document.getElementById('appxBody'); return b && !b.hidden; }"):
            pg.click("#appxToggle")
            pg.wait_for_timeout(300)
        at_play(pg)
        settle(pg, 900)
        pg.screenshot(path=str(OUT / "v15-savings-1440.png"))
        ctx.close()
        br.close()
    httpd.shutdown()
    print("captured:", ", ".join(sorted(p.name for p in OUT.glob("v15-*.png"))))


if __name__ == "__main__":
    main()
