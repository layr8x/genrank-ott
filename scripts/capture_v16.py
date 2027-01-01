#!/usr/bin/env python3
"""v16 — 라이브 빌드 화면 캡처 (docs/screenshots/v16-*.png)

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭·실지연·실차단으로 찍는다.
  v16-first-1440.png · v16-first-390.png · v16-first-320.png   첫 화면 폴드(영수증 + 원문 딥링크 3종)
  v16-receipt-src-2x.png                                       영수증 출처 줄 2배 확대(딥링크 가독성)
  v16-audit-1440.png · v16-audit-390.png                       AI 추천 감사 4장(데스크톱·모바일 전체)
  v16-play-tabs-1440.png · v16-play-tabs-390.png               탭 3개 — 라인 SVG 아이콘(이모지 0)
  v16-battle-result-1440.png · v16-battle-result-390.png       3탭 결과 + AI 편향 진단
  v16-fresh-loading-1440.png                                   freshness 1.6s 지연 — 스켈레톤 + 「최신 주차 확인 중…」
  v16-fresh-slow-1440.png                                      3.5초 무응답 — 「응답이 느려요…」 + [다시 시도]
  v16-fresh-error-1440.png                                     가져오기 실패 — 오류 칩 + [다시 시도]
  v16-fresh-offline-390.png                                    오프라인 안내
  v16-empty-receipt-1440.png                                   OTT 0곳 — 빈 영수증 + [예시로 보기]
  v16-empty-search-1440.png                                    검색 0건 — 빈 상태 + 복구 버튼
  v16-empty-play-390.png                                       본전 타이머 0편 — 「아직 본 작품 없음」
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import pathlib
import socketserver
import threading
import time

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


def open_page(ctx, url, wait_net=True):
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle" if wait_net else "domcontentloaded")
    pg.wait_for_selector("#receipt", timeout=15000)
    pg.wait_for_timeout(500)
    return pg


def settle(pg, ms=800):
    pg.wait_for_timeout(ms)
    pg.evaluate("() => Promise.all(Array.from(document.images).filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight + 200 && r.bottom > -200 && !i.complete; }).map(i => new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 1500); })))")
    pg.wait_for_timeout(250)


def main():
    httpd, port = serve()
    url = BASE.format(port=port)
    with sync_playwright() as p:
        br = p.chromium.launch()

        # 1) 첫 화면 1440 · 390 · 320 — 최신 확인 칩이 사라진 뒤(4.2s) 깨끗한 폴드
        for w, h, name in ((1440, 900, "v16-first-1440.png"), (390, 844, "v16-first-390.png"), (320, 720, "v16-first-320.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            settle(pg)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # 2) 영수증 출처 줄 2배 확대 (딥링크 가독성 검수용)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", device_scale_factor=2)
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.locator("#receipt .rcpt__foot").screenshot(path=str(OUT / "v16-receipt-src-2x.png"))
        ctx.close()

        # 3) AI 추천 감사 4장 — 데스크톱 전체 · 모바일 전체
        for w, h, name in ((1440, 900, "v16-audit-1440.png"), (390, 844, "v16-audit-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            pg.locator("#audit").scroll_into_view_if_needed()
            pg.wait_for_timeout(400)
            pg.locator("#audit").screenshot(path=str(OUT / name))
            ctx.close()

        # 4) 놀이 탭 3개 — 라인 SVG 아이콘 (1440 · 390)
        for w, h, name in ((1440, 900, "v16-play-tabs-1440.png"), (390, 844, "v16-play-tabs-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = open_page(ctx, url)
            pg.wait_for_timeout(3900)
            pg.eval_on_selector("#play", "e => e.scrollIntoView({block:'start'})")
            pg.wait_for_timeout(500)
            settle(pg, 900)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # 5) 배틀 결과 + AI 편향 진단 (1440 · 390)
        for w, h, name in ((1440, 900, "v16-battle-result-1440.png"), (390, 844, "v16-battle-result-390.png")):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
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
            settle(pg, 700)
            pg.screenshot(path=str(OUT / name))
            ctx.close()

        # 6) 느린 응답 — freshness 응답을 붙잡아 둔 채 600ms: 스켈레톤 + 「최신 주차 확인 중…」
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.route("**/assets/freshness.json", lambda route: None)  # 응답 보류 (테스트가 붙잡고 있는 상태)
        pg = open_page(ctx, url, wait_net=False)
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(OUT / "v16-fresh-loading-1440.png"))
        ctx.close()

        # 6b) 정상 응답 — 「최신 주차 확인됨 · 2026-53주」 칩 (3.5초 보였다가 사라진다)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(OUT / "v16-fresh-ok-1440.png"))
        ctx.close()

        # 7) 3.5초 무응답 — 「응답이 느려요…」 + [다시 시도]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")

        def stall(route):
            time.sleep(9)
            try:
                route.abort()
            except Exception:  # noqa: BLE001
                pass

        ctx.route("**/assets/freshness.json", stall)
        pg = open_page(ctx, url, wait_net=False)
        pg.wait_for_timeout(4400)
        pg.screenshot(path=str(OUT / "v16-fresh-slow-1440.png"))
        ctx.close()

        # 8) 가져오기 실패 — 오류 칩 + [다시 시도]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.route("**/assets/freshness.json", lambda route: route.abort())
        pg = open_page(ctx, url, wait_net=False)
        pg.wait_for_timeout(1000)
        pg.screenshot(path=str(OUT / "v16-fresh-error-1440.png"))
        ctx.close()

        # 9) 오프라인 — 390
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(500)
        ctx.set_offline(True)
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "v16-fresh-offline-390.png"))
        ctx.close()

        # 10) 빈 영수증 — OTT 0곳 + [예시로 보기]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(250)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "v16-empty-receipt-1440.png"))
        ctx.close()

        # 11) 검색 0건 — 빈 상태 + [필터 초기화]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(500)
        pg.fill("#searchBox input", "zzzz없는작품")
        pg.wait_for_timeout(700)
        pg.eval_on_selector("#empty", "e => e.scrollIntoView({block:'center'})")
        pg.wait_for_timeout(400)
        settle(pg, 500)
        pg.screenshot(path=str(OUT / "v16-empty-search-1440.png"))
        ctx.close()

        # 12) 본전 타이머 0편 빈 상태 — 390
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        pg = open_page(ctx, url)
        pg.wait_for_timeout(3900)
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(300)
        pg.eval_on_selector("#play", "e => e.scrollIntoView({block:'start'})")
        pg.wait_for_timeout(450)
        settle(pg, 500)
        pg.screenshot(path=str(OUT / "v16-empty-play-390.png"))
        ctx.close()

        br.close()
    httpd.shutdown()
    print("captured:", ", ".join(sorted(p.name for p in OUT.glob("v16-*.png"))))


if __name__ == "__main__":
    main()
