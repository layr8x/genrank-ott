#!/usr/bin/env python3
"""v18.0 — 판결 모드(해지 집행 / 본전 회수) · 3라운드 타임머신 성적표 · 신규 발견 2장 · G4 파레토 약칭 캡처

실제 빌드(index.html + assets/bundle/genrank.js)를 로컬 HTTP 로 띄워 실클릭으로 찍는다.
  v18-guilty-1440.png            유죄 [해지 집행 모드] — 선고 배너(빨간 인주 테두리) + 청구서 강조 + 해지 실행 도구 자동 펼침 (1440)
  v18-innocent-1440.png          무죄 [본전 회수 모드] — 선고 배너 + 청구서 (1440)
  v18-innocent-schedule-1440.png 무죄 [본전 회수 모드] — 편성표 카피 전환 + 정주행 체크리스트(1/3편 체크) (1440)
  v18-timemachine-score-390.png  3라운드 성적표 — 당신의 평균 연도 vs AI 2013.6년 · 결과 1줄 복사 (390)
  v18-findings-new-1440.png      신규 발견 증거 6호(합의 vs 외톨이) · 증거 7호(2020+ 1편당 월 요금 ∞) (1440)
  v18-pareto-390.png             390 파레토 카드 이름 약칭(넷플·티빙·웨이브·왓챠) 1~2줄 (390)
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


def open_page(ctx, url):
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_selector("#audit [data-finding]", timeout=15000)
    pg.wait_for_timeout(700)
    pg.evaluate("() => document.fonts.ready")
    try:
        pg.wait_for_function(WF_FADE, timeout=8000)
    except Exception:  # noqa: BLE001
        pass
    pg.wait_for_timeout(200)
    return pg


def unsticky(pg):
    """full_page 캡처 때 sticky 헤더(.nav)가 이미지 가운데 박히지 않게 static 으로 내리고 맨 위로."""
    pg.evaluate("() => { const n = document.querySelector('.nav'); if (n) n.style.position = 'static'; window.scrollTo(0, 0); }")
    pg.wait_for_timeout(200)


def imgs(pg, sel="#schedule img, #court img"):
    pg.evaluate(
        "(sel) => Promise.all(Array.from(document.querySelectorAll(sel)).map((i) => i.complete ? 1 : new Promise((r) => { i.onload = r; i.onerror = r; })))",
        sel,
    )


def main():
    httpd, port = serve()
    base = "http://127.0.0.1:{port}/index.html".format(port=port)
    made = []
    with sync_playwright() as p:
        br = p.chromium.launch()

        # 1) v18-guilty-1440 — 유죄 [해지 집행 모드]
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, base)
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(700)
        box = pg.evaluate("() => { const t = document.querySelector('#top').getBoundingClientRect().top + scrollY; const b = document.querySelector('[data-rcpt-tools]').getBoundingClientRect(); return {top: Math.round(t), bottom: Math.round(b.top + scrollY + Math.min(300, b.height))}; }")
        unsticky(pg)
        pg.screenshot(path=str(OUT / "v18-guilty-1440.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 6), "width": 1440, "height": box["bottom"] - box["top"] + 20})
        made.append("v18-guilty-1440.png")
        ctx.close()

        # 2) v18-innocent-1440 — 무죄 [본전 회수 모드] (배너 + 청구서)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, base + "?v=innocent&ott=tving,disneyplus")
        box = pg.evaluate("() => { const t = document.querySelector('#top').getBoundingClientRect().top + scrollY; const b = document.querySelector('.hx__more').getBoundingClientRect(); return {top: Math.round(t), bottom: Math.round(b.bottom + scrollY)}; }")
        unsticky(pg)
        pg.screenshot(path=str(OUT / "v18-innocent-1440.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 6), "width": 1440, "height": box["bottom"] - box["top"] + 24})
        made.append("v18-innocent-1440.png")
        ctx.close()

        # 3) v18-innocent-schedule-1440 — 편성표 카피 + 정주행 체크리스트(1편 체크)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, base + "?v=innocent&ott=tving,disneyplus")
        pg.click('[data-binge-item="hometown-cha-cha-cha"]')
        pg.wait_for_timeout(350)
        pg.evaluate("() => window.scrollTo(0, document.querySelector('#schedule').getBoundingClientRect().top + scrollY - 60)")
        pg.wait_for_timeout(400)
        imgs(pg, "#schedule img")
        pg.wait_for_timeout(300)
        box = pg.evaluate("() => { const e = document.querySelector('#schedule'); const r = e.getBoundingClientRect(); return {top: Math.round(r.top + scrollY), h: Math.round(r.height)}; }")
        unsticky(pg)
        pg.screenshot(path=str(OUT / "v18-innocent-schedule-1440.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 8), "width": 1440, "height": box["h"] + 16})
        made.append("v18-innocent-schedule-1440.png")
        ctx.close()

        # 4) v18-timemachine-score-390 — 3라운드 성적표 (390)
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR", permissions=["clipboard-read", "clipboard-write"])
        pg = open_page(ctx, base)
        seed = pg.evaluate("() => document.querySelector('[data-tm]').dataset.tmSeed")
        import json as _json
        plan = pg.evaluate("() => Array.from(document.querySelectorAll('[data-tm]')).map(() => 0)") and None
        # 1·2라운드 2021, 3라운드 슬라이더 2010 → 성적표
        for i in range(3):
            if i == 2:
                pg.evaluate("(v) => { const r = document.querySelector('[data-tm-range]'); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(r, String(v)); r.dispatchEvent(new Event('input', {bubbles: true})); }", 2010)
                pg.wait_for_timeout(150)
            pg.click("[data-tm-go]")
            pg.wait_for_timeout(250)
            pg.click("[data-tm-advance]")
            pg.wait_for_timeout(300)
        pg.click("[data-tm-score-copy]")
        pg.wait_for_timeout(300)
        pg.evaluate("() => window.scrollTo(0, document.querySelector('#court').getBoundingClientRect().top + scrollY - 10)")
        pg.wait_for_timeout(300)
        box = pg.evaluate("() => { const e = document.querySelector('.tm'); const r = e.getBoundingClientRect(); return {top: Math.round(r.top + scrollY), h: Math.round(r.height)}; }")
        unsticky(pg)
        pg.screenshot(path=str(OUT / "v18-timemachine-score-390.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 10), "width": 390, "height": box["h"] + 20})
        made.append("v18-timemachine-score-390.png")
        ctx.close()

        # 5) v18-findings-new-1440 — 증거 6호·7호
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, base)
        pg.evaluate("() => window.scrollTo(0, document.querySelector('[data-finding=\"consensus\"]').getBoundingClientRect().top + scrollY - 120)")
        pg.wait_for_timeout(400)
        box = pg.evaluate("""() => { const head = document.querySelector('#audit .audit__head').getBoundingClientRect(); const c5 = document.querySelector('[data-finding="consensus"]').getBoundingClientRect(); const c6 = document.querySelector('[data-finding="newcost"]').getBoundingClientRect(); const m = document.querySelector('.audit__method').getBoundingClientRect(); return {top: Math.round(head.top + scrollY), bottom: Math.round(m.bottom + scrollY)}; }""")
        unsticky(pg)
        pg.screenshot(path=str(OUT / "v18-findings-new-1440.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 18), "width": 1440, "height": box["bottom"] - box["top"] + 36})
        made.append("v18-findings-new-1440.png")
        ctx.close()

        # 6) v18-pareto-390 — 파레토 약칭
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = open_page(ctx, base)
        pg.click("[data-rcpt-pareto] > summary")
        pg.wait_for_timeout(400)
        pg.evaluate("() => window.scrollTo(0, document.querySelector('.hx__more').getBoundingClientRect().top + scrollY - 120)")
        pg.wait_for_timeout(300)
        box = pg.evaluate("() => { const e = document.querySelector('[data-rcpt-pareto]'); const r = e.getBoundingClientRect(); return {top: Math.round(r.top + scrollY), h: Math.round(r.height)}; }")
        unsticky(pg)
        pg.screenshot(path=str(OUT / "v18-pareto-390.png"), full_page=True, clip={"x": 0, "y": max(0, box["top"] - 12), "width": 390, "height": box["h"] + 24})
        made.append("v18-pareto-390.png")
        ctx.close()

        br.close()
    httpd.shutdown()
    for n in made:
        f = OUT / n
        print(f"{n} {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
