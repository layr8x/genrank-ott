#!/usr/bin/env python3
"""v15 — 🎮 「오늘의 놀이 · 내 기록」 Playwright 감사 (실제 빌드 번들 · 실제 클릭)

로컬 HTTP 서버(contests/genrank-ott)로 index.html + assets/bundle/genrank.js 를 검사한다.
  A. 5해상도(1440×900 · 1280×800 · 1024×768 · 390×844 · 320×720): 가로 넘침 0 · JS 오류 0 · 실패 요청 0
     · 첫 화면 폴드 주인공은 영수증 그대로(영수증·파레토 알약 폴드 안, 놀이 섹션·부록은 폴드 아래) · 탭 3개 ≥ 44px
     · 배틀 카드 2장(포스터 로드·AI 점수/순위 숨김) · 놀이 섹션 WCAG AA 대비 · ₩ 금액 자간 양수 · 탭 포커스 outline
  B. 탭 3개: 클릭 전환(aria-selected · hidden) · ArrowRight 키보드 전환
  C. ① 배틀: 3번 탭 → 일치율·오늘의 1편(Python 계산과 일치) · GenRank 원문 링크 · gr-ott:battle_v1 ·
     [한 판 더] 새 조합 · 2번째 배틀 누적(6판·가중 평균) · [찜] · [이거 봤어요] → watchlog_v1 + 편당 단가 ·
     [본전 타이머에서 보기] → 탭 전환 · 새로고침 영속 · 찜 우선 정렬
  D. ② 본전 타이머: 0편 상태 → [봤어요] 1·2·3편 단가 12,500 → 6,250 → 4,167 · 목표 3/5/10편 · 진행률 ·
     OTT별 본전 문장 · 토글 취소 · 새로고침 영속 · 달 경계(2026-12 기록 → 2027-01 새 달·히스토리 요약)
  E. ③ 누적 절약: 0원 문구 → [해지했어요] 디즈니+ ₩84,000 → 티빙 ₩150,000 → [취소] ₩84,000 · 새로고침 영속 ·
     주간 리포트 0편 문구 · 내 찜/시청작 WoW 변동(지구마불 +2) · 부록 퀴즈 1탭 점프 → 3문항 답 보기 → 🔥 1주 연속 ·
     지난주 연속 3주 → 이어서 4주 · 끊긴 5주 → 1주 · 기존 찜(gr-ott:wishlist) 읽기 · 시뮬 중 해지 대상
  F. localStorage 차단(프라이빗 모드) — 0오류 · 메모리 폴백으로 [봤어요] 단가 하락·[해지했어요] 합산 동작
  G. 정적(index.html SSR): 순서(heroApp < playApp < appendix) · 탭 3 · 배틀 카드 2 · SSR 문구 · h1 1개 ·
     금지 문자열 0(download 등) · og:image ?v=14 불변 · 첫 방문 무저장 · 번들 차단 SSR 폴백
결과: docs/screenshots/audit-v15-report.json · 실패 시 exit 1.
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
import play as P  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
DEMO_SEL = ["tving", "disneyplus"]
BY_ID = {w["id"]: w for w in DS["works"]}
WEEK = DS["meta"]["week_start"]
WEEK_LABEL = DS["meta"]["week_label"]
NOW_MS = int(time.time() * 1000)
STAMP = P.kst_stamp(NOW_MS)
TODAY, MONTH = STAMP["date"], STAMP["month"]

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


def open_page(ctx, url, errs, bad):
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.on("requestfailed", lambda r: bad.append(f"{r.method} {r.url} {r.failure}"))
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_selector("#play [data-play-card='a']", timeout=15000)
    pg.wait_for_timeout(350)
    return pg


def js(pg, src, arg=None):
    return pg.evaluate(src, arg)


def scroll_play(pg):
    pg.eval_on_selector("#play", "e => e.scrollIntoView({block:'start'})")
    pg.wait_for_timeout(450)


def ls_json(pg, key):
    return js(pg, "(k) => { try { const v = localStorage.getItem(k); return v == null ? null : JSON.parse(v); } catch (e) { return null; } }", key)


def main() -> int:
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/index.html"
    with sync_playwright() as p:
        br = p.chromium.launch()
        # ══ A. 5해상도 — 폴드 보호 · 넘침 0 · 오류 0 · 탭/카드/가독성 ══
        for w, h in ((1440, 900), (1280, 800), (1024, 768), (390, 844), (320, 720)):
            g = f"A·{w}×{h}"
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            d = js(pg, """() => { const q = (s) => document.querySelector(s); const bx = (s) => { const e = q(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: Math.round(r.top), b: Math.round(r.bottom), h: Math.round(r.height), w: Math.round(r.width), l: Math.round(r.left), r: Math.round(r.right)}; };
              return {fold: innerHeight, rcpt: bx('#receipt'), more: bx('.hx__more'), play: bx('#play'), head: bx('.todayplay__head'), appx: bx('#appendix'), court: bx('#court'), bench: bx('.bench'), tm: bx('.tm'), sw: document.documentElement.scrollWidth, iw: innerWidth,
                tabs: Array.from(document.querySelectorAll('[data-play-tab]')).map(e => { const r = e.getBoundingClientRect(); return {k: e.dataset.playTab, h: Math.round(r.height), w: Math.round(r.width), t: Math.round(r.top)}; }),
                cards: Array.from(document.querySelectorAll('[data-play-card]')).map(e => { const r = e.getBoundingClientRect(); const img = e.querySelector('img'); return {side: e.dataset.playCard, work: e.dataset.work, w: Math.round(r.width), h: Math.round(r.height), l: Math.round(r.left), r: Math.round(r.right), t: Math.round(r.top), img: !!img, imgOk: img ? img.complete && img.naturalWidth > 0 : false, txt: e.innerText.replace(/\\s+/g, ' ').trim()}; }),
                dotsText: q('[data-play-dots]') ? q('[data-play-dots]').innerText.replace(/\\s+/g, ' ').trim() : null,
                hint: q('.todayplay__hint') ? q('.todayplay__hint').innerText.trim() : null,
                title: q('#playTitle') ? q('#playTitle').innerText.trim() : null,
                hasH1: !!q('#play h1'), first: q('.todayplay__ctitle') ? getComputedStyle(q('.todayplay__ctitle')).wordBreak : null,
              }; }""")
            ok(d["sw"] <= d["iw"], g, f"가로 넘침 0 — {d['sw']} ≤ {d['iw']}")
            ok(len(errs) == 0 and len(bad) == 0, g, f"JS 오류 0 · 실패 요청 0 — errs {errs[:2]} bad {bad[:2]}")
            # v17 — 첫 화면은 제1막 「AI 추천 청문회」(타임머신). 영수증은 제2막 청구서로 내려갔다.
            if (w, h) in ((1440, 900), (390, 844)):
                ok(d["tm"] is not None and d["tm"]["b"] <= h, g, f"v17 첫 화면 폴드 — 제1막 타임머신 전체 폴드 안 (bottom {d['tm']['b'] if d['tm'] else None} ≤ {h})")
            else:
                ok(d["court"] is not None and d["court"]["t"] < h and d["bench"]["b"] <= h, g, f"제1막 마스트헤드·피고석 폴드 안 (bench bottom {d['bench']['b'] if d['bench'] else None} ≤ {h})")
            ok(d["more"] is not None and (d["more"]["b"] <= h or d["more"]["t"] >= h), g, f"파레토·교체 비교 알약 폴드 안 또는 온전히 아래 — {d['more']}")
            ok(d["head"] is not None and d["head"]["t"] >= h - 1, g, f"놀이 섹션 머리(내용)는 첫 화면 아래에서 시작 (head top {d['head']['t'] if d['head'] else None} ≥ {h - 1})")
            ok(d["appx"] is not None and d["appx"]["t"] > d["play"]["b"] - 1, g, f"부록은 놀이 섹션 아래 (appx top {d['appx']['t']} > play bottom {d['play']['b']})")
            ok(len(d["tabs"]) == 3 and all(t["h"] >= 44 and t["w"] >= 76 for t in d["tabs"]), g, f"탭 3개 · 터치 높이 ≥ 44px — {[(t['k'], t['h'], t['w']) for t in d['tabs']]}")
            ok(len(set(t["t"] for t in d["tabs"])) == 1 if w >= 390 else True, g, f"탭 한 줄 배치(≥390) — tops {[t['t'] for t in d['tabs']]}")
            ok(d["title"] == "오늘의 놀이 · 내 기록" and d["hasH1"] is False, g, "놀이 섹션 제목(h2) · h1 없음")
            ok(d["hint"] == "AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!", g, f"배틀 힌트 한 줄 — {d['hint']!r}")
            ok(d["dotsText"] == "● ○ ○ 1/3" or d["dotsText"] == "○ ○ ○ 1/3", g, f"진행 점 — {d['dotsText']!r}")
            cs = d["cards"]
            ok(len(cs) == 2 and cs[0]["side"] == "a" and cs[1]["side"] == "b", g, f"배틀 카드 2장 — {[c['side'] for c in cs]}")
            ok(all(c["w"] >= 120 and c["h"] >= 200 for c in cs), g, f"카드 크게 — {[(c['w'], c['h']) for c in cs]}")
            ok(cs[0]["r"] <= cs[1]["l"] and cs[0]["t"] == cs[1]["t"], g, f"두 카드 나란히 — a.right {cs[0]['r']} ≤ b.left {cs[1]['l']} · top {cs[0]['t']}/{cs[1]['t']}")
            ok(all(c["img"] for c in cs), g, f"포스터 <img> 2장 — {[c['img'] for c in cs]}")
            ok(all(c["work"] in BY_ID for c in cs) and all("tving" in (BY_ID[c["work"]].get("ott_keys") or []) for c in cs), g, f"내 OTT(티빙) 풀 작품 — {[c['work'] for c in cs]}")
            ok(all(("지수" not in c["txt"]) and not re.search(r"\d+\s*위", c["txt"]) and not re.search(r"\d+\.\d", c["txt"]) for c in cs), g, f"AI 순위·점수 숨김 — {[c['txt'] for c in cs]}")
            ok(all(c["l"] >= 0 and c["r"] <= w for c in cs), g, f"카드 가로 범위 안 — {[(c['l'], c['r']) for c in cs]}")
            # v17 — 놀이 섹션이 제3막 아래로 내려가 lazy 포스터가 화면 밖에서 안 불러와질 수 있으니 실제로 스크롤해 보여 준 뒤 잰다
            pg.evaluate("() => { const e = document.querySelector('#play'); if (e) e.scrollIntoView({block: 'center'}); }")
            pg.wait_for_timeout(1400)
            img_ok = js(pg, """() => Array.from(document.querySelectorAll('[data-play-card] img')).map(i => i.complete && i.naturalWidth > 0)""")
            ok(len(img_ok) == 2 and all(img_ok), g, f"포스터 실제 로드 — {img_ok}")

            # 접근성: #play 전체 WCAG AA 대비
            low = js(pg, """() => {
              const lum = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(',').map((x) => parseFloat(x)); if (p.length > 3 && p[3] < 0.5) return null; const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2]); };
              const PAPER = 'rgb(234,227,213)';
              const bgOf = (e) => { let n = e; while (n && n !== document.documentElement) { const cs = getComputedStyle(n); if (n.classList && n.classList.contains('todayplay__paper')) return PAPER; if (n.classList && (n.classList.contains('todayplay__tab') || n.classList.contains('todayplay__btn') || n.classList.contains('todayplay__seenbtn') || n.classList.contains('todayplay__goalbtn') || n.classList.contains('todayplay__cbtn') || n.classList.contains('todayplay__quizgo') || n.classList.contains('todayplay__streakb') || n.classList.contains('todayplay__linkbtn'))) { const m2 = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); if (m2) { const p2 = m2[1].split(',').map(Number); if (!(p2.length > 3 && p2[3] < 0.5)) return cs.backgroundColor; } } const m = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); if (m) { const p = m[1].split(',').map((x) => parseFloat(x)); const a = p.length > 3 ? p[3] : 1; if (a > 0.5) return cs.backgroundColor; } n = n.parentElement; } return 'rgb(6,7,10)'; };
              const out = [];
              document.querySelectorAll('#play *').forEach((e) => {
                if (e.closest('[hidden]') || e.closest('.sr-only') || e.closest('[aria-hidden="true"]')) return;
                const own = Array.from(e.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' ');
                if (!own) return;
                const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
                const cs = getComputedStyle(e); if (cs.visibility === 'hidden') return;
                const fg = lum(cs.color), bg = lum(bgOf(e)); if (fg == null || bg == null) return;
                const L1 = Math.max(fg, bg), L2 = Math.min(fg, bg); const cr = (L1 + 0.05) / (L2 + 0.05);
                const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight) || 400; const large = fs >= 24 || (fs >= 18.66 && fw >= 700); const need = large ? 3.0 : 4.5;
                if (cr < need) out.push([String(e.className).slice(0, 32), own.slice(0, 16), cs.color, bgOf(e), Math.round(cr * 100) / 100, fs]);
              });
              return out.slice(0, 10);
            }""")
            ok(len(low) == 0, g, f"놀이 섹션 WCAG AA 대비 0건 미달 — {low[:3]}")
            # 금액 자간 양수
            amt = js(pg, """() => Array.from(document.querySelectorAll('#play *')).filter(e => { const own = Array.from(e.childNodes).filter(n => n.nodeType === 3).map(n => n.textContent).join(' '); return /₩\\d/.test(own); }).map(e => { const cs = getComputedStyle(e); const fs = parseFloat(cs.fontSize); const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing); return {cls: String(e.className).slice(0, 28), txt: e.textContent.replace(/\\s+/g, ' ').trim().slice(0, 24), ls: +ls.toFixed(3), lsem: +(ls / fs).toFixed(4), fvn: cs.fontVariantNumeric}; })""")
            ok(len(amt) >= 5 and all(a["ls"] >= 0 for a in amt), g, f"₩ 금액 자간 음수 0건 ({len(amt)}개) — {[ (a['cls'], a['lsem']) for a in amt[:4] ]}")
            ok(all("tabular-nums" in (a["fvn"] or "") for a in amt), g, f"금액 tabular-nums — {[a['fvn'] for a in amt[:3]]}")
            # 키보드 포커스 outline
            pg.focus('[data-play-tab="battle"]')
            fv = js(pg, """() => { const e = document.activeElement; const cs = getComputedStyle(e); return {id: e.id, ow: cs.outlineWidth, os: cs.outlineStyle}; }""")
            ok(fv["id"] == "playTab-battle" and fv["os"] != "none" and float(fv["ow"].replace("px", "") or 0) >= 1.5, g, f"탭 :focus-visible outline — {fv}")
            ctx.close()

        # ══ B. 탭 전환 ══
        g = "B·탭전환"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        scroll_play(pg)
        state = lambda: js(pg, """() => ({sel: Array.from(document.querySelectorAll('[data-play-tab]')).map(e => ({k: e.dataset.playTab, on: e.getAttribute('aria-selected'), cls: e.classList.contains('is-on')})), panels: Array.from(document.querySelectorAll('[data-play-panel]')).map(e => ({k: e.dataset.playPanel, hidden: e.hidden, h: Math.round(e.getBoundingClientRect().height)})), focus: document.activeElement ? document.activeElement.id : null})""")
        s0 = state()
        ok(s0["sel"][0]["on"] == "true" and s0["sel"][0]["cls"] and s0["panels"][0]["hidden"] is False and s0["panels"][1]["hidden"] and s0["panels"][2]["hidden"], g, f"기본 탭 = 배틀 — {s0['sel']}")
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(200)
        s1 = state()
        ok(s1["sel"][1]["on"] == "true" and s1["sel"][0]["on"] == "false" and s1["panels"][1]["hidden"] is False and s1["panels"][0]["hidden"], g, f"본전 타이머 탭 클릭 — {s1['panels']}")
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(200)
        s2 = state()
        ok(s2["sel"][2]["on"] == "true" and s2["panels"][2]["hidden"] is False and s2["panels"][1]["hidden"], g, "누적 절약 탭 클릭")
        pg.focus('[data-play-tab="savings"]')
        pg.keyboard.press("ArrowRight")
        pg.wait_for_timeout(200)
        s3 = state()
        ok(s3["sel"][0]["on"] == "true" and s3["panels"][0]["hidden"] is False and s3["focus"] == "playTab-battle", g, f"ArrowRight → 배틀 탭 · 포커스 이동 — {s3}")
        pg.keyboard.press("ArrowLeft")
        pg.wait_for_timeout(200)
        s4 = state()
        ok(s4["sel"][2]["on"] == "true" and s4["focus"] == "playTab-savings", g, "ArrowLeft → 누적 절약")
        pg.click('[data-play-tab="battle"]')
        pg.wait_for_timeout(200)
        ok(len(errs) == 0 and len(bad) == 0, g, f"탭 전환 오류 0 — {errs[:2]} {bad[:2]}")
        ctx.close()

        # ══ C. ① 배틀 시나리오 ══
        g = "C·배틀"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        seed = P.initial_seed(DS, DEMO_SEL)
        rounds = P.battle_plan(DS, DEMO_SEL, seed)
        scroll_play(pg)
        pair0 = js(pg, """() => Array.from(document.querySelectorAll('[data-play-card]')).map(e => e.dataset.work)""")
        ok(pair0 == rounds[0], g, f"첫 짝 = Python battle_plan(초기 시드) — {pair0} vs {rounds[0]}")
        ok(len(set(x for r in rounds for x in r)) == 6, g, "3판 6편 모두 다름")
        ok(js(pg, "() => localStorage.getItem('gr-ott:battle_v1')") is None, g, "첫 방문(무동작) 배틀 저장 없음")
        # 3번 탭: a · b · a
        sides = ["a", "b", "a"]
        picks1 = [rounds[0][0], rounds[1][1], rounds[2][0]]
        for i, sd in enumerate(sides):
            pg.click(f'[data-play-card="{sd}"]')
            pg.wait_for_timeout(200)
            if i < 2:
                cur = js(pg, """() => ({dots: document.querySelector('[data-play-dots]') ? document.querySelector('[data-play-dots]').innerText.replace(/\\s+/g, ' ').trim() : null, n: document.querySelector('[data-play-dots]') ? document.querySelector('[data-play-dots]').dataset.playDots : null, res: !!document.querySelector('[data-play-result]'), pair: Array.from(document.querySelectorAll('[data-play-card]')).map(e => e.dataset.work)})""")
                ok(cur["n"] == str(i + 1) and cur["dots"] == ("● " * (i + 1) + "○ " * (2 - i)).strip() + f" {i + 2}/3", g, f"{i + 1}탭 뒤 진행 점 — {cur['dots']!r} n {cur['n']}")
                ok(cur["res"] is False and cur["pair"] == rounds[i + 1], g, f"{i + 1}탭 뒤 다음 짝 — {cur['pair']}")
        pg.wait_for_timeout(350)
        j1 = P.judge_battle(DS, rounds, picks1)
        res = js(pg, """() => { const w = document.querySelector('[data-play-result]'); if (!w) return null; const a = w.querySelector('a[data-genrank-link]'); const rate = w.querySelector('[data-play-rate]'); return {top: w.dataset.playTop, rateAttr: rate ? rate.dataset.playRate : null, rateTxt: rate ? rate.innerText.replace(/\\s+/g, '') : null, rsub: w.querySelector('[data-play-rsub]') ? w.querySelector('[data-play-rsub]').innerText.replace(/\\s+/g, ' ').trim() : null, topTxt: w.querySelector('.todayplay__toptitle') ? w.querySelector('.todayplay__toptitle').innerText.trim() : null, topMeta: w.querySelector('.todayplay__topmeta') ? w.querySelector('.todayplay__topmeta').innerText.replace(/\\s+/g, ' ').trim() : null, link: a ? {href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'), txt: a.innerText.trim()} : null, seen: w.querySelector('[data-play-seen]') ? w.querySelector('[data-play-seen]').innerText.trim() : null, fav: w.querySelector('[data-play-fav]') ? w.querySelector('[data-play-fav]').innerText.trim() : null, again: w.querySelector('[data-play-again]') ? w.querySelector('[data-play-again]').innerText.trim() : null, cum: w.querySelector('[data-play-cum]') ? w.querySelector('[data-play-cum]').innerText.replace(/\\s+/g, ' ').trim() : null, vis: w.getBoundingClientRect().height > 0}; }""")
        ok(res is not None and res["vis"], g, "3탭 완료 → 결과 카드 표시")
        ok(res["rateAttr"] == str(j1["rate"]) and res["rateTxt"] == f"{j1['rate']}%", g, f"AI 6곳과 취향 일치율 = Python {j1['rate']}% — {res['rateTxt']} (attr {res['rateAttr']})")
        ok(res["top"] == j1["top"] and res["topTxt"] == BY_ID[j1["top"]]["title"], g, f"오늘의 1편 = {BY_ID[j1['top']]['title']} — {res['topTxt']}")
        want_sub = f"3판 중 {j1['matched']}판 일치" + (f" · 동점 {j1['ties']}판 제외" if j1["ties"] else " · AI 우위 = GenRank 지수 높은 쪽")
        ok(res["rsub"] == want_sub, g, f"일치 문장·동률 규칙 명시 — {res['rsub']!r}")
        wtop = BY_ID[j1["top"]]
        ptop = wtop["appearances"][0]
        ok(f"지수 {ptop['score']:.1f}" in res["topMeta"] and f"{ptop['category_label']} {ptop['rank']}위" in res["topMeta"], g, f"1편 분야·순위·지수 표시 — {res['topMeta']!r}")
        ok(res["link"] is not None and res["link"]["href"] == wtop["genrank_url"] and res["link"]["target"] == "_blank" and "noopener" in res["link"]["rel"] and "GenRank 원문" in res["link"]["txt"] and "↗" in res["link"]["txt"], g, f"GenRank 원문 링크 ↗ 실제 작품 URL — {res['link']}")
        ok(res["seen"] == "이거 봤어요" and res["fav"] == "찜" and res["again"] == "한 판 더", g, f"결과 버튼 3개 — {res['seen']}/{res['fav']}/{res['again']}")
        b1 = ls_json(pg, "gr-ott:battle_v1")
        ok(b1 is not None and b1["sets"] == 1 and b1["rounds"] == 3 and b1["matched"] == j1["matched"] and b1["comparable"] == j1["comparable"] and b1["avg"] == j1["rate"], g, f"gr-ott:battle_v1 누적 — {b1}")
        ok(b1["last"]["picks"] == picks1 and b1["last"]["top"] == j1["top"] and b1["last"]["ties"] == j1["ties"] and b1["last"]["rate"] == j1["rate"] and b1["last"]["at"].startswith(TODAY), g, f"마지막 결과 저장 — {b1['last']}")
        ok(res["cum"] == f"누적 3판 · 평균 AI 일치율 {j1['rate']}%", g, f"누적 줄 — {res['cum']!r}")
        # 결과 버튼 3개 터치 높이
        btns = js(pg, """() => Array.from(document.querySelectorAll('[data-play-result] [data-play-seen], [data-play-result] [data-play-fav], [data-play-result] [data-play-again]')).map(e => { const r = e.getBoundingClientRect(); return {t: e.innerText.trim(), h: Math.round(r.height), w: Math.round(r.width)}; })""")
        ok(len(btns) == 3 and all(x["h"] >= 44 for x in btns), g, f"결과 버튼 터치 높이 ≥ 44px — {btns}")

        # [한 판 더] → 새 조합
        pg.click('[data-play-again]')
        pg.wait_for_timeout(300)
        rounds2 = P.battle_plan(DS, DEMO_SEL, (seed + 1) & 0xFFFFFFFF)
        pair2 = js(pg, """() => ({pair: Array.from(document.querySelectorAll('[data-play-card]')).map(e => e.dataset.work), n: document.querySelector('[data-play-dots]') ? document.querySelector('[data-play-dots]').dataset.playDots : null, res: !!document.querySelector('[data-play-result]'), dots: document.querySelector('[data-play-dots]') ? document.querySelector('[data-play-dots]').innerText.replace(/\\s+/g, ' ').trim() : null})""")
        ok(pair2["res"] is False and pair2["n"] == "0" and not any(x in pair2["pair"] for x in rounds[0]), g, f"[한 판 더] → 새 짝(첫 판과 겹침 0) — {pair2['pair']}")
        ok(pair2["pair"] == rounds2[0], g, f"[한 판 더] 짝 = 시드+1 Python — {pair2['pair']} vs {rounds2[0]}")
        # 두 번째 배틀 b·a·a
        for sd in ("b", "a", "a"):
            pg.click(f'[data-play-card="{sd}"]')
            pg.wait_for_timeout(180)
        pg.wait_for_timeout(300)
        picks2 = [rounds2[0][1], rounds2[1][0], rounds2[2][0]]
        j2 = P.judge_battle(DS, rounds2, picks2)
        b2 = ls_json(pg, "gr-ott:battle_v1")
        m = j1["matched"] + j2["matched"]
        c = j1["comparable"] + j2["comparable"]
        avg2 = int(m * 100 / c + 0.5) if c else None
        ok(b2["sets"] == 2 and b2["rounds"] == 6 and b2["matched"] == m and b2["comparable"] == c and b2["avg"] == avg2, g, f"2번째 배틀 누적 — sets {b2['sets']} rounds {b2['rounds']} avg {b2['avg']} (기대 {avg2})")
        cum2 = js(pg, "() => document.querySelector('[data-play-cum]') ? document.querySelector('[data-play-cum]').innerText.replace(/\\s+/g, ' ').trim() : null")
        ok(cum2 == f"누적 6판 · 평균 AI 일치율 {avg2}%", g, f"누적 6판 가중 평균 — {cum2!r}")
        top2 = j2["top"]
        rate2 = js(pg, "() => document.querySelector('[data-play-rate]') ? document.querySelector('[data-play-rate]').innerText.replace(/\\s+/g, '') : null")
        ok(rate2 == f"{j2['rate']}%", g, f"2번째 배틀 일치율 {j2['rate']}% — {rate2}")

        # [찜]
        pg.click('[data-play-fav]')
        pg.wait_for_timeout(250)
        b3 = ls_json(pg, "gr-ott:battle_v1")
        fav_state = js(pg, """() => { const e = document.querySelector('[data-play-fav]'); return {pressed: e.getAttribute('aria-pressed'), txt: e.innerText.trim()}; }""")
        ok(top2 in b3["favorites"] and fav_state["pressed"] == "true" and fav_state["txt"] == "찜", g, f"[찜] → aria-pressed true · favorites 에 {top2} — {fav_state} {b3['favorites']}")
        # [이거 봤어요]
        pg.click('[data-play-seen]')
        pg.wait_for_timeout(300)
        wl = ls_json(pg, "gr-ott:watchlog_v1")
        seen_state = js(pg, """() => { const e = document.querySelector('[data-play-seen]'); const n = document.querySelector('[data-play-seennote]'); return {pressed: e.getAttribute('aria-pressed'), txt: e.innerText.trim(), note: n ? n.innerText.replace(/\\s+/g, ' ').trim() : null, go: !!document.querySelector('[data-play-go-timer]')}; }""")
        ok(seen_state["pressed"] == "true" and seen_state["txt"] == "봤어요", g, f"[이거 봤어요] → ✓ 봤어요 — {seen_state}")
        ok(wl is not None and wl["month"] == MONTH and top2 in wl["watched"] and wl["watched"][top2] == TODAY and wl["goal"] == 3, g, f"gr-ott:watchlog_v1 에 {top2} = {TODAY} · month {MONTH} — {wl}")
        m_after = P.breakeven_model(DS, PRICING, DEMO_SEL, P.roll_watchlog(wl, MONTH))
        ok(seen_state["note"] is not None and f"이달 편당 {P.won(m_after['unit'])}" in seen_state["note"], g, f"[이거 봤어요] 직후 이달 편당 단가 반영 — {seen_state['note']!r} (기대 {P.won(m_after['unit'])})")
        pg.click('[data-play-go-timer]')
        pg.wait_for_timeout(300)
        on_timer = js(pg, """() => ({tab: document.querySelector('.todayplay__tab.is-on') ? document.querySelector('.todayplay__tab.is-on').dataset.playTab : null, unit: document.querySelector('[data-play-unit]') ? document.querySelector('[data-play-unit]').innerText.trim() : null, first: document.querySelector('[data-play-wrow]') ? document.querySelector('[data-play-wrow]').dataset.playWrow : null, firstPressed: document.querySelector('[data-play-watch]') ? document.querySelector('[data-play-watch]').getAttribute('aria-pressed') : null})""")
        ok(on_timer["tab"] == "timer" and on_timer["unit"] == P.won(m_after["unit"]) and on_timer["first"] == top2 and on_timer["firstPressed"] == "true", g, f"[본전 타이머에서 보기] → 탭 전환 · 단가 {P.won(m_after['unit'])} · 찜/봤어요 우선 정렬 — {on_timer}")
        # 찜 우선 정렬 — 찜한 top2 가 목록 첫 줄
        wl_ids = js(pg, """() => Array.from(document.querySelectorAll('[data-play-wrow]')).map(e => e.dataset.playWrow)""")
        exp_list = [w["id"] for w in P.watch_list(DS, DEMO_SEL, P.roll_watchlog(wl, MONTH), b3["favorites"])]
        ok(wl_ids == exp_list and wl_ids[0] == top2, g, f"본전 목록 = Python 정렬(찜 우선 → 봤어요 → 기본) — 첫 줄 {wl_ids[:3]} vs {exp_list[:3]}")

        # 새로고침 영속
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("#play [data-play-card='a']", timeout=15000)
        pg.wait_for_timeout(400)
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(250)
        after_rel = js(pg, """() => ({unit: document.querySelector('[data-play-unit]') ? document.querySelector('[data-play-unit]').innerText.trim() : null, goal: document.querySelector('[data-play-goaltext]') ? document.querySelector('[data-play-goaltext]').innerText.trim() : null, rows: document.querySelectorAll('[data-play-wrow]').length, first: document.querySelector('[data-play-wrow]') ? document.querySelector('[data-play-wrow]').dataset.playWrow : null, pressed: document.querySelector('[data-play-watch]') ? document.querySelector('[data-play-watch]').getAttribute('aria-pressed') : null})""")
        ok(after_rel["unit"] == P.won(m_after["unit"]) and after_rel["first"] == top2 and after_rel["pressed"] == "true" and after_rel["rows"] == 17, g, f"새로고침 뒤 본전 단가·목록 유지 — {after_rel}")
        # 새로고침 뒤 배틀 누적 유지: 세 번째 배틀 완료 → 9판
        seed3 = P.initial_seed(DS, DEMO_SEL)
        rounds3 = P.battle_plan(DS, DEMO_SEL, seed3)
        pg.click('[data-play-tab="battle"]')
        pg.wait_for_timeout(250)
        for sd in ("a", "a", "b"):
            pg.click(f'[data-play-card="{sd}"]')
            pg.wait_for_timeout(160)
        pg.wait_for_timeout(300)
        picks3 = [rounds3[0][0], rounds3[1][0], rounds3[2][1]]
        j3 = P.judge_battle(DS, rounds3, picks3)
        b4 = ls_json(pg, "gr-ott:battle_v1")
        m3, c3 = m + j3["matched"], c + j3["comparable"]
        avg3 = int(m3 * 100 / c3 + 0.5) if c3 else None
        ok(b4["sets"] == 3 and b4["rounds"] == 9 and b4["matched"] == m3 and b4["comparable"] == c3 and b4["avg"] == avg3 and b4["favorites"] == b3["favorites"], g, f"새로고침 뒤 누적 9판 · 찜 유지 — {b4['rounds']}판 avg {b4['avg']} fav {b4['favorites']}")
        cum3 = js(pg, "() => document.querySelector('[data-play-cum]') ? document.querySelector('[data-play-cum]').innerText.replace(/\\s+/g, ' ').trim() : null")
        ok(cum3 == f"누적 9판 · 평균 AI 일치율 {avg3}%", g, f"누적 9판 문장 — {cum3!r}")
        ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 — {errs[:2]} {bad[:2]}")
        ctx.close()

        # ══ D. ② 본전 타이머 ══
        g = "D·본전타이머"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(250)
        scroll_play(pg)
        d0 = js(pg, """() => ({empty: document.querySelector('[data-play-unit-empty]') ? document.querySelector('[data-play-unit-empty]').innerText.trim() : null, sub: document.querySelector('[data-play-unitsub]').innerText.trim(), goal: document.querySelector('[data-play-goaltext]').innerText.trim(), prog: document.querySelector('[data-play-progress]').dataset.playProgress, max: document.querySelector('[data-play-progress]').getAttribute('aria-valuemax'), now: document.querySelector('[data-play-progress]').getAttribute('aria-valuenow'), ott: Array.from(document.querySelectorAll('[data-play-ottrow]')).map(e => e.innerText.replace(/\\s+/g, ' ').trim()), goals: Array.from(document.querySelectorAll('[data-play-goal]')).map(e => ({g: e.dataset.playGoal, p: e.getAttribute('aria-pressed'), h: Math.round(e.getBoundingClientRect().height)})), rows: Array.from(document.querySelectorAll('[data-play-wrow]')).map(e => e.dataset.playWrow), wbtns: Array.from(document.querySelectorAll('[data-play-watch]')).map(e => ({h: Math.round(e.getBoundingClientRect().height), p: e.getAttribute('aria-pressed'), t: e.innerText.trim()}))})""")
        ok(d0["empty"] == "아직 본 작품 없음" and d0["sub"] == "1편 보면 ₩12,500", g, f"0편 상태 — {d0['empty']!r} / {d0['sub']!r}")
        ok(d0["goal"] == "이달 목표 3편 중 0편 · 3편만 더!" and d0["prog"] == "0" and d0["max"] == "3" and d0["now"] == "0", g, f"목표 3편 게이지 0 — {d0['goal']!r} pct {d0['prog']}")
        ok(d0["ott"] == ["티빙 ₩5,500/0편", "디즈니+ ₩7,000/0편"], g, f"OTT별 본전 0편 — {d0['ott']}")
        ok(d0["rows"] == [w["id"] for w in P.watch_list(DS, DEMO_SEL, P.default_watchlog(MONTH), [])] and len(d0["rows"]) == 17, g, f"내 OTT 목록 17편 = Python — {d0['rows'][:4]}")
        ok(len(d0["wbtns"]) == 17 and all(x["h"] >= 44 and x["t"] == "봤어요" and x["p"] == "false" for x in d0["wbtns"]), g, f"[봤어요] 버튼 17개 ≥ 44px — {d0['wbtns'][0]}")
        ok([x["g"] for x in d0["goals"]] == ["3", "5", "10"] and all(x["h"] >= 44 for x in d0["goals"]) and d0["goals"][0]["p"] == "true", g, f"목표 알약 3/5/10편 ≥ 44px — {d0['goals']}")

        def snap():
            return js(pg, """() => ({unit: document.querySelector('[data-play-unit]') ? document.querySelector('[data-play-unit]').innerText.trim() : null, empty: document.querySelector('[data-play-unit-empty]') ? document.querySelector('[data-play-unit-empty]').innerText.trim() : null, sub: document.querySelector('[data-play-unitsub]').innerText.trim(), goal: document.querySelector('[data-play-goaltext]').innerText.trim(), prog: document.querySelector('[data-play-progress]').dataset.playProgress, now: document.querySelector('[data-play-progress]').getAttribute('aria-valuenow'), ott: Array.from(document.querySelectorAll('[data-play-ottrow]')).map(e => e.innerText.replace(/\\s+/g, ' ').trim()), first: document.querySelector('[data-play-wrow]') ? document.querySelector('[data-play-wrow]').dataset.playWrow : null})""")

        wids = [w["id"] for w in P.watch_list(DS, DEMO_SEL, P.default_watchlog(MONTH), [])]
        # 1편
        w1 = wids[0]
        pg.click(f'[data-play-watch="{w1}"]')
        pg.wait_for_timeout(300)
        s1 = snap()
        lg1 = P.toggle_watched(P.default_watchlog(MONTH), w1, TODAY)
        m1 = P.breakeven_model(DS, PRICING, DEMO_SEL, lg1)
        ok(s1["unit"] == "₩12,500" and s1["sub"] == "월 ₩12,500 ÷ 1편" and s1["goal"] == "이달 목표 3편 중 1편 · 2편만 더!" and s1["prog"] == "33" and s1["now"] == "1", g, f"1편 → ₩12,500 · 진행률 33% — {s1}")
        ok(s1["ott"] == [r["text"] for r in m1["ottRows"]], g, f"OTT별 본전 1편 = Python — {s1['ott']}")
        ok(s1["first"] == w1, g, "봤어요 한 작품이 목록 맨 위로")
        wl1 = ls_json(pg, "gr-ott:watchlog_v1")
        ok(wl1["month"] == MONTH and wl1["watched"].get(w1) == TODAY and wl1["goal"] == 3 and wl1["history"] == [], g, f"watchlog_v1 저장 — {wl1}")
        pstate = js(pg, "(id) => document.querySelector(`[data-play-watch=\"${id}\"]`).getAttribute('aria-pressed')", w1)
        ok(pstate == "true", g, "aria-pressed true")
        # 2편 — 현재 목록 두 번째 줄
        w2 = wids[1]
        pg.click(f'[data-play-watch="{w2}"]')
        pg.wait_for_timeout(300)
        s2 = snap()
        ok(s2["unit"] == "₩6,250" and s2["sub"] == "월 ₩12,500 ÷ 2편" and s2["goal"] == "이달 목표 3편 중 2편 · 1편만 더!" and s2["prog"] == "67", g, f"2편 → ₩6,250 · 67% — {s2}")
        # 3편
        w3 = wids[2]
        pg.click(f'[data-play-watch="{w3}"]')
        pg.wait_for_timeout(300)
        s3 = snap()
        ok(s3["unit"] == "₩4,167" and s3["sub"] == "월 ₩12,500 ÷ 3편" and s3["goal"] == "이달 목표 3편 달성!" and s3["prog"] == "100" and s3["now"] == "3", g, f"3편 → ₩4,167 · 달성 100% — {s3}")
        # 목표 5편 · 10편
        pg.click('[data-play-goal="5"]')
        pg.wait_for_timeout(250)
        s5 = snap()
        g5 = js(pg, """() => ({pressed: Array.from(document.querySelectorAll('[data-play-goal]')).map(e => [e.dataset.playGoal, e.getAttribute('aria-pressed')]), max: document.querySelector('[data-play-progress]').getAttribute('aria-valuemax'), w: document.querySelector('[data-play-progress] i').style.width})""")
        ok(s5["goal"] == "이달 목표 5편 중 3편 · 2편만 더!" and s5["prog"] == "60" and g5["max"] == "5" and g5["pressed"] == [["3", "false"], ["5", "true"], ["10", "false"]] and g5["w"] == "60%", g, f"목표 5편 → 60% · 2편만 더 — {s5['goal']} {g5}")
        ok(ls_json(pg, "gr-ott:watchlog_v1")["goal"] == 5, g, "goal 5 저장")
        pg.click('[data-play-goal="10"]')
        pg.wait_for_timeout(250)
        s10 = snap()
        ok(s10["goal"] == "이달 목표 10편 중 3편 · 7편만 더!" and s10["prog"] == "30", g, f"목표 10편 → 30% — {s10}")
        # 토글 취소 — 3편 중 하나 끄기
        pg.click(f'[data-play-watch="{w3}"]')
        pg.wait_for_timeout(300)
        s4 = snap()
        wl4 = ls_json(pg, "gr-ott:watchlog_v1")
        ok(s4["unit"] == "₩6,250" and s4["goal"] == "이달 목표 10편 중 2편 · 8편만 더!" and w3 not in wl4["watched"] and len(wl4["watched"]) == 2, g, f"토글 취소 → 2편 ₩6,250 — {s4['unit']} {wl4['watched']}")
        # 새로고침 영속
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("#play [data-play-card='a']", timeout=15000)
        pg.wait_for_timeout(350)
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(250)
        sr = snap()
        ok(sr["unit"] == "₩6,250" and sr["goal"] == "이달 목표 10편 중 2편 · 8편만 더!" and sr["prog"] == "20", g, f"새로고침 영속 — {sr['unit']} · {sr['goal']}")
        ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 — {errs[:2]} {bad[:2]}")
        ctx.close()

        # ══ D2. 달 경계 — 지난달 기록 → 이번 달 새 시작 + 히스토리 요약 ══
        g = "D2·달경계"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        old_month = "2026-12"
        pre = {"v": 1, "month": old_month, "watched": {"hometown-cha-cha-cha": "2026-12-05", "stranger": "2026-12-20"}, "goal": 5, "history": [{"month": "2026-11", "count": 4, "goal": 3}]}
        ctx.add_init_script(f"try {{ if (!localStorage.getItem('gr-ott:watchlog_v1')) localStorage.setItem('gr-ott:watchlog_v1', {json.dumps(json.dumps(pre))}); }} catch (e) {{}}")
        pg = open_page(ctx, base, errs, bad)
        pg.wait_for_timeout(300)
        wr = ls_json(pg, "gr-ott:watchlog_v1")
        ok(wr["month"] == MONTH and wr["watched"] == {} and wr["goal"] == 5 and wr["history"] == [{"month": "2026-11", "count": 4, "goal": 3}, {"month": old_month, "count": 2, "goal": 5}], g, f"달 바뀜 → 새 달 기록 시작 · 지난달 요약 보관 — {wr}")
        pg.click('[data-play-tab="timer"]')
        pg.wait_for_timeout(250)
        dm = js(pg, """() => ({empty: document.querySelector('[data-play-unit-empty]') ? document.querySelector('[data-play-unit-empty]').innerText.trim() : null, sub: document.querySelector('[data-play-unitsub]').innerText.trim(), goal: document.querySelector('[data-play-goaltext]').innerText.trim(), pressed: Array.from(document.querySelectorAll('[data-play-goal]')).map(e => [e.dataset.playGoal, e.getAttribute('aria-pressed')])})""")
        ok(dm["empty"] == "아직 본 작품 없음" and dm["sub"] == "1편 보면 ₩12,500" and dm["goal"] == "이달 목표 5편 중 0편 · 5편만 더!" and dm["pressed"] == [["3", "false"], ["5", "true"], ["10", "false"]], g, f"새 달 UI — 0편 · 목표 5편 유지 — {dm}")
        ok(len(errs) == 0, g, f"오류 0 — {errs[:2]}")
        ctx.close()

        # ══ E. ③ 누적 절약 · 주간 리포트 ══
        g = "E·누적절약"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(250)
        scroll_play(pg)
        sv0 = js(pg, """() => ({empty: document.querySelector('[data-play-saved-empty]') ? document.querySelector('[data-play-saved-empty]').innerText.replace(/\\s+/g, ' ').trim() : null, rows: Array.from(document.querySelectorAll('[data-play-crow]')).map(e => ({k: e.dataset.playCrow, t: e.innerText.replace(/\\s+/g, ' ').trim()})), cbtn: Array.from(document.querySelectorAll('[data-play-cancel]')).map(e => ({k: e.dataset.playCancel, txt: e.innerText.trim(), h: Math.round(e.getBoundingClientRect().height)})), wow: document.querySelector('[data-play-wowline]') ? document.querySelector('[data-play-wowline]').innerText.replace(/\\s+/g, ' ').trim() : null, wowN: document.querySelector('[data-play-wowline]') ? document.querySelector('[data-play-wowline]').dataset.playWowline : null, mine: document.querySelector('[data-play-mine]') ? document.querySelector('[data-play-mine]').innerText.trim() : null, quizgo: document.querySelector('[data-play-quizgo]') ? {txt: document.querySelector('[data-play-quizgo]').innerText.trim(), href: document.querySelector('[data-play-quizgo]').getAttribute('href'), h: Math.round(document.querySelector('[data-play-quizgo]').getBoundingClientRect().height)} : null, week: document.querySelector('[data-play-weekly] .todayplay__subk') ? document.querySelector('[data-play-weekly] .todayplay__subk').innerText.replace(/\\s+/g, ' ').trim() : null})""")
        ok(sv0["empty"] == "해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!", g, f"0원 문구 — {sv0['empty']!r}")
        ok([r["k"] for r in sv0["rows"]] == ["tving", "disneyplus"] and "월 ₩5,500 · 연 ₩66,000" in sv0["rows"][0]["t"] and "월 ₩7,000 · 연 ₩84,000" in sv0["rows"][1]["t"], g, f"현재 선택 OTT 2곳 해지 버튼 — {sv0['rows']}")
        ok(len(sv0["cbtn"]) == 2 and all(x["txt"] == "해지했어요" and x["h"] >= 44 for x in sv0["cbtn"]), g, f"[해지했어요] 2개 ≥ 44px — {sv0['cbtn']}")
        ok(sv0["wow"] == "이번 주 찜한 작품 변동 0편 · 매주 월요일 06:00 자동 비교" and sv0["wowN"] == "0" and sv0["mine"] == "내 찜·시청작 0편", g, f"주간 리포트 0편 문구 — {sv0['wow']!r} {sv0['mine']!r}")
        ok(sv0["quizgo"] is not None and sv0["quizgo"]["txt"] == "이번 주 퀴즈 풀러 가기 →" and sv0["quizgo"]["href"] == "#quiz" and sv0["quizgo"]["h"] >= 44, g, f"퀴즈 1탭 점프 링크 — {sv0['quizgo']}")
        ok(f"주간 내 기록 리포트 · {WEEK_LABEL}" in (sv0["week"] or ""), g, f"주간 리포트 제목 — {sv0['week']!r}")
        # [해지했어요] 디즈니+
        pg.click('[data-play-cancel="disneyplus"]')
        pg.wait_for_timeout(300)
        sv1 = js(pg, """() => ({saved: document.querySelector('[data-play-saved]') ? document.querySelector('[data-play-saved]').innerText.trim() : null, tail: document.querySelector('.todayplay__savedtail') ? document.querySelector('.todayplay__savedtail').innerText.trim() : null, k: document.querySelector('[data-play-saved]') ? document.querySelector('[data-play-saved]').closest('.todayplay__paper').querySelector('.todayplay__k').innerText.trim() : null, rows: Array.from(document.querySelectorAll('[data-play-crow]')).map(e => ({k: e.dataset.playCrow, t: e.innerText.replace(/\\s+/g, ' ').trim(), on: e.classList.contains('is-on')})), undo: Array.from(document.querySelectorAll('[data-play-undo]')).map(e => ({k: e.dataset.playUndo, txt: e.innerText.trim(), h: Math.round(e.getBoundingClientRect().height)}))})""")
        ok(sv1["saved"] == "₩84,000" and sv1["tail"] == "아꼈어요" and sv1["k"] == "지금까지 연", g, f"디즈니+ 해지 → 지금까지 연 ₩84,000 아꼈어요 — {sv1['k']} {sv1['saved']} {sv1['tail']}")
        ok(sv1["undo"] == [{"k": "disneyplus", "txt": "취소", "h": sv1["undo"][0]["h"]}] and sv1["undo"][0]["h"] >= 44 and sv1["rows"][1]["on"] and "해지 확정" in sv1["rows"][1]["t"] and TODAY in sv1["rows"][1]["t"], g, f"해지 확정 행 + [취소] — {sv1['rows'][1]} {sv1['undo']}")
        sv_ls1 = ls_json(pg, "gr-ott:savings_v1")
        ok(len(sv_ls1["canceled"]) == 1 and sv_ls1["canceled"][0]["ott"] == "disneyplus" and sv_ls1["canceled"][0]["monthly"] == 7000 and sv_ls1["canceled"][0]["at"].startswith(TODAY), g, f"gr-ott:savings_v1 canceled — {sv_ls1['canceled']}")
        # 티빙도 해지 → ₩150,000
        pg.click('[data-play-cancel="tving"]')
        pg.wait_for_timeout(300)
        s150 = js(pg, "() => ({saved: document.querySelector('[data-play-saved]').innerText.trim(), undos: Array.from(document.querySelectorAll('[data-play-undo]')).map(e => e.dataset.playUndo)})")
        ok(s150["saved"] == "₩150,000" and s150["undos"] == ["tving", "disneyplus"], g, f"티빙까지 해지 → ₩150,000 — {s150}")
        # 취소(되돌리기) 티빙 → ₩84,000
        pg.click('[data-play-undo="tving"]')
        pg.wait_for_timeout(300)
        s84 = js(pg, "() => ({saved: document.querySelector('[data-play-saved]').innerText.trim(), cancels: Array.from(document.querySelectorAll('[data-play-cancel]')).map(e => e.dataset.playCancel), undos: Array.from(document.querySelectorAll('[data-play-undo]')).map(e => e.dataset.playUndo)})")
        sl2 = ls_json(pg, "gr-ott:savings_v1")
        ok(s84["saved"] == "₩84,000" and s84["undos"] == ["disneyplus"] and s84["cancels"] == ["tving"] and [c["ott"] for c in sl2["canceled"]] == ["disneyplus"], g, f"[취소] 되돌리기 → ₩84,000 · 디즈니+만 남음 — {s84}")
        # 새로고침 영속
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("#play [data-play-card='a']", timeout=15000)
        pg.wait_for_timeout(350)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(250)
        sr = js(pg, "() => ({saved: document.querySelector('[data-play-saved]') ? document.querySelector('[data-play-saved]').innerText.trim() : null, undo: Array.from(document.querySelectorAll('[data-play-undo]')).map(e => e.dataset.playUndo), empty: !!document.querySelector('[data-play-saved-empty]')})")
        ok(sr["saved"] == "₩84,000" and sr["undo"] == ["disneyplus"] and sr["empty"] is False, g, f"새로고침 영속 ₩84,000 — {sr}")

        # 부록 퀴즈 1탭 점프 → 3문항 답 보기 → 🔥 1주 연속
        scroll_play(pg)
        pg.click('[data-play-quizgo]')
        pg.wait_for_timeout(900)
        qj = js(pg, """() => ({hash: location.hash, open: !document.getElementById('appxBody').hidden, tab: document.querySelector('.appx__tab.is-on') ? document.querySelector('.appx__tab.is-on').dataset.appxTab : null, quiz: !!document.getElementById('quiz') && document.getElementById('quiz').getBoundingClientRect().height > 0})""")
        ok(qj["hash"] == "#quiz" and qj["open"] is True and qj["tab"] == "weekly" and qj["quiz"] is True, g, f"[이번 주 퀴즈 풀러 가기 →] → 부록 열림 · 주간 탭 · #quiz — {qj}")
        for i in (0, 1, 2):
            pg.click(f'#quiz [data-quiz-tab="{i}"]')
            pg.wait_for_timeout(200)
            pg.click("#quiz [data-quiz-reveal]")
            pg.wait_for_timeout(220)
        sv_ls2 = ls_json(pg, "gr-ott:savings_v1")
        ok(sv_ls2["quizStreak"] == {"lastWeek": WEEK, "count": 1}, g, f"퀴즈 3문항 답 보기 → quizStreak lastWeek {WEEK} · count 1 — {sv_ls2['quizStreak']}")
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        st_done = js(pg, """() => { const e = document.querySelector('[data-play-streak-done]'); return e ? {txt: e.innerText.replace(/\\s+/g, ' ').trim(), b: e.querySelector('b') ? e.querySelector('b').innerText.trim() : null, vis: e.getBoundingClientRect().height > 0} : null; }""")
        ok(st_done is not None and st_done["txt"] == "1주 연속 이번 주 퀴즈 완료" and st_done["vis"], g, f"누적 절약 탭 🔥 1주 연속 배지 — {st_done}")
        ok(js(pg, "() => !!document.querySelector('[data-play-quizgo]')") is False, g, "퀴즈 완료 뒤 링크 대신 배지")
        ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 — {errs[:2]} {bad[:2]}")
        ctx.close()

        # E2. 연속 주차 — 지난주 3주 연속 → 이번 주 이어 4주
        g = "E2·연속주차"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        ctx.add_init_script("try { if (!localStorage.getItem('gr-ott:savings_v1')) localStorage.setItem('gr-ott:savings_v1', JSON.stringify({v:1, canceled:[], quizStreak:{lastWeek:'2026-12-20', count:3}, weeklyPicks:{}})); } catch (e) {}")
        pg = open_page(ctx, base, errs, bad)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(250)
        lk = js(pg, "() => document.querySelector('[data-play-quizgo]') ? document.querySelector('[data-play-quizgo]').innerText.trim() : null")
        ok(lk == "3주 연속 · 이번 주 퀴즈 풀러 가기 →", g, f"지난주 3주 연속 → 이어 가기 링크 — {lk!r}")
        pg.click('[data-play-tab="battle"]')
        pg.wait_for_timeout(200)
        # 부록 퀴즈로 이동해 3문항 풀기(해시)
        pg.evaluate("() => { location.hash = '#quiz'; }")
        pg.wait_for_timeout(800)
        for i in (0, 1, 2):
            pg.click(f'#quiz [data-quiz-tab="{i}"]')
            pg.wait_for_timeout(180)
            pg.click("#quiz [data-quiz-reveal]")
            pg.wait_for_timeout(200)
        sv = ls_json(pg, "gr-ott:savings_v1")
        ok(sv["quizStreak"] == {"lastWeek": WEEK, "count": 4}, g, f"이어서 4주 연속 — {sv['quizStreak']}")
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        done = js(pg, "() => document.querySelector('[data-play-streak-done]') ? document.querySelector('[data-play-streak-done]').innerText.replace(/\\s+/g, ' ').trim() : null")
        ok(done == "4주 연속 이번 주 퀴즈 완료", g, f"🔥 4주 연속 배지 — {done!r}")
        ok(len(errs) == 0, g, f"오류 0 — {errs[:2]}")
        ctx.close()

        # E3. 끊긴 연속 — 12-06 에서 멈춘 5주 → 이번 주 퀴즈는 1부터
        g = "E3·끊긴연속"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        ctx.add_init_script("try { if (!localStorage.getItem('gr-ott:savings_v1')) localStorage.setItem('gr-ott:savings_v1', JSON.stringify({v:1, canceled:[], quizStreak:{lastWeek:'2026-12-06', count:5}, weeklyPicks:{}})); } catch (e) {}")
        pg = open_page(ctx, base, errs, bad)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(250)
        lk = js(pg, "() => document.querySelector('[data-play-quizgo]') ? document.querySelector('[data-play-quizgo]').innerText.trim() : null")
        ok(lk == "이번 주 퀴즈 풀러 가기 →", g, f"끊긴 5주 → 연속 배지 없이 링크만 — {lk!r}")
        pg.click('[data-play-tab="battle"]')
        pg.wait_for_timeout(200)
        pg.evaluate("() => { location.hash = '#quiz'; }")
        pg.wait_for_timeout(800)
        for i in (0, 1, 2):
            pg.click(f'#quiz [data-quiz-tab="{i}"]')
            pg.wait_for_timeout(160)
            pg.click("#quiz [data-quiz-reveal]")
            pg.wait_for_timeout(180)
        sv = ls_json(pg, "gr-ott:savings_v1")
        ok(sv["quizStreak"] == {"lastWeek": WEEK, "count": 1}, g, f"끊긴 뒤 1부터 — {sv['quizStreak']}")
        ok(len(errs) == 0, g, f"오류 0 — {errs[:2]}")
        ctx.close()

        # E4. 내 찜·시청작 WoW 변동 — 지구마불(+2) 찜 → 변동 카드
        g = "E4·WoW변동"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        batt = {"v": 1, "sets": 1, "rounds": 3, "matched": 2, "comparable": 3, "avg": 67, "last": None, "favorites": ["earth-arcade", "frieren"]}
        ctx.add_init_script("try { if (!localStorage.getItem('gr-ott:battle_v1')) localStorage.setItem('gr-ott:battle_v1', " + json.dumps(json.dumps(batt)) + "); } catch (e) {}")
        pg = open_page(ctx, base, errs, bad)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        exp_rep = P.weekly_report(DS, ["earth-arcade", "frieren"], WEEK_LABEL, "매주 월요일 06:00 자동 비교")
        wv = js(pg, """() => { const w = document.querySelector('[data-play-wowline]'); const items = Array.from(document.querySelectorAll('[data-play-wowitem]')).map(li => { const a = li.querySelector('a'); return {id: li.dataset.playWowitem, txt: li.innerText.replace(/\\s+/g, ' ').trim(), href: a ? a.getAttribute('href') : null, target: a ? a.getAttribute('target') : null, rel: a ? a.getAttribute('rel') : null}; }); return {txt: w ? w.innerText.replace(/\\s+/g, ' ').trim() : null, n: w ? w.dataset.playWowline : null, mine: document.querySelector('[data-play-mine]') ? document.querySelector('[data-play-mine]').innerText.trim() : null, items}; }""")
        ok(exp_rep["count"] >= 1 and wv["n"] == str(exp_rep["count"]) and wv["txt"] == f"내 찜/시청작 중 {exp_rep['count']}편이 순위 변동!", g, f"내 찜작 중 {exp_rep['count']}편 순위 변동! — {wv['txt']!r} (Python {exp_rep['count']})")
        ok(wv["mine"] == "내 찜·시청작 2편", g, f"내 찜·시청작 2편 — {wv['mine']!r}")
        ea = next((x for x in wv["items"] if x["id"] == "earth-arcade"), None)
        ok(ea is not None and "▲ 지구마불 세계여행 +2" in ea["txt"] and "리얼리티 TV · 5위" in ea["txt"] and ea["href"] == BY_ID["earth-arcade"]["genrank_url"] and ea["target"] == "_blank" and "noopener" in (ea["rel"] or ""), g, f"지구마불 세계여행 ▲ +2 · GenRank 링크 — {ea}")
        ok([x["id"] for x in wv["items"]] == [x["id"] for x in exp_rep["list"][:3]], g, f"변동 목록 정렬 = Python 상위 3 — {[x['id'] for x in wv['items']]} vs {[x['id'] for x in exp_rep['list'][:3]]}")
        svls = ls_json(pg, "gr-ott:savings_v1")
        ok(svls is not None and svls["weeklyPicks"].get(WEEK) == sorted(["earth-arcade", "frieren"]), g, f"weeklyPicks[{WEEK}] 스냅샷 — {svls['weeklyPicks'] if svls else None}")
        ok(len(errs) == 0, g, f"오류 0 — {errs[:2]}")
        ctx.close()

        # E5. 기존 찜(gr-ott:wishlist) 읽기 · 시뮬 중 해지 대상
        g = "E5·기존찜·시뮬"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        ctx.add_init_script("try { if (!localStorage.getItem('gr-ott:wishlist')) localStorage.setItem('gr-ott:wishlist', JSON.stringify(['earth-arcade'])); } catch (e) {}")
        pg = open_page(ctx, base, errs, bad)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        w5 = js(pg, "() => ({mine: document.querySelector('[data-play-mine]').innerText.trim(), n: document.querySelector('[data-play-wowline]').dataset.playWowline, txt: document.querySelector('[data-play-wowline]').innerText.replace(/\\s+/g, ' ').trim()})")
        ok(w5["mine"] == "내 찜·시청작 1편" and w5["n"] == "1" and w5["txt"] == "내 찜/시청작 중 1편이 순위 변동!", g, f"기존 찜 gr-ott:wishlist 도 주간 리포트에 포함 — {w5}")
        # 시뮬: 영수증 [해지해 보기] 디즈니+ → 해지 대상은 디즈니+ 1곳
        pg.click('[data-play-tab="battle"]')
        pg.wait_for_timeout(150)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)
        dis = js(pg, """() => { const b = Array.from(document.querySelectorAll('#receipt [data-sim-toggle]')).find(e => (e.dataset.simToggle || '') === 'disneyplus'); return b ? b.dataset.simToggle : null; }""")
        ok(dis == "disneyplus", g, "영수증 디즈니+ [해지해 보기] 버튼 존재")
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.wait_for_timeout(500)
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(350)
        simrows = js(pg, "() => Array.from(document.querySelectorAll('[data-play-crow]')).map(e => e.dataset.playCrow)")
        ok(simrows == ["disneyplus"], g, f"시뮬 중이면 해지 대상(시뮬로 해지한 OTT)만 — {simrows}")
        ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 — {errs[:2]} {bad[:2]}")
        ctx.close()

        # ══ F. localStorage 차단(프라이빗 모드) — 0오류 · 메모리 폴백 ══
        g = "F·저장차단"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script("Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('The operation is insecure.', 'SecurityError'); } });")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        ok(js(pg, "() => { try { localStorage.getItem('x'); return false; } catch (e) { return true; } }") is True, g, "테스트 환경 — localStorage 접근 차단 확인")
        scroll_play(pg)
        for sd in ("a", "b", "a"):
            pg.click(f'[data-play-card="{sd}"]')
            pg.wait_for_timeout(180)
        pg.wait_for_timeout(300)
        r_f = js(pg, """() => ({res: !!document.querySelector('[data-play-result]'), rate: document.querySelector('[data-play-rate]') ? document.querySelector('[data-play-rate]').innerText.replace(/\\s+/g, '') : null, boundary: !!document.querySelector('[data-error-boundary]'), cum: document.querySelector('[data-play-cum]') ? document.querySelector('[data-play-cum]').innerText.trim() : null})""")
        ok(r_f["res"] and r_f["rate"] is not None and r_f["boundary"] is False, g, f"차단 상태 배틀 결과 정상 — {r_f}")
        pg.click('[data-play-seen]')
        pg.wait_for_timeout(300)
        pg.click('[data-play-go-timer]')
        pg.wait_for_timeout(300)
        tf = js(pg, """() => ({tab: document.querySelector('.todayplay__tab.is-on').dataset.playTab, unit1: document.querySelector('[data-play-unit]') ? document.querySelector('[data-play-unit]').innerText.trim() : null, empty: !!document.querySelector('[data-play-unit-empty]')})""")
        ok(tf["tab"] == "timer" and tf["unit1"] == "₩12,500", g, f"차단 상태 [이거 봤어요] → 본전 타이머 ₩12,500 — {tf}")
        # 한 편 더 → ₩6,250 (메모리 상태 유지)
        wl_f = js(pg, "() => Array.from(document.querySelectorAll('[data-play-wrow]')).map(e => e.dataset.playWrow)")
        second = next(x for x in wl_f if x != js(pg, "() => document.querySelector('[data-play-wrow]').dataset.playWrow"))
        pg.click(f'[data-play-watch="{second}"]')
        pg.wait_for_timeout(300)
        unit2 = js(pg, "() => document.querySelector('[data-play-unit]') ? document.querySelector('[data-play-unit]').innerText.trim() : null")
        ok(unit2 == "₩6,250", g, f"차단 상태 2편 → ₩6,250 (메모리 폴백) — {unit2}")
        pg.click('[data-play-tab="savings"]')
        pg.wait_for_timeout(250)
        pg.click('[data-play-cancel="disneyplus"]')
        pg.wait_for_timeout(300)
        saved_f = js(pg, "() => document.querySelector('[data-play-saved]') ? document.querySelector('[data-play-saved]').innerText.trim() : null")
        ok(saved_f == "₩84,000", g, f"차단 상태 [해지했어요] → ₩84,000 — {saved_f}")
        ok(len(errs) == 0 and len(bad) == 0, g, f"localStorage 차단 0오류 — {errs[:2]} {bad[:2]}")
        ctx.close()

        # ══ F2. 첫 방문 무저장 ══
        g = "F2·첫방문무저장"
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.wait_for_timeout(400)
        ls_keys = js(pg, """() => ['gr-ott:battle_v1','gr-ott:watchlog_v1','gr-ott:savings_v1','gr-ott:otts','gr-ott:last_receipt'].map(k => [k, localStorage.getItem(k)])""")
        ok(all(v is None for _, v in ls_keys), g, f"첫 방문(예시) 아무것도 저장 안 함 — {ls_keys}")
        ok(len(errs) == 0, g, f"오류 0 — {errs[:2]}")
        ctx.close()

        # ══ G. 정적(index.html SSR) ══
        g = "G·정적SSR"
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok('id="playApp" class="todayplayHost"' in idx and '<section class="todayplay" id="play" aria-labelledby="playTitle">' in idx, g, "SSR 놀이 섹션 마운트 지점 · section#play")
        i_hero, i_play, i_appx = idx.find('id="heroApp"'), idx.find('id="playApp"'), idx.find('<section class="appx" id="appendix"')
        ok(0 < i_hero < i_play < i_appx, g, f"DOM 순서 heroApp({i_hero}) < playApp({i_play}) < appendix({i_appx})")
        ok(idx.count('data-play-tab="') == 3 and '<span class="todayplay__tabl">10초 배틀</span></button>' in idx and '<span class="todayplay__tabl">본전 타이머</span></button>' in idx and '<span class="todayplay__tabl">누적 절약</span></button>' in idx and idx.count('class="ico"') >= 3, g, "SSR 탭 3개 — 라인 SVG 아이콘 + 10초 배틀 · 본전 타이머 · 누적 절약 (이모지 0)")
        ok('id="playTitle">오늘의 놀이 · 내 기록</h2>' in idx and idx.count("<h1") == 1, g, "SSR 제목 h2 · h1 1개")
        ok('AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!' in idx and idx.count('data-play-card="') == 2, g, "SSR 배틀 첫 짝 카드 2장 · 힌트 한 줄")
        ok('data-play-card="a" data-work="earth-arcade"' in idx and 'data-play-card="b" data-work="fma-brotherhood"' in idx, g, "SSR 첫 짝 = Python battle_plan(초기 시드) 지구마불 vs 강철의 연금술사")
        ok('data-play-unit-empty><b>아직 본 작품 없음</b>' in idx and 'data-play-unitsub>1편 보면 ₩12,500<' in idx and '이달 목표 3편 중 0편 · 3편만 더!' in idx, g, "SSR 본전 타이머 0편 상태")
        ok('data-play-saved-empty>해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!</p>' in idx and 'data-play-wowline="0">이번 주 찜한 작품 변동 0편 · 매주 월요일 06:00 자동 비교<' in idx and 'data-play-quizgo>이번 주 퀴즈 풀러 가기 →<' in idx, g, "SSR 누적 절약 0원 · 주간 리포트 0편 · 퀴즈 링크")
        ok(idx.count('data-play-cancel="') == 2 and 'data-play-watch="' in idx and idx.count('data-play-goal="') == 3, g, "SSR 해지 버튼 2 · 봤어요 목록 · 목표 알약 3")
        ok("download" not in idx.lower() and "저장 안 함" not in idx, g, "금지 문자열 0 — download · 저장 안 함")
        play_html = idx[idx.find('id="playApp"'):idx.find('<section class="appx" id="appendix"')]
        ok(all(x not in play_html for x in ("data-rcpt-", "data-sim-toggle", "data-rctool", "data-appx-tab", "해지해 보기", "<h1")), g, "놀이 SSR 이 영수증·부록 데이터 속성/문구와 충돌 0")
        ok('property="og:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"' in idx and 'name="twitter:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"' in idx, g, "og:image · twitter:image ?v=14 불변")
        ok(idx.count('https://www.genrank.com/') >= 70 and TYPO_OK(idx), g, "GenRank 링크 수 · 오타 0")

        # 번들 차단(SSR 폴백) — 놀이 섹션 SSR 그대로 보임
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.route("**/assets/bundle/genrank.js", lambda route: route.abort())
        errs, bad = [], []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_timeout(900)
        ssr = js(pg, """() => ({h1: document.querySelector('.hx__h1') ? document.querySelector('.hx__h1').innerText.trim() : null, hv: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null, tabs: document.querySelectorAll('[data-play-tab]').length, cards: Array.from(document.querySelectorAll('[data-play-card]')).map(e => e.dataset.work), hint: document.querySelector('.todayplay__hint') ? document.querySelector('.todayplay__hint').innerText.trim() : null, boundary: !!document.querySelector('[data-error-boundary]'), playVis: document.querySelector('#play') ? document.querySelector('#play').getBoundingClientRect().height > 100 : false})""")
        ok(ssr["h1"] == "피해자 손해배상 청구서" and ssr["hv"] == "₩84,000" and ssr["tabs"] == 3 and ssr["cards"] == ["earth-arcade", "fma-brotherhood"] and ssr["hint"] == "AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!" and ssr["playVis"] and ssr["boundary"] is False, g, f"번들 차단 SSR — 놀이 섹션 카드 2·탭 3 그대로 — {ssr}")
        ok(len(errs) == 0, g, f"번들 차단 오류 0 — {errs[:2]}")
        ctx.close()

        br.close()
    httpd.shutdown()
    total = len(results)
    passed = sum(1 for r in results if r["ok"])
    out = ROOT / "docs/screenshots/audit-v15-report.json"
    out.write_text(json.dumps({"total": total, "passed": passed, "at": time.strftime("%Y-%m-%d %H:%M:%S"), "results": results}, ensure_ascii=False), encoding="utf-8")
    print(f"audit_v15: {passed}/{total} checks")
    if passed != total:
        for r in results:
            if not r["ok"]:
                print(f"  FAIL {r['group']} · {r['msg']}")
        return 1
    return 0


def TYPO_OK(html: str) -> bool:
    return ("라팔" + "텔") not in html


if __name__ == "__main__":
    sys.exit(main())
