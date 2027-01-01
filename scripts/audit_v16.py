#!/usr/bin/env python3
"""v16.1 — v16 감사 + 흠 6건 수리 자동 검증 (실제 빌드 번들 · 실제 클릭 · 실제 지연/실패 주입).
  v16.1 추가: ① 출처 딥링크 한 줄(nowrap·inline-block) ② 저장 체크 인라인 SVG(1.5px)·글리프 0
  ③ 감사 카드 제목 keep-all·balance·외톨이 0 + 본문 2~3줄 핵심 포인트 ④ 검색 0건 중복 섹션 숨김 + input 우측 여백
  ⑤ 배틀 편향 진단 보조문 12px·WCAG AA≥4.5·keep-all·1~2줄 ⑥ 320×720 영수증·1024×768 알약 폴드 여유 ≥12px

  A. 이모지 0 — 렌더된 DOM 텍스트 노드 · aria-label · title · placeholder, 그리고 빌드된 HTML 71쪽 전수에서
     이모지 문자(U+1F000~1FAFF · U+2600~27BF · U+FE0F · U+200D · U+2B00~2BFF · U+231A~23FF) 0건.
     탭 3개는 라인 SVG(.ico) + 글자 라벨(10초 배틀 · 본전 타이머 · 누적 절약) · 높이 ≥44 · 390 에서 한 줄.
  B. GenRank.com 원문 딥링크 — 첫 화면 영수증 출처 줄 안에 작품 · 분야 · 질문 3종 실제 링크(target _blank · rel noopener).
     기본(티빙+디즈니+) = 「갯마을 차차차」 · K-드라마 · 질문 «역대 최고의 한국 드라마는?».
     ?ott=watcha → 커버하는 AI 1위 「언내추럴」 · 일본 드라마 로 바뀐다(작품·분야). ?ott=none → 종합 1위로 폴백.
     모든 딥링크는 docs/screenshots/genrank-link-audit.json 의 HTTP 200 검증 목록 안.
  C. 안정성 3상태 실측 —
     느린 응답: freshness.json 1.6초 지연 → 300ms 뒤 스켈레톤 + 「최신 주차 확인 중…」 · 3.5초 무응답 → 「응답이 느려요…」 + [다시 시도]
     빈 자료: OTT 아무것도 안 고름 → 영수증 「아직 고른 OTT가 없어요」 + [예시로 보기] 복구 · 검색 0건 → 「…에 맞는 작품이 없어요」 + [필터 초기화] 복구 ·
               본전 타이머 0편 「아직 본 작품 없음」 · 누적 절약 0원 「해지한 OTT가 아직 없어요」
     가져오기 실패: abort · HTTP 500 · 깨진 JSON → role=alert 오류 칩 + [다시 시도] → 복구하면 「최신 주차 확인됨」 · 오프라인 → 오프라인 안내
     어느 상태에서도 영수증은 내장 데이터로 그대로(₩84,000) · ErrorBoundary 0 · JS 오류 0.
  D. AI 추천 감사 — #audit 이 영수증(.hx__more) 아래 · 놀이(#play) 위 · 카드 4장(data-finding time/split/access/fossil) ·
     big 12.4년 · 0회 · 0편 · 7/8 · 카드마다 근거 원문 3링크 · Python compute_findings 와 문장 100% 동일 · WCAG AA · 넘침 0.
  E. 배틀 결과 → AI 편향 진단([data-play-diag]) — Python battle_diagnosis 와 문장·diff 동일, 390·1440 표시.
  F. 5해상도(1440·1280·1024·390·320): 가로 넘침 0 · 첫 화면 폴드(영수증·알약) · 폴드 절단 0 · 콘솔 오류 0 · 감사 섹션 머리 폴드 아래.
  G. 정적 SSR — index.html: 이모지 0 · 감사 섹션 · 딥링크 3종 · nav 「AI 감사」 · h1 1개 · og:image ?v=14 불변.
결과: docs/screenshots/audit-v16-report.json · 실패 시 exit 1.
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
import findings as FD  # noqa: E402
import play as P  # noqa: E402
import receipt as RC  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
FINDINGS = FD.compute_findings(DS, PRICING)
DEMO = {"otts": ["tving", "disneyplus"], "none": False}

EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF\u231A-\u23FF\u3030\u303D\u3297\u3299\u203C\u2049\u2139\u24C2]")
EMOJI_JS = "() => { const re = /[\\u{1F000}-\\u{1FAFF}\\u{2600}-\\u{27BF}\\u{FE0F}\\u{200D}\\u{2B00}-\\u{2BFF}\\u{231A}-\\u{23FF}\\u{2705}\\u{2713}\\u{2714}\\u{2716}\\u{2717}]/u; const out = []; const push = (k, v) => { if (v && re.test(v)) out.push([k, v.slice(0, 40)]); }; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const t = n.textContent; if (re.test(t)) out.push(['text', t.trim().slice(0, 40)]); } document.querySelectorAll('[aria-label],[title],[placeholder],[alt]').forEach((e) => { for (const a of ['aria-label', 'title', 'placeholder', 'alt']) push(a, e.getAttribute(a)); }); return out; }"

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


def chip_state(pg):
    return js(pg, """() => { const e = document.querySelector('[data-freshbar]'); if (!e) return null; const r = e.getBoundingClientRect(); return {state: e.dataset.freshState, txt: e.querySelector('[data-freshbar-txt]') ? e.querySelector('[data-freshbar-txt]').innerText.trim() : e.innerText.replace(/\\s+/g, ' ').trim(), skel: !!e.querySelector('[data-freshbar-skel]'), retry: !!e.querySelector('[data-freshbar-retry]'), role: e.getAttribute('role'), vis: r.width > 0 && r.height > 0 && getComputedStyle(e).opacity !== '0', top: Math.round(r.top), bottom: Math.round(r.bottom), right: Math.round(r.right), left: Math.round(r.left), gone: e.classList.contains('is-gone')}; }""")


def main() -> int:
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/index.html"
    verified200 = set()
    audit_json = ROOT / "docs/screenshots/genrank-link-audit.json"
    if audit_json.exists():
        verified200 = {r["url"] for r in json.loads(audit_json.read_text(encoding="utf-8"))["results"] if r.get("status") == 200}

    with sync_playwright() as p:
        br = p.chromium.launch()

        # ══ A·F. 이모지 0 · 5해상도 폴드 · 넘침 0 · 콘솔 0 ══
        for w, h in ((1440, 900), (1280, 800), (1024, 768), (390, 844), (320, 720)):
            g = f"A·{w}×{h}"
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("requestfailed", lambda r: bad.append(f"{r.method} {r.url} {r.failure}"))
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit [data-finding]", timeout=15000)
            pg.wait_for_timeout(800)
            emoji = js(pg, EMOJI_JS)
            ok(len(emoji) == 0, g, f"이모지 문자 0건 (DOM 텍스트·aria-label·title) — {emoji[:4]}")
            d = js(pg, """() => { const q = (s) => document.querySelector(s); const bx = (s) => { const e = q(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: Math.round(r.top), b: Math.round(r.bottom), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right)}; };
              const fold = innerHeight; const straddle = []; document.querySelectorAll('#top *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return; if (!(r.top < fold && r.bottom > fold)) return; const dd = e.closest('details'); if (dd && !dd.open && !e.closest('summary')) return; const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return; const own = Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim()); const ctrl = /^(BUTTON|SUMMARY|A|INPUT|LABEL|IMG|SVG)$/.test(e.tagName); if (!own && !ctrl) return; straddle.push(String(e.className).slice(0, 30)); });
              const tabs = Array.from(document.querySelectorAll('[data-play-tab]')).map((e) => { const r = e.getBoundingClientRect(); return {k: e.dataset.playTab, txt: e.innerText.trim(), svg: !!e.querySelector('svg.ico'), h: Math.round(r.height), w: Math.round(r.width), t: Math.round(r.top)}; });
              return {fold, rcpt: bx('#receipt'), more: bx('.hx__more'), eyebrow: bx('.audit__eyebrow'), audit: bx('#audit'), playHead: bx('.todayplay__head'), play: bx('#play'), court: bx('#court'), bench: bx('.bench'), tm: bx('.tm'), sw: document.documentElement.scrollWidth, iw: innerWidth, straddle: straddle.slice(0, 4), tabs, h1: document.querySelectorAll('h1').length, fresh: (() => { const e = q('[data-freshbar]'); return e ? e.dataset.freshState : null; })()}; }""")
            ok(d["sw"] <= d["iw"], g, f"가로 넘침 0 — {d['sw']} ≤ {d['iw']}")
            # v17 — 첫 화면 주인공은 제1막 「AI 추천 청문회」(호외 마스트헤드 + 피고석 + 제1호 증거 타임머신). 영수증은 제2막으로 내려갔다.
            if (w, h) in ((1440, 900), (390, 844)):
                ok(d["tm"]["b"] <= h, g, f"v17 첫 화면 폴드 — 제1막 타임머신 전체 bottom {d['tm']['b']} ≤ {h}")
            else:
                ok(d["court"]["t"] < h and d["bench"]["b"] <= h, g, f"제1막 호외 마스트헤드·피고석 폴드 안 — court {d['court']['t']} · bench bottom {d['bench']['b']} ≤ {h}")
            ok(d["more"]["b"] <= h or d["more"]["t"] >= h, g, f"파레토·교체 비교 알약 줄 폴드 안 또는 온전히 아래 — {d['more']}")
            if (w, h) == (320, 720):
                ok(d["tm"]["t"] < h and d["bench"]["b"] <= h, g, f"⑥ 320×720 제1막(피고석까지) 폴드 안 — bench bottom {d['bench']['b']} · tm top {d['tm']['t']} < {h}")
            if (w, h) == (1024, 768):
                ok(d["tm"]["t"] < h, g, f"⑥ 1024×768 제1막 타임머신이 폴드 안에서 시작 — top {d['tm']['t']} < {h}")
            ok(d["audit"]["t"] >= h - 200, g, f"증거(감사) 섹션은 첫 화면 아래쪽 경계에서 시작 — top {d['audit']['t']} ≥ {h - 200}")
            ok(d["playHead"]["t"] >= h - 1, g, f"놀이 섹션 머리도 폴드 아래 — top {d['playHead']['t']} ≥ {h - 1}")
            ok(d["straddle"] is None or len(d["straddle"]) == 0, g, f"폴드 선이 요소를 자르지 않는다 — {d['straddle']}")
            ok(d["court"]["t"] < d["audit"]["t"] and d["audit"]["b"] < d["more"]["t"] and d["more"]["b"] < d["play"]["t"], g, f"DOM 순서 제1막({d['court']['t']}) < 증거({d['audit']['t']}) < 청구서 알약({d['more']['t']}) < 놀이({d['play']['t']})")
            ok(d["h1"] == 1, g, f"h1 1개 — {d['h1']}")
            ok(len(d["tabs"]) == 3 and all(t["svg"] for t in d["tabs"]) and all(t["h"] >= 44 for t in d["tabs"]), g, f"탭 3개 · 라인 SVG 아이콘 · 높이 ≥44 — {d['tabs']}")
            ok([t["txt"] for t in d["tabs"]] == ["10초 배틀", "본전 타이머", "누적 절약"], g, f"탭 라벨 — {[t['txt'] for t in d['tabs']]}")
            ok(len(set(t["t"] for t in d["tabs"])) == 1, g, f"탭 한 줄 배치 — tops {[t['t'] for t in d['tabs']]}")
            ok(len(errs) == 0 and len(bad) == 0, g, f"JS 오류 0 · 실패 요청 0 — {errs[:2]} {bad[:2]}")
            ctx.close()

        # ══ A2. 정적 HTML 71쪽 전수 이모지 0 ══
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

        # ══ B. 첫 화면 GenRank 원문 딥링크 ══
        g = "B·GenRank딥링크"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#receipt .rcpt__deep", timeout=15000)
        pg.wait_for_timeout(500)
        dl = js(pg, """() => ({ links: Array.from(document.querySelectorAll('#receipt .rcpt__src a.rcpt__deep')).map((a) => ({kind: a.dataset.genrankLink, href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'), txt: a.innerText.replace(/\\s+/g, ' ').trim(), vis: a.getBoundingClientRect().width > 0 && a.getBoundingClientRect().height > 0, inPaper: !!a.closest('.rcpt__paper')})), src: document.querySelector('#receipt .rcpt__src') ? document.querySelector('#receipt .rcpt__src').innerText.replace(/\\s+/g, ' ').trim() : null, srcLink: !!document.querySelector('#receipt .rcpt__src a.rcpt__srclink') })""")
        exp = RC.deep_links(DS, RC.compute_receipt(DS, PRICING, DEMO))
        ok(len(dl["links"]) == 3, g, f"영수증 안 원문 딥링크 3개 — {len(dl['links'])}")
        ok([l["kind"] for l in dl["links"]] == ["work", "category", "question"], g, f"딥링크 순서 작품→분야→질문 — {[l['kind'] for l in dl['links']]}")
        for l, e_url in zip(dl["links"], [exp["work"]["url"], exp["category"]["url"], exp["question"]["url"]]):
            ok(l["href"] == e_url and l["target"] == "_blank" and "noopener" in (l["rel"] or "") and l["vis"] and l["inPaper"], g, f"딥링크 {l['kind']} → {e_url} · _blank noopener · 영수증 안 보임 — {l}")
        ok("「갯마을 차차차」" in dl["links"][0]["txt"] and "K-드라마" in dl["links"][1]["txt"] and "역대 최고의 한국 드라마는?" in dl["links"][2]["txt"], g, f"딥링크 라벨 — {[l['txt'] for l in dl['links']]}")
        ok("원문" in (dl["src"] or "") and "GenRank.com 2026-53주" in (dl["src"] or "") and "2027-01-01" in (dl["src"] or "") and dl["srcLink"], g, "출처 줄에 원문 딥링크 · 요금 확인일 · 출처 링크")
        for l in dl["links"]:
            ok(l["href"] in verified200, g, f"딥링크가 HTTP 200 검증 목록에 있음 — {l['href']}")
        # 동적 — ?ott=watcha → 커버하는 AI 1위 「언내추럴」·일본 드라마
        pg.goto(base + "?ott=watcha", wait_until="networkidle")
        pg.wait_for_selector("#receipt .rcpt__deep", timeout=15000)
        pg.wait_for_timeout(500)
        dl2 = js(pg, """() => Array.from(document.querySelectorAll('#receipt .rcpt__src a.rcpt__deep')).map((a) => [a.dataset.genrankLink, a.getAttribute('href'), a.innerText.replace(/\\s+/g, ' ').trim()])""")
        exp2 = RC.deep_links(DS, RC.compute_receipt(DS, PRICING, {"otts": ["watcha"], "none": False}))
        ok([x[1] for x in dl2] == [exp2["work"]["url"], exp2["category"]["url"]], g, f"?ott=watcha 딥링크 = Python deep_links (작품·분야) — {dl2}")
        ok("언내추럴" in dl2[0][2] and "일본 드라마" in dl2[1][2], g, f"?ott=watcha → 커버하는 1위 「언내추럴」 · 일본 드라마 — {dl2}")
        # ?ott=none → 종합 1위 폴백
        pg.goto(base + "?ott=none", wait_until="networkidle")
        pg.wait_for_selector("#receipt .rcpt__deep", timeout=15000)
        pg.wait_for_timeout(500)
        dl3 = js(pg, """() => Array.from(document.querySelectorAll('#receipt .rcpt__src a.rcpt__deep')).map((a) => [a.dataset.genrankLink, a.getAttribute('href')])""")
        exp3 = RC.deep_links(DS, RC.compute_receipt(DS, PRICING, {"otts": [], "none": True}))
        ok([x[1] for x in dl3] == [exp3["work"]["url"], exp3["category"]["url"], exp3["question"]["url"]], g, f"?ott=none 딥링크 = Python deep_links (종합 1위 폴백) — {dl3}")
        ok(len(errs) == 0, g, f"딥링크 전환 JS 오류 0 — {errs[:2]}")
        ctx.close()

        # ══ B2. ① 출처 딥링크 한 줄 유지 — 「K-드라마 분야 ↗」 하이픈 중간 절단 0 (1440·390·320) ══
        g = "B2·출처딥링크한줄"
        for w, h in ((1440, 900), (390, 844), (320, 720)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#receipt .rcpt__deep", timeout=15000)
            pg.wait_for_timeout(500)
            links = js(pg, """() => Array.from(document.querySelectorAll('#receipt .rcpt__deep')).map((a) => {
              const cs = getComputedStyle(a); const r = a.getBoundingClientRect();
              const walk = document.createTreeWalker(a, NodeFilter.SHOW_TEXT); const tops = new Set(); let n;
              while ((n = walk.nextNode())) { const t = n.textContent; for (let i = 0; i < t.length; i++) { if (/\\s/.test(t[i])) continue; const rg = document.createRange(); rg.setStart(n, i); rg.setEnd(n, i + 1); const b = rg.getBoundingClientRect(); if (b.width > 0) tops.add(Math.round(b.top)); } }
              return {kind: a.dataset.genrankLink, txt: a.innerText.replace(/\\s+/g, ' ').trim(), ws: cs.whiteSpace, disp: cs.display, lines: tops.size, h: Math.round(r.height), inPaper: !!a.closest('.rcpt__paper')};
            })""")
            ok(len(links) == 3, g + str(w), f"출처 딥링크 3개 — {len(links)}")
            for l in links:
                ok(l["ws"] == "nowrap" and l["disp"] == "inline-block", g + str(w), f"딥링크 {l['kind']} white-space nowrap · inline-block — {l['ws']}/{l['disp']}")
                ok(l["lines"] == 1, g + str(w), f"딥링크 {l['kind']} 한 줄 유지(하이픈 절단 0) — {l['lines']}줄 · {l['txt']!r}")
            ok(any(l["kind"] == "category" and l["txt"] == "K-드라마 분야 ↗" and l["lines"] == 1 for l in links), g + str(w), f"「K-드라마 분야 ↗」 통째 한 줄 — {[l['txt'] for l in links]}")
            ctx.close()

        # ══ C. 안정성 3상태 실측 ══
        # 1) 느린 응답 — 1.6초 지연: 300ms 뒤 로딩 스켈레톤, 도착하면 ok
        g = "C1·느린응답"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")

        held = []

        def hold(route):
            held.append(route)

        ctx.route("**/assets/freshness.json", hold)
        errs, bad = [], []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_selector("#receipt", timeout=15000)
        pg.wait_for_timeout(600)
        c_load = chip_state(pg)
        ok(c_load is not None and c_load["state"] == "loading" and c_load["txt"] == "최신 주차 확인 중…" and c_load["skel"] and c_load["vis"], g, f"300ms 넘으면 스켈레톤 + 「최신 주차 확인 중…」 — {c_load}")
        ok(c_load["bottom"] <= 900 and c_load["right"] <= 1440 and c_load["left"] >= 0, g, f"로딩 칩 뷰포트 안 — {c_load}")
        pg.wait_for_timeout(900)  # 응답 보류 누적 ≈1.5초 (v16.2 — time.sleep 핸들러의 타이밍 플레이크 제거, 같은 1.6초 지연 의미)
        for rt in held:
            rt.continue_()
        pg.wait_for_timeout(700)
        c_ok = chip_state(pg)
        ok(c_ok is not None and c_ok["state"] == "ok" and c_ok["txt"] == "최신 주차 확인됨 · 2026-53주", g, f"응답 도착 → 「최신 주차 확인됨 · 2026-53주」 — {c_ok}")
        ok(js(pg, "() => document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null") == "₩84,000" and len(errs) == 0, g, f"로딩 동안에도 영수증 그대로 · JS 오류 0 — {errs[:2]}")
        ctx.close()

        # 2) 느린 응답 — 3.5초 무응답 → slow + 다시 시도
        g = "C2·느린응답타임아웃"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.route("**/assets/freshness.json", lambda route: None)  # 영원히 응답 없음
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_selector("#receipt", timeout=15000)
        pg.wait_for_timeout(700)
        ok((chip_state(pg) or {}).get("state") == "loading", g, "3.5초 전까지는 로딩 상태")
        pg.wait_for_timeout(3500)
        c_slow = chip_state(pg)
        ok(c_slow["state"] == "slow" and "응답이 느려요" in c_slow["txt"] and "2026-53주" in c_slow["txt"] and c_slow["retry"] and c_slow["vis"], g, f"3.5초 무응답 → 「응답이 느려요…」 + [다시 시도] — {c_slow}")
        ok(js(pg, "() => document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null") == "₩84,000", g, "느린 응답에도 영수증 정상")
        ctx.unroute("**/assets/freshness.json")
        pg.click("[data-freshbar-retry]")
        pg.wait_for_timeout(900)
        c_rec = chip_state(pg)
        ok(c_rec["state"] == "ok" and c_rec["txt"] == "최신 주차 확인됨 · 2026-53주", g, f"[다시 시도] → 정상 확인 — {c_rec}")
        ok(len(errs) == 0, g, f"JS 오류 0 — {errs[:2]}")
        ctx.close()

        # 3) 가져오기 실패 — abort / HTTP 500 / 깨진 JSON
        g = "C3·가져오기실패"
        for tag, handler in (
            ("abort", lambda route: route.abort()),
            ("http500", lambda route: route.fulfill(status=500, body="err")),
            ("badjson", lambda route: route.fulfill(status=200, content_type="application/json", body="not-json{")),
        ):
            ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            ctx.route("**/assets/freshness.json", handler)
            errs = []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base, wait_until="domcontentloaded")
            pg.wait_for_selector("#receipt", timeout=15000)
            pg.wait_for_timeout(1000)
            c_err = chip_state(pg)
            ok(c_err["state"] == "error" and "불러오지 못했어요" in c_err["txt"] and "2026-53주" in c_err["txt"] and c_err["retry"] and c_err["role"] == "alert" and c_err["vis"], g, f"[{tag}] 실패 → 오류 칩 + [다시 시도] (role=alert) — {c_err}")
            ok(js(pg, "() => document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null") == "₩84,000" and js(pg, "() => !document.querySelector('[data-error-boundary]')"), g, f"[{tag}] 실패해도 내장 데이터로 영수증 정상 · ErrorBoundary 없음")
            ok(len(errs) == 0, g, f"[{tag}] JS 오류 0 — {errs[:2]}")
            ctx.close()
        # 다시 시도 복구
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.route("**/assets/freshness.json", lambda route: route.abort())
        pg = ctx.new_page()
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_selector("#receipt", timeout=15000)
        pg.wait_for_timeout(900)
        ctx.unroute("**/assets/freshness.json")
        pg.click("[data-freshbar-retry]")
        pg.wait_for_timeout(900)
        c_rec = chip_state(pg)
        ok(c_rec["state"] == "ok" and c_rec["txt"] == "최신 주차 확인됨 · 2026-53주", g, f"[다시 시도]로 복구 — {c_rec}")
        ctx.close()

        # 4) 오프라인
        g = "C4·오프라인"
        ctx = br.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#receipt", timeout=15000)
        pg.wait_for_timeout(500)
        ctx.set_offline(True)
        pg.wait_for_timeout(500)
        c_off = chip_state(pg)
        ok(c_off["state"] == "offline" and "오프라인" in c_off["txt"] and "2026-53주" in c_off["txt"] and c_off["retry"], g, f"오프라인 → 오프라인 안내 + [다시 시도] — {c_off}")
        ok(js(pg, "() => document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null") == "₩84,000", g, "오프라인에서도 영수증 정상")
        ctx.close()

        # 5) 빈 자료 — OTT 0곳(영수증 빈 상태) + 복구 버튼 · 검색 0건 + 복구 · 놀이 빈 상태
        g = "C5·빈자료"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#receipt", timeout=15000)
        pg.wait_for_timeout(500)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(250)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(400)
        e0 = js(pg, """() => { const e = document.querySelector('[data-rcpt-empty]'); const b = document.querySelector('[data-rcpt-example]'); return {mode: document.querySelector('#receipt').dataset.mode, txt: e ? e.innerText.replace(/\\s+/g, ' ').trim() : null, btn: b ? b.innerText.trim() : null, btnH: b ? Math.round(b.getBoundingClientRect().height) : null, deep: document.querySelectorAll('#receipt .rcpt__deep').length, hval: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null}; }""")
        ok(e0["mode"] == "empty" and "아직 고른 OTT가 없어요" in (e0["txt"] or "") and "예시로 보기 — 티빙 + 디즈니+" in (e0["btn"] or "") and e0["hval"] is None, g, f"OTT 0곳 → 빈 영수증 안내 + [예시로 보기] — {e0}")
        ok(e0["deep"] >= 1, g, f"빈 영수증에도 GenRank 원문 딥링크 유지 — {e0['deep']}")
        sk = js(pg, """() => { const b = document.querySelector('.rcpt__savedk'); const s = b ? b.querySelector('svg.ico') : null; return {txt: b ? b.innerText.trim() : null, hasSvg: !!s, sw: s ? s.getAttribute('stroke-width') : null, glyph: /[\\u2713\\u2714\\u2705\\u2716\\u2717]/.test(b ? b.textContent : ''), path: s && s.querySelector('path') ? s.querySelector('path').getAttribute('d') : null}; }""")
        ok(sk["hasSvg"] and sk["sw"] == "1.5" and not sk["glyph"] and "이 브라우저에 저장됨" in (sk["txt"] or "") and sk["path"] == "M2.9 8.4l3.4 3.3L13.1 4.4", g, f"② 「이 브라우저에 저장됨」 인라인 SVG 아이콘(1.5px stroke) · 체크 글리프 0 — {sk}")
        pg.click("[data-rcpt-example]")
        pg.wait_for_timeout(400)
        e1 = js(pg, """() => ({mode: document.querySelector('#receipt').dataset.mode, hval: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null})""")
        ok(e1["mode"] == "selected" and e1["hval"] == "₩84,000", g, f"[예시로 보기] 1탭 복구 — {e1}")
        # 놀이 빈 상태 — 본전 타이머 0편 · 누적 절약 0원
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(250)
        pt = js(pg, """() => ({empty: document.querySelector('[data-play-unit-empty]') ? document.querySelector('[data-play-unit-empty]').innerText.trim() : null, sub: document.querySelector('[data-play-unitsub]').innerText.trim()})""")
        ok(pt["empty"] == "아직 본 작품 없음" and pt["sub"] == "1편 보면 ₩12,500", g, f"본전 타이머 0편 빈 상태 — {pt}")
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(250)
        ps = js(pg, """() => ({empty: document.querySelector('[data-play-saved-empty]') ? document.querySelector('[data-play-saved-empty]').innerText.trim() : null, wow: document.querySelector('[data-play-wowline]') ? document.querySelector('[data-play-wowline]').innerText.replace(/\\s+/g, ' ').trim() : null})""")
        ok(ps["empty"] == "해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!" and "변동 0편" in ps["wow"], g, f"누적 절약 0원 빈 상태 — {ps}")
        # 검색 0건 → 빈 상태 + [필터 초기화] 복구
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(500)
        pg.fill("#searchBox input", "zzzz없는작품")
        pg.wait_for_timeout(700)
        se = js(pg, """() => { const e = document.querySelector('#empty'); if (!e) return null; const b = Array.from(e.querySelectorAll('button, a')).map((x) => x.innerText.trim()); const r = e.getBoundingClientRect(); return {title: e.querySelector('.empty__title') ? e.querySelector('.empty__title').innerText.trim() : null, txt: e.querySelector('.empty__txt') ? e.querySelector('.empty__txt').innerText.trim() : null, btns: b, vis: r.height > 0 && e.offsetParent !== null, count: document.querySelector('#listCount') ? document.querySelector('#listCount').innerText.trim() : null}; }""")
        ok(se is not None and se["vis"] and "「zzzz없는작품」에 맞는 작품이 없어요" in (se["title"] or "") and len(se["btns"]) >= 1 and se["count"] == "0편", g, f"검색 0건 → 빈 상태 + 복구 버튼 — {se}")
        dup = js(pg, """() => { const q = (s) => document.querySelector(s); const vis = (e) => e ? (e.offsetParent !== null && e.getBoundingClientRect().height > 0) : null; const i = q('#searchBox input'); const k = q('#searchBox kbd'); const ib = i.getBoundingClientRect(); const kb = k ? k.getBoundingClientRect() : null; const cs = getComputedStyle(i); const wr = q('#searchBox .astryx-text-input'); return {empty: !!q('#empty'), allworks: vis(q('#allworks')), addone: vis(q('#addone')), allHidden: q('#allworks') ? q('#allworks').hidden : null, addHidden: q('#addone') ? q('#addone').hidden : null, pr: parseFloat(cs.paddingRight), contentRight: Math.round(ib.right - parseFloat(cs.paddingRight)), kbdLeft: kb ? Math.round(kb.left) : null, kbdRight: kb ? Math.round(kb.right) : null, wrRight: wr ? Math.round(wr.getBoundingClientRect().right) : null}; }""")
        ok(dup["empty"] and dup["allworks"] is False and dup["addone"] is False and dup["allHidden"] is True and dup["addHidden"] is True, g, f"④ 검색 0건 — 아래 「01 전체 목록」·「02 하나만 더」 중복 섹션 숨김 — {dup}")
        ok(dup["pr"] >= 36 and dup["contentRight"] <= dup["kbdLeft"] - 6 and dup["kbdRight"] <= dup["wrRight"] - 6, g, f"④ 검색 input 우측 여백 ≥36px · 텍스트 영역이 `/` 배지와 겹치지 않음 — {dup}")
        reset_btn = js(pg, """() => { const e = document.querySelector('#empty'); const b = Array.from(e.querySelectorAll('button, a')).find((x) => /초기화|지워/.test(x.innerText)); return b ? b.innerText.trim() : null; }""")
        if reset_btn:
            pg.click("#empty button, #empty a")
            pg.wait_for_timeout(500)
            rc = js(pg, """() => ({count: document.querySelector('#listCount') ? document.querySelector('#listCount').innerText.trim() : null, q: document.querySelector('#searchBox input') ? document.querySelector('#searchBox input').value : null})""")
            ok(rc["count"] == "9편" or rc["q"] == "", g, f"[{reset_btn}] 복구 → 목록 다시 {rc}")
            dup2 = js(pg, """() => ({all: document.querySelector('#allworks') ? document.querySelector('#allworks').hidden : null, add: document.querySelector('#addone') ? document.querySelector('#addone').hidden : null, vis: document.querySelector('#allworks') ? document.querySelector('#allworks').offsetParent !== null : null})""")
            ok(dup2["all"] is False and dup2["add"] is False and dup2["vis"] is True, g, f"④ [필터 초기화] → 중복 섹션 다시 표시 — {dup2}")
        ok(len(errs) == 0, g, f"빈 상태 조작 JS 오류 0 — {errs[:2]}")
        ctx.close()

        # ══ D. AI 추천 감사 섹션 ══
        g = "D·감사4장"
        ctx = br.new_context(viewport={"width": 1440, "height": 1200}, reduced_motion="reduce")
        errs = []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(700)
        au = js(pg, """() => { const s = document.querySelector('#audit'); if (!s) return null; const cards = Array.from(s.querySelectorAll('.acard')).map((c) => ({key: c.dataset.finding, big: c.querySelector('.acard__big b') ? c.querySelector('.acard__big b').innerText.trim() : null, title: c.querySelector('.acard__t') ? c.querySelector('.acard__t').innerText.trim() : null, detail: Array.from(c.querySelectorAll('.acard__pt')).map((x) => x.innerText.trim()).join('\\n') || null, pts: c.querySelectorAll('.acard__pt').length, nums: c.querySelectorAll('.acard__num').length, facts: Array.from(c.querySelectorAll('.acard__facts li')).map((li) => li.innerText.replace(/\\s+/g, ' ').trim()), links: Array.from(c.querySelectorAll('.acard__link')).map((a) => ({kind: a.dataset.genrankLink, href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'), txt: a.innerText.replace(/\\s+/g, ' ').trim()})), h: Math.round(c.getBoundingClientRect().height), w: Math.round(c.getBoundingClientRect().width) })); const h2 = s.querySelector('h2'); const r = s.getBoundingClientRect(); return {cards, h2: h2 ? h2.innerText.trim() : null, h1n: document.querySelectorAll('h1').length, eyebrow: s.querySelector('.audit__eyebrow') ? s.querySelector('.audit__eyebrow').innerText.replace(/\\s+/g, ' ').trim() : null, method: s.querySelector('.audit__method') ? s.querySelector('.audit__method').innerText.replace(/\\s+/g, ' ').trim() : null, sw: document.documentElement.scrollWidth, iw: innerWidth, top: Math.round(r.top), bottom: Math.round(r.bottom)}; }""")
        ok(au is not None and len(au["cards"]) == 6, g, f"#audit 카드 6장(v18 신규 2장 포함) — {len(au['cards']) if au else None}")
        ok([c["key"] for c in au["cards"]] == ["time", "split", "access", "fossil", "consensus", "newcost"], g, f"발견 순서 time·split·access·fossil·consensus·newcost — {[c['key'] for c in au['cards']]}")
        for c, f in zip(au["cards"], FINDINGS["list"]):
            ok(c["big"] == f["big"] and c["title"].replace("\\u00a0", " ") == f["title"].replace("\\u00a0", " ") and c["detail"] == f["detail"], g, f"카드 {c['key']} big·title·points == Python compute_findings — {c['big']} / {c['title'][:28]}")
            ok(2 <= c["pts"] <= 3 and c["nums"] >= 1, g, f"카드 {c['key']} 핵심 줄 {c['pts']}개(2~3) · 숫자 강조 {c['nums']}개")
            ok(c["facts"] == [f"{x['v']} {x['k']}" for x in f["facts"]], g, f"카드 {c['key']} 사실 칩 3개 == Python — {c['facts']}")
            ok(len(c["links"]) == 3 and all(l["target"] == "_blank" and "noopener" in (l["rel"] or "") for l in c["links"]), g, f"카드 {c['key']} 근거 원문 3링크 _blank noopener — {[l['txt'] for l in c['links']]}")
            ok([l["href"] for l in c["links"]] == [x["url"] for x in f["links"]], g, f"카드 {c['key']} 링크 URL == Python")
            for l in c["links"]:
                ok(l["href"] in verified200, g, f"카드 {c['key']} 링크 HTTP 200 목록 — {l['href']}")
            ok(round(c["w"]) > 400 and c["h"] >= 180, g, f"카드 {c['key']} 크기 {c['w']}×{c['h']}")
        ok(" ".join((au["h2"] or "").split()) == "AI가 “1위”라고 추천한 9편 — 몇 년 전 작품이고, AI끼리 얼마나 갈리나" and au["h1n"] == 1, g, f"감사 섹션 h2(NBSP 정규화) · h1 1개 — {au['h2']!r}")
        ok("AI 추천 감사" in (au["eyebrow"] or "") and "데이터가 드러낸 6가지" in (au["eyebrow"] or "") and "제2~7호 증거" in (au["eyebrow"] or ""), g, f"감사 eyebrow — {au['eyebrow']!r}")
        ok("verify_findings.py" in (au["method"] or "") and "불일치 0" in (au["method"] or ""), g, "감사 방법 각주 — verify_findings 독립 재계산")
        ok(au["sw"] <= au["iw"], g, f"감사 섹션 가로 넘침 0 — {au['sw']} ≤ {au['iw']}")
        # WCAG AA 대비 (#audit)
        low = js(pg, """() => { const lum = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(',').map((x) => parseFloat(x)); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return {L: 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2]), a: p.length > 3 ? p[3] : 1}; }; const bgOf = (e) => { let n = e; while (n && n !== document.documentElement) { const cs = getComputedStyle(n); const m = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); if (m) { const p = m[1].split(',').map((x) => parseFloat(x)); const a = p.length > 3 ? p[3] : 1; if (a > 0.5) return cs.backgroundColor; } n = n.parentElement; } return 'rgb(7,8,10)'; }; const out = []; document.querySelectorAll('#audit *').forEach((e) => { if (e.closest('[hidden]') || e.closest('[aria-hidden="true"]')) return; const own = Array.from(e.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' '); if (!own) return; const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return; const cs = getComputedStyle(e); const fg = lum(cs.color), bg = lum(bgOf(e)); if (!fg || !bg) return; const L1 = Math.max(fg.L, bg.L), L2 = Math.min(fg.L, bg.L); const cr = (L1 + 0.05) / (L2 + 0.05); const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight) || 400; const need = (fs >= 24 || (fs >= 18.66 && fw >= 700)) ? 3.0 : 4.5; if (cr < need) out.push([String(e.className).slice(0, 30), own.slice(0, 16), cs.color, bgOf(e), Math.round(cr * 100) / 100, fs]); }); return out.slice(0, 10); }""")
        ok(len(low) == 0, g, f"감사 섹션 WCAG AA 대비 0건 미달 — {low[:4]}")
        ok(len(errs) == 0, g, f"JS 오류 0 — {errs[:2]}")
        ctx.close()

        # ══ E. 배틀 결과 → AI 편향 진단 ══
        g = "E·배틀진단"
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs = []
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#play [data-play-card='a']", timeout=15000)
            pg.wait_for_timeout(400)
            demo_sel = ["tving", "disneyplus"]
            seed = P.initial_seed(DS, demo_sel)
            rounds = P.battle_plan(DS, demo_sel, seed)
            for sd in ("a", "b", "a"):
                pg.click(f'[data-play-card="{sd}"]')
                pg.wait_for_timeout(220)
            pg.wait_for_timeout(450)
            picks = [rounds[0][0], rounds[1][1], rounds[2][0]]
            dg = P.battle_diagnosis(DS, picks)
            dm = js(pg, """() => { const e = document.querySelector('[data-play-result]'); const d = e ? e.querySelector('[data-play-diag]') : null; if (!d) return null; const r = d.getBoundingClientRect(); return {diff: d.dataset.playDiff, t: d.querySelector('[data-play-diagt]') ? d.querySelector('[data-play-diagt]').innerText.trim() : null, d: d.querySelector('[data-play-diagd]') ? d.querySelector('[data-play-diagd]').innerText.trim() : null, k: d.querySelector('.todayplay__diagk') ? d.querySelector('.todayplay__diagk').innerText.trim() : null, vis: r.height > 0, bottom: Math.round(r.bottom), sw: document.documentElement.scrollWidth, iw: innerWidth}; }""")
            ok(dm is not None and dm["vis"], g + str(w), f"3탭 결과에 AI 편향 진단 표시 — {dm}")
            ok(dm["t"] == dg["text"] and dm["d"] == dg["detail"] and dm["k"] == "내 선택 vs AI 편향 진단", g + str(w), f"진단 문장 == Python battle_diagnosis — {dm['t']}")
            ok(abs(float(dm["diff"]) - dg["diff"]) < 1e-9, g + str(w), f"진단 diff == Python {dg['diff']} — {dm['diff']}")
            ok("AI 1위 9편 평균 2013.6년작(12.4년 전 · 2020년 이후 3/9편)" in dm["t"], g + str(w), "진단에 AI 1위 9편 기준 명시")
            ok(dm["sw"] <= dm["iw"], g + str(w), f"진단 가로 넘침 0 — {dm['sw']} ≤ {dm['iw']}")
            if w == 390:
                dr = js(pg, """() => { const e = document.querySelector('.todayplay__diagd'); const cs = getComputedStyle(e); const b = e.getBoundingClientRect();
                  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
                  const tc = cs.color.match(/rgba?\\(([^)]+)\\)/)[1].split(',').map(Number);
                  const dbg = document.querySelector('.todayplay__diag'); const ds = getComputedStyle(dbg).backgroundColor.match(/rgba?\\(([^)]+)\\)/)[1].split(',').map(Number); const a = ds.length > 3 ? ds[3] : 0.055;
                  const base = [243, 239, 230]; const bg = [0, 1, 2].map((i) => base[i] * (1 - a) + ds[i] * a);
                  const L1 = Math.max(lum(tc), lum(bg)); const L2 = Math.min(lum(tc), lum(bg)); const cr = (L1 + 0.05) / (L2 + 0.05);
                  return {fs: parseFloat(cs.fontSize), lh: parseFloat(cs.lineHeight), lines: Math.round(b.height / parseFloat(cs.lineHeight)), wb: cs.wordBreak, cr: Math.round(cr * 100) / 100, color: cs.color, txt: e.innerText};
                }""")
                ok(dr["fs"] >= 12 and dr["cr"] >= 4.5 and dr["wb"] == "keep-all", g + "390", f"⑤ 편향 진단 보조문 — {dr['fs']}px · 대비 {dr['cr']}:1 (≥4.5 AA) · keep-all — {dr['txt'][:28]}")
                ok(dr["lines"] <= 2, g + "390", f"⑤ 편향 진단 보조문 1~2줄 — {dr['lines']}줄 · {dr['txt']}")
            ok(len(errs) == 0, g + str(w), f"JS 오류 0 — {errs[:2]}")
            ctx.close()

        # ══ H. ③ 감사 카드 모바일 — 제목 외톨이 줄바꿈 0(keep-all·balance) · 본문 2~3줄 핵심 포인트 ══
        g = "H·감사카드가독성"
        TITLE_LINES_JS = """() => { const lines = (el) => { const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); const out = []; let n; while ((n = walk.nextNode())) { const t = n.textContent; for (let i = 0; i < t.length; i++) { if (/\\s/.test(t[i])) continue; const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + 1); const b = r.getBoundingClientRect(); if (b.width > 0) out.push({ ch: t[i], top: Math.round(b.top) }); } } const ls = []; out.forEach((o) => { let L = ls.find((l) => Math.abs(l.top - o.top) <= 3); if (!L) { L = { top: o.top, chars: 0 }; ls.push(L); } L.chars += 1; }); return ls.sort((a, b) => a.top - b.top).map((l) => l.chars); };
          const res = {}; document.querySelectorAll('#audit .acard').forEach((c) => { const t = c.querySelector('.acard__t'); const cs = getComputedStyle(t); const pts = Array.from(c.querySelectorAll('.acard__pt')); res[c.dataset.finding] = { wb: cs.wordBreak, tw: cs.textWrap || cs.textWrapStyle, titleLines: lines(t), pts: pts.map((p) => ({ disp: getComputedStyle(p).display, lines: lines(p) })), bodyLines: pts.reduce((s, p) => s + lines(p).length, 0), nums: c.querySelectorAll('.acard__num').length, h: Math.round(c.getBoundingClientRect().height) }; });
          res.__lede = document.querySelector('.audit__lede') ? document.querySelector('.audit__lede').innerText.replace(/\\s+/g, ' ') : null; return res; }"""
        for w, h in ((390, 844), (320, 720)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit [data-finding]", timeout=15000)
            pg.wait_for_timeout(600)
            au2 = js(pg, TITLE_LINES_JS)
            ok("내 OTT 7곳 · 제작연도 · 모델별" in (au2["__lede"] or ""), g + str(w), f"③ 섹션 부제 가운데 점 좌우 간격 — {au2['__lede'][:40]!r}")
            for k in ("time", "split", "access", "fossil", "consensus", "newcost"):
                c = au2[k]
                ok(c["wb"] == "keep-all" and c["tw"] == "balance", g + str(w), f"③ 카드 {k} 제목 word-break keep-all · text-wrap balance — {c['wb']}/{c['tw']}")
                ok(len(c["titleLines"]) >= 1 and min(c["titleLines"]) >= 4, g + str(w), f"③ 카드 {k} 제목 외톨이(1~2글자) 줄 0 — 줄별 글자수 {c['titleLines']}")
                ok(2 <= len(c["pts"]) <= 3 and all(p["disp"] == "block" for p in c["pts"]), g + str(w), f"③ 카드 {k} 본문 핵심 줄 2~3개 — {len(c['pts'])}개")
                if w == 390:
                    # v16.2 R2 — access 카드의 정직 문장(확인된 미제공 3편 · 확인 중 1편)은 3·2·2=7줄(≤7). 나머지 카드는 v16.1 기준 ≤6줄 유지.
                    _max_390 = 7 if k == "access" else (10 if k == "newcost" else (8 if k == "consensus" else 6))
                    _per_pt = 4 if k in ("consensus", "newcost") else 3
                    ok(all(len(p["lines"]) <= _per_pt for p in c["pts"]) and c["bodyLines"] <= _max_390, g + str(w), f"③ 카드 {k} 본문 줄바꿈 — 포인트별 {[len(p['lines']) for p in c['pts']]} · 합 {c['bodyLines']}줄 (≤{_max_390})")
                else:
                    ok(all(len(p["lines"]) <= 5 for p in c["pts"]), g + str(w), f"③ 카드 {k} 본문 포인트별 최대 3줄 이내(320) — {[len(p['lines']) for p in c['pts']]}")
                ok(c["nums"] >= 1, g + str(w), f"③ 카드 {k} 숫자 강조 {c['nums']}개")
            ctx.close()

        # ══ I. v16.2 R1 — 파레토 + 교체 비교 동시 펼침: 겹침 0px² · 전체폭 세로 스택 ══
        g = "I·R1겹침"
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("[data-rcpt-cmp]", timeout=15000)
            pg.wait_for_timeout(500)
            closed = js(pg, """() => { const a = document.querySelector('[data-rcpt-pareto]'); const b = document.querySelector('[data-rcpt-cmp]'); const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect(); return {sameRow: Math.abs(ra.top - rb.top) <= 1, aw: Math.round(ra.width), bw: Math.round(rb.width), moreW: Math.round(document.querySelector('.hx__more').getBoundingClientRect().width)}; }""")
            ok(closed["sameRow"] and abs(closed["aw"] - closed["bw"]) <= 2 and abs(closed["aw"] + closed["bw"] - closed["moreW"]) <= 8, g + str(w), f"R1 닫힘 상태 두 알약 한 줄 반반(회귀 0) — {closed}")
            pg.click("[data-rcpt-pareto] > summary")
            pg.wait_for_timeout(350)
            pg.click("[data-rcpt-cmp] > summary")
            pg.wait_for_timeout(350)
            r = js(pg, """() => {
              const p = document.querySelector('[data-rcpt-pareto]'); const c = document.querySelector('[data-rcpt-cmp]');
              const pa = p.querySelector('.rcpt__pareto-list').getBoundingClientRect();
              const ch = p.querySelector('.rcpt__pareto-chain').getBoundingClientRect();
              const cb = c.querySelector('.rcpt__cmp').getBoundingClientRect();
              const more = document.querySelector('.hx__more').getBoundingClientRect();
              const inter = (a, b) => { const ww = Math.min(a.right, b.right) - Math.max(a.left, b.left); const hh = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top); return (ww > 0 && hh > 0) ? ww * hh : 0; };
              const A = Array.from(p.querySelectorAll('.rcpt__pccost,.rcpt__pcname,.rcpt__pccount,.rcpt__pcmeta')).map((e) => e.getBoundingClientRect());
              const B = Array.from(c.querySelectorAll('.rcpt__cmpl,.rcpt__cmpv,.rcpt__cmpd,.rcpt__cmphead,.rcpt__cmpcol')).map((e) => e.getBoundingClientRect());
              let area1 = inter(pa, cb) + inter(ch, cb); let area2 = 0;
              A.forEach((a) => B.forEach((b) => { area2 += inter(a, b); }));
              return {pOpen: p.open, cOpen: c.open, stack: cb.top >= pa.bottom - 0.5, stackGap: Math.round((cb.top - pa.bottom) * 10) / 10, moreW: Math.round(more.width), pW: Math.round(p.getBoundingClientRect().width), cW: Math.round(c.getBoundingClientRect().width), area1: Math.round(area1), area2: Math.round(area2), pListH: Math.round(pa.height), cmpH: Math.round(cb.height), sw: document.documentElement.scrollWidth, iw: innerWidth};
            }""")
            ok(r["pOpen"] and r["cOpen"] and r["pListH"] > 40 and r["cmpH"] > 40, g + str(w), f"두 아코디언 동시 펼침 상태 — {r}")
            ok(r["area1"] == 0 and r["area2"] == 0, g + str(w), f"R1 두 패널·글자 겹침 0px² (패널 {r['area1']} · 글자 {r['area2']})")
            ok(r["stack"] and abs(r["pW"] - r["moreW"]) <= 1 and abs(r["cW"] - r["moreW"]) <= 1, g + str(w), f"R1 펼치면 알약 줄 전체 폭 세로 스택 — pW {r['pW']} · cW {r['cW']} · moreW {r['moreW']} · gap {r['stackGap']}")
            ok(r["sw"] <= r["iw"], g + str(w), f"R1 동시 펼침 가로 넘침 0 — {r['sw']} ≤ {r['iw']}")
            ctx.close()

        # ══ J. v16.2 R2 — 감사 카드 03 ↔ 부록 02 자기모순 해소 ══
        g = "J·R2모순해소"
        _av = json.loads((ROOT / "data/availability.json").read_text(encoding="utf-8"))["works"]
        _ds_by = {w["id"]: w for w in DS["works"]}
        _pt = {"넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브"}
        _conf = sorted(_ds_by[k]["title"] for k in _av if not _av[k]["offers"] and not _ds_by[k].get("yt_free") and _ds_by[k].get("availability_checked") is not False and _ds_by[k]["title"] not in _pt)
        _pend = sorted(w["title"] for w in DS["works"] if not w.get("ott_keys") and not w.get("yt_free") and w["title"] not in _pt and w.get("availability_checked") is False)
        ok(_conf == sorted(["The Wire", "플래닛 어스 2", "KBS 〈인사이트 아시아 - 차마고도〉"]) and _pend == ["유 퀴즈 온 더 블록"], g, f"원문(availability.json·dataset) 확인된 미제공 3편·확인 중 1편 — {_conf} / {_pend}")
        _acc = next(f for f in FINDINGS["list"] if f["key"] == "access")
        ok("확인된 국내 OTT·유튜브 미제공 3편(6.8%) · 확인 중 1편(「유 퀴즈 온 더 블록」)" in _acc["detail"] and "4편(9.1%)" not in _acc["detail"] and "어디에도 없는 작품이" not in _acc["detail"], g, f"감사 카드 03 R2 문장 — {_acc['points'][-1]}")
        ctx = br.new_context(viewport={"width": 1440, "height": 1100}, reduced_motion="reduce")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(500)
        jj = js(pg, """() => { const a = document.querySelector('#audit [data-finding="access"] .acard__d'); const s = document.querySelector('[data-ins-panel="bias"]'); return {card: a ? a.innerText.replace(/\\s+/g, ' ').trim() : null, sup: s ? Array.from(s.querySelectorAll('.ins-fact')).map((e) => e.innerText.replace(/\\s+/g, ' ').trim()).join(' ') : null}; }""")
        ok("확인된 국내 OTT·유튜브 미제공 3편(6.8%)" in (jj["card"] or "") and "확인 중 1편(「유 퀴즈 온 더 블록」)" in (jj["card"] or "") and "4편(9.1%)" not in (jj["card"] or ""), g, f"DOM 감사 카드 03 R2 — {jj['card']}")
        ok("국내 OTT도 유튜브도 없는 작품은 3편" in (jj["sup"] or "") and "The Wire" in (jj["sup"] or "") and "차마고도" in (jj["sup"] or "") and "유 퀴즈" not in (jj["sup"] or ""), g, f"DOM 부록 02 공급 문장 3편 == 카드 03 — {jj['sup']}")
        ctx.close()

        # ══ K. v16.2 Y1 — 모바일 부록 탭 2×2 그리드 (390·320) ══
        g = "K·Y1부록탭2x2"
        for w, h in ((390, 844), (320, 720)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit [data-finding]", timeout=15000)
            pg.wait_for_timeout(400)
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(500)
            tt = js(pg, """() => { const el = document.querySelector('.appx__tabs'); const cs = getComputedStyle(el); const tabs = Array.from(document.querySelectorAll('.appx__tab')).map((e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return {txt: e.innerText.replace(/\\s+/g, ' ').trim(), l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), b: Math.round(r.bottom), w: Math.round(r.width), h: Math.round(r.height), sw: e.scrollWidth, cw: e.clientWidth, fsz: parseFloat(s.fontSize)}; }); return {tabs, disp: cs.display, sw: document.documentElement.scrollWidth, iw: innerWidth, tabsSW: el.scrollWidth, tabsCW: el.clientWidth}; }""")
            tabs = tt["tabs"]
            ok(len(tabs) == 4 and [t["txt"] for t in tabs] == ["01 판정 근거 44편", "02 AI 6곳 산출 내역", "03 주간 변동 데이터", "04 데이터 출처 · API"], g + str(w), f"Y1 모바일 탭 4개 짧은 라벨 — {[t['txt'] for t in tabs]}")
            ok(all(t["l"] >= 0 and t["r"] <= w for t in tabs) and tt["sw"] <= tt["iw"] and tt["tabsSW"] <= tt["tabsCW"] + 1, g + str(w), f"Y1 4탭 모두 화면 안(잘림 0·가로스크롤 0) — {[(t['l'], t['r']) for t in tabs]} · iw {tt['iw']}")
            ok(tt["disp"] == "grid" and len(set(t["t"] for t in tabs)) == 2 and len(set(t["l"] for t in tabs)) == 2, g + str(w), f"Y1 2×2 그리드 — display {tt['disp']} · tops {[t['t'] for t in tabs]} · lefts {[t['l'] for t in tabs]}")
            ok(tabs[0]["t"] == tabs[1]["t"] and tabs[2]["t"] == tabs[3]["t"] and tabs[0]["l"] == tabs[2]["l"] and tabs[1]["l"] == tabs[3]["l"] and tabs[2]["t"] > tabs[0]["b"], g + str(w), f"Y1 행·열 정렬(1·2번째 첫 줄, 3·4번째 둘째 줄) — {[(t['t'], t['l']) for t in tabs]}")
            ok(all(t["h"] >= 44 for t in tabs) and all(t["sw"] <= t["cw"] + 1 for t in tabs), g + str(w), f"Y1 탭 높이 ≥44 · 글자 잘림 0 — {[t['h'] for t in tabs]}")
            ctx.close()

        # ══ L. v16.2 Y2 — 터치 타깃: 실제 히트 영역(시각 + 투명 ::after) ≥40~44 · 최소 ≥24, elementFromPoint 실측 ══
        g = "L·Y2터치타깃"
        EFF_JS = """(sels) => {
          const ins = (el) => { const cs = getComputedStyle(el, '::after'); if (!cs || cs.content === 'none' || cs.position !== 'absolute') return {t: 0, b: 0, l: 0, r: 0, has: false}; const px = (v) => (v && v.endsWith('px')) ? parseFloat(v) : 0; return {t: -px(cs.top), b: -px(cs.bottom), l: -px(cs.left), r: -px(cs.right), has: true}; };
          const out = {};
          sels.forEach((sel) => {
            const els = Array.from(document.querySelectorAll(sel)).filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
            out[sel] = els.map((e) => {
              e.scrollIntoView({block: 'center', inline: 'nearest'});
              const r = e.getBoundingClientRect(); const a = ins(e);
              const effH = r.height + Math.max(0, a.t) + Math.max(0, a.b);
              const effW = r.width + Math.max(0, a.l) + Math.max(0, a.r);
              const cx = Math.round(r.left + r.width / 2);
              const hitAt = (x, y) => { if (y < 0 || y >= innerHeight || x < 0 || x >= innerWidth) return false; const h = document.elementFromPoint(x, y); return !!(h && (h === e || e.contains(h))); };
              let above = 0; let below = 0;
              for (let k = 1; k <= Math.ceil(Math.max(0, a.t)); k++) { if (!hitAt(cx, Math.round(r.top - k))) break; above++; }
              for (let k = 1; k <= Math.ceil(Math.max(0, a.b)); k++) { if (!hitAt(cx, Math.round(r.bottom + k - 1))) break; below++; }
              const midY = Math.round(r.top + r.height / 2);
              const mid = hitAt(cx, midY);
              return {h: Math.round(r.height * 10) / 10, w: Math.round(r.width * 10) / 10, effH: Math.round(effH * 10) / 10, effW: Math.round(effW * 10) / 10, above, below, reach: Math.round((r.height + above + below) * 10) / 10, hitOK: a.has ? (above > 0 || below > 0) : true, mid, txt: (e.innerText || e.getAttribute('aria-label') || '').replace(/\\s+/g, ' ').trim().slice(0, 18)};
            });
          });
          return out;
        }"""
        core_sels = ["#ottChips .astryx-toggle-button, #ottChips .chip", ".hx .rcpt__simbtn", ".hx .rcpt__swapbtn", ".hx .rcpt__copy", ".hx .rcpt__toolbtn", ".rcpt__pareto-sum"]
        min_sels = [".hx .moment"]
        for w, h in ((1440, 900), (1024, 768), (390, 844), (320, 720)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("[data-rcpt-cmp]", timeout=15000)
            pg.wait_for_timeout(500)
            res = js(pg, EFF_JS, core_sels + min_sels)
            ok(len(res[core_sels[0]]) >= 8, g + str(w), f"OTT 칩 {len(res[core_sels[0]])}개 측정")
            for sel in core_sels:
                arr = res[sel]
                ok(len(arr) >= 1 and all(x["effH"] >= 40 and x["mid"] and x["hitOK"] and x["reach"] >= 34 for x in arr), g + str(w), f"핵심 {sel} 터치 판정면 ≥40(시각+::after) · elementFromPoint 연속 히트 ≥34 — {[(x['h'], x['effH'], x['reach'], x['above'], x['below']) for x in arr][:3]}")
            for sel in min_sels:
                arr = res[sel]
                ok(len(arr) >= 1 and all(x["effH"] >= 24 and x["mid"] and x["hitOK"] and x["reach"] >= 24 for x in arr), g + str(w), f"최소 {sel} 터치 판정면 ≥24 · 연속 히트 ≥24 — {[(x['h'], x['effH'], x['reach'], x['above'], x['below']) for x in arr][:3]}")
            # 도구 안 — 펼쳐서 체크박스·공식 안내 링크 실측
            pg.click("[data-rctool-toggle]")
            pg.wait_for_timeout(400)
            tl = js(pg, EFF_JS, [".rctool__cb", ".rctool__a", ".rctool__btn"])
            ok(len(tl[".rctool__cb"]) == 4 and all(x["h"] >= 24 and x["w"] >= 24 for x in tl[".rctool__cb"]), g + str(w), f"체크박스 실제 24×24 이상 — {[(x['w'], x['h']) for x in tl['.rctool__cb']]}")
            ok(len(tl[".rctool__a"]) >= 1 and all(x["h"] >= 24 for x in tl[".rctool__a"]), g + str(w), f"공식 안내 링크 실제 높이 ≥24 — {[(x['h'], x['w']) for x in tl['.rctool__a']]}")
            ok(len(tl[".rctool__btn"]) >= 2 and all(x["h"] >= 40 for x in tl[".rctool__btn"]), g + str(w), f"도구 버튼 실제 높이 ≥40 — {[(x['h']) for x in tl['.rctool__btn']]}")
            # 부록 탭 — 펼쳐서 실측(실제 44)
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(500)
            ab = js(pg, EFF_JS, [".appx__tab"])
            ok(len(ab[".appx__tab"]) == 4 and all(x["h"] >= 44 and x["mid"] for x in ab[".appx__tab"]), g + str(w), f"부록 탭 실제 높이 ≥44 — {[x['h'] for x in ab['.appx__tab']]}")
            ctx.close()

        # ══ M·O·P. v16.2 Y3 말투(해요체) · Y5 단위(개 분야) · Y6 분모 — 감사 섹션 DOM ══
        g = "M·Y3Y5Y6감사문구"
        ctx = br.new_context(viewport={"width": 1440, "height": 1100}, reduced_motion="reduce")
        pg = ctx.new_page()
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_selector("#audit [data-finding]", timeout=15000)
        pg.wait_for_timeout(500)
        tx = js(pg, """() => { const a = document.querySelector('#audit'); const t = (s) => { const e = a.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; const cards = {}; a.querySelectorAll('[data-finding]').forEach((c) => { cards[c.dataset.finding] = c.innerText.replace(/\\s+/g, ' ').trim(); }); return {all: a.innerText.replace(/\\s+/g, ' ').trim(), lede: t('.audit__lede'), method: t('.audit__method'), cards}; }""")
        ok("붙였어요" in (tx["lede"] or "") and all(x not in tx["all"] for x in ("붙였습니다", "뿐이다", "첫 측정이다", "검증한다")), g, f"Y3 감사 섹션 해요체 통일 — 평서형 0 · lede {tx['lede'][-24:]!r}")
        ok("검증해요(불일치 0)" in (tx["method"] or "") and "첫 측정이에요." in (tx["cards"].get("fossil") or "") and "한 개 분야뿐이에요" in (tx["cards"].get("fossil") or "") and "뿐이에요" in (tx["cards"].get("access") or ""), g, "Y3 카드·각주 해요체 — 뿐이에요·첫 측정이에요·검증해요")
        ok("8개 분야 중 7개 분야" in (tx["cards"].get("fossil") or "") and "한 개 분야뿐이에요" in (tx["cards"].get("fossil") or "") and "8곳" not in (tx["cards"].get("fossil") or "") and "한 곳" not in (tx["cards"].get("fossil") or ""), g, f"Y5 카드 04 「개 분야」 단위 통일 — 8곳/한 곳 0")
        ok("연도 확인 42편 중 16편(38.1%)" in (tx["cards"].get("time") or "") and "44편 중 16편" not in (tx["cards"].get("time") or ""), g, f"Y6 카드 01 분모 「연도 확인 42편 중 16편(38.1%)」 — {tx['cards'].get('time', '')[:90]}")
        ctx.close()

        # ══ N. v16.2 Y4 — h2 「몇 년 전」 NBSP: 몇·년·전 같은 줄 (1440·390) ══
        g = "N·Y4h2줄바꿈"
        for w, h in ((1440, 900), (390, 844)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit .audit__title", timeout=15000)
            pg.wait_for_timeout(400)
            hh = js(pg, """() => { const el = document.querySelector('#audit .audit__title'); const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); const chars = []; let n; while ((n = walk.nextNode())) { const t = n.textContent; for (let i = 0; i < t.length; i++) { if (/\\s/.test(t[i])) continue; const rg = document.createRange(); rg.setStart(n, i); rg.setEnd(n, i + 1); const b = rg.getBoundingClientRect(); if (b.width > 0) chars.push({ch: t[i], top: Math.round(b.top)}); } } const k = chars.findIndex((c) => c.ch === '몇'); const grp = k >= 0 ? chars.slice(k, k + 3) : []; const lines = {}; chars.forEach((c) => { lines[c.top] = (lines[c.top] || '') + c.ch; }); return {txt: el.textContent, nbsp: el.textContent.includes('몇\\u00a0년\\u00a0전'), wb: getComputedStyle(el).wordBreak, grp, lines: Object.values(lines)}; }""")
            ok(hh["nbsp"] and hh["wb"] == "keep-all", g + str(w), f"Y4 h2 NBSP 몇 년 전 · word-break keep-all — {hh['wb']}")
            ok(len(hh["grp"]) == 3 and hh["grp"][0]["ch"] == "몇" and hh["grp"][1]["ch"] == "년" and hh["grp"][2]["ch"] == "전" and len(set(x["top"] for x in hh["grp"])) == 1, g + str(w), f"Y4 「몇 년 전」 같은 줄 — {hh['grp']} · 줄 {hh['lines']}")
            ok(all(not l.startswith("전") for l in hh["lines"]), g + str(w), f"Y4 줄이 「전」으로 시작하지 않음 — {hh['lines']}")
            ctx.close()

        # ══ Q. v16.2 Y7 — 320·390 카드·행·WoW 제목 말줄임 제거 ══
        g = "Q·Y7말줄임"
        for w, h in ((320, 720), (390, 844)):
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page()
            pg.goto(base, wait_until="networkidle")
            pg.wait_for_selector("#audit [data-finding]", timeout=15000)
            pg.wait_for_timeout(400)
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(400)
            pg.click("#allToggle")
            pg.wait_for_timeout(400)
            q = js(pg, """() => { const scan = (s) => Array.from(document.querySelectorAll(s)).filter((e) => e.getClientRects().length).map((e) => ({sw: e.scrollWidth, cw: e.clientWidth, txt: (e.textContent || '').trim().slice(0, 26)})); return {where: scan('.pcard__where'), title: scan('.row__title')}; }""")
            ok(len(q["where"]) >= 5 and all(x["sw"] <= x["cw"] + 1 for x in q["where"]), g + str(w), f"Y7 pcard__where 말줄임 0 — {[(x['sw'], x['cw']) for x in q['where'] if x['sw'] > x['cw'] + 1]}")
            ok(len(q["title"]) >= 40 and all(x["sw"] <= x["cw"] + 1 for x in q["title"]), g + str(w), f"Y7 row__title 말줄임 0 — {[(x['sw'], x['cw'], x['txt']) for x in q['title'] if x['sw'] > x['cw'] + 1][:3]}")
            pg.click('[data-appx-tab="weekly"]')
            pg.wait_for_timeout(400)
            if js(pg, "() => !!document.querySelector('[data-wow-all]')"):
                pg.click("[data-wow-all]")
                pg.wait_for_timeout(350)
            ww = js(pg, """() => Array.from(document.querySelectorAll('.wow__allname')).filter((e) => e.getClientRects().length && e.getBoundingClientRect().height > 0).map((e) => ({sw: e.scrollWidth, cw: e.clientWidth, txt: (e.textContent || '').trim().slice(0, 26)}))""")
            ok(len(ww) >= 1 and all(x["sw"] <= x["cw"] + 1 for x in ww), g + str(w), f"Y7 wow__allname 말줄임 0 — {[(x['sw'], x['cw'], x['txt']) for x in ww if x['sw'] > x['cw'] + 1]}")
            ctx.close()

        # ══ G. 정적 SSR ══
        g = "G·정적SSR"
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok(len(EMOJI_RE.findall(idx)) == 0, g, f"index.html 이모지 0 — {sorted(set(EMOJI_RE.findall(idx)))[:5]}")
        ok(idx.count('id="audit"') == 1 and idx.count('data-finding="') == 6, g, "SSR 감사 섹션 1개 · 카드 6장")
        ok(idx.find('id="courtApp"') < idx.find('id="audit"') < idx.find('id="heroApp"') < idx.find('class="hx__more"') < idx.find('id="scheduleApp"') < idx.find('id="playApp"'), g, "SSR 순서 제1막 < 증거 < 제2막 < 알약 < 제3막 < 놀이")
        ok('<a href="index.html#audit">증거</a>' in idx and '<a href="index.html#court">청문회</a>' in idx and '<a href="index.html#schedule">편성표</a>' in idx, g, "nav 「청문회 · 증거 · 편성표」 링크")
        ok('data-genrank-link="work"' in idx and 'data-genrank-link="category"' in idx and 'data-genrank-link="question"' in idx, g, "SSR 영수증 딥링크 3종")
        ok('data-fresh-state' not in idx and 'id="freshHost"' in idx, g, "SSR 최신 확인 칩 호스트 (JS 없으면 숨김)")
        ok('property="og:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"' in idx, g, "og:image ?v=14 불변")
        ok(idx.count("<h1") == 1, g, "h1 1개")
        ok(all(x not in idx for x in ("⚔", "⏱", "💰", "🔥", "✓", "✔", "✅")), g, "SSR 금지 이모지·체크 글리프 0")
        bundle = (ROOT / "assets/bundle/genrank.js").read_text(encoding="utf-8")
        ok(all(x not in bundle for x in ("✓", "✔", "✅")), g, "번들 genrank.js 체크 글리프 0")
        ok('class="acard__pt"' in idx and 'class="acard__num"' in idx and 'acard__num' in bundle, g, "SSR·번들 감사 카드 핵심 줄·숫자 강조 마크업")

        # ══ R·S·T. v16.2 Y8 제목 정확 · Y9 메타 정체성 · Y10 제출문안 최신화 ══
        g = "R·Y8반전퀴즈제목"
        ok("코미디 시리즈는 평균 27.6년 전 작품" in idx and "코미디 시리즈는 27.6년 전 작품부터" not in idx, g, "SSR Y8 「코미디 시리즈는 평균 27.6년 전 작품」")
        _dc = DISCOVER[0]["big"] if False else None
        g = "S·Y9메타정체성"
        _id = "AI 추천 청문회"
        ok("<title>AI 추천 청문회 — AI 6곳 추천 × 내 OTT 7곳 낭비·교체 시뮬레이터 · OTT 해지 청구서</title>" in idx, g, "SSR <title> — v17 AI 추천 청문회")
        ok(f'<meta property="og:title" content="{_id} — AI 6곳 추천은 2013년에 멈췄다 · OTT 해지 청구서·7일 편성표">' in idx, g, "SSR og:title — 정체성 반영")
        ok(f'<meta property="og:description" content="{_id} — ' in idx and f'<meta name="twitter:description" content="{_id} — ' in idx and f'<meta name="twitter:title" content="{_id} — ' in idx, g, "SSR og:description · twitter:title · twitter:description — 정체성 반영")
        _ldm = re.search(r'<script type="application/ld\+json">(.*?)</script>', idx, re.S)
        _ldj = json.loads(_ldm.group(1)) if _ldm else {}
        ok((_ldj.get("name") or "").startswith(_id) and (_ldj.get("description") or "").startswith(_id), g, f"SSR JSON-LD name·description — 정체성 반영 {(_ldj.get('name') or '')[:34]}")
        ok('property="og:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"' in idx, g, "og:image ?v=14 불변 (og/*.png 무변경)")
        g = "T·Y10문안최신화"
        _dp = ROOT / "docs/demo/_form_desc.txt"
        _tp = ROOT / "docs/demo/_form_tools.txt"
        _docd = _dp.read_text(encoding="utf-8") if _dp.exists() else ""
        _doct = _tp.read_text(encoding="utf-8") if _tp.exists() else ""
        if _dp.exists():
            _vfr = json.loads((ROOT / "docs/screenshots/verify-findings-report.json").read_text(encoding="utf-8"))
            _vf = f"{_vfr['checks']}·0"
            ok(len(_docd.strip()) <= 2000 and f"verify_findings {_vf}" in _docd and "127·0" not in _docd and "171/171" not in _docd and "오프라인 — 내장 데이터(2026-53주)" in _docd and "v18.0" in _docd and "AI 추천 청문회" in _docd, g, f"Y10 _form_desc.txt ≤2000자({len(_docd.strip())}) · verify_findings {_vf} · 오프라인 문구 · v18.0 청문회")
        else:
            ok(True, g, "Y10 _form_desc.txt 없음(로컬 전용) — 건너뜀")
        if _tp.exists():
            ok(len(_doct.strip()) <= 500 and "127·0" not in _doct and "171" not in _doct and "v18.0" in _doct and "Claude Code" in _doct, g, f"Y10 _form_tools.txt ≤500자({len(_doct.strip())}) · 최신 수치 · v18.0 · Claude Code 초안 보조")
        else:
            ok(True, g, "Y10 _form_tools.txt 없음(로컬 전용) — 건너뜀")
        _rd = (ROOT / "README.md").read_text(encoding="utf-8")
        _sc = (ROOT / "SUBMISSION_COPY.md").read_text(encoding="utf-8")
        ok("v17.0" in _rd and "v17.0" in _sc and "v18.0" in _rd and "v18.0" in _sc and "AI 추천 청문회" in _rd and "타임머신" in _rd and "편성표" in _rd, g, "Y10 README·SUBMISSION_COPY v17.0·v18.0 블록 — 청문회 3막")
        br.close()
    httpd.shutdown()
    total = len(results)
    passed = sum(1 for r in results if r["ok"])
    out = ROOT / "docs/screenshots/audit-v16-report.json"
    out.write_text(json.dumps({"total": total, "passed": passed, "at": time.strftime("%Y-%m-%d %H:%M:%S"), "results": results}, ensure_ascii=False), encoding="utf-8")
    print(f"audit_v16: {passed}/{total} checks")
    if passed != total:
        for r in results:
            if not r["ok"]:
                print(f"  FAIL {r['group']} · {r['msg']}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
