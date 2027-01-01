#!/usr/bin/env python3
"""v17 — 「AI 추천 청문회」 3막 완전체 자동 감사 (실제 빌드 · 실제 클릭 · 실제 슬라이더 드래그).

  A. 5해상도(1440×900 · 1280×800 · 1024×768 · 390×844 · 320×720)
     가로 넘침 0 · 콘솔/JS 오류 0 · 실패 요청 0 · h1 1개 「AI 추천 청문회」 · Hahmlet 로드 · DOM 이모지 0
     1440×900 · 390×844: 첫 화면 폴드 안에 호외 마스트헤드 + 피고석 6곳 + 제1호 증거 타임머신
     (포스터·제목·슬라이더·[연도 판정 확인]·GenRank 원문 딥링크) 이 온전히 들어온다.
  A2. 빌드 HTML 71쪽 전수 이모지 0 (+ 체크 글리프 0) · 번들 체크 글리프 0
  B. 타임머신 — 슬라이더를 1994 로 밀고 [연도 판정 확인] → 「당신 예상: 1994년 → 실제: 1994년 (32년 전!) — 정확해요!」
     2021 로 되돌리고 확인 → 「당신 예상: 2021년 → 실제: 1994년 (32년 전!)」 · 평균 2013.6년작 · 12.4년 전
     [다른 증거 작품] 9번 순환 = AI 1위 9편 전부 · 링크 = 그 작품 GenRank 원문 (Python court.py 와 같은 문장)
  C. 피고석 AI 6곳 — 6개 버튼 클릭 → 기소 사실·모델·가중치·원문 링크 == Python defendants()
  D. 제2막 판결 — [유죄] → 인주 스탬프 「유죄」 + 사건번호 2026-W53 + 요약 1줄 + localStorage gr-ott:verdict_v1
     [판결문 공유 링크 복사] → 클립보드 ?v=guilty&ott=tving,disneyplus · [무죄] 전환 · ?ott=watcha&v=guilty 복원 ·
     localStorage 차단(프라이빗 모드) 메모리 폴백
  E. 제3막 편성표 — 데모 3편 방송 · 6편 결방 요약 · 7일 칸 + 주말 2부 2장 = 9편 · 빨간 결방 도장 6개 ·
     [넷플릭스 추가해 결방 채우기] 1탭 → 8편 방송 · 1편 결방 + 청구서 실시간 연동 · 구독 없음 0·9 → 채우기 7·2
  F. WCAG AA 대비(홈 전체·상태 후·390) 0건 미달 · ₩ 금액 자간 ≥ 0(음수 0) · tabular-nums · keep-all
  G. R1 무회귀 — 파레토 + 교체 비교 동시 펼침 겹침 0px² · 세로 스택
결과: docs/screenshots/audit-v17-report.json · 실패 시 exit 1.
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import pathlib
import re
import socketserver
import sys
import threading
import time

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/.local/chromium-deps/usr/lib/x86_64-linux-gnu:/workspace/work/ct_audit/libs/usr/lib/x86_64-linux-gnu")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import court as C  # noqa: E402
import schedule as S  # noqa: E402
import receipt as RC  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
TM = C.time_machine(DS)
DEFS = C.defendants(DS)
DEFL = {d["key"]: d for d in DEFS["list"]}
KEYS = [o["key"] for o in DS["otts"]]
NAMES = {o["key"]: o["name"] for o in DS["otts"]}
BY_ID = {w["id"]: w for w in DS["works"]}
TOP1 = [BY_ID[i] for i in DS["top1_ids"]]
DEMO = ["tving", "disneyplus"]
DEMO_S = S.build_schedule(DS, DEMO, False)
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
DEMO_RCPT = RC.compute_receipt(DS, PRICING, {"otts": DEMO, "none": False})
MODE_G = C.mode_info("guilty", DEMO_RCPT["monthly"], DEMO_RCPT["waste_yearly"], DEMO_S["airing"], DEMO_S["total"])
MODE_I = C.mode_info("innocent", DEMO_RCPT["monthly"], DEMO_RCPT["waste_yearly"], DEMO_S["airing"], DEMO_S["total"])
DEMO_AIR = [it for it in DEMO_S["items"] if it["on"]]

EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF\u231A-\u23FF\u3030\u303D\u3297\u3299\u203C\u2049\u2139\u24C2]")
EMOJI_JS = "() => { const re = /[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{FE0F}\\u{200D}\\u{2B00}-\\u{2BFF}\\u{231A}-\\u{23FF}\\u{2705}\\u{2713}\\u{2714}\\u{2716}\\u{2717}]/u; const out = []; const push = (k, v) => { if (v && re.test(v)) out.push([k, v.slice(0, 40)]); }; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const t = n.textContent; if (re.test(t)) out.push(['text', t.trim().slice(0, 40)]); } document.querySelectorAll('[aria-label],[title],[placeholder],[alt]').forEach((e) => { for (const a of ['aria-label', 'title', 'placeholder', 'alt']) push(a, e.getAttribute(a)); }); return out; }"

CONTRAST_JS = """() => {
  const parse = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(',').map((x) => parseFloat(x)); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const over = (f, b) => ({r: f.r * f.a + b.r * (1 - f.a), g: f.g * f.a + b.g * (1 - f.a), b: f.b * f.a + b.b * (1 - f.a), a: 1});
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const bgOf = (e) => { let n = e; const layers = []; while (n && n !== document.documentElement) { if (n.classList && (n.classList.contains('rcpt__paper') || n.classList.contains('todayplay__paper'))) { layers.push({r: 243, g: 239, b: 230, a: 1}); break; } const c = parse(getComputedStyle(n).backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a >= 0.999) break; } n = n.parentElement; } let base = {r: 237, g: 230, b: 214, a: 1}; for (let i = layers.length - 1; i >= 0; i--) base = over(layers[i], base); return base; };
  const out = [];
  document.querySelectorAll('body.page--home main *, body.page--home .freshbar, body.page--home .freshbar *').forEach((e) => {
    if (e.closest('[hidden]') || e.closest('.sr-only') || e.closest('[aria-hidden="true"]')) return;
    if (e.closest('details:not([open])') && !e.closest('summary')) return;
    const own = Array.from(e.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' ');
    if (!own) return;
    const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
    const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return;
    let op = 1, n = e; while (n && n !== document.body) { op *= parseFloat(getComputedStyle(n).opacity || '1'); n = n.parentElement; }
    if (op < 0.5) return;
    const fg0 = parse(cs.color); if (!fg0) return; const bg = bgOf(e); const fg = over(fg0, bg); const L1 = Math.max(lum(fg), lum(bg)), L2 = Math.min(lum(fg), lum(bg)); const cr = (L1 + 0.05) / (L2 + 0.05);
    const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight) || 400; const large = fs >= 24 || (fs >= 18.66 && fw >= 700); const need = large ? 3.0 : 4.5;
    if (cr < need) out.push([String(e.className).slice(0, 36), own.slice(0, 22), cs.color, 'rgb(' + Math.round(bg.r) + ',' + Math.round(bg.g) + ',' + Math.round(bg.b) + ')', Math.round(cr * 100) / 100, fs]);
  });
  return out.slice(0, 12);
}"""

SET_RANGE_JS = """(v) => { const r = document.querySelector('[data-tm-range]'); const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(r, String(v)); r.dispatchEvent(new Event('input', {bubbles: true})); }"""

results: list[dict] = []


def ok(cond: bool, group: str, msg: str):
    results.append({"group": group, "ok": bool(cond), "msg": msg})
    return bool(cond)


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


def js(pg, src, arg=None):
    return pg.evaluate(src, arg)


def main() -> int:
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/index.html"

    with sync_playwright() as br_p:
        br = br_p.chromium.launch()

        # ══ A·5해상도 ══
        for w, h in ((1440, 900), (1280, 800), (1024, 768), (390, 844), (320, 720)):
            g = f"A·{w}×{h}"
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            errs, badreq = [], []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("requestfailed", lambda r: badreq.append(f"{r.method} {r.url}"))
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit [data-finding]", timeout=15000)
            pg.wait_for_timeout(700)
            emoji = js(pg, EMOJI_JS)
            ok(len(emoji) == 0, g, f"DOM 이모지 0 — {emoji[:3]}")
            d = js(pg, """() => { const q = (s) => document.querySelector(s); const bx = (s) => { const e = q(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: Math.round(r.top), b: Math.round(r.bottom), l: Math.round(r.left), r: Math.round(r.right), h: Math.round(r.height)}; };
              const ord = (id) => { const e = document.getElementById(id); return e ? Math.round(e.getBoundingClientRect().top + window.scrollY) : null; };
              const h1 = q('#h1'); const cs = h1 ? getComputedStyle(h1) : null;
              return {sw: document.documentElement.scrollWidth, iw: innerWidth, h1n: document.querySelectorAll('h1').length, h1: h1 ? h1.innerText.trim() : null, h1ff: cs ? cs.fontFamily : null, h1fs: cs ? parseFloat(cs.fontSize) : null,
                hahmlet: document.fonts.check('800 40px Hahmlet'), fonts: [...document.fonts].map((f) => f.family + ':' + f.status),
                court: bx('#court'), mast: bx('.court__mast'), bench: bx('.bench'), tm: bx('.tm'), tmbody: bx('.tm__body'), range: bx('.tm__range'), go: bx('.tm__go'), next: bx('.tm__next'), srclink: bx('.tm__src a'), poster: bx('.tm__poster img'),
                revealHidden: q('[data-tm-reveal]') ? q('[data-tm-reveal]').hidden : null,
                audit: bx('#audit'), hero: bx('#top'), receipt: bx('#receipt'), sched: bx('#schedule'), play: bx('#play'), appx: bx('#appendix'),
                ord: [ord('court'), ord('audit'), ord('heroApp'), ord('receipt'), ord('schedule'), ord('play'), ord('appendix')],
                tmOverflow: (() => { const e = q('.tm'); return e ? e.scrollWidth - e.clientWidth : null; })(),
                courtOverflow: (() => { const e = q('#court'); return e ? e.scrollWidth - e.clientWidth : null; })(),
                schedOverflow: (() => { const e = q('#schedule'); return e ? e.scrollWidth - e.clientWidth : null; })(),
                benchBtns: document.querySelectorAll('[data-bench-btn]').length, sdays: document.querySelectorAll('.sday').length, sprogs: document.querySelectorAll('.sprog').length};
            }""")
            ok(d["sw"] <= d["iw"], g, f"가로 넘침 0 — {d['sw']} ≤ {d['iw']}")
            ok(d["tmOverflow"] is not None and d["tmOverflow"] <= 1 and d["courtOverflow"] <= 1 and d["schedOverflow"] <= 1, g, f"제1·3막 내부 넘침 0 — {d['courtOverflow']}/{d['tmOverflow']}/{d['schedOverflow']}")
            ok(len(errs) == 0 and len(badreq) == 0, g, f"JS 오류 0 · 실패 요청 0 — {errs[:2]} {badreq[:2]}")
            ok(d["h1n"] == 1 and d["h1"] == "AI 추천 청문회", g, f"h1 1개 「AI 추천 청문회」 — {d['h1']!r} × {d['h1n']}")
            ok("Hahmlet" in (d["h1ff"] or "") and d["hahmlet"] is True and any(f.startswith("Hahmlet:loaded") for f in d["fonts"]), g, f"호외 서체 Hahmlet 적용·로드 — {d['h1ff']} · {d['fonts']}")
            ok(d["h1fs"] >= 32, g, f"호외 헤드라인 크기 {d['h1fs']}px ≥ 32")
            ok(d["benchBtns"] == 6 and d["sdays"] == 7 and d["sprogs"] == 9, g, f"피고석 6 · 편성표 7일 칸 · 9편 — {d['benchBtns']}/{d['sdays']}/{d['sprogs']}")
            o = d["ord"]
            ok(o[0] < o[1] < o[2] < o[3] < o[4] < o[5] < o[6], g, f"DOM 순서 제1막 < 증거 < 제2막 < 청구서 < 제3막 < 놀이 < 부록 — {o}")
            ok(d["revealHidden"] is True, g, "판정 전 반전 패널 hidden")
            if (w, h) in ((1440, 900), (390, 844)):
                ok(d["tm"]["b"] <= h, g, f"첫 화면 폴드 — 타임머신 전체 bottom {d['tm']['b']} ≤ {h}")
                ok(d["mast"]["t"] >= 0 and d["bench"]["t"] < d["tm"]["t"] and d["bench"]["b"] <= d["tm"]["t"] + 1, g, f"폴드 — 마스트헤드 → 피고석 → 타임머신 순서 {d['mast']['t']}/{d['bench']['t']}/{d['tm']['t']}")
                ok(0 <= d["range"]["t"] and d["go"]["b"] <= h and d["srclink"]["b"] <= h and d["poster"]["b"] <= h, g, f"폴드 — 슬라이더·[연도 판정 확인]·GenRank 원문·포스터 모두 안 ({d['range']['t']}, {d['go']['b']}, {d['srclink']['b']}, {d['poster']['b']} ≤ {h})")
                ok(d["go"]["h"] >= 44 and d["next"]["h"] >= 44, g, f"[연도 판정 확인]·[다른 증거 작품] 높이 ≥44 — {d['go']['h']}/{d['next']['h']}")
            ctx.close()

        # ══ A2·정적 HTML 전수 이모지 0 ══
        g = "A2·정적이모지"
        files = [ROOT / "index.html", ROOT / "404.html"]
        for d_ in ("c", "w", "ott", "q"):
            files += sorted((ROOT / d_).glob("*/index.html"))
        hits = []
        for f in files:
            t = f.read_text(encoding="utf-8")
            m = EMOJI_RE.findall(t)
            if m:
                hits.append((f.relative_to(ROOT).as_posix(), sorted(set(m))[:6], len(m)))
        ok(len(hits) == 0, g, f"빌드 HTML {len(files)}쪽 이모지 문자 0건 — {hits[:4]}")
        ok(len(files) >= 70, g, f"검사한 HTML 쪽수 {len(files)}")
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        bundle = (ROOT / "assets/bundle/genrank.js").read_text(encoding="utf-8")
        ok(all(x not in idx for x in ("✓", "✔", "✅", "⚔", "⏱", "💰", "🔥")), g, "index.html 체크 글리프·금지 이모지 0")
        ok(all(x not in bundle for x in ("✓", "✔", "✅")), g, "번들 체크 글리프 0")
        ok('class="court__h1" id="h1">AI 추천 청문회</h1>' in idx and idx.count("<h1") == 1, g, "SSR h1 「AI 추천 청문회」 1개")
        ok('id="tmYear" type="range" min="1990" max="2026" step="1" value="2021"' in idx, g, "SSR 슬라이더 1990~2026 · 2021")
        ok('data-verdict-btn="guilty"' in idx and "유죄 — 구독료 낭비 인정" in idx and "무죄 — 그래도 볼 만함" in idx, g, "SSR 판결 버튼 2종")
        ok('data-sched-summary="현재 조합(티빙+디즈니+)으로 이번 주 9편 중 3편 방송 · 6편 결방!"' in idx and 'data-sched-fill="netflix"' in idx, g, "SSR 편성표 요약·1탭 채우기")
        ok('<a href="index.html#court">청문회</a>' in idx and '<a href="index.html#audit">증거</a>' in idx and '<a href="index.html#receipt">청구서</a>' in idx and '<a href="index.html#schedule">편성표</a>' in idx and '<a href="index.html#play">놀이</a>' in idx and '<a href="index.html#data">출처</a>' in idx, g, "SSR 내비 6링크 — 청문회·증거·청구서·편성표·놀이·출처")
        ok('property="og:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"' in idx, g, "og:image ?v=14 불변")

        # ══ B·타임머신 — v18.0 3라운드 미니게임 + 연도 감각 성적표 + 9편 둘러보기 ══
        g = "B·타임머신"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR", permissions=["clipboard-read", "clipboard-write"])
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-tm-range]", timeout=15000)
        pg.wait_for_timeout(500)
        SEED = C.game_seed(DS)
        PLAN = C.game_plan(TM, SEED)
        PITEMS = [TM["items"][i] for i in PLAN]
        t0 = js(pg, """() => ({title: document.querySelector('.tm__title').innerText.trim(), cat: document.querySelector('.tm__cat').innerText.trim(), round: document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim(), roundAttr: document.querySelector('[data-tm]').dataset.tmRound, total: document.querySelector('[data-tm]').dataset.tmTotal, seed: document.querySelector('[data-tm]').dataset.tmSeed, year: document.querySelector('[data-tm-year]').innerText.trim(), val: document.querySelector('[data-tm-range]').value, hidden: document.querySelector('[data-tm-reveal]').hidden, state: document.querySelector('[data-tm]').dataset.tmState, link: document.querySelector('[data-tm-link]').getAttribute('href'), target: document.querySelector('[data-tm-link]').getAttribute('target'), rel: document.querySelector('[data-tm-link]').getAttribute('rel')})""")
        ok(t0["title"] == PITEMS[0]["title"] and t0["cat"] == f"{PITEMS[0]['category']} 1위 · AI 1위 9편 중 {PLAN[0] + 1}번째", g, f"1라운드 첫 작품 「{PITEMS[0]['title']}」 · 분야 1위 · 9편 중 순번 — {t0['cat']}")
        ok(t0["round"] == "라운드 1/3" and t0["roundAttr"] == "1" and t0["total"] == "3" and t0["seed"] == str(SEED), g, f"3라운드 표시 1/3 · 시드 {SEED} — {t0['round']} / {t0['roundAttr']} / {t0['total']} / {t0['seed']}")
        ok(t0["year"] == "2021년" and t0["val"] == "2021" and t0["hidden"] is True and t0["state"] == "idle", g, f"첫 상태 예상 2021년 · 판정 전 숨김 — {t0}")
        ok(t0["link"] == PITEMS[0]["genrankUrl"] and t0["target"] == "_blank" and "noopener" in (t0["rel"] or ""), g, f"타임머신 GenRank 원문 딥링크 — {t0['link']}")
        ok(f"{PITEMS[0]['age']}년 전" not in js(pg, "() => document.querySelector('.tm__main').innerText"), g, "판정 전에는 실제 나이를 숨긴다")
        # 1라운드 — 정확히 맞히기
        js(pg, SET_RANGE_JS, PITEMS[0]["year"])
        pg.wait_for_timeout(200)
        ok(js(pg, "() => document.querySelector('[data-tm-year]').innerText.trim()") == f"{PITEMS[0]['year']}년", g, f"슬라이더를 {PITEMS[0]['year']}로 밀면 예상 연도 표시")
        pg.click("[data-tm-go]")
        pg.wait_for_timeout(350)
        r1 = js(pg, """() => ({hidden: document.querySelector('[data-tm-reveal]').hidden, v: document.querySelector('[data-tm-verdict]').innerText.trim(), stat: document.querySelector('[data-tm-stat]').innerText.trim(), state: document.querySelector('[data-tm]').dataset.tmState, adv: document.querySelector('[data-tm-advance]').innerText.trim()})""")
        ok(r1["hidden"] is False and r1["state"] == "done", g, "판정 후 반전 패널 표시")
        ok(r1["v"] == C.judge_text(PITEMS[0], PITEMS[0]["year"]) == f"당신 예상: {PITEMS[0]['year']}년 → 실제: {PITEMS[0]['year']}년 ({PITEMS[0]['age']}년 전!) — 정확해요!", g, f"정확히 맞힌 반전 문장 == Python — {r1['v']}")
        ok(r1["stat"] == "AI 1위 9편 평균 2013.6년작 — AI 시계는 12.4년 전에 멈춰 있어요.", g, f"평균 문장 — {r1['stat']}")
        ok(r1["adv"] == "다음 라운드 (2/3)", g, f"1라운드 판정 후 버튼 = 다음 라운드 (2/3) — {r1['adv']}")
        pg.click("[data-tm-advance]")
        pg.wait_for_timeout(300)
        r2s = js(pg, """() => ({title: document.querySelector('.tm__title').innerText.trim(), round: document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim(), hidden: document.querySelector('[data-tm-reveal]').hidden, year: document.querySelector('[data-tm-year]').innerText.trim(), state: document.querySelector('[data-tm]').dataset.tmState})""")
        ok(r2s["title"] == PITEMS[1]["title"] and r2s["round"] == "라운드 2/3" and r2s["hidden"] is True and r2s["year"] == "2021년" and r2s["state"] == "idle", g, f"2라운드 전환 — {r2s}")
        # 2라운드 — 2021 그대로 확인
        pg.click("[data-tm-go]")
        pg.wait_for_timeout(300)
        v2 = js(pg, "() => document.querySelector('[data-tm-verdict]').innerText.trim()")
        ok(v2 == C.judge_text(PITEMS[1], 2021), g, f"2라운드 기본 반전 문장 == Python — {v2}")
        pg.click("[data-tm-advance]")
        pg.wait_for_timeout(300)
        ok(js(pg, "() => document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim()") == "라운드 3/3" and js(pg, "() => document.querySelector('.tm__title').innerText.trim()") == PITEMS[2]["title"], g, "3라운드 전환")
        # 3라운드 — 정확히 맞히기 → 성적표
        js(pg, SET_RANGE_JS, PITEMS[2]["year"])
        pg.wait_for_timeout(150)
        pg.click("[data-tm-go]")
        pg.wait_for_timeout(300)
        ok(js(pg, "() => document.querySelector('[data-tm-advance]').innerText.trim()") == "성적표 보기", g, "3라운드 판정 후 버튼 = 성적표 보기")
        pg.click("[data-tm-advance]")
        pg.wait_for_timeout(400)
        SC = C.score_card(TM, [{"index": PLAN[0], "guess": PITEMS[0]["year"]}, {"index": PLAN[1], "guess": 2021}, {"index": PLAN[2], "guess": PITEMS[2]["year"]}])
        sc = js(pg, """() => { const q = (s) => document.querySelector(s); const e = q('[data-tm-score]'); const r = e.getBoundingClientRect(); return {hidden: e.hidden, bodyHidden: q('.tm__body').hidden, state: q('[data-tm]').dataset.tmState, line: q('[data-tm-score-line]').innerText.trim(), cmp: q('[data-tm-score-cmp]').innerText.trim(), exact: q('[data-tm-score-exact]').innerText.replace(/\\s+/g, ' ').trim(), rows: Array.from(document.querySelectorAll('[data-tm-score-row]')).map((x) => x.innerText.replace(/\\s+/g, ' ').trim()), vis: r.height > 0, copy: q('[data-tm-score-copy]').innerText.trim(), reshuffle: !!q('[data-tm-reshuffle]'), again: !!q('[data-tm-again]')}; }""")
        ok(sc["hidden"] is False and sc["vis"] and sc["bodyHidden"] is True and sc["state"] == "score", g, f"성적표 표시 · 본문 숨김 — state {sc['state']}")
        ok(sc["line"] == SC["line"] and sc["line"].startswith("당신의 평균 연도: ") and sc["line"].endswith(" vs AI 6곳 1위 평균: 2013.6년"), g, f"성적표 1줄 == Python — {sc['line']}")
        ok(sc["cmp"] == SC["compareText"] and ("AI는 당신보다" in sc["cmp"] and ("과거에 삽니다" in sc["cmp"] or "최신작을 뽑습니다" in sc["cmp"])), g, f"성적표 비교 문장 == Python — {sc['cmp']}")
        ok(sc["exact"].startswith(f"정확히 맞힌 편 {SC['exact']}/3") and len(sc["rows"]) == 3, g, f"정확히 맞힌 편 {SC['exact']}/3 · 라운드별 3줄 — {sc['exact']}")
        ok(sc["rows"][0].startswith(PITEMS[0]["title"]) and "정확" in sc["rows"][0] and sc["rows"][1].startswith(PITEMS[1]["title"]) and "정확" not in sc["rows"][1], g, f"성적표 3줄 내용 — {sc['rows']}")
        pg.click("[data-tm-score-copy]")
        pg.wait_for_timeout(350)
        clip = js(pg, "() => navigator.clipboard.readText()")
        ok(clip.startswith(SC["copyLine"]) and f"tmseed={SEED}" in clip and js(pg, "() => document.querySelector('[data-tm-score-copy]').innerText.trim()") == "복사했어요", g, f"결과 1줄 복사 — {clip[:90]}")
        ok(sc["copy"] == "결과 1줄 복사" and sc["reshuffle"] and sc["again"], g, "성적표 버튼 3종(복사·다시 뽑기·같은 3편)")
        # 3편 다시 뽑기 — 새 시드 · URL ?tmseed= · 1라운드로 리셋
        pg.click("[data-tm-reshuffle]")
        pg.wait_for_timeout(400)
        rs = js(pg, """() => ({seed: document.querySelector('[data-tm]').dataset.tmSeed, round: document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim(), bodyHidden: document.querySelector('.tm__body').hidden, scoreHidden: document.querySelector('[data-tm-score]').hidden, nou: location.search, title: document.querySelector('.tm__title').innerText.trim()})""")
        new_seed = int(rs["seed"])
        ok(rs["round"] == "라운드 1/3" and rs["bodyHidden"] is False and rs["scoreHidden"] is True and f"tmseed={new_seed}" in (rs["nou"] or ""), g, f"3편 다시 뽑기 → 새 시드 {new_seed} · 1라운드 리셋 · URL tmseed — {rs}")
        ok(rs["title"] == TM["items"][C.game_plan(TM, new_seed)[0]]["title"], g, f"새 시드 3편 == Python game_plan — {rs['title']}")
        # 같은 3편 다시 하기 — 3라운드를 다시 마친 뒤 성적표에서 누른다
        for i_r in range(3):
            pg.click("[data-tm-go]")
            pg.wait_for_timeout(220)
            pg.click("[data-tm-advance]")
            pg.wait_for_timeout(260)
        ok(js(pg, "() => document.querySelector('[data-tm]').dataset.tmState") == "score", g, "다시 뽑은 3편 3라운드 완료 → 성적표")
        pg.click("[data-tm-again]")
        pg.wait_for_timeout(300)
        ok(js(pg, "() => document.querySelector('[data-tm]').dataset.tmSeed") == str(new_seed) and js(pg, "() => document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim()") == "라운드 1/3" and js(pg, "() => document.querySelector('.tm__body').hidden") is False, g, "같은 3편 다시 하기 — 시드 유지 · 1라운드 리셋")
        # 9편 둘러보기 — [다른 증거 작품] 9번 순환
        seen = []
        for _ in range(9):
            pg.click("[data-tm-next]")
            pg.wait_for_timeout(140)
            seen.append(js(pg, """() => ({t: document.querySelector('.tm__title').innerText.trim(), h: document.querySelector('[data-tm-reveal]').hidden, y: document.querySelector('[data-tm-year]').innerText.trim(), l: document.querySelector('[data-tm-link]').getAttribute('href'), p: document.querySelector('.tm__poster img') ? document.querySelector('.tm__poster img').getAttribute('src') : null, br: document.querySelector('[data-tm]').dataset.tmBrowsing, round: document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim()})"""))
        by_title = {it["title"]: it for it in TM["items"]}
        ok(len(seen) == 9 and sorted(x["t"] for x in seen) == sorted(by_title), g, f"다른 증거 작품 9번 순환 = AI 1위 9편 전체 — {[x['t'] for x in seen]}")
        ok(all(x["h"] is True and x["y"] == "2021년" and x["br"] == "1" and x["round"] == "라운드 1/3" for x in seen), g, "둘러보기 — 판정 전 상태 · 예상 2021년 · 라운드 유지")
        ok(all(x["l"] == by_title[x["t"]]["genrankUrl"] and x["p"] for x in seen), g, "둘러보기 9편 모두 그 작품 GenRank 원문 · 실제 포스터")
        ok(js(pg, "() => document.querySelector('.tm__title').innerText.trim()") == rs["title"], g, "9번 순환 후 1라운드 작품으로 복귀")
        # 둘러보기에서 판정 → 라운드로 돌아가기
        pg.click("[data-tm-go]")
        pg.wait_for_timeout(250)
        ok(js(pg, "() => document.querySelector('[data-tm-advance]').innerText.trim()") == "라운드로 돌아가기" and js(pg, "() => document.querySelector('[data-tm-browse-note]') !== null"), g, "둘러보기 판정 — 「라운드로 돌아가기」 안내")
        pg.click("[data-tm-advance]")
        pg.wait_for_timeout(250)
        rb = js(pg, """() => ({title: document.querySelector('.tm__title').innerText.trim(), br: document.querySelector('[data-tm]').dataset.tmBrowsing, hidden: document.querySelector('[data-tm-reveal]').hidden})""")
        ok(rb["title"] == rs["title"] and rb["br"] == "0" and rb["hidden"] is True, g, f"라운드로 돌아가기 — {rb}")
        # 키보드로 슬라이더 조절
        pg.focus("[data-tm-range]")
        before = js(pg, "() => document.querySelector('[data-tm-range]').value")
        pg.keyboard.press("ArrowLeft")
        pg.wait_for_timeout(150)
        after = js(pg, "() => ({v: document.querySelector('[data-tm-range]').value, y: document.querySelector('[data-tm-year]').innerText.trim()})")
        ok(int(after["v"]) == int(before) - 1 and after["y"] == f"{after['v']}년", g, f"키보드 ← 슬라이더 1년 감소 — {before}→{after}")
        ok(len(errs) == 0, g, f"JS 오류 0 — {errs[:2]}")
        ctx.close()
        # 시드 선택 ?tmseed=0 — 그 시드의 3편으로 시작
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base + "?tmseed=0", wait_until="networkidle")
        pg.wait_for_selector("[data-tm-range]", timeout=15000)
        pg.wait_for_timeout(500)
        z = js(pg, """() => ({seed: document.querySelector('[data-tm]').dataset.tmSeed, title: document.querySelector('.tm__title').innerText.trim(), round: document.querySelector('[data-tm-roundlabel]').innerText.replace(/\\s+/g, ' ').trim()})""")
        zp = C.game_plan(TM, 0)
        ok(z["seed"] == "0" and z["title"] == TM["items"][zp[0]]["title"] and z["round"] == "라운드 1/3", g, f"?tmseed=0 시드 선택 복원 — {z}")
        ctx.close()


        # ══ C·피고석 ══
        g = "C·피고석"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-bench-btn]", timeout=15000)
        pg.wait_for_timeout(400)
        labels = js(pg, "() => Array.from(document.querySelectorAll('[data-bench-btn]')).map((e) => e.innerText.trim())")
        ok(labels == ["Gemini", "ChatGPT", "네이버 AI탭", "Claude", "구글 AI 개요", "네이버 AI 브리핑"], g, f"피고석 6곳 — {labels}")
        for key in ("gemini", "chatgpt", "naver_tab", "claude", "google_aio", "naver_briefing"):
            pg.click(f'[data-bench-btn="{key}"]')
            pg.wait_for_timeout(140)
            p = js(pg, """() => ({key: document.querySelector('[data-bench-panel]').dataset.benchPanel, fact: document.querySelector('[data-bench-fact]').innerText.trim(), meta: document.querySelector('.bench__meta').innerText.replace(/\\s+/g, ' ').trim(), href: document.querySelector('[data-bench-link]').getAttribute('href'), target: document.querySelector('[data-bench-link]').getAttribute('target'), pressed: Array.from(document.querySelectorAll('[data-bench-btn]')).filter((e) => e.getAttribute('aria-pressed') === 'true').map((e) => e.dataset.benchBtn)})""")
            exp = DEFL[key]
            ok(p["key"] == key and p["fact"] == C.defendant_fact(exp), g, f"피고 {exp['service']} — 기소 사실 == Python · {p['fact'][:44]}")
            ok(f"{exp['model']} · 가중치 {C.f1(exp['weight'])}%" in p["meta"], g, f"피고 {exp['service']} 모델·가중치 == panel 원문 — {p['meta']}")
            ok(p["href"] == exp["url"] and p["target"] == "_blank" and p["pressed"] == [key], g, f"피고 {exp['service']} 원문 링크 · 활성 1곳 — {p['href']}")
        ok(len(errs) == 0, g, f"JS 오류 0 — {errs[:2]}")
        ctx.close()

        # ══ D·판결 ══
        g = "D·판결"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR", permissions=["clipboard-read", "clipboard-write"])
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-verdict-btn]", timeout=15000)
        pg.wait_for_timeout(500)
        v0 = js(pg, """() => ({out: document.querySelector('[data-verdict-out]').hidden, pressed: Array.from(document.querySelectorAll('[data-verdict-btn]')).map((e) => e.getAttribute('aria-pressed')), attr: document.querySelector('.verdict').dataset.verdict, ls: localStorage.getItem('gr-ott:verdict_v1')})""")
        ok(v0["out"] is True and v0["pressed"] == ["false", "false"] and v0["attr"] == "none" and v0["ls"] is None, g, f"판결 전 상태 — 결과 숨김 · 버튼 미선택 · 저장 없음 — {v0}")
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(400)
        v1 = js(pg, """() => ({out: document.querySelector('[data-verdict-out]').hidden, stamp: document.querySelector('[data-verdict-stamp]').innerText.trim(), line: document.querySelector('[data-verdict-line]').innerText.trim(), copy: document.querySelector('[data-verdict-copy]').innerText.trim(), pressed: Array.from(document.querySelectorAll('[data-verdict-btn]')).map((e) => e.getAttribute('aria-pressed')), attr: document.querySelector('.verdict').dataset.verdict, ls: localStorage.getItem('gr-ott:verdict_v1'), stampFs: parseFloat(getComputedStyle(document.querySelector('[data-verdict-stamp]')).fontSize), stampColor: getComputedStyle(document.querySelector('[data-verdict-stamp]')).color, stampTf: getComputedStyle(document.querySelector('[data-verdict-stamp]')).transform})""")
        ok(v1["out"] is False and v1["stamp"] == "유죄" and v1["attr"] == "guilty" and v1["pressed"] == ["true", "false"], g, f"[유죄] 1탭 → 유죄 스탬프 표시 — {v1['stamp']} / {v1['pressed']}")
        ok(v1["line"] == "사건번호 2026-W53 · 유죄 — 구독료 낭비 인정 · 내 OTT: 티빙 + 디즈니+", g, f"판결 요약 1줄 — {v1['line']}")
        ok(v1["stampColor"] == "rgb(180, 35, 24)" and v1["stampTf"] not in ("none", "") and v1["stampFs"] >= 28, g, f"붉은 인주 스탬프(#B42318) 회전 연출 — {v1['stampColor']} {v1['stampFs']}px {v1['stampTf'][:30]}")
        ls1 = json.loads(v1["ls"]) if v1["ls"] else {}
        ok(ls1.get("v") == "guilty" and ls1.get("otts") == DEMO and ls1.get("none") is False, g, f"localStorage gr-ott:verdict_v1 저장 — {ls1}")
        pg.click("[data-verdict-copy]")
        pg.wait_for_timeout(350)
        clip = js(pg, "() => navigator.clipboard.readText()")
        cl = js(pg, "() => document.querySelector('[data-verdict-copy]').innerText.trim()")
        ok(clip.endswith("/index.html?v=guilty&ott=tving,disneyplus"), g, f"판결문 공유 링크 복사 — {clip}")
        ok("%2C" not in clip and cl == "복사했어요", g, f"복사 피드백 · 사람 읽는 쉼표 — {cl} / {clip}")
        pg.click('[data-verdict-btn="innocent"]')
        pg.wait_for_timeout(350)
        v2 = js(pg, """() => ({stamp: document.querySelector('[data-verdict-stamp]').innerText.trim(), line: document.querySelector('[data-verdict-line]').innerText.trim(), pressed: Array.from(document.querySelectorAll('[data-verdict-btn]')).map((e) => e.getAttribute('aria-pressed')), ls: JSON.parse(localStorage.getItem('gr-ott:verdict_v1') || '{}')})""")
        ok(v2["stamp"] == "무죄" and v2["line"] == "사건번호 2026-W53 · 무죄 — 그래도 볼 만함 · 내 OTT: 티빙 + 디즈니+" and v2["pressed"] == ["false", "true"] and v2["ls"].get("v") == "innocent", g, f"[무죄] 전환 — {v2['stamp']} · {v2['line']} · {v2['ls']}")
        pg.click("[data-verdict-copy]")
        pg.wait_for_timeout(350)
        clip2 = js(pg, "() => navigator.clipboard.readText()")
        ok(clip2.endswith("?v=innocent&ott=tving,disneyplus"), g, f"무죄 공유 링크 — {clip2}")
        ok(len(errs) == 0, g, f"JS 오류 0 — {errs[:2]}")

        # 공유 링크로 다시 열기 — ?ott=watcha&v=guilty
        pg3 = ctx.new_page()
        pg3.goto(base + "?ott=watcha&v=guilty", wait_until="networkidle")
        pg3.wait_for_timeout(700)
        r = js(pg3, """() => ({attr: document.querySelector('.verdict').dataset.verdict, stamp: document.querySelector('[data-verdict-stamp]').innerText.trim(), line: document.querySelector('[data-verdict-line]').innerText.trim(), out: document.querySelector('[data-verdict-out]').hidden, sum: document.querySelector('[data-sched-sum]').innerText.replace(/\\s+/g, ' ').trim(), items: Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((e) => e.dataset.rcptItem), pressed: Array.from(document.querySelectorAll('#ottChips [data-is-pressed="true"]')).map((e) => e.textContent.trim())})""")
        ok(r["attr"] == "guilty" and r["stamp"] == "유죄" and r["out"] is False and r["line"] == "사건번호 2026-W53 · 유죄 — 구독료 낭비 인정 · 내 OTT: 왓챠", g, f"공유 링크 ?ott=watcha&v=guilty 복원 — {r['line']}")
        ok(r["items"] == ["watcha"] and len(r["pressed"]) == 1 and "왓챠" in r["pressed"][0], g, f"공유 링크 OTT 복원 — 영수증 {r['items']} · 칩 {r['pressed']}")
        ok("현재 조합(왓챠)으로 이번 주 9편 중 4편 방송 · 5편 결방!" in r["sum"], g, f"공유 링크 편성표 복원 — {r['sum']}")
        ctx.close()

        # 프라이빗 모드 — localStorage 차단 폴백
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        ctx.add_init_script("try { Object.defineProperty(window, 'localStorage', { get() { throw new Error('blocked'); } }); } catch (e) {}")
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-verdict-btn]", timeout=15000)
        pg.wait_for_timeout(500)
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(350)
        pm = js(pg, """() => ({stamp: document.querySelector('[data-verdict-stamp]').innerText.trim(), out: document.querySelector('[data-verdict-out]').hidden, line: document.querySelector('[data-verdict-line]').innerText.trim()})""")
        ok(pm["stamp"] == "유죄" and pm["out"] is False and "유죄 — 구독료 낭비 인정" in pm["line"], g, f"localStorage 차단(프라이빗 모드)에도 판결 메모리 폴백 동작 — {pm}")
        ok(len(errs) == 0, g, f"localStorage 차단 JS 오류 0 — {errs[:2]}")
        ctx.close()

        # ══ E·편성표 ══
        g = "E·편성표"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#schedule .sprog", timeout=15000)
        pg.wait_for_timeout(600)
        e0 = js(pg, """() => { const s = document.querySelector('#schedule'); const g = (el, q) => { const x = el.querySelector(q); return x ? x.innerText.replace(/\\s+/g, ' ').trim() : null; };
          return {sum: g(s, '[data-sched-sum]'), attr: s.dataset.schedSummary, days: Array.from(s.querySelectorAll('.sday')).map((d) => d.dataset.day), progs: Array.from(s.querySelectorAll('.sprog')).map((p) => ({state: p.dataset.state, work: p.dataset.work, part: p.dataset.part, t: g(p, '.sprog__t'), meta: g(p, '.sprog__meta'), ch: g(p, '.sprog__ch'), stamp: g(p, '.sprog__stamp'), src: p.querySelector('.sprog__src') ? p.querySelector('.sprog__src').getAttribute('href') : null, target: p.querySelector('.sprog__src') ? p.querySelector('.sprog__src').getAttribute('target') : null, poster: !!p.querySelector('.sprog__poster img')})),
            fill: (() => { const b = s.querySelector('[data-sched-fill]'); return b ? {key: b.dataset.schedFill, k: g(b, '.sched__fillk'), n: g(b, '.sched__filln'), after: b.dataset.schedAfter, offAfter: b.dataset.schedOffAfter, h: Math.round(b.getBoundingClientRect().height)} : null; })(),
            stamps: s.querySelectorAll('.sprog__stamp').length, ons: s.querySelectorAll('.sprog[data-state="on"]').length, offs: s.querySelectorAll('.sprog[data-state="off"]').length, extras: s.querySelectorAll('.sched__extra .sprog').length};
        }""")
        ok(e0["sum"] == DEMO_S["summary"] and e0["attr"] == DEMO_S["summary"], g, f"편성표 요약 == Python — {e0['sum']}")
        ok(e0["days"] == ["월", "화", "수", "목", "금", "토", "일"], g, f"월~일 7일 칸 — {e0['days']}")
        ok(e0["ons"] == 3 and e0["offs"] == 6 and e0["stamps"] == 6 and e0["extras"] == 2 and len(e0["progs"]) == 9, g, f"3편 방송 · 6편 결방 · 결방 도장 6 · 주말 2부 2편 · 9편 — {e0['ons']}/{e0['offs']}/{e0['stamps']}/{e0['extras']}")
        exp_order = [it for it in DEMO_S["items"] if it["part"] == "본방송"] + [it for it in DEMO_S["items"] if it["part"] != "본방송"]
        ok([p["work"] for p in e0["progs"]] == [it["workId"] for it in exp_order], g, "9편 순서 == AI 1위 9편(월~일 7편 + 주말 2부 2편)")
        ok([p["state"] for p in e0["progs"]] == ["on" if it["on"] else "off" for it in exp_order], g, "방송/결방 상태 == Python build_schedule")
        for p, it in zip(e0["progs"], exp_order):
            if it["on"]:
                ok(p["ch"] == it["channel"] == "티빙" and p["stamp"] is None and p["poster"], g, f"방송 「{it['title']}」 — 채널 티빙 · 도장 없음 · 포스터")
            else:
                ok(p["stamp"] == "결방" and p["poster"], g, f"결방 「{it['title']}」 — 빨간 결방 도장")
                if it["ytFree"]:
                    ok(p["ch"] == "유튜브에서 무료로 볼 수 있어요", g, f"「{it['title']}」 결방 사유 — 유튜브 무료")
                else:
                    ok(p["ch"] == " · ".join(it["has"]) + "에 있음", g, f"「{it['title']}」 결방 사유 — {it['has']}에 있음")
            ok(p["src"] == it["genrankUrl"] and p["target"] == "_blank", g, f"「{it['title']}」 GenRank 원문 딥링크")
            ok(f"{it['time']}" in p["meta"] and it["category"] in p["meta"], g, f"「{it['title']}」 시간·분야 — {p['meta']}")
        ok(e0["fill"] is not None and e0["fill"]["key"] == "netflix" and e0["fill"]["k"] == "넷플릭스 추가해 결방 채우기" and e0["fill"]["n"] == "결방 6편 → 1편" and e0["fill"]["h"] >= 40, g, f"1탭 결방 채우기 버튼 — {e0['fill']}")
        # 1탭 → 결방 6 → 1
        pg.click("[data-sched-fill]")
        pg.wait_for_timeout(600)
        e1 = js(pg, """() => ({sum: document.querySelector('[data-sched-sum]').innerText.replace(/\\s+/g, ' ').trim(), ons: document.querySelectorAll('.sprog[data-state="on"]').length, offs: document.querySelectorAll('.sprog[data-state="off"]').length, stamps: document.querySelectorAll('.sprog__stamp').length, fill: !!document.querySelector('[data-sched-fill]'), hval: document.querySelector('[data-rcpt-monthly]').innerText.replace(/\\s+/g, ' ').trim(), items: Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((e) => e.dataset.rcptItem), search: location.search, ls: (() => { try { return localStorage.getItem('gr-ott:otts'); } catch (e) { return null; } })(), pressed: Array.from(document.querySelectorAll('#ottChips [data-is-pressed="true"]')).map((e) => e.textContent.trim()), chans: Array.from(document.querySelectorAll('.sprog[data-state="on"] .sprog__ch')).map((e) => e.innerText.trim())})""")
        ok(e1["sum"] == "현재 조합(티빙+디즈니+ · 넷플릭스)으로 이번 주 9편 중 8편 방송 · 1편 결방!", g, f"1탭 후 요약 — {e1['sum']}")
        ok(e1["ons"] == 8 and e1["offs"] == 1 and e1["stamps"] == 1 and e1["fill"] is False, g, f"1탭 후 8편 방송 · 1편 결방 · 도장 1 · 채우기 버튼 사라짐 — {e1['ons']}/{e1['offs']}/{e1['stamps']}")
        ok(e1["items"] == ["netflix", "tving", "disneyplus"] and e1["hval"] == "₩19,500/월", g, f"청구서 실시간 연동 — 품목 {e1['items']} · 월 {e1['hval']}")
        ok("netflix" in (e1["search"] or "") and "netflix" in (e1["ls"] or ""), g, f"선택 저장·URL 동기화 — {e1['search']} · {e1['ls']}")
        ok(len(e1["pressed"]) == 3 and "넷플릭스" in e1["pressed"][0] and "티빙" in e1["pressed"][1] and "디즈니+" in e1["pressed"][2], g, f"OTT 칩 연동 — {e1['pressed']}")
        ok(e1["chans"].count("넷플릭스") >= 5, g, f"방송 채널 갱신 — {e1['chans']}")
        # 구독 없음 → 0·9, 채우기 9→2
        pg.click('#ottChips button:has-text("구독 없음")')
        pg.wait_for_timeout(600)
        e2 = js(pg, """() => ({sum: document.querySelector('[data-sched-sum]').innerText.replace(/\\s+/g, ' ').trim(), ons: document.querySelectorAll('.sprog[data-state="on"]').length, offs: document.querySelectorAll('.sprog[data-state="off"]').length, fill: (() => { const b = document.querySelector('[data-sched-fill]'); return b ? {k: b.querySelector('.sched__fillk').innerText.trim(), n: b.querySelector('.sched__filln').innerText.trim(), key: b.dataset.schedFill} : null; })()})""")
        ok("현재 조합(구독 없음)으로 이번 주 9편 중 0편 방송 · 9편 결방!" == e2["sum"] and e2["ons"] == 0 and e2["offs"] == 9, g, f"구독 없음 — 0편 방송 · 9편 결방 — {e2['sum']}")
        ok(e2["fill"] is not None and e2["fill"]["key"] == "netflix" and e2["fill"]["n"] == "결방 9편 → 2편", g, f"구독 없음 채우기 — {e2['fill']}")
        pg.click("[data-sched-fill]")
        pg.wait_for_timeout(600)
        e3 = js(pg, """() => ({sum: document.querySelector('[data-sched-sum]').innerText.replace(/\\s+/g, ' ').trim(), ons: document.querySelectorAll('.sprog[data-state="on"]').length, pressed: Array.from(document.querySelectorAll('#ottChips [data-is-pressed="true"]')).map((e) => e.textContent.trim())})""")
        ok(e3["ons"] == 7 and "7편 방송 · 2편 결방!" in e3["sum"] and len(e3["pressed"]) == 1 and "넷플릭스" in e3["pressed"][0], g, f"구독 없음 → 넷플릭스 1탭 → 7편 방송 · 2편 결방 — {e3['sum']} {e3['pressed']}")
        ok(len(errs) == 0, g, f"JS 오류 0 — {errs[:2]}")
        ctx.close()

        # ══ F·접근성 대비 · 타이포 ══
        g = "F·접근성타이포"
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#schedule .sprog", timeout=15000)
            pg.wait_for_timeout(600)
            low = js(pg, CONTRAST_JS)
            ok(len(low) == 0, g + str(w), f"홈 전체 WCAG AA 대비 0건 미달(첫 상태) — {low[:3]}")
            pg.click('[data-verdict-btn="guilty"]')
            pg.wait_for_timeout(250)
            pg.click("[data-tm-go]")
            pg.wait_for_timeout(250)
            pg.click("[data-sched-fill]")
            pg.wait_for_timeout(450)
            low2 = js(pg, CONTRAST_JS)
            ok(len(low2) == 0, g + str(w), f"홈 전체 WCAG AA 대비 0건 미달(판결·반전·채우기 후) — {low2[:3]}")
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(500)
            low3 = js(pg, CONTRAST_JS)
            ok(len(low3) == 0, g + str(w), f"부록 펼친 상태 WCAG AA 대비 0건 미달(v17.1 Y1 사각지대 봉합 · rgba 합성) — {low3[:4]}")
            if w == 1440:
                ty = js(pg, """() => {
                  const get = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return {ls: c.letterSpacing === 'normal' ? 0 : parseFloat(c.letterSpacing), fv: c.fontVariantNumeric, wb: c.wordBreak, fs: parseFloat(c.fontSize), ff: c.fontFamily}; };
                  const bad = []; document.querySelectorAll('#top *, #schedule *, #court *').forEach((e) => { const t = e.textContent || ''; if (!/(₩|D-\\d|D-DAY|D\\+\\d)/.test(t)) return; if (e.children.length && !Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) return; const c = getComputedStyle(e); const ls = c.letterSpacing === 'normal' ? 0 : parseFloat(c.letterSpacing); if (ls < -0.001) bad.push([String(e.className).slice(0, 30), t.trim().slice(0, 16), ls]); });
                  return {hval: get('.rcpt__hval'), tmYear: get('.tm__year'), sdayT: get('.sday__t'), count: get('.tm__count'), neg: bad.slice(0, 6),
                    keep: ['.court__sub', '.tm__verdict', '.tm__stat', '.acard__t', '.sched__sum', '.bench__fact', '.verdict__line', '.sched__foot'].map((s) => [s, get(s) ? get(s).wb : null]),
                    serif: ['.court__h1', '.tm__title', '.act2__h', '.sched__h', '.sday__d', '.verdict__stamp'].map((s) => [s, get(s) ? get(s).ff : null]),
                    tab: ['.tm__year', '.sday__t', '.tm__count'].map((s) => [s, get(s) ? get(s).fv : null])};
                }""")
                ok(ty["neg"] == [] , g, f"금액·연도 표시 요소 음수 자간 0건 — {ty['neg']}")
                ok(ty["hval"]["ls"] >= 0 and ty["hval"]["fv"] in ("tabular-nums", "lining-nums tabular-nums", "tabular-nums lining-nums"), g, f"₩ 금액 자간 ≥ 0 · tabular-nums — {ty['hval']}")
                ok(all(x[1] == "keep-all" for x in ty["keep"]), g, f"설명 문장 word-break keep-all — {ty['keep']}")
                ok(all("Hahmlet" in (x[1] or "") for x in ty["serif"]), g, f"호외 제목 6종 Hahmlet — {ty['serif']}")
                ok(all(x[1] in ("tabular-nums", "lining-nums tabular-nums", "tabular-nums lining-nums") for x in ty["tab"]), g, f"숫자 tabular-nums — {ty['tab']}")
            ctx.close()

        # ══ G·R1 무회귀 — 파레토 + 교체 비교 동시 펼침 ══
        g = "G·R1겹침"
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("[data-rcpt-cmp]", timeout=15000)
            pg.wait_for_timeout(500)
            pg.click("[data-rcpt-pareto] > summary")
            pg.wait_for_timeout(300)
            pg.click("[data-rcpt-cmp] > summary")
            pg.wait_for_timeout(350)
            r = js(pg, """() => {
              const p = document.querySelector('[data-rcpt-pareto]'); const c = document.querySelector('[data-rcpt-cmp]');
              const pa = p.querySelector('.rcpt__pareto-list').getBoundingClientRect(); const ch = p.querySelector('.rcpt__pareto-chain').getBoundingClientRect(); const cb = c.querySelector('.rcpt__cmp').getBoundingClientRect();
              const more = document.querySelector('.hx__more').getBoundingClientRect();
              const inter = (a, b) => { const ww = Math.min(a.right, b.right) - Math.max(a.left, b.left); const hh = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); return (ww > 0 && hh > 0) ? ww * hh : 0; };
              const A = Array.from(p.querySelectorAll('.rcpt__pccost,.rcpt__pcname,.rcpt__pccount,.rcpt__pcmeta')).map((e) => e.getBoundingClientRect());
              const B = Array.from(c.querySelectorAll('.rcpt__cmpl,.rcpt__cmpv,.rcpt__cmpd,.rcpt__cmphead,.rcpt__cmpcol')).map((e) => e.getBoundingClientRect());
              let area1 = inter(pa, cb) + inter(ch, cb); let area2 = 0; A.forEach((a) => B.forEach((b) => { area2 += inter(a, b); }));
              return {pOpen: p.open, cOpen: c.open, stack: cb.top >= pa.bottom - 0.5, moreW: Math.round(more.width), pW: Math.round(p.getBoundingClientRect().width), cW: Math.round(c.getBoundingClientRect().width), area1: Math.round(area1), area2: Math.round(area2), sw: document.documentElement.scrollWidth, iw: innerWidth, pListH: Math.round(pa.height), cmpH: Math.round(cb.height)};
            }""")
            ok(r["pOpen"] and r["cOpen"] and r["pListH"] > 40 and r["cmpH"] > 40, g + str(w), f"두 아코디언 동시 펼침 — {r}")
            ok(r["area1"] == 0 and r["area2"] == 0, g + str(w), f"R1 두 패널·글자 겹침 0px² — {r['area1']}/{r['area2']}")
            ok(r["stack"] and abs(r["pW"] - r["moreW"]) <= 1 and abs(r["cW"] - r["moreW"]) <= 1, g + str(w), f"R1 세로 스택 전체 폭 — pW {r['pW']} · cW {r['cW']} · moreW {r['moreW']}")
            ok(r["sw"] <= r["iw"], g + str(w), f"R1 펼침 가로 넘침 0 — {r['sw']} ≤ {r['iw']}")
            ctx.close()

        # ══ H·v17.1 수리 검증 — R1~R4 · Y1~Y6 ══
        g = "H·v171수리"
        SPACE_JS = r"""(sel) => {
          const el = document.querySelector(sel); if (!el) return null;
          const cs = getComputedStyle(el);
          const probe = document.createElement('span');
          probe.style.cssText = 'position:absolute;visibility:hidden;white-space:pre;letter-spacing:' + cs.letterSpacing + ';word-spacing:' + cs.wordSpacing + ';font-family:' + cs.fontFamily + ';font-size:' + cs.fontSize + ';font-weight:' + cs.fontWeight + ';';
          document.body.appendChild(probe);
          probe.textContent = 'AI가 1위로'; const a = probe.getBoundingClientRect().width;
          probe.textContent = 'AI가1위로'; const b = probe.getBoundingClientRect().width;
          probe.remove();
          return Math.round((a - b) * 100) / 100;
        }"""
        HIT_JS = r"""(sels) => {
          const out = {};
          sels.forEach((sel) => {
            out[sel] = Array.from(document.querySelectorAll(sel)).filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && !e.closest('[hidden]'); }).map((e) => {
              e.scrollIntoView({block: 'center', inline: 'nearest'});
              const r = e.getBoundingClientRect();
              const af = getComputedStyle(e, '::after');
              let t = 0, b = 0, has = false;
              if (af && af.content && af.content !== 'none' && af.position === 'absolute') { has = true; t = af.top && af.top.endsWith('px') ? -parseFloat(af.top) : 0; b = af.bottom && af.bottom.endsWith('px') ? -parseFloat(af.bottom) : 0; }
              const effH = r.height + Math.max(0, t) + Math.max(0, b);
              const cx = Math.round(r.left + r.width / 2); const cy = Math.round(r.top + r.height / 2);
              const hit = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, cx)), Math.min(innerHeight - 1, Math.max(0, cy)));
              const mid = !!(hit && (hit === e || e.contains(hit)));
              return {txt: (e.innerText || '').trim().replace(/\s+/g, ' ').slice(0, 22), h: Math.round(r.height * 10) / 10, effH: Math.round(effH * 10) / 10, has: has, mid: mid};
            });
          });
          return out;
        }"""
        TINY_JS = r"""() => {
          const out = []; const w = document.createTreeWalker(document.querySelector('#receipt'), NodeFilter.SHOW_TEXT); let n; const seen = new Set();
          while ((n = w.nextNode())) {
            const t = n.textContent.trim(); if (!t) continue;
            const el = n.parentElement; if (!el || seen.has(el)) continue;
            const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) continue;
            if (el.closest('[hidden]')) continue;
            if (el.closest('[aria-hidden="true"]') && !el.closest('.rcpt__ddsep')) continue;
            const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) continue;
            seen.add(el);
            const fs = parseFloat(cs.fontSize); if (fs < 10.5) out.push([(el.className || el.tagName).toString().slice(0, 32), t.slice(0, 16), fs]);
          }
          return out.slice(0, 14);
        }"""
        want_next = f"다음 자동 갱신: {RC.next_refresh_label()} · weekly_refresh.yml"
        for w, h in ((1440, 900), (390, 844), (320, 720)):
            g2 = g + str(w)
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            errs = []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit [data-finding]", timeout=15000)
            pg.wait_for_timeout(650)
            r = js(pg, r"""() => {
              const q = (s) => document.querySelector(s);
              const em = q('#heroMoment'); const badge = q('.audit__no'); const br = badge ? badge.getBoundingClientRect() : null; const bcs = badge ? getComputedStyle(badge) : null;
              const eb = q('.audit__eyebrow'); const ebr = eb ? eb.getBoundingClientRect() : null;
              const split = q('#audit [data-finding="split"]'); const rcpt = q('#receipt');
              const nx = q('#receipt [data-next-refresh]'); const nxa = nx ? nx.querySelector('a') : null;
              const fresh = q('[data-freshbar]'); const fr = fresh ? fresh.getBoundingClientRect() : null;
              return {
                moment: em ? em.innerText.trim() : null,
                badge: badge ? {txt: badge.innerText.trim(), h: Math.round(br.height * 10) / 10, w: Math.round(br.width * 10) / 10, ws: bcs.whiteSpace, ebRight: Math.round(ebr.right), iw: innerWidth} : null,
                splitTxt: split ? split.innerText.replace(/\s+/g, ' ').trim() : null,
                eyebrowTxt: eb ? eb.innerText.replace(/\s+/g, ' ').trim() : null,
                receiptTxt: rcpt ? rcpt.innerText.replace(/\s+/g, ' ') : null,
                next: nx ? {txt: nx.innerText.replace(/\s+/g, ' ').trim(), href: nxa ? nxa.getAttribute('href') : null, target: nxa ? nxa.getAttribute('target') : null, rel: nxa ? nxa.getAttribute('rel') : null, h: Math.round(nx.getBoundingClientRect().height)} : null,
                fresh: fresh ? {w: Math.round(fr.width), h: Math.round(fr.height), left: Math.round(fr.left), right: Math.round(fr.right), bottom: Math.round(fr.bottom), iw: innerWidth, state: fresh.dataset.freshState} : null,
                sw: document.documentElement.scrollWidth
              };
            }""")
            ok(r["moment"] == "구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에 확인하세요.", g2, f"R1 순간 칩 완결문 — {r['moment']!r}")
            bd = r["badge"] or {}
            ok(bd.get("txt") == "제2~7호 증거" and bd.get("ws") == "nowrap" and bd.get("h", 99) <= 26 and bd.get("ebRight", 9999) <= w, g2, f"R2 증거 배지 1줄 고정 — {bd}")
            ok(r["splitTxt"] is not None and "6곳 중 Gemini 65회(최다)" in r["splitTxt"] and "ChatGPT 37회" in r["splitTxt"] and "네이버 AI탭 24회(최소)" in r["splitTxt"] and "곳별 합산" in r["splitTxt"] and "6곳 합산" not in r["splitTxt"], g2, "Y4 표심 격차 문장 — 「6곳 중 Gemini 65회(최다) … 네이버 AI탭 24회(최소)」")
            ok("요금 계산 너머" in (r["eyebrowTxt"] or "") and "요금÷편수" not in (r["eyebrowTxt"] or ""), g2, f"Y6 증거 머리 문구 — {r['eyebrowTxt']!r}")
            ok("자동 갱신 · 점검" in r["receiptTxt"] and "자동 갱신·" not in r["receiptTxt"], g2, "Y6 가운뎃점 양쪽 공백 — 「자동 갱신 · 점검 D-n」")
            nx = r["next"] or {}
            ok(nx.get("txt") == want_next and nx.get("href") == "https://github.com/layr8x/genrank-ott/blob/main/.github/workflows/weekly_refresh.yml" and nx.get("target") == "_blank" and "noopener" in (nx.get("rel") or ""), g2, f"R4 영수증 다음 자동 갱신 안내 + 워크플로 링크 — {nx}")
            sp = js(pg, SPACE_JS, ".acard__t")
            ok(sp is not None and sp >= 4.0, g2, f"Y3 증거 카드 H3 어절 공백 {sp}px ≥ 4.0px")
            hr = js(pg, HIT_JS, [".sprog__src", ".bench__src", ".moment"])
            for sel, arr in hr.items():
                ok(len(arr) >= 1 and all(x["effH"] >= 40 and x["mid"] for x in arr), g2, f"터치 판정면 ≥40px {sel} — {[(x['h'], x['effH'], x['has'], x['mid']) for x in arr][:3]}")
            if w <= 390:
                hr2 = js(pg, HIT_JS, [".rcpt__deep", ".rcpt__srclink", ".acard__link"])
                for sel, arr in hr2.items():
                    ok(len(arr) >= 1 and all(x["effH"] >= 40 and x["mid"] for x in arr), g2, f"R3 40px 히트영역 {sel} — {[(x['txt'], x['h'], x['effH'], x['mid']) for x in arr][:4]}")
                tiny = js(pg, TINY_JS)
                ok(len(tiny) == 0, g2, f"R3 영수증 초소형 글자 <10.5px 0건 — {tiny}")
                ok(r["sw"] <= w, g2, f"R3 가로 넘침 0 — {r['sw']} ≤ {w}")
            if w == 320:
                sh = js(pg, r"""() => { const h = document.querySelector('#schedule h2.sched__h'); if (!h) return null; const ico = h.querySelector('.ico'); const ir = ico.getBoundingClientRect(); const lines = []; const tw = document.createTreeWalker(h, NodeFilter.SHOW_TEXT); let tn; while ((tn = tw.nextNode())) { if (!tn.textContent.trim()) continue; const rg = document.createRange(); rg.selectNodeContents(tn); for (const r of rg.getClientRects()) lines.push({t: tn.textContent.trim().slice(0, 8), top: Math.round(r.top), bottom: Math.round(r.bottom)}); } const d = getComputedStyle(h).display; const first = lines[0]; const overlap = first ? Math.max(0, Math.min(ir.bottom, first.bottom) - Math.max(ir.top, first.top)) : 0; return {d: d, icoTop: Math.round(ir.top), icoBottom: Math.round(ir.bottom), icoH: Math.round(ir.height), lines: lines, overlap: overlap}; }""")
                ok(sh is not None and sh["d"] == "block" and sh["overlap"] >= sh["icoH"] * 0.6 and sh["lines"][0]["top"] <= sh["icoTop"] + 2 and sh["lines"][0]["bottom"] >= sh["icoBottom"] - 2, g2, f"Y2 320 3막 제목 아이콘 인라인(첫 줄 안에 붙음) — {sh}")
            if w <= 500:
                fr = r["fresh"] or {}
                ok(fr.get("state") == "ok" and fr.get("w", 999) <= 290 and fr.get("left", 0) >= 40 and fr.get("right", 999) <= w, g2, f"Y5 모바일 .freshbar 축약 배지 — {fr}")
                pg.wait_for_timeout(4000)
                fg2 = js(pg, "() => { const e = document.querySelector('[data-freshbar]'); if (!e) return null; const cs = getComputedStyle(e); return {gone: e.classList.contains('is-gone'), opacity: parseFloat(cs.opacity), pe: cs.pointerEvents}; }")
                ok(fg2 is not None and fg2["gone"] and fg2["opacity"] < 0.05 and fg2["pe"] == "none", g2, f"Y5 모바일 .freshbar 3.5초 후 페이드아웃 — {fg2}")
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(450)
            pg.click('[data-appx-tab="source"]')
            pg.wait_for_timeout(300)
            src = js(pg, r"""() => { const p = document.querySelector('#appxPanel-source'); if (!p) return null; const nx = p.querySelector('[data-next-refresh]'); const a = nx ? nx.querySelector('a') : null; const r = nx ? nx.getBoundingClientRect() : null; return {hidden: p.hidden, txt: nx ? nx.innerText.replace(/\s+/g, ' ').trim() : null, href: a ? a.getAttribute('href') : null, target: a ? a.getAttribute('target') : null, vis: r ? (r.width > 0 && r.height > 0) : false}; }""")
            ok(src is not None and src["hidden"] is False and src["vis"] and want_next in (src["txt"] or "") and src["href"] == "https://github.com/layr8x/genrank-ott/blob/main/.github/workflows/weekly_refresh.yml", g2, f"R4 출처 탭 다음 자동 갱신 한 줄 + 워크플로 링크 — {src}")
            ok(len(errs) == 0, g2, f"JS 오류 0 — {errs[:2]}")
            ctx.close()

        # ══ J·v18.0 판결 모드(해지 집행 / 본전 회수) · G1 채널 규칙 · G4 파레토 약칭 · 신규 발견 2장 ══
        g = "J·v18모드"
        for w, h in ((1440, 900), (390, 844)):
            # 유죄 — [해지 집행 모드]: 선고 배너 + 빨간 인주 테두리 + 청구서·해지 도구 자동 펼침
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            errs = []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("[data-verdict-btn]", timeout=15000)
            pg.wait_for_timeout(500)
            ok(js(pg, "() => document.querySelector('[data-vmode-box]').hidden") is True and js(pg, "() => document.querySelector('#top').dataset.vmode") == "none", g + str(w), "판결 전 — 모드 배너 hidden · data-vmode=none")
            pg.click('[data-verdict-btn="guilty"]')
            pg.wait_for_timeout(600)
            gm = js(pg, """() => { const q = (s) => document.querySelector(s); const v = q('[data-vmode-box]'); const cs = getComputedStyle(v); const b = q('[data-vmode-badge]'); const paper = q('.rcpt__paper'); const tools = q('[data-rcpt-tools]'); return {hidden: v.hidden, key: v.dataset.vmodeKey, cls: v.className, badge: q('[data-vmode-badge]').innerText.trim(), kick: q('[data-vmode-kick]').innerText.trim(), title: q('[data-vmode-title]').innerText.trim(), line: q('[data-vmode-line]').innerText.trim(), cta: q('[data-vmode-cta]').innerText.trim(), border: cs.borderColor, bw: parseFloat(cs.borderTopWidth), hx: q('#top').dataset.vmode, toolsOpen: tools.open, outline: getComputedStyle(paper).outlineColor + ' ' + getComputedStyle(paper).outlineStyle, tborder: getComputedStyle(tools).borderColor, tb: b.getBoundingClientRect().height, vtop: Math.round(v.getBoundingClientRect().top), mastTop: Math.round(q('.hx__mast').getBoundingClientRect().top)}; }""")
            ok(gm["cls"] is not None and gm["hidden"] is False and gm["key"] == "guilty" and "vmode--guilty" in gm["cls"], g + str(w), f"유죄 1탭 → [해지 집행 모드] 배너 표시 — {gm['key']} / {gm['cls']}")
            ok(gm["badge"] == MODE_G["badge"] == "해지 집행 모드" and gm["kick"] == "사건 선고 · 유죄 확정" and gm["title"] == MODE_G["title"], g + str(w), f"유죄 배너 문구 == Python — {gm['badge']} · {gm['kick']} · {gm['title']}")
            ok(gm["line"] == MODE_G["line"] and "연 ₩84,000 낭비" in gm["line"], g + str(w), f"유죄 배너 낭비액 실측 == Python — {gm['line'][:56]}")
            ok(gm["cta"] == "청구서 · 해지 도구 열기" and gm["border"] == "rgb(180, 35, 24)" and gm["bw"] >= 2, g + str(w), f"빨간 인주 테두리 {gm['border']} {gm['bw']}px · CTA {gm['cta']}")
            ok(gm["hx"] == "guilty" and "rgb(180, 35, 24)" in gm["outline"] and gm["outline"].endswith("solid"), g + str(w), f"청구서 빨간 테두리 강조 — {gm['outline']}")
            ok(gm["toolsOpen"] is True and gm["tborder"] == "rgb(180, 35, 24)", g + str(w), f"해지 실행 도구 자동 펼침·강조 — open {gm['toolsOpen']} · {gm['tborder']}")
            ok(gm["vtop"] < gm["mastTop"], g + str(w), f"선고 배너가 청구서 머리보다 위(최상단) — {gm['vtop']} < {gm['mastTop']}")
            pg.evaluate("() => window.scrollTo(0, 0)")
            pg.click("[data-vmode-cta]")
            pg.wait_for_timeout(700)
            ok(js(pg, "() => window.scrollY") > 100 and js(pg, "() => document.querySelector('[data-rcpt-tools]').open") is True, g + str(w), "CTA 1탭 → 청구서·해지 도구로 이동")
            lowg = js(pg, CONTRAST_JS)
            ok(len(lowg) == 0, g + str(w), f"유죄 모드(도구 펼침 포함) WCAG AA 0건 미달 — {lowg[:3]}")
            # 새로고침 복원 — ?v=guilty&ott=tving,disneyplus
            pg.goto(base + "?v=guilty&ott=tving,disneyplus", wait_until="networkidle")
            pg.wait_for_timeout(700)
            gr = js(pg, """() => ({hx: document.querySelector('#top').dataset.vmode, key: document.querySelector('[data-vmode-box]').dataset.vmodeKey, badge: document.querySelector('[data-vmode-badge]').innerText.trim(), tools: document.querySelector('[data-rcpt-tools]') ? document.querySelector('[data-rcpt-tools]').open : null, smode: document.querySelector('#schedule').dataset.schedMode, sk: document.querySelector('.sched__kicker').innerText.replace(/\\s+/g, ' ').trim()})""")
            ok(gr["hx"] == "guilty" and gr["key"] == "guilty" and gr["badge"] == "해지 집행 모드" and gr["tools"] is True, g + str(w), f"새로고침 ?v=guilty 복원 — 모드·도구 유지 {gr}")
            ok(gr["smode"] == "guilty" and gr["sk"] == "해지 집행 모드 해지 집행 전 마지막 편성", g + str(w), f"유죄 모드 편성표 카피 — {gr['sk']}")
            ok(len(errs) == 0, g + str(w), f"유죄 모드 JS 오류 0 — {errs[:2]}")
            ctx.close()

            # 무죄 — [본전 회수 모드]: 정주행 체크리스트·본전 타이머 강조
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", locale="ko-KR")
            errs = []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base + "?v=innocent&ott=tving,disneyplus", wait_until="networkidle")
            pg.wait_for_selector("[data-verdict-btn]", timeout=15000)
            pg.wait_for_timeout(700)
            im = js(pg, """() => { const q = (s) => document.querySelector(s); const s = q('#schedule'); const b = q('[data-sched-binge]'); const v = q('[data-vmode-box]'); return {hx: q('#top').dataset.vmode, key: v.dataset.vmodeKey, badge: q('[data-vmode-badge]').innerText.trim(), kick: q('[data-vmode-kick]').innerText.trim(), title: q('[data-vmode-title]').innerText.trim(), line: q('[data-vmode-line]').innerText.trim(), cta: q('[data-vmode-cta]').innerText.trim(), border: getComputedStyle(v).borderColor, smode: s.dataset.schedMode, sk: q('.sched__kicker').innerText.replace(/\\s+/g, ' ').trim(), sl: q('.sched__lede').innerText.replace(/\\s+/g, ' ').trim(), bhiden: b.hidden, bt: q('[data-binge-title]').innerText.trim(), bn: q('[data-binge-note]').innerText.trim(), items: Array.from(b.querySelectorAll('[data-binge-item]')).map((x) => ({id: x.dataset.bingeItem, t: x.innerText.replace(/\\s+/g, ' ').trim(), on: x.getAttribute('aria-pressed'), h: Math.round(x.getBoundingClientRect().height)})), prog: q('[data-binge-prog]') ? q('[data-binge-prog]').innerText.trim() : null, pmode: q('[data-play-mode]') ? q('[data-play-mode]').innerText.replace(/\\s+/g, ' ').trim() : null, timerHidden: q('[data-play-panel=\"timer\"]').hidden, tabSel: Array.from(document.querySelectorAll('[data-play-tab]')).filter((x) => x.getAttribute('aria-selected') === 'true').map((x) => x.dataset.playTab)}; }""")
            ok(im["hx"] == "innocent" and im["key"] == "innocent" and im["badge"] == MODE_I["badge"] == "본전 회수 모드", g + str(w), f"무죄 복원 → [본전 회수 모드] — {im['key']} / {im['badge']}")
            ok(im["kick"] == "사건 선고 · 무죄 확정" and im["title"] == MODE_I["title"] and im["line"] == MODE_I["line"], g + str(w), f"무죄 배너 문구 == Python — {im['title']}")
            ok("이번 주 내 OTT에서 바로 볼 수 있는 3편(전체 9편 중)" in im["line"] and im["cta"] == "정주행 체크리스트 · 본전 타이머 열기" and im["border"] == "rgb(22, 19, 14)", g + str(w), f"무죄 배너 카피·CTA·테두리 — {im['cta']} / {im['border']}")
            ok(im["smode"] == "innocent" and im["sk"] == "본전 회수 모드 이번 주 바로 볼 편 — 정주행 체크리스트" and im["sl"] == MODE_I["schedLede"], g + str(w), f"편성표 카피 전환 == Python — {im['sk']} / {im['sl'][:40]}")
            ok(im["bhiden"] is False and im["bt"] == "정주행 체크리스트 — 이번 주 바로 볼 3편" and im["bn"] == MODE_I["bingeNote"] and im["prog"] == "0/3편", g + str(w), f"정주행 체크리스트 표시 — {im['bt']} · {im['prog']}")
            ok([x["id"] for x in im["items"]] == [it["workId"] for it in DEMO_AIR] and [x["t"] for x in im["items"]][0].startswith("월 21:00") and "갯마을 차차차" in im["items"][0]["t"] and "티빙" in im["items"][0]["t"], g + str(w), f"체크리스트 = 이번 주 방송 {len(DEMO_AIR)}편 == Python — {[x['t'][:18] for x in im['items']]}")
            ok(all(x["h"] >= 44 for x in im["items"]), g + str(w), f"체크리스트 터치 높이 ≥44 — {[x['h'] for x in im['items']]}")
            ok(im["pmode"] is not None and "본전 회수 모드" in im["pmode"] and im["timerHidden"] is False and im["tabSel"] == ["timer"], g + str(w), f"본전 타이머 강조 — 배지 {im['pmode']} · 탭 {im['tabSel']}")
            # 체크 1탭 → 저장 → 새로고침 유지
            first_id = DEMO_AIR[0]["workId"]
            pg.click('[data-binge-item="' + first_id + '"]')
            pg.wait_for_timeout(300)
            ck = js(pg, """(id) => ({on: document.querySelector('[data-binge-item="' + id + '"]').getAttribute('aria-pressed'), prog: document.querySelector('[data-binge-prog]').innerText.trim(), ls: localStorage.getItem('gr-ott:binge_v1')})""", first_id)
            ok(ck["on"] == "true" and ck["prog"] == "1/3편" and first_id in (ck["ls"] or ""), g + str(w), f"체크 1탭 — 1/3편 · gr-ott:binge_v1 저장 — {ck}")
            pg.reload(wait_until="networkidle")
            pg.wait_for_timeout(700)
            ck2 = js(pg, """(id) => ({on: document.querySelector('[data-binge-item="' + id + '"]').getAttribute('aria-pressed'), prog: document.querySelector('[data-binge-prog]').innerText.trim(), mode: document.querySelector('#top').dataset.vmode})""", first_id)
            ok(ck2["on"] == "true" and ck2["prog"] == "1/3편" and ck2["mode"] == "innocent", g + str(w), f"새로고침 후 체크·모드 유지 — {ck2}")
            lowi = js(pg, CONTRAST_JS)
            ok(len(lowi) == 0, g + str(w), f"무죄 모드 WCAG AA 0건 미달 — {lowi[:3]}")
            ok(js(pg, "() => document.documentElement.scrollWidth <= innerWidth"), g + str(w), "무죄 모드 가로 넘침 0")
            if w == 1440:
                ok(len(errs) == 0, g + str(w), f"무죄 모드 JS 오류 0 — {errs[:2]}")
            ctx.close()

        # 1440 — 판결 전 → [무죄] 1탭 실시간 전환(흐름 자체가 바뀐다)
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-verdict-btn]", timeout=15000)
        pg.wait_for_timeout(500)
        pg.click('[data-verdict-btn="innocent"]')
        pg.wait_for_timeout(600)
        sw1 = js(pg, """() => ({hx: document.querySelector('#top').dataset.vmode, badge: document.querySelector('[data-vmode-badge]').innerText.trim(), bhide: document.querySelector('[data-sched-binge]').hidden, sk: document.querySelector('.sched__kicker').innerText.replace(/\\s+/g, ' ').trim(), tab: Array.from(document.querySelectorAll('[data-play-tab]')).filter((x) => x.getAttribute('aria-selected') === 'true').map((x) => x.dataset.playTab), pm: document.querySelector('[data-play-mode]') ? document.querySelector('[data-play-mode]').dataset.playMode : null})""")
        ok(sw1["hx"] == "innocent" and sw1["badge"] == "본전 회수 모드" and sw1["bhide"] is False and sw1["sk"].startswith("본전 회수 모드 이번 주 바로 볼 편") and sw1["tab"] == ["timer"] and sw1["pm"] == "innocent", g + "1440", f"[무죄] 1탭 실시간 — 배너·편성표 체크리스트·본전 타이머 탭 전환 — {sw1}")
        pg.click('[data-verdict-btn="guilty"]')
        pg.wait_for_timeout(600)
        sw2 = js(pg, """() => ({hx: document.querySelector('#top').dataset.vmode, badge: document.querySelector('[data-vmode-badge]').innerText.trim(), bhide: document.querySelector('[data-sched-binge]').hidden, tools: document.querySelector('[data-rcpt-tools]').open, sk: document.querySelector('.sched__kicker').innerText.replace(/\\s+/g, ' ').trim()})""")
        ok(sw2["hx"] == "guilty" and sw2["badge"] == "해지 집행 모드" and sw2["bhide"] is True and sw2["tools"] is True and sw2["sk"].startswith("해지 집행 모드 해지 집행 전"), g + "1440", f"[유죄] 전환 — 체크리스트 숨김 · 해지 도구 열림 — {sw2}")
        ctx.close()

        # G1 — 채널 우선순위 1줄 안내 (실제 코드 규칙 · 문장 == Python)
        g = "J·G1채널규칙"
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#schedule [data-sched-rule]", timeout=15000)
        pg.wait_for_timeout(600)
        rl = js(pg, """() => { const e = document.querySelector('[data-sched-rule]'); const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return {txt: e.innerText.replace(/\\s+/g, ' ').trim(), vis: r.height > 0 && r.width > 0, fs: parseFloat(cs.fontSize), sw: e.scrollWidth, cw: e.clientWidth}; }""")
        exp_rule = S.channel_rule(DS, DEMO_S)
        ok(rl["vis"] and rl["txt"] == exp_rule and "OTT 기본 순서(넷플릭스 → 티빙 → 쿠팡플레이 → 웨이브 → 디즈니+ → 왓챠 → 라프텔)" in rl["txt"], g + "390", f"G1 채널 우선순위 안내 == Python — {rl['txt'][:70]}")
        ok("「갯마을 차차차」는 티빙만 고르면 티빙, 넷플릭스를 더하면 넷플릭스" in rl["txt"], g + "390", "G1 실제 전환 예시(갯마을 차차차 티빙→넷플릭스)")
        ok(rl["fs"] >= 10.5 and rl["sw"] <= rl["cw"] + 1, g + "390", f"G1 안내 가독·넘침 0 — {rl['fs']}px · {rl['sw']}/{rl['cw']}")
        pg.click("[data-sched-fill]")
        pg.wait_for_timeout(500)
        rule2 = js(pg, "() => document.querySelector('[data-sched-rule]').innerText.replace(/\\s+/g, ' ').trim()")
        ok(rule2 == exp_rule, g + "390", "OTT 조합이 바뀌어도 규칙 문장 그대로")
        ctx.close()

        # G4 — 390 파레토 카드 이름 2줄 이내 약칭 / 1440 풀네임
        g = "J·G4파레토약칭"
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-rcpt-pareto]", timeout=15000)
        pg.wait_for_timeout(500)
        pg.click("[data-rcpt-pareto] > summary")
        pg.wait_for_timeout(350)
        pp = js(pg, """() => { const lines = (el) => { const cs = getComputedStyle(el); const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.3; const r = el.getBoundingClientRect(); return Math.max(1, Math.round(r.height / lh)); }; const steps = Array.from(document.querySelectorAll('[data-pareto-step]')).map((b) => { const full = b.querySelector('.rcpt__pcname--full'); const sh = b.querySelector('.rcpt__pcname--short'); const r = sh.getBoundingClientRect(); const br = b.getBoundingClientRect(); return {step: b.dataset.paretoStep, fullDisp: getComputedStyle(full).display, shortDisp: getComputedStyle(sh).display, shortTxt: sh.innerText.trim(), shortLines: lines(sh), shortH: Math.round(r.height), cardW: Math.round(br.width), ovf: sh.scrollWidth > sh.clientWidth + 1, ch: Math.round(br.height)}; }); return {steps, sw: document.documentElement.scrollWidth, iw: innerWidth}; }""")
        ok(pp["sw"] <= pp["iw"], g + "390", "390 가로 넘침 0")
        ok(all(s["fullDisp"] == "none" and s["shortDisp"] != "none" for s in pp["steps"]), g + "390", f"390 — 풀네임 숨김 · 약칭 표시 — {[(s['fullDisp'], s['shortDisp']) for s in pp['steps']][:2]}")
        last = pp["steps"][-1]
        ok(last["step"] == "netflix,tving,wavve,watcha" and last["shortTxt"] == "넷플·티빙·웨이브·왓챠", g + "390", f"4곳 약칭 「넷플·티빙·웨이브·왓챠」 — {last['shortTxt']}")
        ok(all(1 <= s["shortLines"] <= 2 and not s["ovf"] for s in pp["steps"]), g + "390", f"390 파레토 이름 전 단계 ≤2줄 · 넘침 0 — {[(s['shortTxt'], s['shortLines'], s['shortH']) for s in pp['steps']]}")
        ok(last["shortLines"] == 1 and last["ch"] <= 110, g + "390", f"4곳 카드도 1줄 · 높이 {last['ch']}px ≤ 110 (v17 4줄 → 1줄)")
        ctx.close()
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("[data-rcpt-pareto]", timeout=15000)
        pg.wait_for_timeout(500)
        pg.click("[data-rcpt-pareto] > summary")
        pg.wait_for_timeout(350)
        pf = js(pg, """() => { const b = document.querySelector('[data-pareto-step="netflix,tving,wavve,watcha"]'); const full = b.querySelector('.rcpt__pcname--full'); const sh = b.querySelector('.rcpt__pcname--short'); return {fullTxt: full.innerText.trim(), fullDisp: getComputedStyle(full).display, shortDisp: getComputedStyle(sh).display}; }""")
        ok(pf["fullTxt"] == "넷플릭스+티빙+웨이브+왓챠" and pf["fullDisp"] != "none" and pf["shortDisp"] == "none", g + "1440", f"1440 풀네임 유지(무회귀) — {pf}")
        ctx.close()

        # 신규 발견 2장 — 6장·실측 값·원문 링크 (390·1440 DOM == Python)
        g = "J·신규발견2장"
        ctx = br.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(600)
        fc = js(pg, """() => Array.from(document.querySelectorAll('#audit [data-finding]')).map((c) => ({key: c.dataset.finding, no: c.querySelector('.acard__no').innerText.trim(), big: c.querySelector('.acard__big b').innerText.trim(), title: c.querySelector('.acard__t').innerText.trim(), facts: Array.from(c.querySelectorAll('.acard__facts li')).map((li) => li.innerText.replace(/\\s+/g, ' ').trim()), links: Array.from(c.querySelectorAll('.acard__link')).map((a) => a.getAttribute('href')), pts: Array.from(c.querySelectorAll('.acard__pt')).map((x) => x.innerText.trim())}))""")
        ok([c["key"] for c in fc] == ["time", "split", "access", "fossil", "consensus", "newcost"], g, f"발견 카드 6장 순서 — {[c['key'] for c in fc]}")
        c5 = fc[4]; c6 = fc[5]
        ok(c5["no"] == "증거 6호" and c5["big"] == "6/9편" and c5["title"] == "AI 6곳 전원이 입을 모은 작품 6편 — 1곳만 언급한 외톨이 추천 0편", g, f"신규 A 카드 — {c5['no']} · {c5['big']} · {c5['title']}")
        ok("AI 6곳 전원 언급 6편(66.7%) · 5곳 언급 3편(33.3%) · 1곳만 언급 0편" in " ".join(c5["pts"]) and "빠진 한 곳은 셋 다 네이버 AI탭(답변 32개에서 0회)" in " ".join(c5["pts"]), g, f"신규 A 핵심 줄 실측 — {c5['pts'][:2]}")
        ok(len(c5["facts"]) == 3 and len(c5["links"]) == 3 and len(c5["pts"]) == 3, g, "신규 A 사실 3 · 링크 3 · 핵심 줄 3")
        ok(c6["no"] == "증거 7호" and c6["big"] == "₩688" and c6["title"] == "2020년 이후 AI 추천 1편당 월 요금 — 티빙 ₩688부터 웨이브 ₩1,833, 3곳은 ∞", g, f"신규 B 카드 — {c6['no']} · {c6['big']} · {c6['title']}")
        ok("티빙 ₩688(₩5,500÷8편) · 넷플릭스 ₩700(₩7,000÷10편) · 왓챠 ₩1,580(₩7,900÷5편) · 웨이브 ₩1,833(₩5,500÷3편)" in " ".join(c6["pts"]) and "쿠팡플레이(₩7,890) · 디즈니+(₩7,000) · 라프텔(₩9,900)은 1편당 요금을 낼 수 없어요(∞)" in " ".join(c6["pts"]) and "분모: AI 1~5위 44편 중 제작연도 확인 42편 · 2020년 이후 16편(OTT 제공 13편 + 유튜브 무료 3편)" in " ".join(c6["pts"]), g, f"신규 B 핵심 줄·분모·∞ — {c6['pts']}")
        ok(len(c6["facts"]) == 3 and len(c6["links"]) == 3 and len(c6["pts"]) == 3, g, "신규 B 사실 3 · 링크 3 · 핵심 줄 3")
        ok(js(pg, "() => document.querySelector('.audit__eyebrow').innerText.replace(/\\s+/g, ' ').trim()").find("제2~7호 증거") >= 0 and "데이터가 드러낸 6가지" in js(pg, "() => document.querySelector('.audit__eyebrow').innerText"), g, "증거 배지 「제2~7호 증거」 · 「데이터가 드러낸 6가지」")
        ctx.close()
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce", locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(600)
        m6 = js(pg, """() => ({n: document.querySelectorAll('#audit [data-finding]').length, sw: document.documentElement.scrollWidth, iw: innerWidth, c5h: Math.round(document.querySelector('[data-finding=\"consensus\"]').getBoundingClientRect().height), c6h: Math.round(document.querySelector('[data-finding=\"newcost\"]').getBoundingClientRect().height), c5lines: document.querySelectorAll('[data-finding=\"consensus\"] .acard__pt').length, c6lines: document.querySelectorAll('[data-finding=\"newcost\"] .acard__pt').length})""")
        ok(m6["n"] == 6 and m6["sw"] <= m6["iw"] and m6["c5h"] >= 180 and m6["c6h"] >= 180, g + "390", f"390 카드 6장 · 넘침 0 · 크기 — {m6}")
        ctx.close()

        br.close()
    httpd.shutdown()
    total = len(results)
    passed = sum(1 for r in results if r["ok"])
    out = ROOT / "docs/screenshots/audit-v17-report.json"
    out.write_text(json.dumps({"total": total, "passed": passed, "at": time.strftime("%Y-%m-%d %H:%M:%S"), "results": results}, ensure_ascii=False), encoding="utf-8")
    print(f"audit_v17: {passed}/{total} checks")
    if passed != total:
        for r in results:
            if not r["ok"]:
                print(f"  FAIL {r['group']} · {r['msg']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
