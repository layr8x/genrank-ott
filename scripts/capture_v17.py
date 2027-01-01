#!/usr/bin/env python3
"""v17 — 「AI 추천 청문회」 3막 화면 캡처 (docs/screenshots/v17-*.png)

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭으로 찍는다.
  v17-court-1440.png              제1막 첫 화면 (호외 마스트헤드 + 피고석 + 타임머신) 1440×900
  v17-court-390.png               모바일 첫 화면 390×844
  v17-verdict-revealed-1440.png   타임머신 반전 + [유죄] 인주 스탬프 + 판결문 1줄 (위→아래 연결)
  v17-schedule-1440.png           제3막 7일 TV 편성표 · 빨간 결방 도장
  v17-schedule-390.png            모바일 편성표
  v17-receipt-1440.png            제2막 피해자 손해배상 청구서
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
    pg.wait_for_selector("#audit [data-finding]", timeout=15000)
    pg.wait_for_timeout(900)
    pg.evaluate("() => document.fonts.ready")
    return pg


def main():
    httpd, port = serve()
    url = BASE.format(port=port)
    with sync_playwright() as p:
        br = p.chromium.launch()
        # 1) 1440 첫 화면
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.screenshot(path=str(OUT / "v17-court-1440.png"))
        ctx.close()

        # 2) 390 첫 화면
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.screenshot(path=str(OUT / "v17-court-390.png"))
        ctx.close()

        # 3) 1440 — 타임머신 반전 + 유죄 스탬프 (한 장에 위→아래로)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.click("[data-tm-go]")
        pg.wait_for_timeout(350)
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(450)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.wait_for_timeout(250)
        pg.evaluate("() => { const f = document.querySelector('[data-freshbar]'); if (f) f.style.display = 'none'; }")
        vb = pg.evaluate("() => Math.round(document.querySelector('[data-verdict-out]').getBoundingClientRect().bottom + window.scrollY)")
        pg.screenshot(path=str(OUT / "v17-verdict-revealed-1440.png"), full_page=True, clip={"x": 0, "y": 0, "width": 1440, "height": min(vb + 28, 4200)})
        ctx.close()

        # 4) 1440 편성표 — 섹션 전체
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.evaluate("() => { const e = document.querySelector('#schedule'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 70); }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => Promise.all(Array.from(document.querySelectorAll('#schedule img')).map((i) => i.complete ? 1 : new Promise((r) => { i.onload = r; i.onerror = r; })))")
        pg.wait_for_timeout(400)
        pg.evaluate("() => { const f = document.querySelector('[data-freshbar]'); if (f) f.style.display = 'none'; }")
        sh = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().height)")
        top = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().top + window.scrollY)")
        pg.screenshot(path=str(OUT / "v17-schedule-1440.png"), full_page=True, clip={"x": 0, "y": max(0, top - 8), "width": 1440, "height": sh + 16})
        ctx.close()

        # 5) 390 편성표 — 섹션 전체
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        top = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().top + window.scrollY)")
        pg.evaluate("() => window.scrollTo(0, document.querySelector('#schedule').getBoundingClientRect().top + window.scrollY - 60)")
        pg.wait_for_timeout(700)
        pg.evaluate("() => Promise.all(Array.from(document.querySelectorAll('#schedule img')).map((i) => i.complete ? 1 : new Promise((r) => { i.onload = r; i.onerror = r; })))")
        pg.wait_for_timeout(500)
        pg.evaluate("() => { const f = document.querySelector('[data-freshbar]'); if (f) f.style.display = 'none'; }")
        sh = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().height)")
        pg.screenshot(path=str(OUT / "v17-schedule-390.png"), full_page=True, clip={"x": 0, "y": max(0, top - 8), "width": 390, "height": sh + 16})
        ctx.close()

        # 6) 1440 제2막 청구서 — 판결·청구서 섹션 전체(#top)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        top = pg.evaluate("() => Math.round(document.querySelector('#top').getBoundingClientRect().top + window.scrollY)")
        sh = pg.evaluate("() => Math.round(document.querySelector('#top').getBoundingClientRect().height)")
        pg.screenshot(path=str(OUT / "v17-receipt-1440.png"), full_page=True, clip={"x": 0, "y": max(0, top - 26), "width": 1440, "height": sh + 26})
        ctx.close()

        br.close()
    httpd.shutdown()
    for n in ("v17-court-1440.png", "v17-court-390.png", "v17-verdict-revealed-1440.png", "v17-schedule-1440.png", "v17-schedule-390.png", "v17-receipt-1440.png"):
        f = OUT / n
        print(f"{n} {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
