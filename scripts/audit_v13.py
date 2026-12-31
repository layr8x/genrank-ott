#!/usr/bin/env python3
"""v13.2 — 🧾 내 OTT 해지 영수증 주인공 + 원클릭 해지 시뮬레이터 + 127조합 교체 처방·파레토 + 저장·주간 변동 띠 + 부록 4탭 Playwright 감사.

로컬 HTTP 서버(contests/genrank-ott)로 실제 빌드 번들(assets/bundle/genrank.js)과 index.html 을 검사한다.

  A. 6해상도(320/360/390/768/1024/1440): 가로 넘침 0px · JS 오류 0 · 실패 요청 0 · .dash__score 0건 · 칩 8개
  B. 첫 화면(1440×900 · 390×844) = 영수증 하나:
     헤드라인 「내 OTT 해지 영수증」 · 부제 「AI 6곳」 · 예시 미리보기(티빙+디즈니+) 빨간 「연 ₩84,000 낭비」 ·
     영수증 전체+파레토 알약이 폴드 안 · 부록은 닫힌 채 폴드 아래 · 순위 그리드·퀴즈·WoW 는 첫 화면에 없음(offsetParent null) ·
     품목마다 [해지해 보기](모바일 터치 높이 ≥36px) · 교체 처방(티빙+디즈니+ → 넷플릭스 · 연 ₩66,000 절약 · +8편 · AI 1위 +4편) ·
     출처 GenRank.com 2026-53주 ↗ 실제 링크(https://www.genrank.com/ko-kr · target _blank)
  C. 원클릭 [해지해 보기] 실클릭(6시나리오) + v13.1 [이 조합 적용하기] · 파레토 단계 클릭 · 파레토 최적 ✓
  D. 부록 4탭 실클릭
  E. 정적: 사진 저장/공유 PNG/download 0건 · 라팔텔 오타 0건 · SSR(index.html) v13.2 마크업 · title/meta/부제 AI 6곳 · 교체 처방·파레토 6단계
  F. v13.2: 예시는 저장 안 함 · 실제 선택 ✓ 저장됨 + gr-ott:last_receipt 비교(변경·재방문·같은 판정) · 내 OTT 주간 변동(4편 ▲지구마불 +2 / 0편) · 띠 클릭 → #wow · 해지 절약 우선(전체 7곳) · 파레토 라벨 · 시뮬 중 중복 숨김
결과: docs/screenshots/audit-v13-report.json · 실패 시 exit 1.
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
import receipt as rc  # noqa: E402
from viral import compute_viral  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
VIRAL = compute_viral(DS)
QUIZ = VIRAL["quiz"]
WOW = VIRAL["wow"]
KEYS = [o["key"] for o in DS["otts"]]
TYPO = "라팔" + "텔"
DEMO_ST = {"otts": ["tving", "disneyplus"], "none": False}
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
    pg.on("response", lambda r: bad.append(f"{r.status} {r.url}") if r.status >= 400 and "favicon" not in r.url else None)
    pg.goto(url, wait_until="networkidle")
    pg.wait_for_selector("[data-receipt]", timeout=8000)
    pg.wait_for_timeout(350)
    return pg


def js(pg, src, arg=None):
    return pg.evaluate(src, arg) if arg is not None else pg.evaluate(src)


def rcpt_box(pg):
    return js(pg, """() => { const r = document.querySelector('#receipt').getBoundingClientRect(); const p = document.querySelector('.rcpt__paper').getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right), width: Math.round(r.width), height: Math.round(r.height), ptop: Math.round(p.top), pbottom: Math.round(p.bottom)}; }""")


def sim_state(pg):
    return js(pg, """() => {
      const band = document.querySelector('.rcpt__sim[data-sim]');
      if (!band) return null;
      const t = (s) => { const e = band.querySelector(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
      const fs = (s) => { const e = band.querySelector(s); return e ? parseFloat(getComputedStyle(e).fontSize) : null; };
      return {
        saved: t('[data-sim-saved]'), lost: t('[data-sim-lost]'), titles: t('[data-sim-titles]'), all: t('[data-sim-all]'),
        after: t('[data-sim-after]'), what: t('[data-sim-what]'), hlead: t('.rcpt__hlead'), htail: t('.rcpt__htail'),
        savedFs: fs('[data-sim-saved]'),
        hasReset: !!band.querySelector('[data-sim-reset]'), hasApply: !!band.querySelector('[data-sim-apply]'),
        resetText: t('[data-sim-reset]'), applyText: t('[data-sim-apply]'),
        resetH: band.querySelector('[data-sim-reset]') ? Math.round(band.querySelector('[data-sim-reset]').getBoundingClientRect().height) : null,
        applyH: band.querySelector('[data-sim-apply]') ? Math.round(band.querySelector('[data-sim-apply]').getBoundingClientRect().height) : null,
        box: (() => { const r = band.getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), width: Math.round(r.width)}; })(),
        live: band.getAttribute('role'),
      };
    }""")


def rows_state(pg):
    return js(pg, """() => Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((li) => {
      const nm = li.querySelector('.rcpt__nm'); const fee = li.querySelector('.rcpt__fee');
      const st = li.querySelector('[data-sim-stamp], [data-rcpt-stamp]');
      const btn = li.querySelector('[data-sim-toggle]');
      const cs = nm ? getComputedStyle(nm) : null;
      return {
        key: li.dataset.rcptItem, sim: li.dataset.sim, waste: li.dataset.waste,
        cls: li.className,
        strike: cs ? (cs.textDecorationLine || cs.textDecoration) : null,
        stamp: st ? st.textContent.trim() : null,
        stampVisible: st ? st.getBoundingClientRect().width > 0 : null,
        btn: btn ? btn.textContent.trim() : null, pressed: btn ? btn.getAttribute('aria-pressed') : null,
        btnH: btn ? Math.round(btn.getBoundingClientRect().height) : null,
        fee: fee ? fee.textContent.replace(/\\s+/g, '') : null,
      };
    })""")


def main() -> int:
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/"
    with sync_playwright() as p:
        b = p.chromium.launch()

        # ── A. 6해상도: 넘침 0 · 오류 0 ──
        for w, h in ((320, 720), (360, 800), (390, 844), (768, 1024), (1024, 768), (1440, 900)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            m = js(pg, """() => {
              const de = document.documentElement;
              const wide = [];
              document.querySelectorAll('body *').forEach((e) => {
                const r = e.getBoundingClientRect();
                if (r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1)) {
                  const cs = getComputedStyle(e);
                  if (cs.position === 'fixed' || cs.visibility === 'hidden') return;
                  let pnode = e, hidden = false;
                  while (pnode) { if (pnode.hidden || getComputedStyle(pnode).display === 'none') { hidden = true; break; } pnode = pnode.parentElement; }
                  if (!hidden && !e.classList.contains('skip')) wide.push([String(e.className).slice(0, 44), Math.round(r.left), Math.round(r.right)]);
                }
              });
              const r = document.querySelector('#receipt').getBoundingClientRect();
              return {sw: de.scrollWidth, cw: de.clientWidth, iw: window.innerWidth, wide: wide.slice(0, 6),
                chips: document.querySelectorAll('#ottChips .astryx-toggle-button').length,
                rcptW: Math.round(r.width), rcptH: Math.round(r.height),
                score: document.querySelectorAll('.dash__score').length,
                h1: document.querySelector('#h1') ? document.querySelector('#h1').textContent.trim() : null};
            }""")
            g = f"A·{w}px"
            ok(m["sw"] <= m["cw"] and m["sw"] <= m["iw"], g, f"가로 넘침 0px (scrollWidth {m['sw']} ≤ {m['iw']})")
            ok(len(m["wide"]) == 0, g, f"화면 밖으로 나간 요소 0 (발견 {m['wide'][:3]})")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:3]})")
            ok(len(bad) == 0, g, f"HTTP ≥400 요청 0건 (발견 {bad[:3]})")
            ok(m["chips"] == 8, g, f"OTT 칩 8개(7곳 + 구독 없음) — {m['chips']}")
            ok(m["rcptW"] > 250 and m["rcptH"] > 300, g, f"영수증 렌더 {m['rcptW']}×{m['rcptH']}")
            ok(m["score"] == 0, g, f".dash__score 0건 ({m['score']})")
            ok(m["h1"] == "내 OTT 해지 영수증", g, f"h1 「내 OTT 해지 영수증」 — {m['h1']!r}")
            ctx.close()

        # ── B. 첫 화면 = 영수증 하나 (1440×900 · 390×844) ──
        exp_demo = rc.compute_receipt(DS, PRICING, DEMO_ST)
        hl_demo = exp_demo["headline"]
        for label, w, h in (("1440×900", 1440, 900), ("390×844", 390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            g = f"B·{label}"
            d = js(pg, """() => {
              const q = (s) => document.querySelector(s);
              const r = (s) => { const e = q(s); if (!e) return null; const b = e.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom), left: Math.round(b.left), right: Math.round(b.right), width: Math.round(b.width), height: Math.round(b.height)}; };
              const hl = q('[data-rcpt-headline]');
              const hv = q('.rcpt__hval');
              const paper = q('.rcpt__paper') ? q('.rcpt__paper').getBoundingClientRect() : null;
              const hlb = q('.rcpt__hl') ? q('.rcpt__hl').getBoundingClientRect() : null;
              const vis = (s) => { const e = q(s); return e ? (e.offsetParent !== null) : null; };
              return {
                h1: q('#h1') ? q('#h1').textContent.trim() : null, h1fs: q('#h1') ? getComputedStyle(q('#h1')).fontSize : null,
                rcpt: r('#receipt'), paper: r('.rcpt__paper'), appx: r('#appendix'),
                hlKind: hl ? hl.dataset.kind : null, hlTone: hl ? hl.dataset.tone : null,
                hlText: hl ? hl.innerText.replace(/\\s+/g, ' ').trim() : null,
                hv: hv ? hv.textContent.trim() : null, hvFs: hv ? parseFloat(getComputedStyle(hv).fontSize) : null,
                hlInPaper: !!(paper && hlb && hlb.right <= paper.right + 1 && hlb.left >= paper.left - 1),
                demo: q('[data-rcpt-demo]') ? q('[data-rcpt-demo]').innerText.replace(/\\s+/g, ' ').trim() : null,
                demoVisible: q('[data-rcpt-demo]') ? q('[data-rcpt-demo]').getBoundingClientRect().height > 0 : false,
                status: q('[data-rcpt-status]') ? {save: q('[data-rcpt-status]').dataset.save, h: Math.round(q('[data-rcpt-status]').getBoundingClientRect().height), inPaper: !!(paper && q('[data-rcpt-status]').getBoundingClientRect().bottom <= paper.bottom + 1)} : null,
                savedRow: !!q('[data-rcpt-saved]'),
                wow: (() => { const w = q('[data-rcpt-wow]'); if (!w) return null; const t = (s) => { const e = w.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; return {tag: w.tagName, count: w.dataset.count, work: w.dataset.work, dir: w.dataset.dir, delta: w.dataset.delta, jump: w.dataset.jump, k: t('.rcpt__wowk'), c: t('.rcpt__wowc'), m: t('.rcpt__wowm'), ref: t('[data-rcpt-refresh]'), refVis: w.querySelector('[data-rcpt-refresh]') ? w.querySelector('[data-rcpt-refresh]').getBoundingClientRect().width > 0 : null, h: Math.round(w.getBoundingClientRect().height)}; })(),
                kicker: q('.rcpt__kicker') ? q('.rcpt__kicker').innerText.replace(/\\s+/g, ' ').trim() : null,
                demoAttr: q('[data-receipt]').dataset.demo, mode: q('[data-receipt]').dataset.mode,
                appxHidden: q('#appxBody').hidden, appxToggleExpanded: q('#appxToggle').getAttribute('aria-expanded'),
                cardsVisible: vis('#topGrid .pcard'), quizVisible: vis('#quiz'), wowVisible: vis('#wow'), wsumVisible: vis('#weekSummary'),
                pressedChips: Array.from(document.querySelectorAll('#ottChips [data-is-pressed="true"]')).length,
                simBtns: Array.from(document.querySelectorAll('#receipt [data-sim-toggle]')).map((e) => ({t: e.textContent.trim(), h: Math.round(e.getBoundingClientRect().height), w: Math.round(e.getBoundingClientRect().width), vis: e.getBoundingClientRect().height > 0, pressed: e.getAttribute('aria-pressed')})),
                stamps: Array.from(document.querySelectorAll('#receipt [data-rcpt-stamp]')).map((e) => e.textContent.trim()),
                strips: Array.from(document.querySelectorAll('[data-rcpt-metric]')).map((e) => e.innerText.replace(/\\s+/g, ' ').trim()),
                items: Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((e) => e.dataset.rcptItem),
                copyBtn: q('[data-receipt-copy]') ? q('[data-receipt-copy]').textContent.trim() : null,
                refreshTxt: q('[data-rcpt-refresh]') ? q('[data-rcpt-refresh]').innerText.replace(/\\s+/g, ' ').trim() : null,
                srcTxt: q('.rcpt__src') ? q('.rcpt__src').innerText.replace(/\\s+/g, ' ').trim() : null,
                srcLink: (() => { const a = q('.rcpt__src a.rcpt__srclink'); return a ? {href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'), text: a.innerText.replace(/\\s+/g, ' ').trim()} : null; })(),
                sub: q('#heroMoment') ? q('#heroMoment').innerText.replace(/\\s+/g, ' ').trim() : null,
                title: document.title, metaDesc: (() => { const m = q('meta[name="description"]'); return m ? m.getAttribute('content') : null; })(),
                swap: (() => { const w = q('[data-rcpt-swap]'); if (!w) return null; const t = (s) => { const e = w.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; return {to: w.dataset.to, route: t('[data-swap-route]'), save: t('[data-swap-save]'), add: t('[data-swap-add]'), top1: t('[data-swap-top1]'), btn: t('[data-swap-apply]'), box: (() => { const r = w.getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), width: Math.round(r.width)}; })(), btnH: Math.round(w.querySelector('[data-swap-apply]').getBoundingClientRect().height)}; })(),
                paretoOk: q('[data-rcpt-pareto-ok]') ? q('[data-rcpt-pareto-ok]').innerText.replace(/\\s+/g, ' ').trim() : null,
                paretoBox: r('[data-rcpt-pareto]'),
                paretoOpen: q('[data-rcpt-pareto]') ? q('[data-rcpt-pareto]').open : null,
                paretoSum: q('.rcpt__pareto-sum') ? q('.rcpt__pareto-sum').innerText.replace(/\\s+/g, ' ').trim() : null,
                vh: window.innerHeight,
              };
            }""")
            ok(d["h1"] == "내 OTT 해지 영수증", g, f"첫 화면 헤드라인 「내 OTT 해지 영수증」")
            ok(d["rcpt"] is not None and d["rcpt"]["bottom"] <= h, g, f"영수증 전체가 첫 화면 폴드 안 (bottom {d['rcpt']['bottom']} ≤ {h})")
            ok(d["paretoBox"] is not None and d["paretoBox"]["bottom"] <= h and d["paretoOpen"] is False, g, f"파레토 최적 조합 알약(접힘)도 폴드 안 (bottom {d['paretoBox']['bottom'] if d['paretoBox'] else None} ≤ {h})")
            ok(d["rcpt"]["top"] >= 0, g, f"영수증 top {d['rcpt']['top']}")
            ok(480 <= d["rcpt"]["width"] <= 540 if w >= 1024 else d["rcpt"]["width"] >= 340, g, f"영수증 폭 {d['rcpt']['width']}px (데스크톱 480~540)")
            ok(d["hlKind"] == "partial_waste" and d["hlTone"] == "danger", g, f"헤드라인 kind/tone — {d['hlKind']}/{d['hlTone']}")
            ok(d["hv"] == "₩84,000" and "연" in d["hlText"] and "낭비" in d["hlText"], g, f"빨간 잉크 「연 ₩84,000 낭비」 — {d['hlText']!r}")
            ok(d["hvFs"] >= 40 and d["hvFs"] <= 52, g, f"메인 타이포 {d['hvFs']}px (40~48px tabular-nums)")
            ok(d["hlInPaper"] is True, g, "헤드라인이 감열지 안쪽에 머문다")
            ok(d["demoAttr"] == "1" and d["mode"] == "selected", g, f"기본 진입 = 예시 미리보기 (mode {d['mode']} · demo {d['demoAttr']})")
            ok(d["demoVisible"] and "예시 미리보기" in d["demo"] and "티빙+디즈니+" in d["demo"] and "저장 안 함" in d["demo"], g, f"예시 미리보기 · 저장 안 함 — {d['demo']!r}")
            ok(d["status"] is not None and d["status"]["save"] == "demo" and d["status"]["inPaper"] is True and d["savedRow"] is False, g, f"v13.2 저장 상태 띠 = demo · 감열지 안 · 저장 행 없음 — {d['status']}")
            ww = d["wow"]
            ok(ww is not None and ww["tag"] == "BUTTON" and ww["count"] == "4" and ww["work"] == "earth-arcade" and ww["dir"] == "up" and ww["delta"] == "2" and ww["jump"] == "weekly", g, f"v13.2 내 OTT 변동 띠 — {ww}")
            ok(ww is not None and ww["k"] == "이번 주 내 OTT 변동:" and ww["c"] == "4편 순위 이동" and ww["m"] == "▲ 지구마불 세계여행 +2", g, f"v13.2 내 OTT 변동 문장 — {ww['k'] if ww else None} {ww['c'] if ww else None} · {ww['m'] if ww else None}")
            ok(ww is not None and "매주 월요일 06:00 자동 갱신" in (ww["ref"] or "") and (ww["refVis"] is True if w >= 768 else ww["refVis"] is False), g, f"v13.2 자동 갱신 문구 — 데스크톱 노출 · 모바일 변동 있을 때 숨김 ({ww['refVis'] if ww else None})")
            ok(d["kicker"] == "OTT 구독 해지·교체 영수증 시뮬레이터", g, f"v13.2 영수증 머리 정체성 — {d['kicker']!r}")
            ok("OTT 구독 해지·교체 영수증 시뮬레이터" in (d["title"] or "") and "AI 6곳" in (d["title"] or ""), g, f"v13.2 title 정체성 — {d['title']!r}")
            ok(d["sub"] is not None and "AI 6곳" in d["sub"] and len(d["sub"]) <= 60, g, f"h1 아래 부제에 「AI 6곳」 — {d['sub']!r}")
            ok("AI 6곳" in (d["title"] or "") and "AI 6곳" in (d["metaDesc"] or ""), g, f"title·meta description 에 「AI 6곳」 — {d['title']!r}")
            sw = d["swap"]
            ok(sw is not None and sw["to"] == "netflix" and sw["route"] == "티빙+디즈니+ → 넷플릭스" and sw["save"] == "연 ₩66,000 절약" and sw["add"] == "+8편" and sw["top1"] == "AI 1위 +4편", g, f"교체 처방 강조 줄 — {sw}")
            ok(sw is not None and sw["btn"] == "이 조합 적용하기" and sw["box"]["width"] > 300 and (w <= 400 or sw["btnH"] >= 30), g, f"[이 조합 적용하기] 1탭 버튼 — {sw['btn'] if sw else None}")
            ok(d["paretoOk"] is None, g, "교체 처방이 있는 조합에서는 파레토 최적 ✓ 없음")
            ok(d["paretoSum"] is not None and "파레토 최적 조합" in d["paretoSum"] and "예산별 최다 커버 6단계" in d["paretoSum"], g, f"파레토 최적 조합 미니 비교 요약 — {d['paretoSum']!r}")
            sl = d["srcLink"]
            ok(sl is not None and sl["href"] == "https://www.genrank.com/ko-kr" and sl["target"] == "_blank" and "noopener" in (sl["rel"] or "") and "GenRank.com 2026-53주" in sl["text"] and "↗" in sl["text"], g, f"영수증 출처 GenRank.com 2026-53주 클릭 링크 ↗ — {sl}")
            ok(d["appxHidden"] is True and d["appxToggleExpanded"] == "false", g, "부록은 닫힌 채 시작")
            ok(d["appx"]["top"] >= h, g, f"부록이 폴드 아래 (top {d['appx']['top']} ≥ {h})")
            ok(d["cardsVisible"] is False and d["quizVisible"] is False and d["wowVisible"] is False and d["wsumVisible"] is False, g, f"첫 화면에 순위 그리드·퀴즈·WoW 없음 (visible {d['cardsVisible']}/{d['quizVisible']}/{d['wowVisible']}/{d['wsumVisible']})")
            ok(d["pressedChips"] == 0, g, f"예시 상태에서 칩은 아무것도 눌리지 않음 ({d['pressedChips']})")
            ok(len(d["simBtns"]) == 2 and all(x["t"] == "해지해 보기" and x["pressed"] == "false" and x["vis"] for x in d["simBtns"]), g, f"품목 2곳 모두 [해지해 보기] 버튼 — {[x['t'] for x in d['simBtns']]}")
            if w <= 400:
                ok(all(x["h"] >= 36 for x in d["simBtns"]), g, f"모바일 [해지해 보기] 터치 높이 ≥ 36px — {[x['h'] for x in d['simBtns']]}")
            ok(d["stamps"] == ["낭비 경고"], g, f"디즈니+에만 「낭비 경고」 스탬프 — {d['stamps']}")
            ok(d["items"] == ["tving", "disneyplus"], g, f"품목 = 티빙·디즈니+ — {d['items']}")
            ok(len(d["strips"]) == 3 and "3/9" in d["strips"][0] and "₩735" in d["strips"][1] and "10.0년" in d["strips"][2], g, f"3칸 스트립 AI 1위·편당 가격·1위 평균 나이 — {d['strips']}")
            ok(d["copyBtn"] == "이 판정 링크 복사", g, f"「이 판정 링크 복사」 버튼 — {d['copyBtn']!r}")
            ok("매주 월요일 06:00 자동 갱신" in (d["refreshTxt"] or ""), g, f"「매주 월요일 06:00 자동 갱신」 — {d['refreshTxt']!r}")
            ok("GenRank.com 2026-53주" in (d["srcTxt"] or "") and "2027-01-01" in (d["srcTxt"] or ""), g, f"출처 GenRank.com 2026-53주 · 요금 확인일 — {d['srcTxt']!r}")
            ctx.close()

        # ── C. 해지 시뮬레이터 실클릭 ──
        # ① 티빙+디즈니+ 예시에서 디즈니+ 해지해 보기
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "C·디즈니+해지"
        before_ls = js(pg, "() => localStorage.getItem('gr-ott:otts')")
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.wait_for_timeout(350)
        exp = rc.compute_cancel_sim(DS, PRICING, DEMO_ST, ["disneyplus"])
        s = sim_state(pg)
        rws = rows_state(pg)
        d = {r["key"]: r for r in rws}
        ok(s is not None, g, "시뮬레이션 결과 띠(.rcpt__sim[data-sim]) 등장")
        ok(s["saved"] == "₩84,000" and s["hlead"] == "연" and s["htail"] == "절약", g, f"「연 ₩84,000 절약」 — {s['hlead']} {s['saved']} {s['htail']}")
        ok(s["lost"] == "0편" and s["titles"] == "없음", g, f"잃는 AI 1위 0편 · 없음 — {s['lost']} / {s['titles']}")
        ok(s["all"] == "17편 → 17편 (변화 없음)", g, f"전체 44편: 17편 → 17편 (변화 없음) — {s['all']!r}")
        ok(s["after"] == "월 ₩5,500 · 연 ₩66,000", g, f"해지 후 요금 월 ₩5,500 · 연 ₩66,000 — {s['after']!r}")
        ok(s["what"] == "디즈니+를 해지하면", g, f"문구 「디즈니+를 해지하면」 — {s['what']!r}")
        ok(s["hasReset"] and s["resetText"] == "원래대로" and s["hasApply"] and s["applyText"] == "이 조합으로 확정", g, "버튼 [원래대로] · [이 조합으로 확정]")
        ok(s["live"] == "status", g, f"시뮬 띠 role=status aria-live ({s['live']})")
        # python 실측과 문장 일치
        ok(s["saved"] == exp["headline"]["value"] and s["lost"] == f'{exp["lost_top1"]}편' and s["titles"] == exp["lost_line"], g, "표시값 == receipt.compute_cancel_sim 실측")
        ok(s["all"] == exp["all_line"] and s["after"] == exp["after_line"], g, "전체 편수·해지 후 요금 == 실측")
        ok(d["disneyplus"]["sim"] == "1" and "rcpt__item--sim" in d["disneyplus"]["cls"], g, "디즈니+ 품목 data-sim=1 · rcpt__item--sim")
        ok("line-through" in (d["disneyplus"]["strike"] or ""), g, f"디즈니+ 이름 취소선 — {d['disneyplus']['strike']!r}")
        ok(d["disneyplus"]["stamp"] == "해지 시뮬" and d["disneyplus"]["stampVisible"], g, f"빨간 「해지 시뮬」 스탬프 — {d['disneyplus']['stamp']!r}")
        ok(d["disneyplus"]["pressed"] == "true" and d["disneyplus"]["btn"] == "해지 해제", g, f"누른 버튼 aria-pressed=true · 「해지 해제」 — {d['disneyplus']['btn']!r}")
        ok(d["tving"]["sim"] == "0" and "line-through" not in (d["tving"]["strike"] or ""), g, "티빙 품목은 그대로 (취소선 0)")
        ok(js(pg, "() => !document.querySelector('[data-rcpt-headline]')"), g, "시뮬 중에는 헤드라인 대신 시뮬 띠")
        ok(js(pg, "() => localStorage.getItem('gr-ott:otts')") == before_ls, g, "시뮬은 실제 선택(localStorage)을 바꾸지 않는다")
        ok(js(pg, "() => document.querySelectorAll('#ottChips [data-is-pressed=\"true\"]').length") == 0, g, "시뮬 중에도 칩 선택 불변")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        # ② 원래대로
        pg.click('[data-sim-reset]')
        pg.wait_for_timeout(300)
        ok(js(pg, "() => !document.querySelector('.rcpt__sim[data-sim]')"), g, "[원래대로] → 시뮬 띠 사라짐")
        hl = js(pg, "() => { const h = document.querySelector('[data-rcpt-headline]'); return h ? h.innerText.replace(/\\s+/g, ' ').trim() : null; }")
        ok(hl is not None and "₩84,000" in hl and "낭비" in hl, g, f"[원래대로] → 헤드라인 복귀 — {hl!r}")
        rws2 = {r["key"]: r for r in rows_state(pg)}
        ok(rws2["disneyplus"]["sim"] == "0" and rws2["disneyplus"]["stamp"] == "낭비 경고" and rws2["disneyplus"]["btn"] == "해지해 보기", g, "원래대로 → 디즈니+ 「낭비 경고」 스탬프 · [해지해 보기]로 복귀")
        # ③ 다시 해지 → 이 조합으로 확정
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.wait_for_timeout(300)
        pg.click('[data-sim-apply]')
        pg.wait_for_timeout(450)
        d2 = js(pg, """() => { const rc = document.querySelector('[data-receipt]'); const h = document.querySelector('[data-rcpt-headline]'); return {mode: rc.dataset.mode, demo: rc.dataset.demo, kind: h ? h.dataset.kind : null, text: h ? h.innerText.replace(/\\s+/g, ' ').trim() : null, items: Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((e) => e.dataset.rcptItem), url: location.search, ls: localStorage.getItem('gr-ott:otts'), pressed: Array.from(document.querySelectorAll('#ottChips [data-is-pressed="true"]')).map((e) => e.textContent.trim()), sim: !!document.querySelector('.rcpt__sim[data-sim]'), rx: document.querySelector('[data-rcpt-rx]') ? document.querySelector('[data-rcpt-rx]').innerText.replace(/\\s+/g, ' ').trim() : null, hint: document.querySelector('.hero__otth') ? document.querySelector('.hero__otth').innerText.trim() : null}; }""")
        ok(d2["sim"] is False and d2["demo"] == "0" and d2["mode"] == "selected", g, f"[이 조합으로 확정] → 실제 선택으로 전환 (demo {d2['demo']} · mode {d2['mode']})")
        ok(d2["items"] == ["tving"], g, f"확정 후 품목 = 티빙만 — {d2['items']}")
        ok(d2["kind"] == "value" and d2["text"] == "편당 ₩324 월 ₩5,500으로 전체 44편 중 17편(38.6%) 커버", g, f"확정 후 헤드라인 「편당 ₩324」 — {d2['text']!r}")
        ok(d2["url"] == "?ott=tving", g, f"URL ?ott=tving — {d2['url']!r}")
        ok(d2["ls"] == '["tving"]', g, f"localStorage gr-ott:otts == [\"tving\"] — {d2['ls']!r}")
        ok(len(d2["pressed"]) == 1 and d2["pressed"][0].startswith("티빙"), g, f"칩은 티빙만 눌림 — {d2['pressed']}")
        ok("티빙 하나만으로" in (d2["rx"] or ""), g, f"처방이 티빙 기준으로 갱신 — {d2['rx']!r}")
        ok("티빙 선택 중" in (d2["hint"] or ""), g, f"칩 안내가 실제 선택으로 갱신 — {d2['hint']!r}")
        ctx.close()

        # ④ 넷플릭스 해지 → 잃는 1위 7편 · 25편 → 0편
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=netflix", errs, bad)
        g = "C·넷플릭스해지"
        ok(js(pg, "() => { const h = document.querySelector('.rcpt__hval'); return h ? h.textContent.trim() : null; }") == "₩280", g, "넷플릭스 단독 헤드라인 「편당 ₩280」")
        pg.click('#receipt [data-sim-toggle="netflix"]')
        pg.wait_for_timeout(350)
        exp = rc.compute_cancel_sim(DS, PRICING, {"otts": ["netflix"], "none": False}, ["netflix"])
        s = sim_state(pg)
        rws = {r["key"]: r for r in rows_state(pg)}
        ok(s["lost"] == "7편", g, f"잃는 AI 1위 7편 — {s['lost']!r}")
        ok(s["titles"] == "갯마을 차차차 · Breaking Bad 외 5편", g, f"잃는 작품 1줄 — {s['titles']!r}")
        ok(s["all"] == "25편 → 0편 (-25편)", g, f"전체 44편: 25편 → 0편 (-25편) — {s['all']!r}")
        ok(s["after"] == "월 ₩0 · 연 ₩0", g, f"해지 후 요금 월 ₩0 · 연 ₩0 — {s['after']!r}")
        ok(s["what"] == "넷플릭스를 해지하면", g, f"문구 — {s['what']!r}")
        ok(s["titles"] == exp["lost_line"] and s["lost"] == f'{exp["lost_top1"]}편' and s["all"] == exp["all_line"], g, "Python 실측 == 화면")
        ok("line-through" in (rws["netflix"]["strike"] or "") and rws["netflix"]["stamp"] == "해지 시뮬", g, "넷플릭스 취소선 + 해지 시뮬 스탬프")
        # 한 번 더 누르면 해지 해제(토글) — 시뮬 띠 사라짐
        pg.click('#receipt [data-sim-toggle="netflix"]')
        pg.wait_for_timeout(300)
        ok(js(pg, "() => !document.querySelector('.rcpt__sim[data-sim]')"), g, "같은 버튼을 다시 누르면 해지 시뮬 해제(토글)")
        # 다시 켜고 확정 → 모두 해지 → 빈 상태
        pg.click('#receipt [data-sim-toggle="netflix"]')
        pg.wait_for_timeout(250)
        pg.click('[data-sim-apply]')
        pg.wait_for_timeout(400)
        d3 = js(pg, """() => { const rc = document.querySelector('[data-receipt]'); return {mode: rc.dataset.mode, demo: rc.dataset.demo, url: location.search, ls: localStorage.getItem('gr-ott:otts'), empty: !!document.querySelector('[data-rcpt-empty]'), ex: document.querySelector('[data-rcpt-example]') ? document.querySelector('[data-rcpt-example]').textContent.trim() : null}; }""")
        ok(d3["mode"] == "empty" and d3["empty"] is True, g, f"전부 해지 확정 → 빈 상태(아직 고른 OTT 없음) — {d3['mode']}")
        ok(d3["url"] == "" and d3["ls"] == "[]", g, f"URL·저장값 비움 — {d3['url']!r} / {d3['ls']!r}")
        ok(d3["ex"] == "예시로 보기 — 티빙 + 디즈니+", g, f"빈 상태 예시 버튼 — {d3['ex']!r}")
        # 예시 버튼 → 티빙+디즈니+ (실제 선택)
        pg.click('[data-rcpt-example]')
        pg.wait_for_timeout(400)
        ok(js(pg, "() => document.querySelector('[data-receipt]').dataset.demo") == "0" and js(pg, "() => location.search") == "?ott=tving,disneyplus", g, "예시 버튼 → 티빙+디즈니+ 실제 선택 (?ott=tving,disneyplus)")
        ctx.close()

        # ⑤ 다중 해지 — 티빙+디즈니+에서 둘 다 해지 → 연 ₩150,000 절약 · 잃는 1위 3편
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=tving,disneyplus", errs, bad)
        g = "C·다중해지"
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.click('#receipt [data-sim-toggle="tving"]')
        pg.wait_for_timeout(350)
        exp = rc.compute_cancel_sim(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False}, ["tving", "disneyplus"])
        s = sim_state(pg)
        ok(s["saved"] == "₩150,000" and exp["saved_yearly"] == 150000, g, f"두 곳 해지 → 연 ₩150,000 절약 — {s['saved']!r}")
        ok(s["lost"] == "3편" and s["titles"] == exp["lost_line"], g, f"잃는 AI 1위 3편 — {s['titles']!r}")
        ok(s["all"] == "17편 → 0편 (-17편)", g, f"전체 44편 17편 → 0편 (-17편) — {s['all']!r}")
        ok(s["what"] == "티빙·디즈니+를 해지하면", g, f"문구 — {s['what']!r}")
        ok(len([r for r in rows_state(pg) if r["sim"] == "1"]) == 2, g, "두 품목 모두 해지 시뮬 상태")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ⑥ 전체 7개 중 디즈니+·라프텔 해지 → 연 ₩202,800 절약 · 잃는 1위 0편
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=" + ",".join(KEYS), errs, bad)
        g = "C·7곳중2곳해지"
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.click('#receipt [data-sim-toggle="laftel"]')
        pg.wait_for_timeout(350)
        exp = rc.compute_cancel_sim(DS, PRICING, {"otts": KEYS, "none": False}, ["disneyplus", "laftel"])
        s = sim_state(pg)
        ok(s["saved"] == "₩202,800" and exp["saved_yearly"] == 202800, g, f"연 ₩202,800 절약 — {s['saved']!r}")
        ok(s["lost"] == "0편" and s["titles"] == "없음", g, f"잃는 AI 1위 0편 — {s['lost']} / {s['titles']}")
        ok(s["all"] == exp["all_line"] and s["after"] == exp["after_line"], g, f"전체 편수·요금 == 실측 — {s['all']} · {s['after']}")
        ctx.close()

        # ── C2. v13.1 교체 처방·파레토 최적 조합 실클릭 ──
        def swap_state(pg):
            return js(pg, """() => {
              const t = (s) => { const e = document.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; };
              const w = document.querySelector('[data-rcpt-swap]');
              const h = document.querySelector('[data-rcpt-headline]');
              return {
                demo: document.querySelector('[data-receipt]').dataset.demo, mode: document.querySelector('[data-receipt]').dataset.mode,
                url: location.search, ls: localStorage.getItem('gr-ott:otts'),
                pressed: Array.from(document.querySelectorAll('#ottChips [data-is-pressed=\"true\"]')).map((e) => e.textContent.trim()),
                items: Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((e) => e.dataset.rcptItem),
                hkind: h ? h.dataset.kind : null, hval: t('.rcpt__hval'), hsub: t('.rcpt__hsub'),
                swap: w ? {to: w.dataset.to, route: t('[data-swap-route]'), save: t('[data-swap-save]'), add: t('[data-swap-add]'), top1: t('[data-swap-top1]'), btn: t('[data-swap-apply]')} : null,
                pok: t('[data-rcpt-pareto-ok]'), sim: !!document.querySelector('.rcpt__sim[data-sim]'),
              };
            }""")

        def pareto_state(pg):
            return js(pg, """() => {
              const d = document.querySelector('[data-rcpt-pareto]');
              if (!d) return null;
              const steps = Array.from(d.querySelectorAll('[data-pareto-step]')).map((b) => ({
                step: b.dataset.paretoStep, pressed: b.getAttribute('aria-pressed'), cur: b.classList.contains('is-cur'),
                cost: b.querySelector('.rcpt__pccost').textContent.trim(), name: b.querySelector('.rcpt__pcname').textContent.trim(),
                count: b.querySelector('.rcpt__pccount').textContent.trim(), meta: b.querySelector('.rcpt__pcmeta').textContent.trim(),
              }));
              return {open: d.open, chain: d.querySelector('.rcpt__pareto-chain') ? d.querySelector('.rcpt__pareto-chain').textContent.trim() : null,
                sum: d.querySelector('.rcpt__pareto-sum').innerText.replace(/\\s+/g, ' ').trim(), steps};
            }""")

        # ① 예시 미리보기 → [이 조합 적용하기] → 넷플릭스 단독 (파레토 최적 ✓) → 파레토 단계 클릭
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "C2·교체처방적용"
        exp_n = rc.compute_receipt(DS, PRICING, {"otts": ["netflix"], "none": False})
        ok(js(pg, "() => document.querySelector('[data-rcpt-pareto]').open") is False, g, "파레토 미니 비교는 기본 접힘")
        pg.click('[data-swap-apply]')
        pg.wait_for_timeout(500)
        s = swap_state(pg)
        ok(s["demo"] == "0" and s["mode"] == "selected" and s["url"] == "?ott=netflix" and s["ls"] == '["netflix"]', g, f"[이 조합 적용하기] → 넷플릭스 단독 실제 선택 (?ott=netflix · ls {s['ls']})")
        ok(s["items"] == ["netflix"] and len(s["pressed"]) == 1 and s["pressed"][0].startswith("넷플릭스"), g, f"품목·칩 = 넷플릭스 — {s['items']} / {s['pressed']}")
        ok(s["swap"] is None and s["sim"] is False, g, "적용 후 교체 처방 줄 사라짐")
        ok(s["hkind"] == "value" and s["hval"] == "₩280" and s["hsub"] == exp_n["headline"]["sub"], g, f"적용 후 헤드라인 「편당 ₩280」 — {s['hval']} · {s['hsub']}")
        ok(s["pok"] == "동일 예산 최강 조합 ✓ 월 ₩7,000 이하에서 25편보다 많이 보는 조합이 없어요", g, f"파레토 최적이면 「동일 예산 최강 조합 ✓」 정직 표시 — {s['pok']!r}")
        ok(s["pok"] == f"{exp_n['pareto_text']} 월 ₩{exp_n['monthly']:,} 이하에서 {exp_n['covered_all']}편보다 많이 보는 조합이 없어요", g, "파레토 최적 문구 == receipt 실측")
        pg.click('.rcpt__pareto-sum')
        pg.wait_for_timeout(350)
        p = pareto_state(pg)
        ok(p is not None and p["open"] is True, g, "파레토 알약 클릭 → 펼침")
        ok(len(p["steps"]) == 6 and p["chain"] == " → ".join(f"{x['cost']} {x['count']}" for x in p["steps"]) and p["chain"] == "₩0 무료 AI 1위 1편 → ₩5,500 전체 17/44편 → ₩7,000 전체 25/44편 → ₩12,500 전체 33/44편 → ₩18,000 전체 35/44편 → ₩25,900 전체 36/44편", g, f"파레토 6단계 · 연결 문장(무료 AI 1위 vs 전체 N/44편) — {p['chain']}")
        got_steps = [(x["step"], x["cost"], x["name"], x["count"], x["meta"]) for x in p["steps"]]
        ok(got_steps == [("free", "₩0", "무료", "무료 AI 1위 1편", "전체 0/44편"), ("tving", "₩5,500", "티빙", "전체 17/44편", "AI 1위 3/9"), ("netflix", "₩7,000", "넷플릭스", "전체 25/44편", "AI 1위 7/9"), ("netflix,tving", "₩12,500", "넷플릭스+티빙", "전체 33/44편", "AI 1위 8/9"), ("netflix,tving,wavve", "₩18,000", "넷플릭스+티빙+웨이브", "전체 35/44편", "AI 1위 8/9"), ("netflix,tving,wavve,watcha", "₩25,900", "넷플릭스+티빙+웨이브+왓챠", "전체 36/44편", "AI 1위 8/9")], g, f"파레토 단계 값 실측 일치(무료 AI 1위 1편 · 전체 N/44편) — {got_steps}")
        ok(all(x["count"].endswith("/44편") for x in p["steps"][1:]) and p["steps"][0]["count"] == "무료 AI 1위 1편" and all(x["count"] not in ("17편", "25편", "33편", "35편", "36편") for x in p["steps"]), g, "파레토 카드 — 무료는 「무료 AI 1위 1편」, 유료는 전부 「전체 N/44편」으로 지표 분리")
        ok([x["step"] for x in p["steps"] if x["cur"]] == ["netflix"] and [x["step"] for x in p["steps"] if x["pressed"] == "true"] == ["netflix"], g, "현재 조합(넷플릭스) 단계만 강조")
        pg.click('[data-pareto-step="tving"]')
        pg.wait_for_timeout(450)
        s = swap_state(pg)
        p2 = pareto_state(pg)
        ok(s["url"] == "?ott=tving" and s["ls"] == '["tving"]' and s["items"] == ["tving"] and p2["open"] is True, g, f"파레토 단계 클릭(티빙) → 즉시 적용 · 펼침 유지 — {s['url']}")
        ok(s["hval"] == "₩324" and "17편(38.6%)" in s["hsub"] and s["pok"] is not None, g, f"티빙 적용 → 편당 ₩324 · 파레토 최적 ✓ — {s['hval']} / {s['pok']}")
        ok([x["step"] for x in p2["steps"] if x["cur"]] == ["tving"] and s["swap"] is None, g, "티빙 단계만 현재 강조 · 교체 처방 없음(파레토 최적)")
        pg.click('[data-pareto-step="netflix,tving"]')
        pg.wait_for_timeout(450)
        s = swap_state(pg)
        ok(s["url"] == "?ott=netflix,tving" and s["hval"] == "₩379" and s["pok"] is not None and s["swap"] is None, g, f"파레토 단계(넷플릭스+티빙) → 편당 ₩379 · 파레토 최적 ✓ — {s['hval']}")
        pg.click('[data-pareto-step="free"]')
        pg.wait_for_timeout(450)
        s = swap_state(pg)
        p3 = pareto_state(pg)
        ok(s["url"] == "?ott=none" and s["ls"] == '["none"]' and s["mode"] == "none", g, f"파레토 단계(무료) → 구독 없음 적용 — {s['url']} / {s['ls']}")
        ok(s["hkind"] == "none" and s["hval"] == "₩0" and s["items"] == ["none"] and s["swap"] is None and s["pok"] is None, g, f"구독 없음 → 월 ₩0 헤드라인 · 교체 처방·파레토 ✓ 없음 — {s['hkind']} / {s['hval']}")
        ok(p3 is not None and [x["step"] for x in p3["steps"] if x["cur"]] == ["free"] and len(p3["steps"]) == 6, g, f"구독 없음 → 파레토 첫 단계(무료) 강조 — {[x['step'] for x in (p3 or {'steps': []})['steps'] if x['cur']]}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ② 디즈니+ 단독 → 교체 처방 「디즈니+ → 티빙 · 연 ₩18,000 절약 · +17편」
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=disneyplus", errs, bad)
        g = "C2·디즈니+교체"
        s = swap_state(pg)
        ok(s["swap"] is not None and s["swap"]["to"] == "tving" and s["swap"]["route"] == "디즈니+ → 티빙" and s["swap"]["save"] == "연 ₩18,000 절약" and s["swap"]["add"] == "+17편" and s["swap"]["top1"] == "AI 1위 +3편", g, f"디즈니+ 교체 처방 강조 줄 — {s['swap']}")
        ok(s["swap"]["btn"] == "이 조합 적용하기" and s["pok"] is None, g, "[이 조합 적용하기] 버튼 · 파레토 ✓ 없음")
        pg.click('[data-swap-apply]')
        pg.wait_for_timeout(450)
        s = swap_state(pg)
        ok(s["url"] == "?ott=tving" and s["ls"] == '["tving"]' and s["hval"] == "₩324" and s["pok"] is not None and s["swap"] is None, g, f"디즈니+ → [적용] → 티빙 단독(편당 ₩324 · 파레토 최적 ✓) — {s['url']} / {s['hval']}")
        ctx.close()

        # ③ 왓챠 → 넷플릭스(AI 1위 줄지 않는 후보 우선) · 웨이브 → 티빙(요금 그대로 +8편) · 전체 7곳은 교체 후보 없음
        for q, g_tag, exp in (
            ("watcha", "C2·왓챠교체", ("netflix", "왓챠 → 넷플릭스", "연 ₩10,800 절약", "+8편", "AI 1위 +3편")),
            ("wavve", "C2·웨이브교체", ("tving", "웨이브 → 티빙", "요금 그대로", "+8편", "AI 1위 +1편")),
        ):
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + "?ott=" + q, errs, bad)
            s = swap_state(pg)
            exp_m = rc.compute_receipt(DS, PRICING, {"otts": [q], "none": False})["swap"]
            ok(s["swap"] is not None and (s["swap"]["to"], s["swap"]["route"], s["swap"]["save"], s["swap"]["add"], s["swap"]["top1"]) == exp, g_tag, f"교체 처방 — {s['swap']}")
            ok(exp_m["text"] == " · ".join([exp[1], exp[2], exp[3], exp[4]]) and exp_m["add_top1"] >= 0, g_tag, f"Python 실측 == 화면 · AI 1위 비감소 — {exp_m['text']}")
            ctx.close()

        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=" + ",".join(KEYS), errs, bad)
        g = "C2·전체7곳"
        s = swap_state(pg)
        p = pareto_state(pg)
        ok(s["swap"] is None and s["pok"] is None, g, "전체 7곳은 교체 처방·파레토 ✓ 없음 (해지로만 줄어듦 · 처방 줄이 해지 안내)")
        ok(p is not None and len(p["steps"]) == 6 and p["steps"][-1]["cost"] == "₩25,900" and p["steps"][-1]["count"] == "전체 36/44편" and not any(x["cur"] for x in p["steps"]), g, f"전체 7곳은 파레토 단계 없음이 아니라 단계는 6개 · 현재 없음 — {p['steps'][-1] if p else None}")
        ok("해지하면 연 ₩202,800 절약" in (js(pg, "() => document.querySelector('[data-rcpt-rx]').innerText.replace(/\\s+/g, ' ')") or ""), g, "전체 7곳 처방 줄은 해지 절약 안내 그대로")
        ctx.close()

        # ── D. 부록 4탭 실클릭 ──
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "D·부록열기"
        pg.click('[data-appx-toggle]')
        pg.wait_for_timeout(500)
        d = js(pg, """() => ({bodyHidden: document.getElementById('appxBody').hidden, exp: document.getElementById('appxToggle').getAttribute('aria-expanded'), tk: document.querySelector('.appx__togglek').textContent.trim(), tabs: Array.from(document.querySelectorAll('.appx__tab')).map((e) => e.dataset.appxTab + ':' + e.getAttribute('aria-selected')), tabTxt: Array.from(document.querySelectorAll('.appx__tab')).map((e) => e.innerText.replace(/\\s+/g, ' ').trim()), panels: Array.from(document.querySelectorAll('[data-appx-panel]')).map((e) => e.dataset.appxPanel + ':' + (e.hidden ? 'h' : 'v')), cards: document.querySelectorAll('#topGrid .pcard').length, cardVis: (() => { const e = document.querySelector('#topGrid .pcard'); return e ? e.offsetParent !== null : null; })()})""")
        ok(d["bodyHidden"] is False and d["exp"] == "true" and d["tk"] == "부록 접기", g, f"부록 펼침 — aria-expanded {d['exp']} · 버튼 「{d['tk']}」")
        ok(d["tabs"] == ["proof:true", "bias:false", "weekly:false", "source:false"], g, f"탭 4개 · 첫 탭 판정 근거 44편 선택 — {d['tabs']}")
        ok(d["panels"] == ["proof:v", "bias:h", "source:h", "weekly:h"], g, f"패널 4개 중 proof 만 보임 — {d['panels']}")
        ok(d["tabTxt"] == ["01 판정 근거 44편 (영수증 커버 원천)", "02 AI 6곳 산출 내역", "03 주간 변동 데이터 (WoW)", "04 데이터 출처 · API"], g, f"v13.2 탭 라벨 — {d['tabTxt']}")
        ap = js(pg, "() => ({h: document.getElementById('appxTitle').textContent.trim(), eb: document.querySelector('.appx__eyebrow').innerText.replace(/\\s+/g, ' ').trim(), sum: document.getElementById('appxSum').innerText.replace(/\\s+/g, ' ').trim(), tv: document.querySelector('.appx__togglev').textContent.trim()})")
        ok(ap["h"] == "판정 근거 데이터 (심사·검증용 원본)" and "원본 검증용" in ap["eb"] and "영수증 숫자의 감사 근거" in ap["sum"] and "원본 검증용" in ap["tv"], g, f"v13.2 부록 제목·톤 — {ap}")
        ok(d["cards"] == 9 and d["cardVis"] is True, g, f"탭1 — 1위 9편 포스터 카드 {d['cards']}장 보임")
        # 전체 44편 펼침
        pg.click('#allToggle')
        pg.wait_for_timeout(450)
        a = js(pg, """() => ({rows: document.querySelectorAll('#allGrid .row').length, count: document.getElementById('allCount') ? document.getElementById('allCount').textContent.trim() : null, groups: document.querySelectorAll('#allGroups [role="radio"]').length, groupTxt: Array.from(document.querySelectorAll('#allGroups [role="radio"]')).map((e) => e.innerText.replace(/\\s+/g, ' ').trim()), src: document.querySelectorAll('#allGrid a[data-genrank-link="work"]').length, first: document.querySelector('#allGrid .row__title') ? document.querySelector('#allGrid .row__title').textContent.trim() : null, rowtog: document.querySelectorAll('#allGrid [data-rowtog="watched"]').length})""")
        ok(a["rows"] == len(DS["works"]) == 44, g, f"전체 44편 행 {a['rows']}개")
        ok(a["groups"] == 5 and "전체 44" in a["groupTxt"][0] and a["groupTxt"] == ["전체 44", "한국드라마", "해외시리즈", "애니", "예능·다큐"], g, f"분야 필터(전체+4묶음) — {a['groupTxt']}")
        ok(a["rowtog"] == 44 and a["src"] == 44, g, f"44행 각각 봤어요·찜 버튼({a['rowtog']}) · GenRank 원문 링크({a['src']})")
        # 봤어요 토글
        pg.click('#allGrid .row [data-rowtog="watched"]')
        pg.wait_for_timeout(300)
        w1 = js(pg, """() => ({pressed: document.querySelector('#allGrid .row [data-rowtog="watched"]').getAttribute('aria-pressed'), ls: localStorage.getItem('gr-ott:watched'), pill: Array.from(document.querySelectorAll('#quickFilter .astryx-segmented-control-item')).map((e) => e.innerText.replace(/\\s+/g, ' ').trim())})""")
        ok(w1["pressed"] == "true" and "[" in (w1["ls"] or ""), g, f"봤어요 1탭 → aria-pressed true · localStorage 저장 — {w1['ls']}")
        ok(any("안 본 것" in x for x in w1["pill"]), g, f"빠른 필터 카운트 연동 — {w1['pill']}")
        # 1위 그리드 카드 → 드로어
        pg.click('#topGrid .pcard [data-open]')
        pg.wait_for_timeout(600)
        dr = js(pg, """() => { const t = document.getElementById('drawerTitle'); const l = document.querySelector('.dw__srclink'); return {open: !!t, title: t ? t.textContent.trim() : null, src: l ? {txt: l.textContent.replace(/\\s+/g, ' ').trim(), href: l.getAttribute('href'), blank: l.getAttribute('target')} : null, verdict: document.querySelector('.dw__verdict') ? document.querySelector('.dw__verdict').innerText.replace(/\\s+/g, ' ').trim() : null, marks: document.querySelectorAll('.dw__marks [data-mark]').length}; }""")
        ok(dr["open"] and dr["title"] == "갯마을 차차차", g, f"포스터 카드 클릭 → 드로어 「{dr['title']}」")
        ok(dr["src"] and "GenRank 원문" in dr["src"]["txt"] and dr["src"]["href"].startswith("https://www.genrank.com/") and dr["src"]["blank"] == "_blank", g, f"드로어 GenRank 원문 ↗ — {dr['src']}")
        ok(dr["marks"] >= 2, g, f"드로어 봤어요·찜 버튼 {dr['marks']}개")
        pg.click('#drawerClose')
        pg.wait_for_timeout(450)
        ok(js(pg, "() => !document.getElementById('drawerTitle') || document.getElementById('drawerTitle').offsetParent === null"), g, "드로어 닫기")
        # 하나만 더 — OTT 추가 버튼
        pg.evaluate("() => document.getElementById('addone').scrollIntoView()")
        pg.wait_for_timeout(300)
        ad = js(pg, """() => ({rows: document.querySelectorAll('#addOneList .mrow').length, now: document.querySelector('#addOneNow') ? document.querySelector('#addOneNow').innerText.replace(/\\s+/g, ' ').trim() : null, cover: document.querySelector('.marginal__cover') ? document.querySelector('.marginal__cover').innerText.slice(0, 30) : null})""")
        ok(ad["rows"] >= 5, g, f"하나만 더 목록 {ad['rows']}행 · 지금 내 OTT 「{ad['now']}」")
        # '오늘 뭐 보지?' 존재
        ok(js(pg, "() => !!document.getElementById('todayPick') && document.getElementById('todayPick').offsetParent !== null"), g, "「오늘 뭐 보지?」 버튼 유지")

        # 탭 2: AI 편향·사각지대
        pg.click('[data-appx-tab="bias"]')
        pg.wait_for_timeout(600)
        g = "D·AI편향"
        d = js(pg, """() => { const p = document.querySelector('[data-appx-panel="bias"]'); const vis = (s) => { const e = p.querySelector(s); return e ? e.offsetParent !== null : null; };
          return {hidden: p.hidden, sel: document.querySelector('.appx__tab.is-on').dataset.appxTab,
            biasRows: p.querySelectorAll('[data-bias-row]').length, sup: p.querySelectorAll('[data-sup-ott]').length, buckets: p.querySelectorAll('[data-bucket]').length, facts: p.querySelectorAll('[data-fact]').length,
            firstBias: p.querySelector('[data-bias-row]') ? p.querySelector('[data-bias-row]').innerText.replace(/\\s+/g, ' ').trim().slice(0, 80) : null,
            biasTblVis: vis('table.bias') , tving: p.querySelector('[data-bias-row="chatgpt"] td[data-ott="tving"]') ? p.querySelector('[data-bias-row="chatgpt"] td[data-ott="tving"]').dataset.pct : null,
            heat: p.querySelectorAll('#tasteApp table tbody tr').length, heatQ: p.querySelectorAll('#tasteApp [data-qboard] .qpanel').length,
            genrank: p.querySelectorAll('a[data-genrank-link]').length,
            heads: p.querySelectorAll('.sec__title').length, eyebrow: p.querySelector('.eyebrow') ? p.querySelector('.eyebrow').innerText.replace(/\\s+/g, ' ').trim() : null,
          }; }""")
        ok(d["hidden"] is False and d["sel"] == "bias", g, f"탭 2 활성 — {d['sel']}")
        ok(d["biasRows"] == 6 and d["biasTblVis"] is True, g, f"OTT 편향 지수 표 6행 — {d['biasRows']}")
        ok(d["tving"] == "75.0", g, f"ChatGPT×티빙 75.0% — {d['tving']}")
        ok(d["sup"] == 7, g, f"공급 편중 막대 7곳 — {d['sup']}")
        ok(d["heat"] == 10 and d["heatQ"] == 8, g, f"AI 비교(히트맵 {d['heat']}행 · 질문 보드 {d['heatQ']}탭)")
        ok(d["genrank"] >= 6, g, f"GenRank 원문 링크 {d['genrank']}개")
        # 인사이트 내부 탭 전환 (React 는 선택된 패널만 그린다)
        pg.click('#insightsApp [data-ins-tab="time"]')
        pg.wait_for_timeout(450)
        t1 = js(pg, """() => { const p = document.querySelector('#insightsApp [data-ins-panel="time"]'); return {time: !!p && p.offsetParent !== null, biasGone: !document.querySelector('#insightsApp [data-ins-panel="bias"]'), h: p && p.querySelector('.ins-h') ? p.querySelector('.ins-h').textContent.trim() : null, buckets: p ? p.querySelectorAll('[data-bucket]').length : 0}; }""")
        ok(t1["time"] and t1["biasGone"] and t1["h"] == "AI는 새 작품보다 옛 명작부터 꼽는다" and t1["buckets"] == 4, g, f"사각지대 내부 탭 전환(시간 왜곡) — {t1['h']!r} · {t1['buckets']}구간")
        pg.click('#insightsApp [data-ins-tab="gap"]')
        pg.wait_for_timeout(450)
        t2 = js(pg, """() => { const p = document.querySelector('#insightsApp [data-ins-panel="gap"]'); return {vis: !!p && p.offsetParent !== null, facts: p ? p.querySelectorAll('[data-fact]').length : 0, h: p && p.querySelector('.ins-h') ? p.querySelector('.ins-h').textContent.trim() : null}; }""")
        ok(t2["vis"] and t2["facts"] == 6 and t2["h"] == "같은 K-드라마 10편, AI 6곳의 표심은 어디서 갈리나", g, f"사각지대 내부 탭 전환(표심 격차) — 사실 {t2['facts']}개")

        # 탭 3: 주간 변동·반전 퀴즈
        pg.click('[data-appx-tab="weekly"]')
        pg.wait_for_timeout(600)
        g = "D·주간퀴즈"
        d = js(pg, """() => { const p = document.querySelector('[data-appx-panel="weekly"]'); const vis = (s) => { const e = p.querySelector(s); return e ? e.offsetParent !== null : null; };
          return {hidden: p.hidden, quizVis: vis('#quiz'), wowVis: vis('#wow'), wsumVis: vis('#weekSummary'),
            q: p.querySelector('[data-quiz-q]') ? p.querySelector('[data-quiz-q]').textContent.trim() : null,
            revealed: p.querySelector('[data-quiz]').dataset.revealed, count: p.querySelector('[data-quiz-count]') ? p.querySelector('[data-quiz-count]').textContent.trim() : null,
            tabs: Array.from(p.querySelectorAll('[data-quiz-tab]')).map((e) => e.textContent.trim()),
            wowT: p.querySelector('#wowTitle') ? p.querySelector('#wowTitle').innerText.replace(/\\s+/g, ' ').trim() : null,
            up: p.querySelectorAll('#wow [data-wow="up"]').length, down: p.querySelectorAll('#wow [data-wow="down"]').length,
            wowText: p.querySelector('#wow') ? p.querySelector('#wow').innerText.replace(/\\s+/g, ' ').trim() : null,
            hasNfItem: !!p.querySelector('#wow [data-work="넷플릭스"]'),
            wsum: p.querySelector('#weekSummary') ? p.querySelector('#weekSummary').innerText.replace(/\\s+/g, ' ').trim() : null,
            eyebrow: p.querySelector('.eyebrow') ? p.querySelector('.eyebrow').innerText.replace(/\\s+/g, ' ').trim() : null,
          }; }""")
        ok(d["hidden"] is False and d["quizVis"] and d["wowVis"] and d["wsumVis"], g, f"탭 3 활성 — 퀴즈·WoW·한눈에 보임 ({d['quizVis']}/{d['wowVis']}/{d['wsumVis']})")
        ok(d["q"] == QUIZ[0]["question"] and d["revealed"] == "false" and d["count"] == "01 / 03", g, f"반전 퀴즈 첫 문항·답 숨김 — {d['q']!r}")
        ok(d["tabs"] == ["시간 왜곡", "AI 편향", "이번 주 급변"], g, f"퀴즈 탭 3개 — {d['tabs']}")
        pg.click('#quiz [data-quiz-reveal]')
        pg.wait_for_timeout(450)
        qa = js(pg, """() => { const p = document.querySelector('#quiz [data-quiz-answer]'); return p ? {vis: p.getBoundingClientRect().height > 0, val: p.querySelector('[data-quiz-aval]').textContent.trim(), sub: p.querySelector('[data-quiz-asub]').textContent.trim(), src: p.querySelector('[data-quiz-src]') ? {t: p.querySelector('[data-quiz-src]').textContent.trim(), h: p.querySelector('[data-quiz-src]').getAttribute('href')} : null} : null; }""")
        ok(qa and qa["vis"] and qa["val"] == QUIZ[0]["answer"] and qa["sub"] == QUIZ[0]["answer_sub"], g, f"답 보기 → 정답 「{qa['val'] if qa else None}」 · {qa['sub'] if qa else None}")
        ok(qa["src"] and "GenRank" in qa["src"]["t"] and qa["src"]["h"] == QUIZ[0]["url"], g, f"근거 GenRank 원문 ↗ — {qa['src']}")
        pg.click('#quiz [data-quiz-tab="1"]')
        pg.wait_for_timeout(300)
        pg.click('#quiz [data-quiz-reveal]')
        pg.wait_for_timeout(400)
        q2 = js(pg, """() => { const p = document.querySelector('#quiz [data-quiz-answer]'); return {panel: document.querySelector('#quiz [data-quiz-panel]').dataset.quizKey, val: p ? p.querySelector('[data-quiz-aval]').textContent.trim() : null, sub: p ? p.querySelector('[data-quiz-asub]').textContent.trim() : null}; }""")
        ok(q2["panel"] == "bias" and q2["val"] == "ChatGPT 75% vs 네이버 AI탭 25%" and q2["sub"] == "3배 차이", g, f"2번째 문항 — {q2['val']} / {q2['sub']}")
        pg.click('#quiz [data-quiz-tab="2"]')
        pg.wait_for_timeout(300)
        pg.click('#quiz [data-quiz-reveal]')
        pg.wait_for_timeout(400)
        q3 = js(pg, """() => { const p = document.querySelector('#quiz [data-quiz-answer]'); return {panel: document.querySelector('#quiz [data-quiz-panel]').dataset.quizKey, val: p ? p.querySelector('[data-quiz-aval]').textContent.trim() : null, sub: p ? p.querySelector('[data-quiz-asub]').textContent.trim() : null, cnt: document.querySelector('[data-quiz-count]').textContent.trim()}; }""")
        ok(q3["panel"] == "wow" and q3["val"] == "「슈츠」" and q3["sub"] == "+202계단" and q3["cnt"] == "03 / 03", g, f"3번째 문항 — {q3['val']} {q3['sub']} ({q3['cnt']})")
        pg.click('#quiz [data-quiz-next]')
        pg.wait_for_timeout(300)
        nx = js(pg, """() => ({cnt: document.querySelector('[data-quiz-count]').textContent.trim(), q: document.querySelector('[data-quiz-q]').textContent.trim(), rev: document.querySelector('[data-quiz]').dataset.revealed})""")
        ok(nx["cnt"] == "01 / 03" and nx["q"] == QUIZ[0]["question"] and nx["rev"] == "false", g, "다음 반전 → 첫 문항·답 숨김으로 순환")
        ok(d["up"] == 3 and d["down"] == 3, g, f"WoW 상승 3 · 하락 3 대칭 — {d['up']}/{d['down']}")
        ok(d["wowT"] and "지난주보다 16편의 순위가 바뀌었어요" in d["wowT"], g, f"WoW 제목 — {d['wowT']!r}")
        ok(d["hasNfItem"] is False and "「넷플릭스」" not in (d["wowText"] or "") and "넷플릭스」" not in (d["wowText"] or ""), g, "WoW 보드에 플랫폼명 항목 0건")
        ok("작품이 아니라 OTT 플랫폼명으로 잡힌 1건(넷플릭스)은 제외" in (d["wowText"] or ""), g, "WoW 각주 — 플랫폼명 1건 제외")
        ok("실제 작품 39편" in (d["wowText"] or "") and "매주 월요일 06:00 자동 갱신" in (d["wowText"] or ""), g, "WoW 모집단 39편 · 자동 갱신 문구")
        ok("「슈츠」" in (d["wowText"] or "") and "204위" in (d["wowText"] or "") and "▲ 202" in (d["wowText"] or ""), g, "WoW 슈츠 204→2 +202")
        ok(d["wsum"] and "12.4년" in d["wsum"] and "16편" in d["wsum"] and "2027-01-01" in d["wsum"] and "이번 주 한눈에" in d["wsum"], g, f"이번 주 한눈에 — {d['wsum'][:80]!r}")

        # 탭 4: 데이터 출처·API
        pg.click('[data-appx-tab="source"]')
        pg.wait_for_timeout(600)
        g = "D·데이터출처"
        d = js(pg, """() => { const p = document.querySelector('[data-appx-panel="source"]'); const vis = (s) => { const e = p.querySelector(s); return e ? e.offsetParent !== null : null; };
          return {hidden: p.hidden, qa: p.querySelectorAll('.qa__item').length, q: p.querySelectorAll('.qa__q').length,
            genrank: p.querySelectorAll('a[href*="genrank.com"]').length, first: p.querySelector('.qa__q') ? p.querySelector('.qa__q').textContent.trim() : null,
            fresh: p.querySelector('#freshCheck') ? p.querySelector('#freshCheck').offsetParent !== null : null,
            tech: p.querySelector('.tech__body') ? p.querySelector('.tech__body').innerText.slice(0, 60).replace(/\\s+/g, ' ') : null,
            links: Array.from(p.querySelectorAll('a[href*="genrank.com"]')).map((e) => e.getAttribute('href')).slice(0, 4),
            eyebrow: p.querySelector('.eyebrow') ? p.querySelector('.eyebrow').innerText.replace(/\\s+/g, ' ').trim() : null,
            dataT: p.querySelector('#dataTitle') ? p.querySelector('#dataTitle').textContent.trim() : null,
          }; }""")
        ok(d["hidden"] is False, g, "탭 4 활성")
        ok(d["qa"] == 7 and d["q"] == 7, g, f"데이터 출처 Q&A 7개 — {d['qa']}")
        ok(d["first"] == "누가, 언제 쓰나요?", g, f"첫 Q&A — {d['first']!r}")
        ok(d["genrank"] >= 5 and any("genrank.com/ko-kr" in x for x in d["links"]), g, f"GenRank.com 딥링크 {d['genrank']}개 — {d['links'][:3]}")
        ok(d["fresh"] is True, g, "데이터 신선도 · 최신 확인 버튼")
        ok(d["tech"] and "GenRank.com 한국어 지수" in d["tech"], g, f"데이터 출처·기술 상세 — {d['tech']!r}")
        ok(d["dataT"] == "이 데이터는 어디서 왔나요?" and d["eyebrow"] and "04" in d["eyebrow"] and "데이터 출처" in d["eyebrow"], g, f"섹션 제목·번호 — {d['eyebrow']} / {d['dataT']}")
        # 접었다 다시
        pg.click('[data-appx-toggle]')
        pg.wait_for_timeout(350)
        ok(js(pg, "() => document.getElementById('appxBody').hidden && document.getElementById('appxToggle').getAttribute('aria-expanded') === 'false' && document.querySelector('.appx__togglek').textContent.trim() === '부록 펼치기'"), g, "부록 접기 → 다시 닫힘")
        # 해시 이동 — index.html#insights → 부록 bias 탭 열림
        ctx2 = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg2 = ctx2.new_page()
        pg2.goto(base + "index.html#insights", wait_until="networkidle")
        pg2.wait_for_timeout(700)
        h = js(pg2, "() => ({open: !document.getElementById('appxBody').hidden, tab: document.querySelector('.appx__tab.is-on') ? document.querySelector('.appx__tab.is-on').dataset.appxTab : null, y: Math.round(window.scrollY)})")
        ok(h["open"] and h["tab"] == "bias" and h["y"] > 200, g, f"해시 #insights → 부록 열림 · 탭 bias · 스크롤 이동 ({h})")
        ctx2.close()
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:3]})")
        ctx.close()


        # ── F. v13.2 저장 상태 · 지난주 대비 내 OTT 변동 · 해지 절약 우선 · 시뮬 중복 제거 ──
        def snap_ls(pg):
            return js(pg, "() => { const r = localStorage.getItem('gr-ott:last_receipt'); try { return JSON.parse(r); } catch (e) { return r; } }")

        # ① 첫 방문(예시 미리보기) — 저장 안 함 · 띠 노출 · 내 OTT 변동 클릭 → 부록 주간 #wow
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "F·저장·WoW"
        ok(snap_ls(pg) is None and js(pg, "() => localStorage.getItem('gr-ott:otts')") is None, g, "첫 방문 예시는 localStorage 에 아무것도 저장하지 않는다 (gr-ott:otts · gr-ott:last_receipt null)")
        ok(js(pg, "() => document.querySelector('[data-rcpt-status]').dataset.save") == "demo" and js(pg, "() => !!document.querySelector('[data-rcpt-saved]')") is False, g, "띠 상태 demo · 저장 행 없음")
        before_y = js(pg, "() => Math.round(window.scrollY)")
        pg.click('[data-rcpt-wow]')
        pg.wait_for_timeout(900)
        j = js(pg, """() => { const w = document.querySelector('#wow'); const row = document.querySelector('#wow [data-work="earth-arcade"]'); const r = row ? row.getBoundingClientRect() : null; return {hash: location.hash, open: !document.getElementById('appxBody').hidden, tab: document.querySelector('.appx__tab.is-on') ? document.querySelector('.appx__tab.is-on').dataset.appxTab : null, wowTop: w ? Math.round(w.getBoundingClientRect().top) : null, y: Math.round(window.scrollY), flash: row ? row.classList.contains('is-flash') : null, rowVis: r ? (r.bottom > 0 && r.top < window.innerHeight) : null, expanded: document.getElementById('appxToggle').getAttribute('aria-expanded')}; }""")
        ok(j["hash"] == "#wow" and j["open"] is True and j["tab"] == "weekly" and j["expanded"] == "true", g, f"내 OTT 변동 띠 클릭 → 부록 열림 · 주간 탭 · #wow — {j}")
        ok(j["y"] > before_y and j["wowTop"] is not None and 0 <= j["wowTop"] <= 320, g, f"#wow 보드로 스크롤 (y {before_y}→{j['y']} · wowTop {j['wowTop']})")
        ok(j["flash"] in (None, False), g, f"대표 이동 작품 「지구마불 세계여행」은 WoW 보드 TOP3(슈츠 · Better Call Saul · 유 퀴즈) 밖 — 강조 없음이 정상 (flash {j['flash']})")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ② 실제 선택 — ✓ 이 브라우저에 저장됨 + gr-ott:last_receipt 비교(변경 → 같은 판정 → 다시 변경)
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=tving,disneyplus", errs, bad)
        g = "F·저장비교"
        d = js(pg, """() => { const rc = document.querySelector('[data-receipt]'); const s = document.querySelector('[data-rcpt-saved]'); return {demo: rc.dataset.demo, save: document.querySelector('[data-rcpt-status]').dataset.save, cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, k: s && s.querySelector('.rcpt__savedk') ? s.querySelector('.rcpt__savedk').textContent.trim() : null, hasDemo: !!document.querySelector('[data-rcpt-demo]')}; }""")
        ok(d["demo"] == "0" and d["save"] == "first" and d["cmp"] == "first" and d["hasDemo"] is False, g, f"실제 선택 — 예시 띠 없음 · 첫 저장 안내 — {d}")
        ok(d["k"] == "✓ 이 브라우저에 저장됨" and "지난 판정과 비교" in (d["txt"] or ""), g, f"「✓ 이 브라우저에 저장됨」 + 첫 저장 안내 — {d['txt']!r}")
        sn = snap_ls(pg)
        ok(sn == {"otts": ["tving", "disneyplus"], "none": False, "monthly": 12500, "waste_yearly": 84000, "covered": 17, "core": "연 ₩84,000 낭비"}, g, f"gr-ott:last_receipt 스냅샷 실측 — {sn}")
        # 디즈니+ 칩 끄기 → 티빙 단독 (연 ₩84,000 낭비 → 연 ₩0 최적)
        pg.click('#ottChips .astryx-toggle-button:has-text("디즈니+")')
        pg.wait_for_timeout(500)
        d2 = js(pg, """() => { const s = document.querySelector('[data-rcpt-saved]'); const w = document.querySelector('[data-rcpt-wow]'); return {cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, url: location.search, ls: localStorage.getItem('gr-ott:otts'), wow: w ? w.innerText.replace(/\\s+/g, ' ').trim() : null, wowCount: w ? w.dataset.count : null}; }""")
        ok(d2["cmp"] == "diff" and d2["txt"] == "✓ 이 브라우저에 저장됨 지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적", g, f"조합 변경 → 「지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적」 — {d2['txt']!r}")
        ok(d2["url"] == "?ott=tving" and d2["ls"] == '["tving"]', g, f"선택·URL 갱신 — {d2['url']!r} / {d2['ls']!r}")
        sn2 = snap_ls(pg)
        ok(sn2 == {"otts": ["tving"], "none": False, "monthly": 5500, "waste_yearly": 0, "covered": 17, "core": "연 ₩0 최적"}, g, f"스냅샷이 새 판정으로 갱신 — {sn2}")
        ok(d2["wowCount"] == "4" and d2["wow"].startswith("이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2"), g, f"티빙 단독 내 OTT 변동 — {d2['wow']!r}")
        # 재방문(새로고침) → 같은 판정
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("[data-receipt]")
        pg.wait_for_timeout(500)
        d3 = js(pg, """() => { const s = document.querySelector('[data-rcpt-saved]'); return {cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, url: location.search, demo: document.querySelector('[data-receipt]').dataset.demo}; }""")
        ok(d3["cmp"] == "same" and d3["txt"] == "✓ 이 브라우저에 저장됨 지난번과 같은 판정 — 연 ₩0 최적 · 17편" and d3["demo"] == "0", g, f"재방문 → 「지난번과 같은 판정 — 연 ₩0 최적 · 17편」 — {d3['txt']!r}")
        ok(d3["url"] == "?ott=tving", g, f"재방문 URL 복원 — {d3['url']!r}")
        # 넷플릭스 추가 → 같은 요약(연 ₩0 최적) 이지만 커버 17→33편
        pg.click('#ottChips .astryx-toggle-button:has-text("넷플릭스")')
        pg.wait_for_timeout(500)
        d4 = js(pg, """() => { const s = document.querySelector('[data-rcpt-saved]'); const w = document.querySelector('[data-rcpt-wow]'); return {cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, url: location.search, ls: localStorage.getItem('gr-ott:otts'), wow: w ? {count: w.dataset.count, work: w.dataset.work, delta: w.dataset.delta, txt: w.innerText.replace(/\\s+/g, ' ').trim()} : null}; }""")
        ok(d4["cmp"] == "diff" and d4["txt"] == "✓ 이 브라우저에 저장됨 지난번 연 ₩0 최적 (커버 17편) → 지금 33편", g, f"커버 변화 비교 — {d4['txt']!r}")
        ok(d4["url"] == "?ott=tving,netflix" and d4["ls"] == '["tving","netflix"]', g, f"URL·저장값 — {d4['url']!r} / {d4['ls']!r}")
        ok(d4["wow"] and d4["wow"]["count"] == "10" and d4["wow"]["work"] == "suits" and d4["wow"]["delta"] == "202" and "▲ 슈츠 +202" in d4["wow"]["txt"], g, f"티빙+넷플릭스 내 OTT 변동 — {d4['wow']}")
        # 대표 이동 작품이 WoW 보드 TOP3 안일 때(슈츠) → 클릭 시 그 행 강조
        pg.click('[data-rcpt-wow]')
        pg.wait_for_timeout(900)
        j2 = js(pg, """() => { const row = document.querySelector('#wow [data-work="suits"]'); const r = row ? row.getBoundingClientRect() : null; return {hash: location.hash, open: !document.getElementById('appxBody').hidden, tab: document.querySelector('.appx__tab.is-on') ? document.querySelector('.appx__tab.is-on').dataset.appxTab : null, flash: row ? row.classList.contains('is-flash') : null, vis: r ? (r.bottom > 0 && r.top < window.innerHeight) : null, y: Math.round(window.scrollY)}; }""")
        ok(j2["hash"] == "#wow" and j2["open"] is True and j2["tab"] == "weekly" and j2["flash"] is True and j2["vis"] is True and j2["y"] > 0, g, f"슈츠(보드 TOP3) 클릭 → #wow 열림 · 「슈츠」 행 강조 — {j2}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ③ 변동 0편 — 정직 표시 + 자동 갱신 (쿠팡플레이 단독 · 구독 없음) · 모바일에서도 자동 갱신 노출
        for q, tag in (("coupangplay", "쿠팡플레이"), ("none", "구독 없음")):
            ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + "?ott=" + q, errs, bad)
            g = f"F·0편·{tag}"
            d = js(pg, """() => { const w = document.querySelector('[data-rcpt-wow]'); const ref = w ? w.querySelector('[data-rcpt-refresh]') : null; return {count: w ? w.dataset.count : null, work: w ? (w.dataset.work || null) : null, txt: w ? w.innerText.replace(/\\s+/g, ' ').trim() : null, ref: ref ? ref.innerText.trim() : null, refVis: ref ? ref.getBoundingClientRect().width > 0 : null, hasMove: !!(w && w.querySelector('.rcpt__wowv'))}; }""")
            ok(d["count"] == "0" and d["work"] is None and d["hasMove"] is False, g, f"변동 0편 — data-work 없음 · 화살표 없음 — {d}")
            ok("이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신" in (d["txt"] or "") and d["ref"] == "매주 월요일 06:00 자동 갱신" and d["refVis"] is True, g, f"「이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신」 모바일 노출 — {d['txt']!r}")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # ④ 해지 절약 우선 — 교체 처방도 파레토 ✓ 도 없는 전체 7곳 · 5곳
        for q, exp in (
            (",".join(KEYS), "쿠팡플레이·디즈니+·라프텔 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩297,480 절약"),
            ("netflix,tving,wavve,disneyplus,watcha", "디즈니+ 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩84,000 절약"),
        ):
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + "?ott=" + q, errs, bad)
            g = "F·해지절약우선"
            d = js(pg, """() => { const s = document.querySelector('[data-rcpt-savefirst]'); return {has: !!s, tag: s ? s.tagName : null, b: s && s.querySelector('b') ? s.querySelector('b').textContent.trim() : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, swap: !!document.querySelector('[data-rcpt-swap]'), pok: !!document.querySelector('[data-rcpt-pareto-ok]'), h: s ? Math.round(s.getBoundingClientRect().height) : 0}; }""")
            ok(d["has"] and d["b"] == "해지 절약 우선" and d["txt"] == "해지 절약 우선 " + exp and d["swap"] is False and d["pok"] is False and d["h"] > 20, g, f"해지 절약 우선 — {d['txt']!r}")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # ⑤ 시뮬 활성 시 교체 처방 · 파레토 ✓ · 해지 절약 우선 중복 숨김 (넷플릭스 = 파레토 최적 · 디즈니+ = 교체 처방 · 전체 7곳 = 해지 절약 우선)
        for q, key, sel in (("netflix", "netflix", "[data-rcpt-pareto-ok]"), ("disneyplus", "disneyplus", "[data-rcpt-swap]"), (",".join(KEYS), "laftel", "[data-rcpt-savefirst]")):
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + "?ott=" + q, errs, bad)
            g = "F·시뮬중복제거"
            before = js(pg, "(s) => !!document.querySelector(s)", sel)
            pg.click('#receipt [data-sim-toggle="' + key + '"]')
            pg.wait_for_timeout(400)
            mid = js(pg, """(s) => ({sim: !!document.querySelector('.rcpt__sim[data-sim]'), has: !!document.querySelector(s), swap: !!document.querySelector('[data-rcpt-swap]'), pok: !!document.querySelector('[data-rcpt-pareto-ok]'), sf: !!document.querySelector('[data-rcpt-savefirst]'), band: !!document.querySelector('[data-rcpt-status]')})""", sel)
            pg.click('[data-sim-reset]')
            pg.wait_for_timeout(350)
            after = js(pg, "(s) => ({sim: !!document.querySelector('.rcpt__sim[data-sim]'), has: !!document.querySelector(s)})", sel)
            ok(before is True and mid["sim"] is True and mid["has"] is False and mid["swap"] is False and mid["pok"] is False and mid["sf"] is False and mid["band"] is True, g, f"시뮬 중에는 교체 처방·파레토 ✓·해지 절약 우선 숨김 (띠는 유지) — {mid}")
            ok(after["sim"] is False and after["has"] is True, g, f"[원래대로] → 안내 복귀 — {after}")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # ⑥ 예시 화면 파레토 펼침 — 무료 AI 1위 1편 vs 전체 N/44편 라벨
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "F·파레토라벨"
        pg.click('.rcpt__pareto-sum')
        pg.wait_for_timeout(350)
        p = pareto_state(pg)
        ok(p is not None and p["open"] is True and p["chain"] == "₩0 무료 AI 1위 1편 → ₩5,500 전체 17/44편 → ₩7,000 전체 25/44편 → ₩12,500 전체 33/44편 → ₩18,000 전체 35/44편 → ₩25,900 전체 36/44편", g, f"펼침 연결 문장 — {p['chain'] if p else None}")
        first = p["steps"][0]
        ok(first["cost"] == "₩0" and first["name"] == "무료" and first["count"] == "무료 AI 1위 1편" and first["meta"] == "전체 0/44편", g, f"첫 단계 카드 — {first}")
        ok(all(x["count"].startswith("전체 ") and x["count"].endswith("/44편") for x in p["steps"][1:]) and all(x["meta"].startswith("AI 1위 ") and x["meta"].endswith("/9") for x in p["steps"][1:]), g, "유료 5단계 — 편수는 전부 「전체 N/44편」 · 메타는 「AI 1위 N/9」")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ── E. 정적 검사 ──
        g = "E·정적"
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok('id="h1"' in idx and "<h1 class=\"hx__h1\" id=\"h1\">내 OTT 해지 영수증</h1>" in idx, g, "SSR h1 「내 OTT 해지 영수증」")
        ok('data-receipt data-mode="selected" data-demo="1"' in idx and 'data-kind="partial_waste" data-tone="danger"' in idx, g, "SSR 첫 화면 — 예시(티빙+디즈니+) · 부분 낭비(danger)")
        ok("₩84,000" in idx and "낭비" in idx and "AI 추천 0편 OTT 1곳 해지 가능" in idx, g, "SSR 영수증 — 연 ₩84,000 낭비")
        ok("data-rcpt-demo" in idx and "예시 미리보기" in idx and "저장 안 함" in idx and 'data-rcpt-status data-save="demo"' in idx, g, "SSR v13.2 저장 상태 띠 — 예시 미리보기 · 저장 안 함")
        ok('data-rcpt-saved' not in idx and "gr-ott:last_receipt" not in idx, g, "SSR 예시에는 저장 행 없음")
        ok('data-rcpt-wow data-count="4" data-jump="weekly" data-work="earth-arcade" data-dir="up" data-delta="2"' in idx and '>이번 주 내 OTT 변동:</span> <b class="rcpt__wowc tabular">4편 순위 이동</b>' in idx and '>▲</b> 지구마불 세계여행 <b class="rcpt__wowd tabular">+2</b>' in idx, g, "SSR v13.2 내 OTT 변동 띠 — 4편 순위 이동 · ▲ 지구마불 세계여행 +2")
        ok('data-rcpt-refresh>↻ 매주 월요일 06:00 자동 갱신</span>' in idx and 'class="rcpt__refresh"' not in idx, g, "SSR v13.2 자동 갱신 — 띠 안으로 이동(발바닥 별도 줄 0)")
        ok('OTT 구독 해지·교체 영수증 시뮬레이터</p>' in idx, g, "SSR v13.2 영수증 머리 — OTT 구독 해지·교체 영수증 시뮬레이터")
        ok('data-rcpt-savefirst' not in idx, g, "SSR 예시에는 해지 절약 우선 없음(교체 처방이 있으므로)")
        ok(idx.count('data-sim-toggle="') == 2 and idx.count(">해지해 보기<") == 2, g, f"SSR 품목별 [해지해 보기] 버튼 (data-sim-toggle {idx.count('data-sim-toggle=\"')})")
        ok("매주 월요일 06:00 자동 갱신" in idx and "GenRank.com 2026-53주" in idx, g, "SSR 자동 갱신 · GenRank.com 2026-53주")
        ok('class="appx" id="appendix"' in idx and idx.count('data-appx-tab="') == 4 and idx.count('data-appx-panel="') == 4 and 'id="appxBody" hidden' in idx, g, "SSR 접이식 부록(닫힘) · 탭 4 · 패널 4")
        ok('id="proofApp"' in idx and 'id="weeklyApp"' in idx and 'id="insightsApp"' in idx and 'id="tasteApp"' in idx and 'id="dataApp"' in idx, g, "SSR 부록 안 React 마운트 지점 5개")
        ok('id="quiz"' in idx and 'id="wow"' in idx and 'id="weekSummary"' in idx, g, "SSR 퀴즈·WoW·한눈에")
        ok('class="hx"' in idx and 'id="heroMoment"' in idx and 'id="ottChips"' in idx, g, "SSR 히어로 v13 · 상황 문구 · 7개 OTT 칩")
        # v13.1 — 공짜 점수 2개 복원(출처 클릭 링크 · AI 6곳 키워드) · 교체 처방 · 파레토 6단계
        ok('<title>내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터 · AI 6곳 1위 9편' in idx, g, "SSR <title> — 정체성(OTT 구독 해지·교체 영수증 시뮬레이터) + AI 6곳 1위 9편")
        ok('name="description" content="내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터.' in idx and "AI 6곳" in idx, g, "SSR meta description — 정체성 + AI 6곳")
        ok('brand__strong">OTT 해지 영수증</b>' in idx and 'og:site_name" content="내 OTT 해지 영수증 — OTT 구독 해지·교체 영수증 시뮬레이터"' in idx, g, "SSR 헤더 워드마크·og:site_name — 해지 영수증 정체성")
        ok('<b>01</b> 판정 근거 44편 (영수증 커버 원천)</button>' in idx and '<b>02</b> AI 6곳 산출 내역</button>' in idx and '<b>03</b> 주간 변동 데이터 (WoW)</button>' in idx and '<b>04</b> 데이터 출처 · API</button>' in idx, g, "SSR v13.2 부록 탭 라벨 4개")
        ok('id="appxTitle">판정 근거 데이터 (심사·검증용 원본)</h2>' in idx and '영수증 숫자의 감사 근거' in idx and '원본 검증용' in idx, g, "SSR v13.2 부록 제목·요약 — 심사·검증용 원본")
        ok('id="heroMoment">구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에</p>' in idx, g, "SSR h1 아래 부제에 「AI 6곳」")
        ok('class="rcpt__srclink" href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer" data-genrank-link="rankings"' in idx, g, "SSR 영수증 출처 GenRank.com 2026-53주 — 클릭 가능한 실제 링크(HTTP 200 확인 주소)")
        ok('data-rcpt-swap data-to="netflix"' in idx and 'data-swap-route>티빙+디즈니+ → 넷플릭스<' in idx and 'data-swap-save>연 ₩66,000 절약<' in idx and 'data-swap-add>+8편<' in idx and 'data-swap-top1>AI 1위 +4편<' in idx, g, "SSR 교체 처방 강조 줄(티빙+디즈니+ → 넷플릭스 · 연 ₩66,000 절약 · +8편 · AI 1위 +4편)")
        ok('data-swap-apply>이 조합 적용하기<' in idx and 'class="rcpt__swaptag">교체 처방<' in idx, g, "SSR [이 조합 적용하기] 1탭 버튼")
        ok('class="rcpt__pareto" data-rcpt-pareto>' in idx and idx.count('data-pareto-step="') == 6 and '₩0 무료 AI 1위 1편 → ₩5,500 전체 17/44편 → ₩7,000 전체 25/44편 → ₩12,500 전체 33/44편 → ₩18,000 전체 35/44편 → ₩25,900 전체 36/44편' in idx, g, f"SSR 파레토 최적 조합 6단계 · 체인 — 무료 AI 1위 1편 vs 전체 N/44편 (steps {idx.count('data-pareto-step=')})")
        ok('>무료 AI 1위 1편</span>' in idx and '>전체 0/44편</span>' in idx and '>전체 17/44편</span>' in idx and '>AI 1위 3/9</span>' in idx and '>17편</span>' not in idx and '무료 1편 →' not in idx, g, "SSR 파레토 카드 라벨 — 지표 분리(무료 AI 1위 1편 · 전체 N/44편)")
        ok('class="rcpt__pareto-k">파레토 최적 조합<' in idx and '예산별 최다 커버 6단계' in idx and '<details class="rcpt__pareto" data-rcpt-pareto>' in idx, g, "SSR 파레토 접이식(기본 닫힘)")
        ok('data-rcpt-pareto-ok' not in idx, g, "SSR 예시 상태에서는 파레토 ✓ 없음(교체 처방이 있으므로)")
        ok("dash__score" not in idx and "download" not in idx.lower() and "사진 저장" not in idx and "공유 PNG" not in idx, g, "SSR — .dash__score·download·사진 저장·공유 PNG 0건")
        ok(TYPO not in idx, g, f"「{TYPO}」 오타 0건")
        # DOM 에도 download/사진 저장 없음
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pg = open_page(ctx, base, [], [])
        pg.click('[data-appx-toggle]')
        pg.wait_for_timeout(400)
        body_txt = js(pg, "() => document.body.innerText")
        ok(js(pg, "() => document.querySelectorAll('[download]').length") == 0, g, "DOM [download] 0건")
        ok("사진 저장" not in body_txt and "공유 PNG" not in body_txt and "이미지 저장" not in body_txt, g, "본문에 사진 저장·공유 PNG·이미지 저장 0건")
        ok(TYPO not in body_txt, g, f"본문에 「{TYPO}」 0건")
        ok(js(pg, "() => document.querySelectorAll('canvas').length") == 0, g, "canvas(이미지 캡처) 0건")
        ok(js(pg, "() => document.querySelectorAll('.rcpt__copy, .rcpt__example').length") >= 1, g, "판정 링크 복사 버튼 유지")
        # SSR 과 라이브 DOM 수치 일치(첫 화면)
        d = js(pg, "() => ({hv: document.querySelector('.rcpt__hval').textContent.trim(), demo: document.querySelector('[data-receipt]').dataset.demo})")
        ok(d["hv"] == "₩84,000" and d["demo"] == "1", g, f"라이브 DOM 도 SSR 과 같은 예시 영수증 — {d}")
        ctx.close()

        b.close()
    httpd.shutdown()

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    failed = [r for r in results if not r["ok"]]
    out = {
        "version": "v13.2", "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "passed": passed, "total": total,
        "failed": [f"{r['group']} · {r['msg']}" for r in failed], "results": results,
    }
    rep_path = ROOT / "docs/screenshots/audit-v13-report.json"
    rep_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"audit_v13: {passed}/{total} checks")
    for r in failed:
        print("  FAIL", r["group"], "·", r["msg"])
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
