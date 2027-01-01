#!/usr/bin/env python3
"""v16.2 — R1·R2 + Y1~Y10 전수 수리 화면 캡처 (docs/screenshots/v162-*.png)

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭으로 찍는다.
  v162-both-open-1440.png · v162-both-open-390.png   R1 파레토+교체 비교 동시 펼침 — 겹침 0 세로 스택
  v162-appx-tabs-390.png · v162-appx-tabs-320.png    Y1 모바일 부록 탭 2×2 그리드
  v162-audit-1440.png · v162-audit-390.png           R2·Y3·Y4·Y5·Y6·Y7 감사 카드 문구·줄바꿈
  v162-first-320.png                                 첫 화면 320×720 회귀 0 (Y2 폴드 유지)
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


def main():
    httpd, port = serve()
    url = BASE.format(port=port)
    with sync_playwright() as p:
        br = p.chromium.launch()

        # R1 — 두 아코디언 동시 펼침 (1440 · 390)
        for w, h, name in ((1440, 900, "v162-both-open-1440.png"), (390, 844, "v162-both-open-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            pg.click("[data-rcpt-pareto] > summary")
            pg.wait_for_timeout(350)
            pg.click("[data-rcpt-cmp] > summary")
            pg.wait_for_timeout(400)
            pg.eval_on_selector(".hx__more", "e => e.scrollIntoView({block: 'end'})")
            pg.wait_for_timeout(400)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # Y1 — 모바일 부록 탭 2×2 (390 · 320)
        for w, h, name in ((390, 844, "v162-appx-tabs-390.png"), (320, 720, "v162-appx-tabs-320.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(600)
            pg.eval_on_selector(".appx__tabsWrap", "e => e.scrollIntoView({block: 'start'})")
            pg.wait_for_timeout(400)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # 감사 4장 — R2·Y3·Y4·Y5·Y6·Y7 (1440 · 390)
        for w, h, name in ((1440, 900, "v162-audit-1440.png"), (390, 844, "v162-audit-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            pg.locator("#audit").scroll_into_view_if_needed()
            pg.wait_for_timeout(400)
            pg.locator("#audit").screenshot(path=str(OUT / name))
            ctx.close()

        # 첫 화면 320×720 (Y2 폴드 회귀 0)
        ctx = br.new_context(viewport={"width": 320, "height": 720}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.screenshot(path=str(OUT / "v162-first-320.png"))
        ctx.close()

        br.close()
    httpd.shutdown()
    print("captured:", ", ".join(sorted(x.name for x in OUT.glob("v162-*.png"))))


if __name__ == "__main__":
    main()
