#!/usr/bin/env python3
"""v16.1 — 흠 6건 수리 라이브 빌드 화면 캡처 (docs/screenshots/v161-*.png)

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭으로 찍는다.
  v161-first-1440.png · v161-first-390.png · v161-first-320.png   첫 화면 폴드(① 출처 딥링크 한 줄 · ⑥ 여유)
  v161-first-1024.png                                            1024×768 — 알약 줄 폴드 여유
  v161-receipt-src-2x.png                                        영수증 출처 줄 2배 확대(「K-드라마 분야 ↗」 통째)
  v161-empty-receipt-1440.png                                    OTT 0곳 — ② 「이 브라우저에 저장됨」 인라인 SVG(1.5px)
  v161-audit-1440.png · v161-audit-390.png                       ③ AI 추천 감사 — 균형 제목 · 2~3줄 핵심 포인트 · 숫자 강조
  v161-empty-search-1440.png                                     ④ 검색 0건 — 중복 헤더 숨김 · `/` 배지 겹침 0
  v161-battle-result-390.png                                     ⑤ 배틀 결과 AI 편향 진단 보조문 12px·2줄
"""
from __future__ import annotations

import functools
import http.server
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
    pg.wait_for_selector("#receipt", timeout=15000)
    pg.wait_for_timeout(500)
    return pg


def settle(pg, ms=600):
    pg.wait_for_timeout(ms)
    pg.evaluate("() => Promise.all(Array.from(document.images).filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight + 200 && r.bottom > -200 && !i.complete; }).map(i => new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 1500); })))")
    pg.wait_for_timeout(200)


def main():
    httpd, port = serve()
    url = BASE.format(port=port)
    with sync_playwright() as p:
        br = p.chromium.launch()

        # ①⑥ 첫 화면 — 1440 · 390 · 320 · 1024
        for w, h, name in (
            (1440, 900, "v161-first-1440.png"),
            (390, 844, "v161-first-390.png"),
            (320, 720, "v161-first-320.png"),
            (1024, 768, "v161-first-1024.png"),
        ):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            settle(pg)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # ① 영수증 출처 줄 2배 확대
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", device_scale_factor=2)
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.locator("#receipt .rcpt__foot").screenshot(path=str(OUT / "v161-receipt-src-2x.png"))
        ctx.close()

        # ② 빈 영수증 — 「이 브라우저에 저장됨」 SVG 체크
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(250)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "v161-empty-receipt-1440.png"))
        ctx.close()

        # ③ AI 추천 감사 4장 — 데스크톱 · 모바일 전체
        for w, h, name in ((1440, 900, "v161-audit-1440.png"), (390, 844, "v161-audit-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            pg.locator("#audit").scroll_into_view_if_needed()
            pg.wait_for_timeout(400)
            pg.locator("#audit").screenshot(path=str(OUT / name))
            ctx.close()

        # ④ 검색 0건 — 중복 섹션 숨김 · `/` 배지
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(500)
        pg.fill("#searchBox input", "zzzz없는작품")
        pg.wait_for_timeout(700)
        pg.eval_on_selector("#empty", "e => e.scrollIntoView({block:'center'})")
        pg.wait_for_timeout(400)
        settle(pg, 400)
        pg.screenshot(path=str(OUT / "v161-empty-search-1440.png"))
        ctx.close()

        # ⑤ 배틀 결과 → AI 편향 진단 (390)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.eval_on_selector("#play", "e => e.scrollIntoView({block:'start'})")
        pg.wait_for_timeout(400)
        for sd in ("a", "b", "a"):
            pg.click(f'[data-play-card="{sd}"]')
            pg.wait_for_timeout(260)
        pg.wait_for_timeout(450)
        pg.eval_on_selector("#play", "e => e.scrollIntoView({block:'start'})")
        pg.wait_for_timeout(300)
        pg.eval_on_selector("[data-play-diag]", "e => e.scrollIntoView({block:'center'})")
        pg.wait_for_timeout(400)
        settle(pg, 500)
        pg.screenshot(path=str(OUT / "v161-battle-result-390.png"))
        ctx.close()

        br.close()
    httpd.shutdown()
    print("captured:", ", ".join(sorted(x.name for x in OUT.glob("v161-*.png"))))


if __name__ == "__main__":
    main()
