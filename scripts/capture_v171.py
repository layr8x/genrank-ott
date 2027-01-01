#!/usr/bin/env python3
"""v17.1 — R1~R4 · Y1~Y6 전수 수리 화면 캡처 (docs/screenshots/v17-*.png 재촬영 + v171-*.png 신규)

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭으로 찍는다.
  v17-court-1440.png · v17-court-390.png        공식 첫 화면 재촬영 (R2 배지 1줄 · Y6 문구 · Y5 freshbar 정리)
  v17-verdict-revealed-1440.png                  타임머신 반전 + 유죄 스탬프 (1440)
  v17-schedule-1440.png · v17-schedule-390.png   제3막 7일 편성표 (1440 · 390)
  v17-receipt-1440.png                           제2막 청구서 (1440)
  v171-verdict-390.png                           v17.1 — 390 판결 후 (유죄 스탬프 + 공유 버튼)
  v171-receipt-390.png                           v17.1 — 390 청구서 전체 (R3 큰 글자 · R4 다음 자동 갱신)
  v171-audit-390.png · v171-audit-1440.png       v17.1 — 증거 배지 1줄 · Y3 어절 간격 · Y4 문장
  v171-sched-320.png                             v17.1 — 320 3막 제목 TV 아이콘 인라인 (Y2)
  v171-fresh-loading-1440.png                    FreshApp — 「최신 주차 확인 중…」 스켈레톤
  v171-fresh-ok-1440.png                         FreshApp — 「최신 주차 확인됨 · 2026-53주」
  v171-fresh-ok-390.png                          FreshApp — 390 축약 배지 (Y5)
  v171-fresh-slow-1440.png                       FreshApp — 「응답이 느려요…」 + [다시 시도]
  v171-fresh-error-1440.png                      FreshApp — 실패 칩(role=alert) + [다시 시도]
  v171-fresh-offline-390.png                     FreshApp — 오프라인 안내 (390)
"""
from __future__ import annotations

import functools
import http.server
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
WF_FADE = "() => { const f = document.querySelector('[data-freshbar]'); return !f || f.classList.contains('is-gone'); }"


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


def open_page(ctx, url, clean=True, wait_net=True):
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle" if wait_net else "domcontentloaded")
    pg.wait_for_selector("#audit [data-finding]", timeout=15000)
    pg.wait_for_timeout(700)
    pg.evaluate("() => document.fonts.ready")
    if clean:
        # v17.1 Y5 — 「최신 주차 확인됨」 칩은 3.5초 뒤 스스로 사라진다. 공식 캡처는 사라진 뒤를 찍는다.
        try:
            pg.wait_for_function(WF_FADE, timeout=8000)
        except Exception:  # noqa: BLE001
            pass
        pg.wait_for_timeout(200)
    return pg


def main():
    httpd, port = serve()
    url = BASE.format(port=port)
    made = []
    with sync_playwright() as p:
        br = p.chromium.launch()

        # 1) 공식 1440 첫 화면
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.screenshot(path=str(OUT / "v17-court-1440.png")); made.append("v17-court-1440.png")
        ctx.close()

        # 2) 공식 390 첫 화면
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.screenshot(path=str(OUT / "v17-court-390.png")); made.append("v17-court-390.png")
        ctx.close()

        # 3) 1440 — 타임머신 반전 + 유죄 스탬프
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.click("[data-tm-go]")
        pg.wait_for_timeout(350)
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(450)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.wait_for_timeout(250)
        vb = pg.evaluate("() => Math.round(document.querySelector('[data-verdict-out]').getBoundingClientRect().bottom + window.scrollY)")
        pg.screenshot(path=str(OUT / "v17-verdict-revealed-1440.png"), full_page=True, clip={"x": 0, "y": 0, "width": 1440, "height": min(vb + 28, 4200)})
        made.append("v17-verdict-revealed-1440.png")
        ctx.close()

        # 4) 1440 편성표 — 섹션 전체
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.evaluate("() => { const e = document.querySelector('#schedule'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 70); }")
        pg.wait_for_timeout(700)
        pg.evaluate("() => Promise.all(Array.from(document.querySelectorAll('#schedule img')).map((i) => i.complete ? 1 : new Promise((r) => { i.onload = r; i.onerror = r; })))")
        pg.wait_for_timeout(400)
        sh = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().height)")
        top = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().top + window.scrollY)")
        pg.screenshot(path=str(OUT / "v17-schedule-1440.png"), full_page=True, clip={"x": 0, "y": max(0, top - 8), "width": 1440, "height": sh + 16})
        made.append("v17-schedule-1440.png")
        ctx.close()

        # 5) 390 편성표 — 섹션 전체
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        top = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().top + window.scrollY)")
        pg.evaluate("() => window.scrollTo(0, document.querySelector('#schedule').getBoundingClientRect().top + window.scrollY - 60)")
        pg.wait_for_timeout(700)
        pg.evaluate("() => Promise.all(Array.from(document.querySelectorAll('#schedule img')).map((i) => i.complete ? 1 : new Promise((r) => { i.onload = r; i.onerror = r; })))")
        pg.wait_for_timeout(500)
        sh = pg.evaluate("() => Math.round(document.querySelector('#schedule').getBoundingClientRect().height)")
        pg.screenshot(path=str(OUT / "v17-schedule-390.png"), full_page=True, clip={"x": 0, "y": max(0, top - 8), "width": 390, "height": sh + 16})
        made.append("v17-schedule-390.png")
        ctx.close()

        # 6) 1440 제2막 청구서 — 섹션 전체(#top)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        top = pg.evaluate("() => Math.round(document.querySelector('#top').getBoundingClientRect().top + window.scrollY)")
        sh = pg.evaluate("() => Math.round(document.querySelector('#top').getBoundingClientRect().height)")
        pg.screenshot(path=str(OUT / "v17-receipt-1440.png"), full_page=True, clip={"x": 0, "y": max(0, top - 26), "width": 1440, "height": sh + 26})
        made.append("v17-receipt-1440.png")
        ctx.close()

        # 7) v171-verdict-390 — 390 판결 후 (유죄 스탬프 + 요약 + 공유 버튼)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR", permissions=["clipboard-read", "clipboard-write"])
        pg = open_page(ctx, url)
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(450)
        box = pg.evaluate("""() => { const a = document.querySelector('.act2').getBoundingClientRect(); const o = document.querySelector('[data-verdict-out]').getBoundingClientRect(); return {top: Math.round(a.top + scrollY), bottom: Math.round(o.bottom + scrollY)}; }""")
        pg.screenshot(path=str(OUT / "v171-verdict-390.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 10), "width": 390, "height": box["bottom"] - box["top"] + 22})
        made.append("v171-verdict-390.png")
        ctx.close()

        # 8) v171-receipt-390 — 390 청구서 전체 (순간 칩·OTT 칩·청구서·파레토/교체 비교 알약)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        box = pg.evaluate("""() => { const t = document.querySelector('#top .hx__mast').getBoundingClientRect(); const m = document.querySelector('.hx__more').getBoundingClientRect(); return {top: Math.round(t.top + scrollY), bottom: Math.round(m.bottom + scrollY)}; }""")
        pg.screenshot(path=str(OUT / "v171-receipt-390.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 14), "width": 390, "height": box["bottom"] - box["top"] + 30})
        made.append("v171-receipt-390.png")
        ctx.close()

        # 9) v171-audit-390 / 1440 — 배지 1줄 · Y3 어절 간격 · Y4 문장
        for w, h in ((390, 844), (1440, 900)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            pg = open_page(ctx, url)
            box = pg.evaluate("""() => { const a = document.querySelector('#audit .audit__head').getBoundingClientRect(); const cards = document.querySelectorAll('#audit [data-finding]'); const last = cards[1].getBoundingClientRect(); return {top: Math.round(a.top + scrollY), bottom: Math.round(last.bottom + scrollY)}; }""")
            pg.screenshot(path=str(OUT / f"v171-audit-{w}.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 16), "width": w, "height": box["bottom"] - box["top"] + 32})
            made.append(f"v171-audit-{w}.png")
            ctx.close()

        # 10) v171-sched-320 — 320 3막 제목 TV 아이콘 인라인 (Y2)
        ctx = br.new_context(viewport={"width": 320, "height": 720}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, url)
        pg.evaluate("() => { const e = document.querySelector('#schedule'); window.scrollTo(0, e.getBoundingClientRect().top + window.scrollY - 74); }")
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "v171-sched-320.png"))
        made.append("v171-sched-320.png")
        ctx.close()

        # 11) FreshApp 상태 증빙 — v171-fresh-*.png
        # 11a) 로딩 (응답 보류 350ms)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        ctx.route("**/assets/freshness.json", lambda route: None)
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / "v171-fresh-loading-1440.png")); made.append("v171-fresh-loading-1440.png")
        ctx.close()

        # 11b) 정상 — 「최신 주차 확인됨 · 2026-53주」 (1440)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(OUT / "v171-fresh-ok-1440.png")); made.append("v171-fresh-ok-1440.png")
        ctx.close()

        # 11c) 정상 — 390 축약 배지 (Y5)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(350)
        pg.screenshot(path=str(OUT / "v171-fresh-ok-390.png")); made.append("v171-fresh-ok-390.png")
        ctx.close()

        # 11d) 3.5초 무응답 — 「응답이 느려요…」 + [다시 시도]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")

        def stall(route):
            time.sleep(9)
            try:
                route.abort()
            except Exception:  # noqa: BLE001
                pass

        ctx.route("**/assets/freshness.json", stall)
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(4400)
        pg.screenshot(path=str(OUT / "v171-fresh-slow-1440.png")); made.append("v171-fresh-slow-1440.png")
        ctx.close()

        # 11e) 가져오기 실패 — 오류 칩 + [다시 시도]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        ctx.route("**/assets/freshness.json", lambda route: route.abort())
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(1000)
        pg.screenshot(path=str(OUT / "v171-fresh-error-1440.png")); made.append("v171-fresh-error-1440.png")
        ctx.close()

        # 11f) 오프라인 — 390
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(500)
        ctx.set_offline(True)
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT / "v171-fresh-offline-390.png")); made.append("v171-fresh-offline-390.png")
        ctx.close()

        br.close()
    httpd.shutdown()
    for n in made:
        f = OUT / n
        print(f"{n} {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
