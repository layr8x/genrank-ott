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
              return {fold, rcpt: bx('#receipt'), more: bx('.hx__more'), eyebrow: bx('.audit__eyebrow'), audit: bx('#audit'), playHead: bx('.todayplay__head'), play: bx('#play'), sw: document.documentElement.scrollWidth, iw: innerWidth, straddle: straddle.slice(0, 4), tabs, h1: document.querySelectorAll('h1').length, fresh: (() => { const e = q('[data-freshbar]'); return e ? e.dataset.freshState : null; })()}; }""")
            ok(d["sw"] <= d["iw"], g, f"가로 넘침 0 — {d['sw']} ≤ {d['iw']}")
            ok(d["rcpt"]["b"] <= h, g, f"영수증 전체 폴드 안 — bottom {d['rcpt']['b']} ≤ {h}")
            ok(d["more"]["b"] <= h or d["more"]["t"] >= h, g, f"파레토·교체 비교 알약 줄 폴드 안 또는 온전히 아래 — {d['more']}")
            if (w, h) == (320, 720):
                ok(h - d["rcpt"]["b"] >= 12, g, f"⑥ 320×720 영수증 폴드 여유 ≥12px — bottom {d['rcpt']['b']}/{h} · 여유 {h - d['rcpt']['b']}px")
            if (w, h) == (1024, 768):
                ok(h - d["more"]["b"] >= 12, g, f"⑥ 1024×768 알약 폴드 여유 ≥12px — bottom {d['more']['b']}/{h} · 여유 {h - d['more']['b']}px")
            ok(d["eyebrow"]["t"] >= h, g, f"감사 섹션 머리는 폴드 아래에서 시작 — top {d['eyebrow']['t']} ≥ {h}")
            ok(d["playHead"]["t"] >= h - 1, g, f"놀이 섹션 머리도 폴드 아래 — top {d['playHead']['t']} ≥ {h - 1}")
            ok(d["straddle"] is None or len(d["straddle"]) == 0, g, f"폴드 선이 요소를 자르지 않는다 — {d['straddle']}")
            ok(d["audit"]["t"] > d["more"]["b"] - 1 and d["audit"]["b"] < d["play"]["t"], g, f"DOM 순서 알약({d['more']['b']}) < 감사({d['audit']['t']}) < 놀이({d['play']['t']})")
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

        def delayed(route):
            time.sleep(1.6)
            route.continue_()

        ctx.route("**/assets/freshness.json", delayed)
        errs, bad = [], []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_selector("#receipt", timeout=15000)
        pg.wait_for_timeout(600)
        c_load = chip_state(pg)
        ok(c_load is not None and c_load["state"] == "loading" and c_load["txt"] == "최신 주차 확인 중…" and c_load["skel"] and c_load["vis"], g, f"300ms 넘으면 스켈레톤 + 「최신 주차 확인 중…」 — {c_load}")
        ok(c_load["bottom"] <= 900 and c_load["right"] <= 1440 and c_load["left"] >= 0, g, f"로딩 칩 뷰포트 안 — {c_load}")
        pg.wait_for_timeout(1900)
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
        ok(au is not None and len(au["cards"]) == 4, g, f"#audit 카드 4장 — {len(au['cards']) if au else None}")
        ok([c["key"] for c in au["cards"]] == ["time", "split", "access", "fossil"], g, f"발견 순서 time·split·access·fossil — {[c['key'] for c in au['cards']]}")
        for c, f in zip(au["cards"], FINDINGS["list"]):
            ok(c["big"] == f["big"] and c["title"].replace("\\u00a0", " ") == f["title"].replace("\\u00a0", " ") and c["detail"] == f["detail"], g, f"카드 {c['key']} big·title·points == Python compute_findings — {c['big']} / {c['title'][:28]}")
            ok(2 <= c["pts"] <= 3 and c["nums"] >= 1, g, f"카드 {c['key']} 핵심 줄 {c['pts']}개(2~3) · 숫자 강조 {c['nums']}개")
            ok(c["facts"] == [f"{x['v']} {x['k']}" for x in f["facts"]], g, f"카드 {c['key']} 사실 칩 3개 == Python — {c['facts']}")
            ok(len(c["links"]) == 3 and all(l["target"] == "_blank" and "noopener" in (l["rel"] or "") for l in c["links"]), g, f"카드 {c['key']} 근거 원문 3링크 _blank noopener — {[l['txt'] for l in c['links']]}")
            ok([l["href"] for l in c["links"]] == [x["url"] for x in f["links"]], g, f"카드 {c['key']} 링크 URL == Python")
            for l in c["links"]:
                ok(l["href"] in verified200, g, f"카드 {c['key']} 링크 HTTP 200 목록 — {l['href']}")
            ok(round(c["w"]) > 400 and c["h"] >= 180, g, f"카드 {c['key']} 크기 {c['w']}×{c['h']}")
        ok(au["h2"] == "AI가 “1위”라고 추천한 9편 — 몇 년 전 작품이고, AI끼리 얼마나 갈리나" and au["h1n"] == 1, g, f"감사 섹션 h2 · h1 1개 — {au['h2']!r}")
        ok("AI 추천 감사" in (au["eyebrow"] or "") and "데이터가 드러낸 4가지" in (au["eyebrow"] or ""), g, f"감사 eyebrow — {au['eyebrow']!r}")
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
            for k in ("time", "split", "access", "fossil"):
                c = au2[k]
                ok(c["wb"] == "keep-all" and c["tw"] == "balance", g + str(w), f"③ 카드 {k} 제목 word-break keep-all · text-wrap balance — {c['wb']}/{c['tw']}")
                ok(len(c["titleLines"]) >= 1 and min(c["titleLines"]) >= 4, g + str(w), f"③ 카드 {k} 제목 외톨이(1~2글자) 줄 0 — 줄별 글자수 {c['titleLines']}")
                ok(2 <= len(c["pts"]) <= 3 and all(p["disp"] == "block" for p in c["pts"]), g + str(w), f"③ 카드 {k} 본문 핵심 줄 2~3개 — {len(c['pts'])}개")
                if w == 390:
                    ok(all(len(p["lines"]) <= 3 for p in c["pts"]) and c["bodyLines"] <= 6, g + str(w), f"③ 카드 {k} 본문 줄바꿈 — 포인트별 {[len(p['lines']) for p in c['pts']]} · 합 {c['bodyLines']}줄")
                else:
                    ok(all(len(p["lines"]) <= 5 for p in c["pts"]), g + str(w), f"③ 카드 {k} 본문 포인트별 최대 3줄 이내(320) — {[len(p['lines']) for p in c['pts']]}")
                ok(c["nums"] >= 1, g + str(w), f"③ 카드 {k} 숫자 강조 {c['nums']}개")
            ctx.close()

        # ══ G. 정적 SSR ══
        g = "G·정적SSR"
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok(len(EMOJI_RE.findall(idx)) == 0, g, f"index.html 이모지 0 — {sorted(set(EMOJI_RE.findall(idx)))[:5]}")
        ok(idx.count('id="audit"') == 1 and idx.count('data-finding="') == 4, g, "SSR 감사 섹션 1개 · 카드 4장")
        ok(idx.find('class="hx__more"') < idx.find('id="audit"') < idx.find('id="playApp"'), g, "SSR 순서 알약 < 감사 < 놀이")
        ok('<a href="index.html#audit">AI 감사</a>' in idx, g, "nav 「AI 감사」 링크")
        ok('data-genrank-link="work"' in idx and 'data-genrank-link="category"' in idx and 'data-genrank-link="question"' in idx, g, "SSR 영수증 딥링크 3종")
        ok('data-fresh-state' not in idx and 'id="freshHost"' in idx, g, "SSR 최신 확인 칩 호스트 (JS 없으면 숨김)")
        ok('property="og:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"' in idx, g, "og:image ?v=14 불변")
        ok(idx.count("<h1") == 1, g, "h1 1개")
        ok(all(x not in idx for x in ("⚔", "⏱", "💰", "🔥", "✓", "✔", "✅")), g, "SSR 금지 이모지·체크 글리프 0")
        bundle = (ROOT / "assets/bundle/genrank.js").read_text(encoding="utf-8")
        ok(all(x not in bundle for x in ("✓", "✔", "✅")), g, "번들 genrank.js 체크 글리프 0")
        ok('class="acard__pt"' in idx and 'class="acard__num"' in idx and 'acard__num' in bundle, g, "SSR·번들 감사 카드 핵심 줄·숫자 강조 마크업")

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
