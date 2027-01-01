#!/usr/bin/env python3
"""v14.0 — 🧾 내 OTT 해지 영수증 + 중복 구독(겹침) 경고 + 교체 비교 1탭(현재 vs 교체 4지표) + OTT별 체크리스트·점검일(v2)·D-day 배지 + 「울려요」 외톨이 제거 + 오류/오프라인/저장차단 폴백 · v13.4 회귀 0 Playwright 감사.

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
  G. v13.3(회귀 0): ① WoW 전체 변동 목록(16편) + 지구마불 세계여행 행 자동 펼침·강조 ② 1280×800·1024×768·320×720 첫 화면 폴드 ③ 모바일 자동 갱신 상시 ④ 부록 4탭 아이보리 톤 + WCAG AA 0건 미달 ⑤ 금액 자간 전수(letter-spacing ≥ 0.008em·tabular-nums)
  H. v13.4: ① 해지 실행 도구 — 닫힘(첫 화면 높이 변화 0·복사 버튼과 같은 줄) → 펼침(체크리스트 4·공식 링크·확인 n/4 localStorage 유지·텍스트 영수증 복사==Python·.ics Blob 다운로드 RFC 5545 파싱·날짜 변경) · [해지해 보기] 시뮬 활성 시 자동 펼침 · 적용 뒤 넷플릭스 · 구독 없음엔 없음 ② 예시 문구 「예시 조합 · 내 OTT를 고르면 자동 저장」(+title 실제 동작) · 「저장 안 함」 0 ③ 「7곳 최저 유료」 1줄(nowrap·상자 1개·높이 ≤16px) ④ 390×844 하단 여유 ≥ 16px
  I. v14.0: ① 중복 구독(겹침) 1줄(Python 실측 일치·중복 구독 경고 배지·3곳·시뮬 중 숨김) ② 교체 비교 1탭(파레토 알약 옆 같은 줄·현재 vs 교체 4지표·Python 일치·넘침 0)
     ③ OTT별 체크리스트·점검일(localStorage gr-ott:cancel_check_v2) 영속·D-day 배지(첫 화면 WoW 줄 + 도구) ④ v13.4 전역 키 → v2 마이그레이션 ⑤ 「울려요」 외톨이 줄바꿈 제거(1440·390·320)
     ⑥ localStorage 차단(프라이빗 모드) 폴백 ⑦ freshness fetch 실패 + [다시 시도] · 오프라인 · 번들 차단(SSR) · 오래된 데이터 경고 ⑧ 첫 화면 전체 WCAG AA 대비 · 금액 자간 · focus-visible
     ⑨ 5해상도(1440×900·1280×800·1024×768·390×844·320×720) 폴드 ⑩ GenRank 링크 전수 · SEO 메타 · JSON-LD · robots · sitemap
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
            ok(m["h1"] == "AI 추천 청문회", g, f"v17 h1 「AI 추천 청문회」 — {m['h1']!r}")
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
                wow: (() => { const w = q('[data-rcpt-wow]'); if (!w) return null; const t = (s) => { const e = w.querySelector(s); return e ? e.innerText.replace(/\\s+/g, ' ').trim() : null; }; const refEl = w.querySelector('[data-rcpt-refresh]'); const movEl = w.querySelector('.rcpt__wowm'); let refBox = null; if (refEl) { const r = refEl.getBoundingClientRect(); const wb = w.getBoundingClientRect(); const mb = movEl ? movEl.getBoundingClientRect() : null; const cs = getComputedStyle(refEl); refBox = {w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), bottom: Math.round(r.bottom), right: Math.round(r.right), left: Math.round(r.left), wowLeft: Math.round(wb.left), wowRight: Math.round(wb.right), wowBottom: Math.round(wb.bottom), inside: r.right <= wb.right - 1 + 0.5 && r.left >= wb.left - 0.5 && r.bottom <= wb.bottom + 0.5, below: mb ? r.top >= mb.bottom - 0.5 : null, fits: refEl.scrollWidth <= refEl.clientWidth + 1, ws: cs.whiteSpace, disp: cs.display}; } return {tag: w.tagName, count: w.dataset.count, work: w.dataset.work, dir: w.dataset.dir, delta: w.dataset.delta, jump: w.dataset.jump, k: t('.rcpt__wowk'), c: t('.rcpt__wowc'), m: t('.rcpt__wowm'), ref: t('[data-rcpt-refresh]'), refVis: refEl ? refEl.getBoundingClientRect().width > 0 : null, refBox, h: Math.round(w.getBoundingClientRect().height)}; })(),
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
                paretoBox: r('[data-rcpt-pareto]'), tm: r('.tm'), court: r('#court'),
                paretoOpen: q('[data-rcpt-pareto]') ? q('[data-rcpt-pareto]').open : null,
                paretoSum: q('.rcpt__pareto-sum') ? q('.rcpt__pareto-sum').innerText.replace(/\\s+/g, ' ').trim() : null,
                vh: window.innerHeight,
              };
            }""")
            ok(d["h1"] == "AI 추천 청문회", g, f"v17 첫 화면 헤드라인 「AI 추천 청문회」")
            ok(d["tm"] is not None and d["tm"]["bottom"] <= h, g, f"v17 첫 화면 폴드 — 제1막 타임머신 전체가 폴드 안 (bottom {d['tm']['bottom'] if d['tm'] else None} ≤ {h})")
            ok(d["paretoBox"] is not None and d["paretoOpen"] is False, g, f"파레토 최적 조합 알약은 접힘 상태 (제2막 청구서 아래) — {d['paretoBox']}")
            ok(d["rcpt"]["top"] >= 0, g, f"영수증 top {d['rcpt']['top']}")
            ok(480 <= d["rcpt"]["width"] <= 540 if w >= 1024 else d["rcpt"]["width"] >= 340, g, f"영수증 폭 {d['rcpt']['width']}px (데스크톱 480~540)")
            ok(d["hlKind"] == "partial_waste" and d["hlTone"] == "danger", g, f"헤드라인 kind/tone — {d['hlKind']}/{d['hlTone']}")
            ok(d["hv"] == "₩84,000" and "연" in d["hlText"] and "낭비" in d["hlText"], g, f"빨간 잉크 「연 ₩84,000 낭비」 — {d['hlText']!r}")
            ok(d["hvFs"] >= 40 and d["hvFs"] <= 52, g, f"메인 타이포 {d['hvFs']}px (40~48px tabular-nums)")
            ok(d["hlInPaper"] is True, g, "헤드라인이 감열지 안쪽에 머문다")
            ok(d["demoAttr"] == "1" and d["mode"] == "selected", g, f"기본 진입 = 예시 조합 (mode {d['mode']} · demo {d['demoAttr']})")
            ok(d["demoVisible"] and d["demo"] == "예시 조합 티빙+디즈니+ · 내 OTT를 고르면 자동 저장" and "저장 안 함" not in d["demo"] and "예시 미리보기" not in d["demo"], g, f"v13.4 예시 문구 — 「예시 조합 · 내 OTT를 고르면 자동 저장」 (부정 문구 제거) — {d['demo']!r}")
            ok(d["status"] is not None and d["status"]["save"] == "demo" and d["status"]["inPaper"] is True and d["savedRow"] is False, g, f"v13.2 저장 상태 띠 = demo · 감열지 안 · 저장 행 없음 — {d['status']}")
            ww = d["wow"]
            ok(ww is not None and ww["tag"] == "BUTTON" and ww["count"] == "4" and ww["work"] == "earth-arcade" and ww["dir"] == "up" and ww["delta"] == "2" and ww["jump"] == "weekly", g, f"v13.2 내 OTT 변동 띠 — {ww}")
            ok(ww is not None and ww["k"] == "이번 주 내 OTT 변동:" and ww["c"] == "4편 순위 이동" and ww["m"] == "▲ 지구마불 세계여행 +2", g, f"v13.2 내 OTT 변동 문장 — {ww['k'] if ww else None} {ww['c'] if ww else None} · {ww['m'] if ww else None}")
            ok(ww is not None and "매주 월요일 06:00 자동 갱신" in (ww["ref"] or "") and ww["refVis"] is True, g, f"v13.3 자동 갱신 문구 — 변동 4편 상태에서도 데스크톱·모바일 모두 노출 ({ww['refVis'] if ww else None})")
            if w <= 400:
                rb = ww["refBox"] if ww else None
                ok(rb is not None and rb["below"] is True and rb["inside"] is True and rb["fits"] is True and rb["h"] <= 14 and rb["w"] > 60, g, f"v13.3 모바일 자동 갱신 — 변동 문장 아래 자기 줄 · 영수증 폭 안 · 넘침 0 — {rb}")
            ok(d["kicker"] == "OTT 구독 해지·교체 영수증 시뮬레이터", g, f"v13.2 영수증 머리 정체성 — {d['kicker']!r}")
            ok("AI 추천 청문회" in (d["title"] or "") and "AI 6곳" in (d["title"] or "") and "교체 시뮬레이터" in (d["title"] or ""), g, f"v17 title 정체성 (AI 추천 청문회 · OTT 해지 청구서) — {d['title']!r}")
            ok(d["sub"] is not None and "AI 6곳" in d["sub"] and len(d["sub"]) <= 60, g, f"h1 아래 부제에 「AI 6곳」 — {d['sub']!r}")
            ok("AI 6곳" in (d["title"] or "") and "AI 6곳" in (d["metaDesc"] or ""), g, f"title·meta description 에 「AI 6곳」 — {d['title']!r}")
            sw = d["swap"]
            ok(sw is not None and sw["to"] == "netflix" and sw["route"] == "티빙+디즈니+ → 넷플릭스" and sw["save"] == "연 ₩66,000 절약" and sw["add"] == "+8편" and sw["top1"] == "AI 1위 +4편", g, f"교체 처방 강조 줄 — {sw}")
            ok(sw is not None and sw["btn"] == "이 조합 적용하기" and sw["box"]["width"] > 300 and (w <= 400 or sw["btnH"] >= 30), g, f"[이 조합 적용하기] 1탭 버튼 — {sw['btn'] if sw else None}")
            ok(d["paretoOk"] is None, g, "교체 처방이 있는 조합에서는 파레토 최적 ✓ 없음")
            ok(d["paretoSum"] is not None and "파레토 최적 조합" in d["paretoSum"] and (("예산별 최다 커버 6단계" if w >= 768 else "6단계") in d["paretoSum"]), g, f"파레토 최적 조합 미니 비교 요약 — {d['paretoSum']!r}")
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
        ok(s["pok"] == "동일 예산 최강 조합 월 ₩7,000 이하에서 25편보다 많이 보는 조합이 없어요", g, f"파레토 최적이면 「동일 예산 최강 조합」 정직 표시 — {s['pok']!r}")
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
        j = js(pg, """() => { const w = document.querySelector('#wow'); const row = document.querySelector('#wow [data-work="earth-arcade"]'); const det = w ? w.querySelector('[data-wow-all]') : null; const r = row ? row.getBoundingClientRect() : null; const cs = row ? getComputedStyle(row) : null; return {hash: location.hash, open: !document.getElementById('appxBody').hidden, tab: document.querySelector('.appx__tab.is-on') ? document.querySelector('.appx__tab.is-on').dataset.appxTab : null, wowTop: w ? Math.round(w.getBoundingClientRect().top) : null, y: Math.round(window.scrollY), flash: row ? row.classList.contains('is-flash') : null, jump: row ? row.classList.contains('is-jump') : null, rowCls: row ? row.className : null, detOpen: det ? det.open : null, rect: r ? {t: Math.round(r.top), b: Math.round(r.bottom)} : null, rowFullVis: r ? (r.top >= 0 && r.bottom <= window.innerHeight) : null, rowVis: r ? (r.bottom > 0 && r.top < window.innerHeight) : null, txt: row ? row.innerText.replace(/\\s+/g, ' ').trim() : null, prev: row ? row.dataset.prev : null, rank: row ? row.dataset.rank : null, delta: row ? row.dataset.delta : null, bg: cs ? cs.backgroundColor : null, border: cs ? cs.borderTopColor : null, shadow: cs ? cs.boxShadow : null, expanded: document.getElementById('appxToggle').getAttribute('aria-expanded')}; }""")
        ok(j["hash"] == "#wow" and j["open"] is True and j["tab"] == "weekly" and j["expanded"] == "true", g, f"내 OTT 변동 띠 클릭 → 부록 열림 · 주간 탭 · #wow — {j}")
        ok(j["y"] > before_y and j["wowTop"] is not None and -400 <= j["wowTop"] <= 320, g, f"#wow 보드로 스크롤 — 대표 이동 행이 화면에 오도록 (y {before_y}→{j['y']} · wowTop {j['wowTop']})")
        ok(j["detOpen"] is True, g, f"v13.3 TOP3 밖 「지구마불 세계여행」 → 「전체 변동 목록」이 자동으로 펼쳐진다 (detOpen {j['detOpen']})")
        ok(j["jump"] is True and j["flash"] is True, g, f"v13.3 「지구마불 세계여행」 행 지속 강조(is-jump) + 깜빡임(is-flash) — {j['rowCls']}")
        ok(j["rowFullVis"] is True, g, f"v13.3 「지구마불 세계여행」 행이 화면 안에 온전히 보인다 — rect {j['rect']} (viewport 900)")
        ok(j["prev"] == "7" and j["rank"] == "5" and j["delta"] == "2" and j["txt"] is not None and "「지구마불 세계여행」" in j["txt"] and "리얼리티 TV · 지난주 7위" in j["txt"] and "▲ 2" in j["txt"] and ("5위" in j["txt"] or "5 위" in j["txt"]), g, f"v13.3 「지구마불 세계여행」 행 실측 — 7위→5위 +2 · 리얼리티 TV (고쳐 꾸민 수치 0) — {j['txt']!r}")
        ok(j["bg"] == "rgb(246, 227, 174)" and j["border"] == "rgb(138, 90, 0)", g, f"v13.3 「지구마불 세계여행」 행 강조 스타일 — 배경 {j['bg']} · 테두리 {j['border']}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ② 실제 선택 — 이 브라우저에 저장됨 + gr-ott:last_receipt 비교(변경 → 같은 판정 → 다시 변경)
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=tving,disneyplus", errs, bad)
        g = "F·저장비교"
        d = js(pg, """() => { const rc = document.querySelector('[data-receipt]'); const s = document.querySelector('[data-rcpt-saved]'); return {demo: rc.dataset.demo, save: document.querySelector('[data-rcpt-status]').dataset.save, cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, k: s && s.querySelector('.rcpt__savedk') ? s.querySelector('.rcpt__savedk').textContent.trim() : null, hasDemo: !!document.querySelector('[data-rcpt-demo]')}; }""")
        ok(d["demo"] == "0" and d["save"] == "first" and d["cmp"] == "first" and d["hasDemo"] is False, g, f"실제 선택 — 예시 띠 없음 · 첫 저장 안내 — {d}")
        ok(d["k"] == "이 브라우저에 저장됨" and "지난 판정과 비교" in (d["txt"] or ""), g, f"「이 브라우저에 저장됨」 + 첫 저장 안내 — {d['txt']!r}")
        sn = snap_ls(pg)
        ok(sn == {"otts": ["tving", "disneyplus"], "none": False, "monthly": 12500, "waste_yearly": 84000, "covered": 17, "core": "연 ₩84,000 낭비"}, g, f"gr-ott:last_receipt 스냅샷 실측 — {sn}")
        # 디즈니+ 칩 끄기 → 티빙 단독 (연 ₩84,000 낭비 → 연 ₩0 최적)
        pg.click('#ottChips .astryx-toggle-button:has-text("디즈니+")')
        pg.wait_for_timeout(500)
        d2 = js(pg, """() => { const s = document.querySelector('[data-rcpt-saved]'); const w = document.querySelector('[data-rcpt-wow]'); return {cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, url: location.search, ls: localStorage.getItem('gr-ott:otts'), wow: w ? w.innerText.replace(/\\s+/g, ' ').trim() : null, wowCount: w ? w.dataset.count : null}; }""")
        ok(d2["cmp"] == "diff" and d2["txt"] == "이 브라우저에 저장됨 지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적", g, f"조합 변경 → 「지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적」 — {d2['txt']!r}")
        ok(d2["url"] == "?ott=tving" and d2["ls"] == '["tving"]', g, f"선택·URL 갱신 — {d2['url']!r} / {d2['ls']!r}")
        sn2 = snap_ls(pg)
        ok(sn2 == {"otts": ["tving"], "none": False, "monthly": 5500, "waste_yearly": 0, "covered": 17, "core": "연 ₩0 최적"}, g, f"스냅샷이 새 판정으로 갱신 — {sn2}")
        ok(d2["wowCount"] == "4" and d2["wow"].startswith("이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2"), g, f"티빙 단독 내 OTT 변동 — {d2['wow']!r}")
        # 재방문(새로고침) → 같은 판정
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("[data-receipt]")
        pg.wait_for_timeout(500)
        d3 = js(pg, """() => { const s = document.querySelector('[data-rcpt-saved]'); return {cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, url: location.search, demo: document.querySelector('[data-receipt]').dataset.demo}; }""")
        ok(d3["cmp"] == "same" and d3["txt"] == "이 브라우저에 저장됨 지난번과 같은 판정 — 연 ₩0 최적 · 17편" and d3["demo"] == "0", g, f"재방문 → 「지난번과 같은 판정 — 연 ₩0 최적 · 17편」 — {d3['txt']!r}")
        ok(d3["url"] == "?ott=tving", g, f"재방문 URL 복원 — {d3['url']!r}")
        # 넷플릭스 추가 → 같은 요약(연 ₩0 최적) 이지만 커버 17→33편
        pg.click('#ottChips .astryx-toggle-button:has-text("넷플릭스")')
        pg.wait_for_timeout(500)
        d4 = js(pg, """() => { const s = document.querySelector('[data-rcpt-saved]'); const w = document.querySelector('[data-rcpt-wow]'); return {cmp: s ? s.dataset.cmp : null, txt: s ? s.innerText.replace(/\\s+/g, ' ').trim() : null, url: location.search, ls: localStorage.getItem('gr-ott:otts'), wow: w ? {count: w.dataset.count, work: w.dataset.work, delta: w.dataset.delta, txt: w.innerText.replace(/\\s+/g, ' ').trim()} : null}; }""")
        ok(d4["cmp"] == "diff" and d4["txt"] == "이 브라우저에 저장됨 지난번 연 ₩0 최적 (커버 17편) → 지금 33편", g, f"커버 변화 비교 — {d4['txt']!r}")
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

        # ── G. v13.3 — ① 전체 변동 목록 + 지구마불 강조 · ② 중간·초소형 폴드 · ③ 모바일 자동 갱신 · ④ 부록 아이보리 톤 · ⑤ 금액 자간 ──
        # G1. WoW 「전체 변동 목록」 — 기본 접힘 · 16편 · 펼치면 지구마불 세계여행 행이 보인다
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "G1·전체변동목록"
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(450)
        pg.click('[data-appx-tab="weekly"]')
        pg.wait_for_timeout(650)
        d = js(pg, """() => { const w = document.querySelector('#wow'); const det = w.querySelector('[data-wow-all]'); const sum = det ? det.querySelector('.wow__all-sum') : null; const row = w.querySelector('[data-wow-all-row][data-work="earth-arcade"]'); return {
            topUp: w.querySelectorAll('[data-wow="up"]').length, topDown: w.querySelectorAll('[data-wow="down"]').length,
            allRows: w.querySelectorAll('[data-wow-all-row]').length, allUp: w.querySelectorAll('[data-wow-all-list="up"] [data-wow-all-row]').length, allDown: w.querySelectorAll('[data-wow-all-list="down"] [data-wow-all-row]').length,
            open: det ? det.open : null, sum: sum ? sum.innerText.replace(/\\s+/g, ' ').trim() : null,
            rowVisClosed: row ? (row.checkVisibility ? row.checkVisibility() : row.getBoundingClientRect().height > 0) : null,
            prev: row ? row.dataset.prev : null, rank: row ? row.dataset.rank : null, delta: row ? row.dataset.delta : null, dir: row ? row.dataset.dir : null,
            eaTxt: row ? (row.textContent || '').replace(/\\s+/g, ' ').trim() : null, hasNf: !!w.querySelector('[data-work="넷플릭스"]') }; }""")
        ok(d["topUp"] == 3 and d["topDown"] == 3, g, f"TOP3 3:3 대칭 유지 — 전체 목록이 data-wow 카운트를 늘리지 않는다 ({d['topUp']}/{d['topDown']})")
        ok(d["open"] is False and d["rowVisClosed"] is False, g, f"전체 변동 목록은 기본 접힘 (닫힌 행 높이 {d['rowVisClosed']})")
        ok(d["allRows"] == 16 and d["allUp"] == 9 and d["allDown"] == 7, g, f"전체 변동 목록 = 16편 (상승 9 · 하락 7) — {d['allRows']} ({d['allUp']}/{d['allDown']})")
        ok(d["sum"] is not None and "전체 변동 목록" in d["sum"] and "상승 9편 · 하락 7편 — TOP3 밖 변동작까지 전부" in d["sum"] and "16편" in d["sum"], g, f"전체 변동 목록 요약 — {d['sum']!r}")
        ok(d["prev"] == "7" and d["rank"] == "5" and d["delta"] == "2" and d["dir"] == "up" and "「지구마불 세계여행」" in (d["eaTxt"] or "") and "리얼리티 TV · 지난주 7위" in (d["eaTxt"] or "") and "▲ 2" in (d["eaTxt"] or "") and ("5위" in (d["eaTxt"] or "") or "5 위" in (d["eaTxt"] or "")), g, f"전체 변동 목록 안 지구마불 세계여행 행 실측 — {d['eaTxt']!r}")
        ok(d["hasNf"] is False, g, "전체 변동 목록에 플랫폼명(넷플릭스) 항목 0건")
        pg.click(".wow__all-sum")
        pg.wait_for_timeout(450)
        d2 = js(pg, """() => { const w = document.querySelector('#wow'); const det = w.querySelector('[data-wow-all]'); const rows = Array.from(w.querySelectorAll('[data-wow-all-row]')); const vis = rows.filter(r => r.getBoundingClientRect().height > 0).length; const ea = w.querySelector('[data-wow-all-row][data-work="earth-arcade"]'); const r = ea.getBoundingClientRect(); return {open: det.open, vis, eaH: Math.round(r.height), eaVis: r.height > 0 && r.width > 0}; }""")
        ok(d2["open"] is True and d2["vis"] == 16 and d2["eaVis"] is True, g, f"요약 클릭 → 펼침 · 16행 전부 보임 (지구마불 행 {d2['eaH']}px) — {d2}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # G2. 중간·초소형 폴드 — 1280×800 · 1024×768 · 320×720
        for w, h in ((1280, 800), (1024, 768), (320, 720)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            g = f"G2·폴드{w}×{h}"
            d = js(pg, """() => {
              const vh = window.innerHeight; const q = (s) => document.querySelector(s);
              const b = (s) => { const e = q(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: Math.round(r.top), b: Math.round(r.bottom)}; };
              const rc = q('#receipt');
              const straddle = [];
              rc.querySelectorAll('*').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return; const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return; if (r.top < vh - 0.5 && r.bottom > vh + 0.5) straddle.push(String(e.className).slice(0, 40) + ' ' + Math.round(r.top) + '~' + Math.round(r.bottom)); });
              const strip = q('.rcpt__strip'); let stripB = null; if (strip) { const kids = Array.from(strip.children).map(k => k.getBoundingClientRect().bottom); stripB = Math.round(Math.max(...kids)); }
              return {vh, sw: document.documentElement.scrollWidth, iw: window.innerWidth,
                tm: b('.tm'), bench: b('.bench'), court: b('#court'),
                rcpt: b('#receipt'), pareto: b('[data-rcpt-pareto]'), head: b('[data-rcpt-headline]'), hero: b('.rcpt__hero'), stripB,
                items: b('.rcpt__items'), totals: b('.rcpt__totals'), rx: b('[data-rcpt-rx]'), swap: b('[data-rcpt-swap]'), paretoOk: b('[data-rcpt-pareto-ok]'), savefirst: b('[data-rcpt-savefirst]'),
                copy: b('[data-receipt-copy]'), fine: b('.rcpt__fine'), hval: q('.rcpt__hval') ? q('.rcpt__hval').textContent.trim() : null,
                straddle: straddle.slice(0, 6), straddleN: straddle.length,
                title: q('#h1') ? q('#h1').textContent.trim() : null };
            }""")
            ok(d["title"] == "AI 추천 청문회", g, "v17 첫 화면 h1 「AI 추천 청문회」")
            ok(d["sw"] <= d["iw"], g, f"가로 넘침 0px (scrollWidth {d['sw']} ≤ {d['iw']})")
            # v17 — 첫 화면은 제1막(호외 마스트헤드·피고석·타임머신). 영수증 청구서(연 ₩84,000 낭비)는 제2막으로 내려갔다.
            ok(d["court"] is not None and d["court"]["t"] < h and d["bench"]["b"] <= h, g, f"제1막 호외 마스트헤드·피고석이 폴드 안 (bench bottom {d['bench']['b'] if d['bench'] else None} ≤ {h})")
            ok(d["tm"] is not None and d["tm"]["t"] < h, g, f"제1막 타임머신이 폴드 안에서 시작 (top {d['tm']['t'] if d['tm'] else None} < {h})")
            if (w, h) == (1280, 800):
                ok(d["tm"]["b"] <= h, g, f"1280×800 타임머신 전체 폴드 안 (bottom {d['tm']['b'] if d['tm'] else None} ≤ {h})")
            ok(d["straddleN"] == 0, g, f"폴드 선이 영수증 안 요소를 어중간하게 자르지 않는다 (straddle {d['straddleN']} {d['straddle'][:2]})")
            ok(d["pareto"] is not None and (d["pareto"]["b"] <= h or d["pareto"]["t"] >= h), g, f"파레토 알약은 폴드 안에 온전히 있거나 폴드 아래에 온전히 있다 — {d['pareto']} (vh {h})")
            ok(d["hval"] == "₩84,000", g, f"제2막 청구서 총액 헤드라인 값 = {d['hval']}")
            ok(d["head"] is not None and d["stripB"] is not None and d["rx"] is not None and (d["swap"] is not None or d["paretoOk"] is not None or d["savefirst"] is not None) and d["copy"] is not None and d["fine"] is not None, g, "제2막 청구서 구성 — 헤드라인·3칸 스트립·처방·CTA·복사·각주 모두 존재")
            ok(d["head"]["b"] < d["stripB"] < d["rx"]["b"] < (d["swap"] or d["paretoOk"] or d["savefirst"])["b"] < d["copy"]["b"] < d["fine"]["b"], g, "청구서 세로 순서 — 헤드라인 < 스트립 < 처방 < CTA < 복사 < 각주")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # G3. ⑤ 금액 자간 — 모든 금액 셀렉터 letter-spacing ≥ 0.01em(음수 0) · tabular-nums 유지 · 모바일 넘침 0
        AMT_JS = """(sels) => {
          const out = [];
          for (const [sel, label] of sels) {
            const e = document.querySelector(sel);
            if (!e) { out.push({sel, label, missing: true}); continue; }
            const cs = getComputedStyle(e); const fs = parseFloat(cs.fontSize);
            const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing);
            const ws = cs.wordSpacing === 'normal' ? 0 : parseFloat(cs.wordSpacing);
            const r = e.getBoundingClientRect();
            out.push({sel, label, text: (e.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 40), fs: +fs.toFixed(1), ls: +ls.toFixed(2), lsem: +(ls / fs).toFixed(4), ws: +ws.toFixed(2), wsem: +(ws / fs).toFixed(3), fvn: cs.fontVariantNumeric, h: Math.round(r.height), w: Math.round(r.width), sw: e.scrollWidth, cw: e.clientWidth, single: r.height <= fs * 1.6, fits: e.scrollWidth <= e.clientWidth + 1});
          }
          return out;
        }"""
        AMT_JS2 = AMT_JS[AMT_JS.index("(sels) => {"):]
        RECEIPT_AMTS = [
            (".rcpt__hlead", "헤드라인 「연」", 0.01), (".rcpt__hval", "헤드라인 ₩84,000", 0.02), (".rcpt__htail", "헤드라인 「낭비」", 0.01),
            (".rcpt__saved", "저장 비교 줄", 0.01), (".rcpt__wow", "내 OTT 변동 띠", 0.008),
            (".rcpt__cv", "3칸 스트립 AI 1위", 0.015), ('[data-rcpt-metric="per-title"] .rcpt__cv', "3칸 스트립 편당 가격", 0.015),
            (".rcpt__fee", "품목 월 요금", 0.015), (".rcpt__totm", "합계 월", 0.015), (".rcpt__totm--year", "합계 연", 0.015),
            (".rcpt__rx", "1줄 처방", 0.01), (".rcpt__swaptxt", "교체 처방 문장", 0.01), (".rcpt__swapgain b[data-swap-save]", "교체 처방 절약액", 0.012),
        ]
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "G3·금액자간1440"
        rows = js(pg, AMT_JS2, [[a, b_, c] for a, b_, c in RECEIPT_AMTS])
        for r in rows:
            ok(not r.get("missing") and r["lsem"] >= 0 and r["ls"] >= 0 and r["lsem"] >= 0.008 and r["fvn"].startswith("tabular"), g, f"{r['label']} ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) ≥ 0 · tabular-nums · {r.get('text')!r}")
        for sel in (".rcpt__hval", '[data-rcpt-metric="per-title"] .rcpt__cv', ".rcpt__fee", ".rcpt__totm", ".rcpt__totm--year"):
            r = next(x for x in rows if x["sel"] == sel)
            ok(r["single"] and r["fits"], g, f"금액 한 줄 · 넘침 0 — {sel} h{r['h']} sw{r['sw']} cw{r['cw']}")
        rrx = next(x for x in rows if x["sel"] == ".rcpt__rx"); rsav = next(x for x in rows if x["sel"] == ".rcpt__saved")
        ok(rrx["wsem"] >= 0.15 and rsav["wsem"] >= 0.15, g, f"단어 간격 word-spacing — 처방 {rrx['wsem']}em · 저장 비교 {rsav['wsem']}em (≥ 0.15em)")
        # 영수증 안 ₩ 가 들어간 모든 텍스트 노드: 음수 letter-spacing 0건
        neg = js(pg, """() => { const bad = []; document.querySelectorAll('#receipt *').forEach((e) => { if (e.children.length && !Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) return; const t = (e.textContent || ''); if (!/₩/.test(t)) return; const cs = getComputedStyle(e); const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing); if (ls < -0.001) bad.push([String(e.className).slice(0, 36), t.trim().slice(0, 24), ls]); }); return bad; }""")
        ok(len(neg) == 0, g, f"영수증 안 ₩ 표시 요소 전수 — 음수 자간 0건 (발견 {neg[:3]})")
        # 파레토 펼침 → 단계별 월 요금 자간
        pg.click(".rcpt__pareto-sum")
        pg.wait_for_timeout(400)
        rows = js(pg, AMT_JS2, [[".rcpt__pareto-chain", "파레토 체인", 0.01], [".rcpt__pccost", "파레토 단계 ₩0", 0.015], [".rcpt__pc:nth-child(2) .rcpt__pccost", "파레토 단계 ₩5,500", 0.015], [".rcpt__pc:nth-child(3) .rcpt__pccost", "파레토 단계 ₩7,000", 0.015], [".rcpt__pccount", "파레토 편수", 0.01], [".rcpt__pcmeta", "파레토 메타", 0.008]])
        for r in rows:
            ok(not r.get("missing") and r["ls"] >= 0 and r["lsem"] >= 0.008, g, f"{r['label']} ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) · {r.get('text')!r}")
        # 해지 시뮬 → 절약액 헤드라인·해지 후 요금
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.wait_for_timeout(400)
        rows = js(pg, AMT_JS2, [[".rcpt__sim .rcpt__hval", "해지 시뮬 절약액", 0.02], ["[data-sim-after]", "해지 후 요금 월 ₩5,500 · 연 ₩66,000", 0.008], [".rcpt__simrow dd b", "잃는 AI 1위 0편", 0.01]])
        for r in rows:
            ok(not r.get("missing") and r["ls"] >= 0 and r["lsem"] >= 0.008, g, f"{r['label']} ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) · {r.get('text')!r}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # 모바일 390×844 · 320×720 — 금액 줄바꿈·잘림·넘침 0
        for w, h in ((390, 844), (320, 720)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            g = f"G3·금액모바일{w}"
            rows = js(pg, AMT_JS2, [[a, b_, c] for a, b_, c in [(".rcpt__hval", "헤드라인 ₩84,000", 0.02), ('[data-rcpt-metric="per-title"] .rcpt__cv', "편당 가격 ₩735", 0.015), (".rcpt__fee", "품목 월 요금", 0.015), (".rcpt__totm", "합계 월", 0.015), (".rcpt__totm--year", "합계 연", 0.015), (".rcpt__rx", "1줄 처방", 0.01), (".rcpt__swapgain b[data-swap-save]", "교체 처방 절약액", 0.012), (".rcpt__saved", "저장 비교 줄", 0.01)]])
            for r in rows:
                ok(not r.get("missing") and r["ls"] >= 0 and r["lsem"] >= 0.008, g, f"{r['label']} ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) · fs {r.get('fs')} · {r.get('text')!r}")
            for sel in (".rcpt__hval", '[data-rcpt-metric="per-title"] .rcpt__cv', ".rcpt__fee", ".rcpt__totm", ".rcpt__totm--year"):
                r = next(x for x in rows if x["sel"] == sel)
                ok(r["single"] and r["fits"], g, f"모바일 금액 한 줄 · 넘침 0 — {sel} h{r['h']} sw{r['sw']} cw{r['cw']}")
            # 영수증 폭 안 — 모든 금액 요소가 부모 폭을 넘지 않는다
            over = js(pg, """() => { const bad = []; document.querySelectorAll('#receipt *').forEach((e) => { if (e.children.length && !Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) return; const t = (e.textContent || ''); if (!/₩/.test(t)) return; if (e.scrollWidth > e.clientWidth + 1) bad.push([String(e.className).slice(0, 36), t.trim().slice(0, 20), e.scrollWidth, e.clientWidth]); const r = e.getBoundingClientRect(); const pr = e.parentElement.getBoundingClientRect(); if (r.right > pr.right + 1.5) bad.push([String(e.className).slice(0, 36), 'right-overflow', Math.round(r.right), Math.round(pr.right)]); }); return bad; }""")
            ok(len(over) == 0, g, f"모바일 영수증 안 ₩ 요소 넘침 0건 (발견 {over[:3]})")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # G4. ④ 부록 4탭 아이보리 톤 + WCAG AA 대비 + 금액·숫자 자간
        CONTRAST_JS = """() => {
          const lum = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(',').map((x) => parseFloat(x)); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return {L: 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2]), a: p.length > 3 ? p[3] : 1}; };
          const bgOf = (e) => { let n = e; while (n && n !== document.documentElement) { const cs = getComputedStyle(n); const m = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); if (m) { const p = m[1].split(',').map((x) => parseFloat(x)); const a = p.length > 3 ? p[3] : 1; if (a > 0.5) return cs.backgroundColor; } n = n.parentElement; } return 'rgb(243,239,230)'; };
          const out = [];
          document.querySelectorAll('#appendix *').forEach((e) => {
            if (e.closest('[hidden]')) return;
            const own = Array.from(e.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' ');
            if (!own) return;
            const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
            const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return;
            if (e.closest('.sr-only')) return;
            let op = 1, n = e; while (n && n !== document.body) { op *= parseFloat(getComputedStyle(n).opacity || '1'); n = n.parentElement; }
            if (op < 0.5) return;
            const fg = lum(cs.color), bg = lum(bgOf(e)); if (!fg || !bg) return;
            const L1 = Math.max(fg.L, bg.L), L2 = Math.min(fg.L, bg.L); const cr = (L1 + 0.05) / (L2 + 0.05);
            const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight) || 400; const large = fs >= 24 || (fs >= 18.66 && fw >= 700); const need = large ? 3.0 : 4.5;
            if (cr < need) out.push([String(e.className).slice(0, 34), own.slice(0, 20), cs.color, bgOf(e), Math.round(cr * 100) / 100, fs]);
          });
          return out.slice(0, 8);
        }"""
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "G4·부록아이보리"
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(500)
        base_tone = js(pg, """() => { const a = getComputedStyle(document.getElementById('appendix')); const h = getComputedStyle(document.querySelector('.appx__h')); const s = getComputedStyle(document.querySelector('.appx__tabsWrap')); return {bg: a.backgroundColor, color: a.color, hColor: h.color, tabsBg: s.backgroundColor}; }""")
        ok(base_tone["bg"] == "rgb(243, 239, 230)" and base_tone["color"] == "rgb(20, 20, 22)", g, f"부록 펼침 배경 = 감열지 아이보리 #F3EFE6 · 잉크 #141416 — {base_tone}")
        ok(base_tone["hColor"] == "rgb(20, 20, 22)" and base_tone["tabsBg"] == "rgb(243, 239, 230)", g, f"부록 제목 ink · 탭 바 아이보리 — {base_tone}")
        for tab, sample in (("proof", ".pcard"), ("bias", ".ins-panel"), ("weekly", ".quiz"), ("source", ".qa__item")):
            pg.click(f'[data-appx-tab="{tab}"]')
            pg.wait_for_timeout(650)
            if tab == "weekly":
                pg.click("#quiz [data-quiz-reveal]")
                pg.wait_for_timeout(400)
                pg.click("#quiz [data-quiz-tab='0']")
                pg.wait_for_timeout(250)
                pg.click("#quiz [data-quiz-reveal]")
                pg.wait_for_timeout(350)
            tone = js(pg, """(sel) => { const e = document.querySelector(sel); if (!e) return null; const cs = getComputedStyle(e); const m = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); const p = m ? m[1].split(',').map((x) => parseFloat(x)) : [0, 0, 0]; const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; const L = 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2]); return {sel, bg: cs.backgroundColor, L: Math.round(L * 100) / 100}; }""", sample)
            ok(tone is not None and tone["L"] >= 0.8, g, f"탭 {tab} 표면이 아이보리 계열 밝은 종이 (표본 {sample} — {tone})")
            low = js(pg, CONTRAST_JS)
            ok(len(low) == 0, g, f"탭 {tab} 안 모든 텍스트 WCAG AA 대비 (4.5:1 · 큰 글씨 3:1) — 낮은 것 {low[:2]}")
        # 부록 안 금액·숫자 자간 (주간 탭 · AI 편향 탭)
        pg.click('[data-appx-tab="weekly"]')
        pg.wait_for_timeout(600)
        appx_rows = js(pg, AMT_JS2, [[".wsum__cv", "이번 주 한눈에 12.4년", 0.015], ["[data-wsum=\"changed\"] .wsum__cv", "지난주 대비 변동 16편", 0.015], ["[data-wsum=\"checked\"] .wsum__cv", "요금 기준일 2027-01-01", 0.015], [".quiz__a b", "반전 퀴즈 정답 숫자", 0.015], [".quiz__asub", "반전 퀴즈 보조", 0.01], [".wow__pos b", "WoW 순위", 0.008], [".wow__delta b", "WoW 변동 ▲ 202", 0.015], [".wow__allpos b", "전체 변동 목록 순위", 0.015], [".wow__alldelta b", "전체 변동 목록 ▲ 2", 0.015]])
        for r in appx_rows:
            ok(not r.get("missing") and r["ls"] >= 0 and r["lsem"] >= 0.008, g, f"부록 주간 숫자 ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) · {r.get('text')!r}")
        pg.click('[data-appx-tab="bias"]')
        pg.wait_for_timeout(600)
        appx_rows = js(pg, AMT_JS2, [["table.bias td b", "OTT 편향 지수 %", 0.01], ["table.bias td small", "OTT 편향 지수 n/den", 0.01], [".supbars b", "공급 편중 막대 수치", 0.01], [".ins-fact", "사각지대 사실 문장", 0.005]])
        for r in appx_rows:
            ok(not r.get("missing") and r["ls"] >= 0 and r["lsem"] >= 0.005, g, f"부록 AI 편향 숫자 ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) · {r.get('text')!r}")
        # 부록 안 ₩ 표시 요소 음수 자간 0건
        neg = js(pg, """() => { const bad = []; document.querySelectorAll('#appendix *').forEach((e) => { if (e.closest('[hidden]')) return; if (e.children.length && !Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) return; const t = (e.textContent || ''); if (!/₩/.test(t)) return; const cs = getComputedStyle(e); const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing); if (ls < -0.001) bad.push([String(e.className).slice(0, 36), t.trim().slice(0, 24), ls]); }); return bad; }""")
        ok(len(neg) == 0, g, f"부록 안 ₩ 표시 요소 전수 — 음수 자간 0건 (발견 {neg[:3]})")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ── H. v13.4 — ① 해지 실행 도구(체크리스트·공식 링크·텍스트 영수증·.ics) ② 예시 문구 ③ 「7곳 최저 유료」 1줄 · 390×844 하루 여유 ──
        import datetime as _dt

        def _ics_parse(text: str) -> dict:
            errs_: list[str] = []
            raw = text.encode("utf-8")
            if not raw.endswith(b"\r\n"):
                errs_.append("CRLF 종료 아님")
            if b"\n" in raw.replace(b"\r\n", b"") or b"\r" in raw.replace(b"\r\n", b""):
                errs_.append("CRLF 아닌 줄바꿈")
            phys = text.split("\r\n")
            if phys and phys[-1] == "":
                phys = phys[:-1]
            for i, ln in enumerate(phys):
                if len(ln.encode("utf-8")) > 75:
                    errs_.append(f"line {i + 1}: 75옥텟 초과 {len(ln.encode('utf-8'))}")
                if i and ln.startswith(" ") is False and False:
                    pass
            logical: list[str] = []
            for ln in phys:
                if ln.startswith(" ") and logical:
                    logical[-1] += ln[1:]
                else:
                    logical.append(ln)
            comps: list[dict] = []
            stack: list[dict] = []
            for ln in logical:
                if ":" not in ln:
                    errs_.append(f"':' 없음 {ln[:40]!r}")
                    continue
                head, val = ln.split(":", 1)
                parts = head.split(";")
                name = parts[0].upper()
                params = {}
                for pt in parts[1:]:
                    if "=" in pt:
                        pk, pv = pt.split("=", 1)
                        params[pk.upper()] = pv
                if name == "BEGIN":
                    c = {"type": val.upper(), "props": {}, "children": []}
                    (stack[-1]["children"] if stack else comps).append(c)
                    stack.append(c)
                elif name == "END":
                    if not stack or stack[-1]["type"] != val.upper():
                        errs_.append(f"BEGIN/END 불일치 END:{val}")
                    else:
                        stack.pop()
                elif stack:
                    stack[-1]["props"].setdefault(name, []).append({"value": val, "params": params})
                else:
                    errs_.append(f"컴포넌트 밖 속성 {name}")
            if stack:
                errs_.append("닫히지 않은 컴포넌트")
            return {"errors": errs_, "comps": comps, "physical": phys, "logical": logical}

        def _find(parsed, ctype):
            for c in parsed["comps"]:
                if c["type"] == ctype:
                    return c
            for c in parsed["comps"]:
                for ch in c["children"]:
                    if ch["type"] == ctype:
                        return ch
            return None

        # H1. 도구 닫힘(첫 화면) — 1440×900 · 390×844: 복사 버튼과 같은 줄 · 높이 변화 0 · 390 하단 여유 ≥ 16px
        for w, h in ((1440, 900), (390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            g = f"H1·닫힘{w}"
            d = js(pg, """() => {
              const q = (s) => document.querySelector(s);
              const r = (s) => { const e = q(s); if (!e) return null; const b = e.getBoundingClientRect(); return {top: Math.round(b.top), bottom: Math.round(b.bottom), h: Math.round(b.height), w: Math.round(b.width)}; };
              const det = q('[data-rcpt-tools]');
              return {open: det ? det.open : null, sum: r('.rcpt__toolbtn'), copy: r('.rcpt__copy'), acts: r('.rcpt__acts'), tool: r('#rcptTools'),
                toolDisp: q('#rcptTools') ? getComputedStyle(q('#rcptTools')).display : null,
                sumTxt: q('.rcpt__toolbtn') ? q('.rcpt__toolbtn').innerText.replace(/\\s+/g, ' ').trim() : null,
                sumTag: q('.rcpt__toolbtn') ? q('.rcpt__toolbtn').tagName : null,
                rcpt: r('#receipt'), pareto: r('.rcpt__pareto'), tm: r('.tm'), vh: window.innerHeight,
                slack: q('.tm') ? Math.round(window.innerHeight - q('.tm').getBoundingClientRect().bottom) : null,
                demo: q('[data-rcpt-demo]') ? q('[data-rcpt-demo]').innerText.replace(/\\s+/g, ' ').trim() : null,
                demoTitle: q('[data-rcpt-demo]') ? q('[data-rcpt-demo]').getAttribute('title') : null,
                demoH: q('[data-rcpt-demo]') ? Math.round(q('[data-rcpt-demo]').getBoundingClientRect().height) : null,
                downloadEls: document.querySelectorAll('[download]').length, canvas: document.querySelectorAll('canvas').length};
            }""")
            ok(d["open"] is False and d["toolDisp"] == "none" and d["tool"] is not None and d["tool"]["h"] == 0, g, f"해지 실행 도구 details 기본 닫힘 · 본문 높이 0 — open {d['open']} · disp {d['toolDisp']} · tool {d['tool']}")
            ok(d["sumTag"] == "SUMMARY" and d["sum"] is not None and d["copy"] is not None and d["sum"]["top"] == d["copy"]["top"] and abs(d["sum"]["h"] - d["copy"]["h"]) <= 1 and abs(d["sum"]["bottom"] - d["copy"]["bottom"]) <= 1, g, f"요약 버튼이 [이 판정 링크 복사] 와 같은 줄·같은 높이 — copy {d['copy']} · sum {d['sum']}")
            ok(d["sumTxt"] == ("해지 실행 도구 체크리스트 · 텍스트 · .ics" if w >= 768 else "해지 실행 도구"), g, f"요약 버튼 문구 — {d['sumTxt']!r}")
            ok(d["acts"]["h"] == d["copy"]["h"] and d["acts"]["bottom"] <= d["rcpt"]["bottom"], g, f"액션 줄 높이 = 버튼 높이 (첫 화면 높이 변화 0) — acts {d['acts']} · copy {d['copy']}")
            ok(d["tm"] is not None and d["tm"]["bottom"] <= h, g, f"v17 첫 화면 — 제1막 타임머신이 폴드 안 — bottom {d['tm']['bottom']} ≤ {h}")
            if w == 390:
                ok(d["slack"] is not None and d["slack"] >= 16, g, f"390×844 폴드 하단 여유 ≥ 16px — slack {d['slack']}px (타임머신 bottom {d['tm']['bottom']}, vh {d['vh']})")
            ok(d["demo"] == "예시 조합 티빙+디즈니+ · 내 OTT를 고르면 자동 저장" and "저장 안 함" not in (d["demo"] or "") and "예시 미리보기" not in (d["demo"] or ""), g, f"첫 화면 예시 문구 — 부정적 「저장 안 함」 대신 「예시 조합 · 내 OTT를 고르면 자동 저장」 — {d['demo']!r}")
            ok(d["demoTitle"] == "예시 조합은 저장하지 않고, 내 OTT를 한 곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장됩니다", g, f"예시 문구 title — 실제 동작(예시는 저장 안 함 → OTT를 고르면 이 브라우저에 자동 저장) — {d['demoTitle']!r}")
            ok(d["demoH"] is not None and d["demoH"] <= (20 if w == 390 else 26), g, f"v13.4 예시 문구 1줄 유지 (모바일 390 줄바꿈 0) — 높이 {d['demoH']}px")
            ok(d["downloadEls"] == 0 and d["canvas"] == 0, g, f"닫힌 화면에 [download]·canvas 0건 — {d['downloadEls']}/{d['canvas']}")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # H2. 도구 펼침 — 체크리스트(localStorage 유지) · 공식 링크 · 텍스트 복사 · .ics 다운로드(파싱 PASS) · 날짜 변경
        exp_date = rc.default_check_date()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", accept_downloads=True, permissions=["clipboard-read", "clipboard-write"], locale="ko-KR")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "H2·도구펼침"
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(500)
        d = js(pg, """() => {
          const q = (s) => document.querySelector(s);
          const det = q('[data-rcpt-tools]');
          const box = q('#rcptTools').getBoundingClientRect(); const paper = q('.rcpt__paper').getBoundingClientRect();
          return {open: det.open, aria: q('[data-rctool-toggle]').getAttribute('aria-controls'),
            vis: q('#rcptTools').offsetParent !== null, h: Math.round(box.height), w: Math.round(box.width),
            inPaper: box.left >= paper.left - 1 && box.right <= paper.right + 1 && box.bottom <= paper.bottom + 1,
            k: q('.rctool__k') ? q('.rctool__k').innerText.replace(/\\s+/g, ' ').trim() : null,
            target: q('[data-rctool-target]') ? q('[data-rctool-target]').textContent.trim() : null,
            targets: q('[data-rctool-targets]') ? q('[data-rctool-targets]').dataset.rctoolTargets : null,
            prog: q('[data-rctool-prog]') ? q('[data-rctool-prog]').textContent.trim() : null,
            checks: Array.from(document.querySelectorAll('[data-rctool-check]')).map((e) => ({id: e.dataset.rctoolCheck, ch: e.checked, h: Math.round(e.getBoundingClientRect().height), vis: e.getBoundingClientRect().width > 0})),
            items: Array.from(document.querySelectorAll('.rctool__item')).map((e) => e.innerText.replace(/\\s+/g, ' ').trim()),
            linkHref: q('[data-rctool-link]') ? q('[data-rctool-link]').getAttribute('href') : null,
            linkTxt: q('[data-rctool-link]') ? q('[data-rctool-link]').innerText.replace(/\\s+/g, ' ').trim() : null,
            linkTarget: q('[data-rctool-link]') ? q('[data-rctool-link]').getAttribute('target') : null,
            linkRel: q('[data-rctool-link]') ? q('[data-rctool-link]').getAttribute('rel') : null,
            copyTxt: q('[data-rctool-copytext]') ? q('[data-rctool-copytext]').textContent.trim() : null,
            icsTxt: q('[data-rctool-ics]') ? q('[data-rctool-ics]').textContent.trim() : null,
            dateVal: q('[data-rctool-date]') ? q('[data-rctool-date]').value : null,
            dateMin: q('[data-rctool-date]') ? q('[data-rctool-date]').min : null,
            note: q('.rctool__note') ? q('.rctool__note').innerText.replace(/\\s+/g, ' ').trim() : null,
            msg: q('[data-rctool-msg]') ? q('[data-rctool-msg]').innerText.trim() : null,
            sumBg: getComputedStyle(q('[data-rctool-toggle]')).backgroundColor};
        }""")
        ok(d["open"] is True and d["vis"] is True and d["h"] > 250 and d["inPaper"] is True, g, f"요약 클릭 → 도구 펼침 · 감열지 안 · 높이 {d['h']}px · 폭 {d['w']}px")
        ok("해지 전 확인" in (d["k"] or "") and "확인 0/4" in (d["k"] or "") and d["target"] == "디즈니+" and d["targets"] == "disneyplus", g, f"도구 머리 — 해지 전 확인 · 확인 0/4 · 대상 디즈니+ — {d['k']!r} / {d['target']!r}")
        ok(len(d["checks"]) == 4 and all(x["ch"] is False and x["vis"] and x["h"] >= 14 for x in d["checks"]) and [x["id"] for x in d["checks"]] == ["watch", "billing", "profile", "contract"], g, f"체크리스트 4항목 체크박스(미체크) — {d['checks']}")
        ok(len(d["items"]) == 4 and "시청 중인 작품·남은 회차 마무리" in d["items"][0] and "다음 결제일 확인" in d["items"][1] and "프로필·시청 기록·찜 목록 백업" in d["items"][2] and "연간 약정·할인 위약금 확인" in d["items"][3], g, f"체크리스트 문구 4줄 — {d['items']}")
        ok(d["linkHref"] == "https://help.disneyplus.com/ko/article/disneyplus-cancel" and d["linkTarget"] == "_blank" and "noopener" in (d["linkRel"] or "") and d["linkTxt"] == "디즈니+ 고객센터 — 멤버십 취소 안내 ↗", g, f"공식 해지 안내 링크 — {d['linkHref']} · {d['linkTxt']!r}")
        ok(d["copyTxt"] == "이 판정 텍스트로 복사" and d["icsTxt"] == "캘린더 알림 .ics", g, f"버튼 라벨 — {d['copyTxt']!r} / {d['icsTxt']!r}")
        ok(d["dateVal"] == exp_date, g, f"점검일 기본값 = 다음 월요일 — {d['dateVal']} (기대 {exp_date})")
        ok("해지는 각 OTT 공식 앱·웹에서 직접 진행해요" in (d["note"] or "") and "09:00(KST)" in (d["note"] or ""), g, f"도구 각주 — 정직 안내 — {d['note']!r}")
        ok(d["sumBg"] == "rgb(20, 20, 22)", g, f"펼친 요약 버튼 활성(잉크) — {d['sumBg']}")

        # 체크 → 확인 n/4 · localStorage gr-ott:cancel_check · 새로고침 후 유지
        pg.check('[data-rctool-check="watch"]')
        pg.check('[data-rctool-check="billing"]')
        pg.wait_for_timeout(300)
        c1 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), ls: localStorage.getItem('gr-ott:cancel_check_v2'), m1: document.querySelector('[data-rctool-check=\"watch\"]').checked, m2: document.querySelector('[data-rctool-check=\"profile\"]').checked})""")
        ok(c1["prog"] == "확인 2/4" and c1["m1"] is True and c1["m2"] is False, g, f"체크리스트 2개 확인 → 확인 2/4 — {c1}")
        ok(c1["ls"] == '{"version":2,"otts":{"disneyplus":{"checks":{"watch":true,"billing":true},"date":""}}}', g, f"체크리스트 localStorage gr-ott:cancel_check_v2 OTT별 저장 — {c1['ls']!r}")
        ok("확인 2/4" in (js(pg, "() => document.querySelector('[data-rctool-prog]').textContent")), g, "진행 표시 갱신")
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("[data-receipt]")
        pg.wait_for_timeout(500)
        r1 = js(pg, """() => ({open: document.querySelector('[data-rcpt-tools]').open})""")
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(400)
        r2 = js(pg, """() => ({checked: Array.from(document.querySelectorAll('[data-rctool-check]')).filter((e) => e.checked).map((e) => e.dataset.rctoolCheck), prog: document.querySelector('[data-rctool-prog]').textContent.trim()})""")
        ok(r1["open"] is False and r2["checked"] == ["watch", "billing"] and r2["prog"] == "확인 2/4", g, f"새로고침 후 체크리스트 유지 — {r2}")
        # 체크 해제 → 저장값에서 빠진다
        pg.uncheck('[data-rctool-check="watch"]')
        pg.wait_for_timeout(250)
        c2 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), ls: localStorage.getItem('gr-ott:cancel_check_v2')})""")
        ok(c2["prog"] == "확인 1/4" and c2["ls"] == '{"version":2,"otts":{"disneyplus":{"checks":{"billing":true},"date":""}}}', g, f"체크 해제 → 확인 1/4 · 저장값 갱신 — {c2}")
        pg.check('[data-rctool-check="watch"]')
        pg.wait_for_timeout(200)

        # 텍스트 영수증 복사 — 클립보드 실측 == Python receipt_text(예시 상태)
        exp_text = rc.receipt_text(rc.compute_receipt(DS, PRICING, DEMO_ST), None)
        pg.click("[data-rctool-copytext]")
        pg.wait_for_timeout(500)
        clip = js(pg, "() => navigator.clipboard.readText()")
        ok(clip == exp_text, g, f"「이 판정 텍스트로 복사」 클립보드 == 깔끔한 요약 영수증 7줄 — got {clip[:90]!r}…")
        cl = clip.split("\n") if clip else []
        ok(len(cl) == 7 and cl[0] == "내 OTT 해지 영수증 · GenRank.com 2026-53주" and cl[1] == "현재 조합: 티빙 + 디즈니+ (월 ₩12,500 · 연 ₩150,000)" and cl[2] == "판정: 연 ₩84,000 낭비" and cl[3] == "처방: 디즈니+는 AI 추천 0편 — 해지하면 연 ₩84,000 절약" and cl[4].startswith("교체 처방: 티빙+디즈니+ → 넷플릭스") and cl[5] == "출처: GenRank.com 2026-53주 · https://www.genrank.com/ko-kr" and cl[6] == "내 영수증: https://layr8x.github.io/genrank-ott/?ott=tving,disneyplus", g, f"텍스트 영수증 구성 — 조합·금액·낭비액·처방·교체·출처 URL·내 링크 — {cl}")
        ok(js(pg, "() => document.querySelector('[data-rctool-msg]').innerText").find("텍스트 영수증을 복사했어요") >= 0, g, "복사 안내 메시지 표시")
        ok(js(pg, "() => document.activeElement ? document.activeElement.tagName : ''") != "CANVAS", g, "복사 후 포커스 정상")

        # .ics 내려받기 — Blob 다운로드 · 실제 파일 파싱(RFC 5545)
        with pg.expect_download(timeout=8000) as dl:
            pg.click("[data-rctool-ics]")
        dls = dl.value
        fn = dls.suggested_filename
        ics_bytes = open(dls.path(), "rb").read()
        ics_text = ics_bytes.decode("utf-8")
        parsed = _ics_parse(ics_text)
        ok(fn == f"genrank-ott-cancel-check-{exp_date}.ics", g, f".ics 파일명 — {fn}")
        ok(not parsed["errors"], g, f".ics RFC 5545 파싱 오류 0 — {parsed['errors'][:3]}")
        ok(ics_text.startswith("BEGIN:VCALENDAR\r\n") and ics_text.endswith("END:VCALENDAR\r\n") and b"\r\n" in ics_bytes, g, ".ics BEGIN:VCALENDAR ~ END:VCALENDAR · CRLF")
        vcal = _find(parsed, "VCALENDAR")
        tz = _find(parsed, "VTIMEZONE")
        ev = _find(parsed, "VEVENT")
        ok(vcal is not None and vcal["props"]["VERSION"][0]["value"] == "2.0" and any(p["value"].startswith("-//GenRank OTT//") for p in vcal["props"].get("PRODID", [])), g, ".ics VERSION 2.0 · PRODID")
        ok(tz is not None and tz["props"]["TZID"][0]["value"] == "Asia/Seoul", g, ".ics VTIMEZONE Asia/Seoul")
        ok(ev is not None, g, ".ics VEVENT 존재")
        if ev:
            P = ev["props"]
            dd = exp_date.replace("-", "")
            ok(P["DTSTART"][0]["value"] == f"{dd}T090000" and P["DTSTART"][0]["params"].get("TZID") == "Asia/Seoul", g, f".ics DTSTART = 점검일 09:00 KST — {P['DTSTART'][0]['value']}")
            ok(P["DTEND"][0]["value"] == f"{dd}T093000" and P["DTEND"][0]["params"].get("TZID") == "Asia/Seoul", g, f".ics DTEND = 09:30 KST — {P['DTEND'][0]['value']}")
            ok(P["SUMMARY"][0]["value"] == "OTT 해지 점검 — 디즈니+", g, f".ics SUMMARY — {P['SUMMARY'][0]['value']!r}")
            import re as _re
            ok(bool(_re.match(r"^\d{8}T\d{6}Z$", P["DTSTAMP"][0]["value"])), g, f".ics DTSTAMP UTC 형식 — {P['DTSTAMP'][0]['value']}")
            ok(P["UID"][0]["value"] == f"genrank-ott-cancel-{dd}-disneyplus@layr8x.github.io", g, f".ics UID — {P['UID'][0]['value']}")
            desc = P["DESCRIPTION"][0]["value"]
            ok("\\n" in desc and "현재 조합: 티빙 + 디즈니+" in desc and "판정: 연 ₩84" in desc and "처방: 디즈니+" in desc and "https://www.genrank.com/ko-kr" in desc and "https://help.disneyplus.com/ko/article/disneyplus-cancel" in desc, g, f".ics DESCRIPTION — 조합·판정·처방·출처·공식 링크 (접힘 펼침 후 원문) — {desc[:120]!r}")
            ok(P["URL"][0]["value"] == "https://www.genrank.com/ko-kr", g, ".ics URL = GenRank 출처")
            alarm = [c for c in ev["children"] if c["type"] == "VALARM"]
            ok(bool(alarm) and alarm[0]["props"]["ACTION"][0]["value"] == "DISPLAY" and alarm[0]["props"]["TRIGGER"][0]["value"] == "PT0S", g, ".ics VALARM 알림 DISPLAY · PT0S")
        ok(len(parsed["physical"]) > len(parsed["logical"]) and all(len(x.encode("utf-8")) <= 75 for x in parsed["physical"]), g, f".ics 75옥텟 줄 접기 — 물리 {len(parsed['physical'])} / 논리 {len(parsed['logical'])} 줄")
        msg1 = js(pg, "() => document.querySelector('[data-rctool-msg]').innerText")
        ok(f"내려받기 시작 — genrank-ott-cancel-check-{exp_date}.ics" in msg1 and "09:00 KST" in msg1, g, f".ics 내려받기 안내 — {msg1!r}")
        ok(js(pg, "() => document.querySelectorAll('[download]').length") == 0 and js(pg, "() => document.querySelectorAll('canvas').length") == 0, g, "내려받기 뒤에도 DOM [download]·canvas 0건 (임시 앵커 회수)")

        # 날짜 변경 → 새 날짜로 다시 내려받기 (DTSTART·UID·파일명 반영)
        pg.fill("[data-rctool-date]", "2027-02-01")
        pg.wait_for_timeout(300)
        with pg.expect_download(timeout=8000) as dl2:
            pg.click("[data-rctool-ics]")
        dls2 = dl2.value
        ics2 = open(dls2.path(), "rb").read().decode("utf-8")
        p2 = _ics_parse(ics2)
        ev2 = _find(p2, "VEVENT")
        ok(dls2.suggested_filename == "genrank-ott-cancel-check-2027-02-01.ics" and not p2["errors"], g, f"날짜 변경(2027-02-01) → 파일명·파싱 — {dls2.suggested_filename}")
        ok(ev2 is not None and ev2["props"]["DTSTART"][0]["value"] == "20270201T090000" and ev2["props"]["DTEND"][0]["value"] == "20270201T093000" and ev2["props"]["UID"][0]["value"] == "genrank-ott-cancel-20270201-disneyplus@layr8x.github.io", g, f"날짜 변경 → DTSTART·DTEND·UID 반영 — {ev2['props']['DTSTART'][0]['value'] if ev2 else None}")
        ok(ics2 != ics_text, g, "날짜별 .ics 내용 다름")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # H3. 시뮬 활성 → 도구 자동 펼침 · 대상 = 시뮬 해지 OTT · 텍스트·.ics 에 해지 시뮬 반영
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", accept_downloads=True, permissions=["clipboard-read", "clipboard-write"], locale="ko-KR")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "H3·시뮬자동열림"
        pg.click('[data-sim-toggle="disneyplus"]')
        pg.wait_for_timeout(700)
        d = js(pg, """() => { const q = (s) => document.querySelector(s); const t = q('#rcptTools'); return {sim: !!q('.rcpt__sim'), open: q('[data-rcpt-tools]').open, vis: t ? t.offsetParent !== null : false, target: q('[data-rctool-target]') ? q('[data-rctool-target]').textContent.trim() : null, link: q('[data-rctool-link]') ? q('[data-rctool-link]').getAttribute('href') : null, toolH: t ? Math.round(t.getBoundingClientRect().height) : 0}; }""")
        ok(d["sim"] is True and d["open"] is True and d["vis"] is True and d["toolH"] > 250, g, f"[해지해 보기] → 시뮬 띠 + 해지 실행 도구 자동 펼침 — {d}")
        ok(d["target"] == "디즈니+" and d["link"] == "https://help.disneyplus.com/ko/article/disneyplus-cancel", g, f"시뮬 대상 = 해지 시뮬 OTT 디즈니+ · 공식 링크 유지 — {d}")
        exp_sim_text = rc.receipt_text(rc.compute_receipt(DS, PRICING, DEMO_ST), rc.compute_cancel_sim(DS, PRICING, DEMO_ST, ["disneyplus"]))
        pg.click("[data-rctool-copytext]")
        pg.wait_for_timeout(500)
        clip2 = js(pg, "() => navigator.clipboard.readText()")
        ok(clip2 == exp_sim_text and "해지 시뮬: 디즈니+를 해지하면 연 ₩84,000 절약 · 잃는 AI 1위 0편(없음) · 전체 17편 → 17편 (변화 없음) · 해지 후 월 ₩5,500 · 연 ₩66,000" in clip2 and "교체 처방:" not in clip2, g, f"시뮬 중 텍스트 영수증 — 해지 시뮬 줄 포함 · 교체 처방 줄 없음 — {clip2[:160]!r}")
        with pg.expect_download(timeout=8000) as dl3:
            pg.click("[data-rctool-ics]")
        ics3 = open(dl3.value.path(), "rb").read().decode("utf-8")
        p3 = _ics_parse(ics3)
        ev3 = _find(p3, "VEVENT")
        ok(not p3["errors"] and ev3 is not None and ev3["props"]["SUMMARY"][0]["value"] == "OTT 해지 점검 — 디즈니+" and "해지 시뮬: 디즈니+를 해지하면" in ev3["props"]["DESCRIPTION"][0]["value"], g, ".ics(시뮬) — SUMMARY 디즈니+ · DESCRIPTION 해지 시뮬 줄 · 파싱 오류 0")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # H4. 교체 처방 적용 뒤(넷플릭스 단독) — 대상 = 현재 조합 넷플릭스 · 링크·텍스트·ics 반영
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", accept_downloads=True, permissions=["clipboard-read", "clipboard-write"], locale="ko-KR")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "H4·적용뒤"
        pg.click("[data-swap-apply]")
        pg.wait_for_timeout(700)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(500)
        d = js(pg, """() => { const q = (s) => document.querySelector(s); return {open: q('[data-rcpt-tools]').open, target: q('[data-rctool-target]') ? q('[data-rctool-target]').textContent.trim() : null, link: q('[data-rctool-link]') ? q('[data-rctool-link]').getAttribute('href') : null, linkTxt: q('[data-rctool-link]') ? q('[data-rctool-link]').innerText.replace(/\\s+/g, ' ').trim() : null, demo: q('[data-receipt]').dataset.demo, saved: localStorage.getItem('gr-ott:otts')}; }""")
        ok(d["open"] is True and d["target"] == "넷플릭스" and d["link"] == "https://help.netflix.com/ko/node/407" and "넷플릭스 고객센터 — 해지 방법" in (d["linkTxt"] or ""), g, f"[이 조합 적용하기] → 넷플릭스 단독: 도구 대상 넷플릭스 · 공식 링크 넷플릭스 고객센터 — {d}")
        ok(d["demo"] == "0" and d["saved"] == '["netflix"]', g, f"적용 뒤 실제 선택으로 저장 — {d['saved']!r}")
        pg.click("[data-rctool-copytext]")
        pg.wait_for_timeout(500)
        clip3 = js(pg, "() => navigator.clipboard.readText()")
        sl = clip3.split("\n")
        ok(sl[1] == "현재 조합: 넷플릭스 (월 ₩7,000 · 연 ₩84,000)" and "판정: 편당 ₩280" in clip3 and "파레토 최적: 동일 예산 최강 조합" in clip3 and "내 영수증: https://layr8x.github.io/genrank-ott/?ott=netflix" in clip3 and "교체 처방:" not in clip3, g, f"적용 뒤 텍스트 영수증 — 넷플릭스 단독 · 편당 ₩280 · 파레토 최적 — {clip3!r}")
        with pg.expect_download(timeout=8000) as dl4:
            pg.click("[data-rctool-ics]")
        ics4 = open(dl4.value.path(), "rb").read().decode("utf-8")
        p4 = _ics_parse(ics4)
        ev4 = _find(p4, "VEVENT")
        ok(not p4["errors"] and ev4 is not None and ev4["props"]["SUMMARY"][0]["value"] == "OTT 해지 점검 — 넷플릭스" and "https://help.netflix.com/ko/node/407" in ev4["props"]["DESCRIPTION"][0]["value"] and ev4["props"]["UID"][0]["value"].endswith("-20270104-netflix@layr8x.github.io"), g, f".ics(넷플릭스) — SUMMARY·공식 링크·UID — {ev4['props']['UID'][0]['value'] if ev4 else None}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # H5. 구독 없음 — 도구 없음(해지할 OTT 없음) · 복사 버튼은 전체 폭 유지
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=none", errs, bad)
        g = "H5·구독없음"
        d = js(pg, """() => { const q = (s) => document.querySelector(s); const c = q('.rcpt__copy'); const a = q('.rcpt__acts'); return {tools: !!q('[data-rcpt-tools]'), copyW: c ? Math.round(c.getBoundingClientRect().width) : null, actsW: a ? Math.round(a.getBoundingClientRect().width) : null, txt: q('.rcpt__copy') ? q('.rcpt__copy').textContent.trim() : null}; }""")
        ok(d["tools"] is False and d["txt"] == "이 판정 링크 복사" and d["copyW"] == d["actsW"], g, f"구독 없음에는 해지 실행 도구 없음 · 복사 버튼 전체 폭 — {d}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # H6. 부록 주간 탭 「이번 주 한눈에」 — 「7곳 최저 유료」 1줄 (1440 · 390)
        for w, h in ((1440, 900), (390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            g = f"H6·주간한줄{w}"
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(500)
            pg.click('[data-appx-tab="weekly"]')
            pg.wait_for_timeout(800)
            d = js(pg, """() => {
              const cell = document.querySelector('.weekly .wsum__cell[data-wsum="checked"]');
              const cs = cell.querySelector('.wsum__cs'); const cv = cell.querySelector('.wsum__cv');
              const rb = cs.getBoundingClientRect(); const rv = cv.getBoundingClientRect(); const st = getComputedStyle(cs);
              const cb = cell.getBoundingClientRect();
              return {txt: cs.textContent.trim(), ws: st.whiteSpace, h: Math.round(rb.height * 10) / 10, w: Math.round(rb.width), sw: cs.scrollWidth, cw: cs.clientWidth,
                rects: cs.getClientRects().length, top: Math.round(rb.top), bottom: Math.round(rb.bottom), cvb: Math.round(rv.bottom), cvTop: Math.round(rv.top),
                cellW: Math.round(cb.width), cellSW: cell.scrollWidth, cellCW: cell.clientWidth, cellH: Math.round(cb.height),
                cvTxt: cv.textContent.trim(), fs: parseFloat(st.fontSize)};
            }""")
            ok(d["txt"] == "7곳 최저 유료" and d["cvTxt"] == "2027-01-01", g, f"요금 기준일 칸 문구 — {d['cvTxt']!r} / {d['txt']!r}")
            ok(d["ws"] == "nowrap" and d["rects"] == 1 and d["h"] <= 16 and d["sw"] <= d["cw"] + 1, g, f"「7곳 최저 유료」 한 줄 표시 — nowrap {d['ws']} · 상자 {d['rects']}개 · 높이 {d['h']}px ≤ 16 · 넘침 {d['sw']}/{d['cw']} · 글자 {d['fs']}px")
            ok(d["cellSW"] <= d["cellCW"] + 1, g, f"칸 가로 넘침 0 — cell scroll {d['cellSW']} ≤ {d['cellCW']}")
            if w >= 768:
                ok(d["top"] >= d["cvb"] - 1, g, f"「7곳 최저 유료」가 값 아래 자기 줄에 온전히 (top {d['top']} ≥ 값 bottom {d['cvb']}) — 값 옆에서 쪼개지지 않는다")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # ── I. v14 — ① 중복 구독(겹침) 1줄 ② 교체 비교 1탭 ③ OTT별 체크리스트·점검일·D-day ④ v1 마이그레이션
        #            ⑤ 「울려요」 외톨이 제거 ⑥ localStorage 차단 폴백 ⑦ fetch 실패·오프라인·번들 차단·신선도 경고
        #            ⑧ 신규 요소 WCAG AA 대비·자간·focus-visible ⑨ 5해상도 폴드 ⑩ GenRank 링크·SEO·JSON-LD
        def _model(st):
            return rc.compute_receipt(DS, PRICING, st)

        # I1. 중복 구독(겹침) 줄 — 예시(티빙+디즈니+) 0편 / 넷플릭스+티빙 9편 중복 경고
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "I1·겹침"

        def ov_state():
            return js(pg, """() => { const e = document.querySelector('[data-rcpt-overlap]'); if (!e) return null; const t = e.querySelector('.rcpt__ovtxt'); const tag = e.querySelector('.rcpt__ovtag'); const r = e.getBoundingClientRect(); const rx = document.querySelector('[data-rcpt-rx]').getBoundingClientRect(); const tot = document.querySelector('.rcpt__totals').getBoundingClientRect(); return {dup: e.dataset.dup, net: e.dataset.net, top1dup: e.dataset.top1dup, text: t ? t.textContent.trim() : '', tag: tag ? tag.textContent.trim() : '', tagBg: tag ? getComputedStyle(tag).backgroundColor : null, title: e.getAttribute('title'), top: Math.round(r.top), bottom: Math.round(r.bottom), h: Math.round(r.height), rxTop: Math.round(rx.top), totBottom: Math.round(tot.bottom), fs: parseFloat(getComputedStyle(e).fontSize)}; }""")

        o0 = ov_state()
        ok(o0 is not None and o0["dup"] == "0" and o0["net"] == "0" and o0["top1dup"] == "0" and o0["text"] == "겹침 0편 — 실질 순증 0편" and o0["tag"] == "2곳 합계", g, f"예시(티빙+디즈니+) 겹침 줄 — {o0}")
        ok(o0 is not None and o0["totBottom"] <= o0["top"] and o0["bottom"] <= o0["rxTop"], g, f"겹침 줄 위치 — 합계 아래 · 처방 위 ({o0['totBottom']} ≤ {o0['top']} … {o0['bottom']} ≤ {o0['rxTop']})")
        ok("합집합" in (o0["title"] or "") and "중복 슬롯" in (o0["title"] or "") and "가장 넓은 단일 OTT" in (o0["title"] or ""), g, f"겹침 줄 title — 계산 근거 (합집합·중복 슬롯·단일 최대) — {o0['title']!r}")
        ov_n = _model({"otts": ["netflix", "tving"], "none": False})["overlap"]
        pg.goto(base + "?ott=netflix,tving", wait_until="networkidle")
        pg.wait_for_timeout(450)
        o1 = ov_state()
        ok(o1 is not None and (o1["dup"], o1["net"], o1["top1dup"]) == (str(ov_n["dup"]), str(ov_n["net"]), str(ov_n["top1_dup"])) and o1["dup"] == "9" and o1["net"] == "8" and o1["top1dup"] == "2", g, f"넷플릭스+티빙 겹침 — Python 실측 {ov_n['dup']}/{ov_n['top1_dup']}/{ov_n['net']} == 화면 {o1}")
        ok(o1 is not None and o1["tag"] == "중복 구독" and o1["tagBg"] == "rgb(179, 38, 30)" and o1["text"] == "겹침 9편(AI 1위 2편) — 실질 순증 8편", g, f"중복 구독 경고 배지(빨간 잉크) + 문장 — {o1}")
        pg.goto(base + "?ott=netflix,tving,wavve", wait_until="networkidle")
        pg.wait_for_timeout(450)
        ov_3 = _model({"otts": ["netflix", "tving", "wavve"], "none": False})["overlap"]
        o3 = ov_state()
        ok(o3 is not None and o3["dup"] == str(ov_3["dup"]) and o3["net"] == str(ov_3["net"]) and o3["text"] == ov_3["text"] and int(o3["dup"]) <= int(ov_3["extra"]), g, f"3곳(넷플릭스+티빙+웨이브) 겹침 {ov_3['dup']}편(중복 슬롯 {ov_3['extra']}) — {o3}")
        pg.goto(base + "?ott=netflix", wait_until="networkidle")
        pg.wait_for_timeout(450)
        ok(ov_state() is None, g, "1곳(넷플릭스)만 고르면 겹침 줄 없음")
        pg.goto(base + "?ott=none", wait_until="networkidle")
        pg.wait_for_timeout(450)
        ok(ov_state() is None, g, "구독 없음엔 겹침 줄 없음")
        pg.goto(base + "?ott=tving,disneyplus", wait_until="networkidle")
        pg.wait_for_timeout(450)
        pg.click('#receipt [data-sim-toggle="disneyplus"]')
        pg.wait_for_timeout(450)
        ok(ov_state() is None, g, "해지 시뮬 중에는 겹침 줄 숨김")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # I2. 교체 비교 1탭 — 알약 클릭 → 현재 vs 넷플릭스 4지표 (Python 실측과 일치)
        g = "I2·교체비교"
        fx_td = _model({"otts": ["tving", "disneyplus"], "none": False})
        sw_rows = [(r["key"], r["label"], r["from"], r["to"], r["delta"], r["dir"]) for r in fx_td["swap"]["compare"]["rows"]]
        for w, h in ((1440, 900), (390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            g2 = f"{g}{w}"
            d0 = js(pg, """() => { const c = document.querySelector('[data-rcpt-cmp]'); const p = document.querySelector('[data-rcpt-pareto]'); if (!c) return null; const cr = c.getBoundingClientRect(); const pr = p.getBoundingClientRect(); const s = c.querySelector('summary'); return {open: c.open, to: c.dataset.to, sum: s.innerText.replace(/\\s+/g, ' ').trim(), vis: s.getBoundingClientRect().width > 0, cw: Math.round(cr.width), ch: Math.round(cr.height), top: Math.round(cr.top), bottom: Math.round(cr.bottom), sameRow: Math.abs(Math.round(cr.top) - Math.round(pr.top)) <= 1, gap: Math.round(cr.left - pr.right), paperBottom: Math.round(document.querySelector('.rcpt__paper').getBoundingClientRect().bottom)}; }""")
            ok(d0 is not None and d0["open"] is False and d0["to"] == "netflix" and d0["sameRow"] and d0["gap"] >= 4 and d0["ch"] <= 40, g2, f"교체 비교 알약 — 파레토 알약 옆 같은 줄 · 접힘 한 줄 (v17 제2막 청구서 아래) — {d0}")
            ok(d0 is not None and (("교체 비교" in d0["sum"] and "현재 vs 넷플릭스" in d0["sum"]) if w >= 768 else ("교체 비교" in d0["sum"] and "vs 넷플릭스" in d0["sum"])), g2, f"교체 비교 요약 문구 — {d0['sum'] if d0 else None!r}")
            pg.click("[data-rcpt-cmp] summary")
            pg.wait_for_timeout(450)
            d1 = js(pg, """() => { const c = document.querySelector('[data-rcpt-cmp]'); const pn = c.querySelector('.rcpt__cmp'); const pr = pn.getBoundingClientRect(); const more = document.querySelector('.hx__more').getBoundingClientRect(); const rows = Array.from(c.querySelectorAll('.rcpt__cmprow')).map((r) => ({key: r.dataset.cmpRow, label: r.querySelector('.rcpt__cmpl').textContent.trim(), from: r.querySelector('.rcpt__cmpv--from').textContent.trim(), to: r.querySelector('.rcpt__cmpv--to').textContent.trim(), delta: r.querySelector('.rcpt__cmpd').textContent.trim(), dir: r.dataset.dir, dcls: r.querySelector('.rcpt__cmpd').className})); const over = Array.from(c.querySelectorAll('*')).filter((e) => e.scrollWidth > e.clientWidth + 1).length; return {open: c.open, vis: pn.offsetParent !== null, w: Math.round(pr.width), l: Math.round(pr.left), r: Math.round(pr.right), moreL: Math.round(more.left), moreR: Math.round(more.right), rows, head: pn.querySelector('.rcpt__cmphead').innerText.replace(/\\s+/g, ' ').trim(), over, sw: document.documentElement.scrollWidth, iw: window.innerWidth, parH: Math.round(document.querySelector('[data-rcpt-pareto]').getBoundingClientRect().height)}; }""")
            ok(d1["open"] is True and d1["vis"] and abs(d1["l"] - d1["moreL"]) <= 1 and abs(d1["r"] - d1["moreR"]) <= 1 and d1["w"] >= 240, g2, f"알약 클릭 → 비교 패널 펼침 · 알약 줄 전체 폭 — {d1['l']}..{d1['r']} / more {d1['moreL']}..{d1['moreR']} (w {d1['w']})")
            ok(d1["parH"] <= 40, g2, f"비교를 펼쳐도 파레토 알약은 한 줄 그대로 — {d1['parH']}px")
            got_rows = [(r["key"], r["label"], r["from"], r["to"], r["delta"], r["dir"]) for r in d1["rows"]]
            ok(got_rows == sw_rows, g2, f"4지표 == Python 실측 — 화면 {got_rows} / 기대 {sw_rows}")
            ok(got_rows == [("yearly", "연 비용", "₩150,000", "₩84,000", "−₩66,000", "good"), ("per", "편당 가격", "₩735", "₩280", "−₩455", "good"), ("top1", "AI 1위", "3/9", "7/9", "+4편", "good"), ("all", "전체 편수", "17/44", "25/44", "+8편", "good")], g2, f"교체 비교 핀값 — 연·편당·AI 1위·전체 — {got_rows}")
            ok("현재 티빙+디즈니+" in d1["head"] and "교체 넷플릭스" in d1["head"] and d1["over"] == 0 and d1["sw"] <= d1["iw"], g2, f"비교 패널 머리 — 현재/교체 · 넘침 0 — {d1['head']!r} over {d1['over']}")
            ok(all("rcpt__cmpd--good" in r["dcls"] or "rcpt__cmpd--same" in r["dcls"] or "rcpt__cmpd--bad" in r["dcls"] for r in d1["rows"]), g2, "개선/동일/악화 색 구분 클래스")
            ok(len(errs) == 0, g2, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        ok(js(pg, "() => !!document.querySelector('[data-rcpt-cmp]')") is True, g, "교체 처방 있는 예시 상태엔 교체 비교 알약 존재")
        pg.click("[data-swap-apply]")
        pg.wait_for_timeout(600)
        d2 = js(pg, """() => ({cmp: !!document.querySelector('[data-rcpt-cmp]'), par: !!document.querySelector('[data-rcpt-pareto]'), moreKids: document.querySelectorAll('.hx__more > *').length, parW: document.querySelector('.hx__more > *') ? Math.round(document.querySelector('.hx__more > *').getBoundingClientRect().width) : null, saved: localStorage.getItem('gr-ott:otts')})""")
        ok(d2["cmp"] is False and d2["par"] is True and d2["moreKids"] == 1 and d2["parW"] >= 480 and d2["saved"] == '["netflix"]', g, f"[이 조합 적용하기] → 교체 처방·비교 알약 사라짐 · 파레토 알약 혼자 전체 폭 — {d2}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # I3. OTT별 체크리스트·점검일 저장(localStorage v2) + D-day 배지 + 새로고침 복원
        g = "I3·OTT별체크"
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", locale="ko-KR")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(400)
        pg.check('[data-rctool-check="watch"]')
        pg.check('[data-rctool-check="billing"]')
        pg.wait_for_timeout(300)
        s1 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), v2: localStorage.getItem('gr-ott:cancel_check_v2'), v1: localStorage.getItem('gr-ott:cancel_check'), sum: document.querySelector('[data-rctool-summary]').textContent.trim(), ddk: document.querySelector('[data-rctool-ddk]').textContent.trim(), dd: document.querySelector('[data-rctool-dday]').textContent.trim(), saved: document.querySelector('[data-rctool-dday]').dataset.saved, woDd: document.querySelector('[data-rcpt-dday]').textContent.trim(), woSaved: document.querySelector('[data-rcpt-dday]').dataset.saved})""")
        ok(s1["prog"] == "확인 2/4" and s1["v2"] == '{"version":2,"otts":{"disneyplus":{"checks":{"watch":true,"billing":true},"date":""}}}' and s1["v1"] is None, g, f"OTT별 체크 → v2 저장(디즈니+) — {s1}")
        _ddy = rc.dday_info(rc.default_check_date())
        ok(s1["sum"] == f"확인 2/4 · {_ddy['label']}" and s1["ddk"] == "다음 점검일" and s1["dd"] == _ddy["text"] and s1["saved"] == "0", g, f"요약줄·도구 머리 D-day — {s1['sum']!r} / {s1['ddk']} {s1['dd']} (saved {s1['saved']})")
        ok(s1["woDd"] == f"점검 {_ddy['label']}" and s1["woSaved"] == "0", g, f"첫 화면 WoW 줄 D-day 배지 — {s1['woDd']!r} saved {s1['woSaved']}")
        pg.fill("[data-rctool-date]", "2027-01-05")
        pg.wait_for_timeout(400)
        exp_dd = rc.dday_info("2027-01-05", None)
        s2 = js(pg, """() => ({v2: JSON.parse(localStorage.getItem('gr-ott:cancel_check_v2') || 'null'), ddk: document.querySelector('[data-rctool-ddk]').textContent.trim(), dd: document.querySelector('[data-rctool-dday]').textContent.trim(), saved: document.querySelector('[data-rctool-dday]').dataset.saved, days: document.querySelector('[data-rctool-dday]').dataset.days, sum: document.querySelector('[data-rctool-summary]').textContent.trim(), woDd: document.querySelector('[data-rcpt-dday]').textContent.trim(), woSaved: document.querySelector('[data-rcpt-dday]').dataset.saved, woDays: document.querySelector('[data-rcpt-dday]').dataset.days, woTitle: document.querySelector('[data-rcpt-dday]').getAttribute('title')})""")
        ok(s2["v2"]["otts"]["disneyplus"]["date"] == "2027-01-05" and s2["v2"]["otts"]["disneyplus"]["checks"] == {"watch": True, "billing": True}, g, f"점검일 저장 — v2 disneyplus.date = 2027-01-05 (체크 유지) — {s2['v2']}")
        ok(s2["ddk"] == "내 점검일" and s2["dd"] == f'{exp_dd["label"]} · 1월 5일 점검 예정' and s2["saved"] == "1" and s2["days"] == str(exp_dd["days"]), g, f"저장한 점검일 → 내 점검일 {exp_dd['label']} — {s2['dd']} (saved {s2['saved']})")
        ok(s2["sum"] == f'확인 2/4 · {exp_dd["label"]}' and s2["woDd"] == f'점검 {exp_dd["label"]}' and s2["woSaved"] == "1" and s2["woDays"] == str(exp_dd["days"]) and f"내 점검일 {exp_dd['long']}" in (s2["woTitle"] or ""), g, f"첫 화면 배지도 저장 점검일로 — {s2['woDd']} · {s2['woTitle']!r}")
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("[data-receipt]")
        pg.wait_for_timeout(500)
        s3 = js(pg, """() => ({open: document.querySelector('[data-rcpt-tools]').open, sum: document.querySelector('[data-rctool-summary]').textContent.trim(), woDd: document.querySelector('[data-rcpt-dday]').textContent.trim(), date: document.querySelector('[data-rctool-date]').value})""")
        ok(s3["open"] is False and s3["sum"] == f'확인 2/4 · {exp_dd["label"]}' and s3["woDd"] == f'점검 {exp_dd["label"]}' and s3["date"] == "2027-01-05", g, f"새로고침 후 유지 — 요약 {s3['sum']!r} · WoW {s3['woDd']!r} · 점검일 입력 {s3['date']}")
        pg.goto(base + "?ott=netflix,tving", wait_until="networkidle")
        pg.wait_for_timeout(500)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(400)
        m1 = js(pg, """() => ({targets: document.querySelector('[data-rctool-targets]').dataset.rctoolTargets, otts: Array.from(document.querySelectorAll('[data-rctool-ott]')).map((e) => [e.dataset.rctoolOtt, e.textContent.trim(), e.getAttribute('aria-pressed'), e.className]), prog: document.querySelector('[data-rctool-prog]').textContent.trim(), checks: Array.from(document.querySelectorAll('[data-rctool-check]')).filter((e) => e.checked).length, date: document.querySelector('[data-rctool-date]').value, ddk: document.querySelector('[data-rctool-ddk]').textContent.trim()})""")
        ok(m1["targets"] == "netflix,tving" and ["netflix", "넷플릭스", "true", "rctool__ott is-on"] in m1["otts"] and [x[0] for x in m1["otts"]] == ["netflix", "tving"] and m1["prog"] == "확인 0/4" and m1["checks"] == 0 and m1["date"] == rc.default_check_date() and m1["ddk"] == "다음 점검일", g, f"넷플릭스+티빙 — OTT별 알약 2개 · 넷플릭스 0/4(디즈니+ 체크와 독립) · 기본 점검일 — {m1}")
        pg.click('[data-rctool-ott="tving"]')
        pg.wait_for_timeout(250)
        pg.check('[data-rctool-check="contract"]')
        pg.wait_for_timeout(300)
        pg.fill("[data-rctool-date]", "2027-02-01")
        pg.wait_for_timeout(300)
        m2 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), v2: JSON.parse(localStorage.getItem('gr-ott:cancel_check_v2') || 'null'), pressed: Array.from(document.querySelectorAll('[data-rctool-ott]')).map((e) => [e.dataset.rctoolOtt, e.getAttribute('aria-pressed')])})""")
        ok(m2["prog"] == "확인 1/4" and m2["pressed"] == [["netflix", "false"], ["tving", "true"]] and m2["v2"]["otts"]["tving"] == {"checks": {"contract": True}, "date": "2027-02-01"} and m2["v2"]["otts"]["disneyplus"]["checks"] == {"watch": True, "billing": True} and m2["v2"]["otts"]["disneyplus"]["date"] == "2027-01-05", g, f"티빙 알약 → 티빙 체크·점검일 따로 저장 · 디즈니+ 그대로 — {m2}")
        pg.click('[data-rctool-ott="netflix"]')
        pg.wait_for_timeout(250)
        ok(js(pg, "() => document.querySelector('[data-rctool-prog]').textContent.trim()") == "확인 0/4", g, "넷플릭스 알약 → 0/4 (티빙 체크 안 섞임)")
        pg.goto(base + "?ott=tving,disneyplus", wait_until="networkidle")
        pg.wait_for_timeout(500)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(350)
        m3 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), date: document.querySelector('[data-rctool-date]').value, checked: Array.from(document.querySelectorAll('[data-rctool-check]')).filter((e) => e.checked).map((e) => e.dataset.rctoolCheck)})""")
        ok(m3["prog"] == "확인 2/4" and m3["date"] == "2027-01-05" and m3["checked"] == ["watch", "billing"], g, f"디즈니+ 로 돌아오면 그대로 2/4 · 점검일 2027-01-05 — {m3}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # I4. v13.4 전역 키(gr-ott:cancel_check) → OTT별 v2 마이그레이션 (1회 · 새로고침 유지)
        g = "I4·마이그레이션"
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script("try { if (!localStorage.getItem('gr-ott:cancel_check_v2')) localStorage.setItem('gr-ott:cancel_check', JSON.stringify({watch:true,billing:true})); } catch (e) {}")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(400)
        g1 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), checked: Array.from(document.querySelectorAll('[data-rctool-check]')).filter((e) => e.checked).map((e) => e.dataset.rctoolCheck), v2: localStorage.getItem('gr-ott:cancel_check_v2'), v1: localStorage.getItem('gr-ott:cancel_check'), sum: document.querySelector('[data-rctool-summary]').textContent.trim()})""")
        ok(g1["prog"] == "확인 2/4" and g1["checked"] == ["watch", "billing"] and g1["v2"] == '{"version":2,"otts":{"disneyplus":{"checks":{"watch":true,"billing":true},"date":""}}}' and g1["v1"] == '{"watch":true,"billing":true}' and g1["sum"] == f"확인 2/4 · {rc.dday_info(rc.default_check_date())['label']}", g, f"v1 전역 체크 → 첫 대상(디즈니+) v2 로 마이그레이션 · v1 원본 보존 — {g1}")
        pg.reload(wait_until="networkidle")
        pg.wait_for_selector("[data-receipt]")
        pg.wait_for_timeout(500)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(350)
        g2 = js(pg, "() => document.querySelector('[data-rctool-prog]').textContent.trim()")
        ok(g2 == "확인 2/4", g, f"마이그레이션 뒤 새로고침 — 확인 2/4 유지 ({g2})")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # I5. 「울려요」 외톨이 줄바꿈 제거 — 1440 · 390 · 320 (도구 각주 줄 수·마지막 줄 폭)
        g = "I5·외톨이제거"
        for w, h in ((1440, 900), (390, 844), (320, 720)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            pg.click("[data-rctool-toggle]")
            pg.wait_for_timeout(450)
            n = js(pg, """() => { const e = document.querySelector('.rctool__note'); const r = document.createRange(); r.selectNodeContents(e); const rects = Array.from(r.getClientRects()).map((x) => ({l: Math.round(x.left), r: Math.round(x.right), t: Math.round(x.top), w: Math.round(x.width)})); const box = e.getBoundingClientRect(); const lines = []; rects.forEach((x) => { const hit = lines.find((ln) => Math.abs(ln.t - x.t) < 4); if (hit) { hit.l = Math.min(hit.l, x.l); hit.r = Math.max(hit.r, x.r); } else lines.push({l: x.l, r: x.r, t: x.t}); }); const cs = getComputedStyle(e); return {text: e.innerText.replace(/\\s+/g, ' ').trim(), lines: lines.map((ln) => ({w: ln.r - ln.l, t: ln.t})), w: Math.round(box.width), fs: parseFloat(cs.fontSize), sw: e.scrollWidth, cw: e.clientWidth}; }""")
            ok("울려요" not in n["text"] and "알림이 등록돼요" in n["text"] and "09:00(KST)" in n["text"], g + str(w), f"각주 문구 — 「울려요」 제거 · 점검일 09:00(KST) 알림 등록 안내 — {n['text'][-44:]!r}")
            ok(len(n["lines"]) in (1, 2) and n["sw"] <= n["cw"] + 1 and n["lines"][-1]["w"] >= n["w"] * 0.32, g + str(w), f"외톨이 줄 없음 — {len(n['lines'])}줄 · 마지막 줄 폭 {n['lines'][-1]['w'] if n['lines'] else 0}px ≥ {round(n['w'] * 0.32)}px (박스 {n['w']}px) · {n['lines']}")
            if w == 1440:
                ok(len(n["lines"]) == 1, g + str(w), f"데스크톱 1줄 — {n['lines']}")
            ok(len(errs) == 0, g + str(w), f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # I6. localStorage 차단(프라이빗 모드) — 앱이 깨지지 않고 메모리로 동작
        g = "I6·저장차단"
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.add_init_script("Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('The operation is insecure.', 'SecurityError'); } });")
        errs, bad = [], []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(600)
        ok(js(pg, "() => { try { localStorage.getItem('x'); return false; } catch (e) { return true; } }") is True, g, "테스트 환경 — localStorage 접근이 실제로 차단됨(SecurityError)")
        d = js(pg, """() => ({rcpt: !!document.querySelector('#receipt'), hval: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null, chips: document.querySelectorAll('#ottChips button').length, boundary: !!document.querySelector('[data-error-boundary]')})""")
        ok(d["rcpt"] and d["hval"] == "₩84,000" and d["chips"] >= 8 and d["boundary"] is False and len(errs) == 0, g, f"localStorage 차단 상태에서 첫 화면 정상 렌더 · 오류 경계 없음 — {d} errs {errs[:2]}")
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(350)
        pg.click('#ottChips button:has-text("구독 없음")')
        pg.wait_for_timeout(350)
        d2 = js(pg, """() => ({mode: document.querySelector('[data-receipt]').dataset.mode, boundary: !!document.querySelector('[data-error-boundary]'), hval: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null})""")
        ok(d2["mode"] == "none" and d2["hval"] == "₩0" and d2["boundary"] is False and len(errs) == 0, g, f"저장 불가 상태에서도 선택·계산 동작(구독 없음) — {d2} errs {errs[:2]}")
        pg.goto(base, wait_until="networkidle")
        pg.wait_for_timeout(450)
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(400)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(450)
        pg.check('[data-rctool-check="watch"]')
        pg.wait_for_timeout(300)
        pg.fill("[data-rctool-date]", "2027-01-06")
        pg.wait_for_timeout(350)
        d3 = js(pg, """() => ({prog: document.querySelector('[data-rctool-prog]').textContent.trim(), dd: document.querySelector('[data-rctool-dday]').textContent.trim(), saved: document.querySelector('[data-rctool-dday]').dataset.saved, boundary: !!document.querySelector('[data-error-boundary]')})""")
        ok(d3["prog"] == "확인 1/4" and "1월 6일" in d3["dd"] and d3["saved"] == "1" and d3["boundary"] is False and len(errs) == 0, g, f"저장 불가 상태에서도 도구 체크·점검일이 메모리로 동작 — {d3} errs {errs[:2]}")
        ctx.close()

        # I7. fetch 실패(신선도 확인) → 한국어 안내 + [다시 시도] / 오프라인 / 번들 차단(SSR) / 오래된 데이터 경고
        g = "I7·오류방어"
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        ctx.route("**/assets/freshness.json", lambda route: route.abort())
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_timeout(700)
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(400)
        pg.click('[data-appx-tab="source"]')
        pg.wait_for_timeout(1200)
        f1 = js(pg, """() => ({state: document.querySelector('[data-fresh]').dataset.freshState, msg: document.querySelector('#freshMsg').innerText.replace(/\\s+/g, ' ').trim(), btn: document.querySelector('#freshCheck').innerText.trim(), role: document.querySelector('#freshMsg').getAttribute('role'), rcpt: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null})""")
        ok(f1["state"] == "error" and "최신 확인에 실패했어요" in f1["msg"] and "계속 볼 수 있어요" in f1["msg"] and f1["btn"] == "다시 시도" and f1["role"] == "alert" and f1["rcpt"] == "₩84,000", g, f"freshness fetch 실패 → 한국어 안내 + [다시 시도] · 영수증은 그대로 — {f1}")
        ctx.unroute("**/assets/freshness.json")
        pg.click("#freshCheck")
        pg.wait_for_timeout(1200)
        f2 = js(pg, """() => ({state: document.querySelector('[data-fresh]').dataset.freshState, msg: document.querySelector('#freshMsg').innerText.replace(/\\s+/g, ' ').trim(), btn: document.querySelector('#freshCheck').innerText.trim(), ok: !!document.querySelector('[data-fresh-ok]')})""")
        ok(f2["state"] == "ok" and "방금 확인했어요" in f2["msg"] and f2["btn"] == "최신 확인" and f2["ok"] is True, g, f"[다시 시도] → 정상 확인 — {f2}")
        ctx.set_offline(True)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.click('#ottChips button:has-text("티빙")')
        pg.wait_for_timeout(400)
        pg.click('#ottChips button:has-text("디즈니+")')
        pg.wait_for_timeout(400)
        f3 = js(pg, """() => ({hval: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null, items: Array.from(document.querySelectorAll('#receipt [data-rcpt-item]')).map((e) => e.dataset.rcptItem), boundary: !!document.querySelector('[data-error-boundary]')})""")
        ok(f3["items"] == ["tving", "disneyplus"] and f3["boundary"] is False and f3["hval"] == "₩84,000" and len(errs) == 0, g, f"오프라인에서도 선택·계산 동작(네트워크 호출 0) — {f3} errs {errs[:2]}")
        ctx.close()
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        ctx.route("**/assets/bundle/genrank.js", lambda route: route.abort())
        errs2, bad2 = [], []
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs2.append(str(e)))
        pg.goto(base, wait_until="domcontentloaded")
        pg.wait_for_timeout(800)
        s = js(pg, """() => ({h1: document.querySelector('#h1') ? document.querySelector('#h1').textContent.trim() : null, hval: document.querySelector('.rcpt__hval') ? document.querySelector('.rcpt__hval').textContent.trim() : null, chips: document.querySelectorAll('#ottChips button').length, appx: !!document.querySelector('#appendix'), boundary: !!document.querySelector('[data-error-boundary]'), copy: !!document.querySelector('[data-receipt-copy]')})""")
        ok(s["h1"] == "AI 추천 청문회" and s["hval"] == "₩84,000" and s["chips"] >= 8 and s["appx"] is True and s["boundary"] is False and s["copy"] is True and len(errs2) == 0, g, f"JS 번들 차단(오프라인 첫 로드) → SSR 첫 화면 그대로 — {s} errs {errs2[:2]}")
        ctx.close()
        for tag, today, expect in (("정상", "2027-01-01", False), ("경과", "2027-01-20", True)):
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            ctx.add_init_script(f"window.__GR_TODAY__ = '{today}';")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            pg.click("[data-appx-toggle]")
            pg.wait_for_timeout(400)
            pg.click('[data-appx-tab="source"]')
            pg.wait_for_timeout(1000)
            st = js(pg, """() => { const e = document.querySelector('[data-fresh-stale]'); return e ? {days: e.dataset.freshStale, txt: e.innerText.replace(/\\s+/g, ' ').trim(), vis: e.getBoundingClientRect().height > 0} : null; }""")
            if expect:
                ok(st is not None and st["vis"] and st["days"] == "20" and "20일 지났어요" in st["txt"], g, f"데이터 20일 경과 → 오래된 데이터 경고 표시 — {st}")
            else:
                ok(st is None, g, f"데이터 정상(경과 1일) → 경고 숨김 — {st}")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
            ctx.close()

        # I8. 신규 요소 WCAG AA 대비 · 금액 자간 · focus-visible (1440)
        g = "I8·접근성대비"
        CONTRAST_TOP_JS = """() => {
          const lum = (c) => { const m = c.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(',').map((x) => parseFloat(x)); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return {L: 0.2126 * f(p[0]) + 0.7152 * f(p[1]) + 0.0722 * f(p[2]), a: p.length > 3 ? p[3] : 1}; };
          const bgOf = (e) => { let n = e; while (n && n !== document.documentElement) { const cs = getComputedStyle(n); if (n.classList && n.classList.contains('rcpt__paper')) return 'rgb(243,239,230)'; const m = cs.backgroundColor.match(/rgba?\\(([^)]+)\\)/); if (m) { const p = m[1].split(',').map((x) => parseFloat(x)); const a = p.length > 3 ? p[3] : 1; if (a > 0.5) return cs.backgroundColor; } n = n.parentElement; } return 'rgb(13,14,16)'; };
          const out = [];
          document.querySelectorAll('#top *').forEach((e) => {
            if (e.closest('[hidden]') || e.closest('.sr-only') || e.closest('[aria-hidden="true"]')) return;
            const own = Array.from(e.childNodes).filter((n) => n.nodeType === 3 && n.textContent.trim()).map((n) => n.textContent.trim()).join(' ');
            if (!own) return;
            const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return;
            const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none') return;
            let op = 1, n = e; while (n && n !== document.body) { op *= parseFloat(getComputedStyle(n).opacity || '1'); n = n.parentElement; }
            if (op < 0.5) return;
            const fg = lum(cs.color), bg = lum(bgOf(e)); if (!fg || !bg) return;
            const L1 = Math.max(fg.L, bg.L), L2 = Math.min(fg.L, bg.L); const cr = (L1 + 0.05) / (L2 + 0.05);
            const fs = parseFloat(cs.fontSize), fw = parseInt(cs.fontWeight) || 400; const large = fs >= 24 || (fs >= 18.66 && fw >= 700); const need = large ? 3.0 : 4.5;
            if (cr < need) out.push([String(e.className).slice(0, 34), own.slice(0, 18), cs.color, bgOf(e), Math.round(cr * 100) / 100, fs, Math.round(r.top)]);
          });
          return out.slice(0, 14);
        }"""
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.click("[data-rcpt-cmp] summary")
        pg.wait_for_timeout(350)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(450)
        top_low = js(pg, CONTRAST_TOP_JS)
        ok(len(top_low) == 0, g, f"첫 화면 전체(영수증 + 겹침 + 비교 패널 + 도구) WCAG AA 대비 — 낮은 것 {top_low[:4]}")
        rows = js(pg, AMT_JS2, [[".rcpt__overlap", "겹침 줄", 0.008], [".rcpt__ovtxt", "겹침 문장", 0.008], [".rcpt__dday", "점검 D-day 배지", 0.015], [".rcpt__cmpv--from", "교체 비교 현재값", 0.008], [".rcpt__cmpv--to", "교체 비교 교체값", 0.008], [".rcpt__cmpd", "교체 비교 증감", 0.01], [".rctool__prog", "확인 n/4", 0.01], [".rctool__dd", "도구 D-day", 0.01], [".rctool__date", "점검일 입력", 0.01]])
        for r in rows:
            ok(not r.get("missing") and r["ls"] >= 0 and r["lsem"] >= 0.008, g, f"자간 양수 ({r['sel']}) — ls {r.get('ls')}px ({r.get('lsem')}em) · {r.get('text')!r}")
        neg2 = js(pg, """() => { const bad = []; document.querySelectorAll('#top *').forEach((e) => { if (e.children.length && !Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim())) return; const t = (e.textContent || ''); if (!/(₩|D-\\d|D-DAY|D\\+\\d)/.test(t)) return; const cs = getComputedStyle(e); const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing); if (ls < -0.001) bad.push([String(e.className).slice(0, 36), t.trim().slice(0, 20), ls]); }); return bad.slice(0, 6); }""")
        ok(len(neg2) == 0, g, f"첫 화면 금액·숫자 표시 요소 음수 자간 0건 — {neg2[:3]}")
        # focus-visible: 복사 버튼에 포커스 → 키보드 Tab 으로 도구(닫힘) → 파레토 → 교체 비교 알약까지 이동
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(350)
        pg.evaluate("() => document.querySelector('[data-receipt-copy]').focus()")
        pg.keyboard.press("Tab")
        pg.keyboard.press("Tab")
        pg.keyboard.press("Tab")
        pg.wait_for_timeout(200)
        fv2 = js(pg, """() => { const el = document.querySelector('[data-rcpt-cmp] summary'); const cs = getComputedStyle(el); return {active: document.activeElement === el, tag: document.activeElement ? document.activeElement.className : null, ow: cs.outlineWidth, os: cs.outlineStyle, oc: cs.outlineColor}; }""")
        ok(fv2["active"] and fv2["os"] != "none" and float(fv2["ow"].replace("px","") or 0) >= 1.5, g, f":focus-visible — 키보드 Tab 으로 교체 비교 알약 포커스 · outline 표시 — {fv2}")
        pg.goto(base + "?ott=netflix,tving", wait_until="networkidle")
        pg.wait_for_timeout(450)
        pg.click("[data-rctool-toggle]")
        pg.wait_for_timeout(400)
        aria = js(pg, """() => ({otts: Array.from(document.querySelectorAll('[data-rctool-ott]')).map((e) => [e.dataset.rctoolOtt, e.getAttribute('aria-pressed'), e.getAttribute('type')]), tabs: Array.from(document.querySelectorAll('#rcptTools button, #rcptTools input, #rcptTools a')).filter((e) => e.tabIndex >= 0).map((e) => e.className.split(' ')[0])})""")
        ok(aria["otts"] == [["netflix", "true", "button"], ["tving", "false", "button"]] and "rctool__ott" in aria["tabs"] and "rctool__cb" in aria["tabs"], g, f"OTT별 알약 aria-pressed · 도구 안 키보드 포커스 대상 — {aria}")
        pg.evaluate("() => document.querySelector('[data-receipt-copy]').focus()")
        pg.keyboard.press("Tab")
        pg.keyboard.press("Tab")
        pg.wait_for_timeout(200)
        fv3 = js(pg, """() => { const el = document.querySelector('[data-rctool-ott]'); const cs = getComputedStyle(el); return {active: document.activeElement === el, cl: document.activeElement ? document.activeElement.className : null, ow: cs.outlineWidth, os: cs.outlineStyle}; }""")
        ok(fv3["active"] and fv3["os"] != "none" and float(fv3["ow"].replace("px","") or 0) >= 1.5, g, f":focus-visible — OTT별 알약 키보드 포커스 outline — {fv3}")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # I9. 5해상도 첫 화면 폴드 — 1440×900 · 1280×800 · 1024×768 · 390×844 · 320×720
        g = "I9·5해상도폴드"
        for w, h in ((1440, 900), (1280, 800), (1024, 768), (390, 844), (320, 720)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base, errs, bad)
            d = js(pg, """() => { const q = (s) => document.querySelector(s); const b = (s) => { const e = q(s); if (!e) return null; const r = e.getBoundingClientRect(); return {t: Math.round(r.top), b: Math.round(r.bottom), h: Math.round(r.height), w: Math.round(r.width), l: Math.round(r.left), r: Math.round(r.right)}; }; const fold = window.innerHeight; const straddle = []; document.querySelectorAll('#top *').forEach((e) => { const r = e.getBoundingClientRect(); if (r.width === 0 || r.height === 0) return; if (!(r.top < fold && r.bottom > fold)) return; const dd = e.closest('details'); if (dd && !dd.open && !e.closest('summary')) return; const cs = getComputedStyle(e); if (cs.visibility === 'hidden' || cs.display === 'none' || cs.contentVisibility === 'hidden') return; const own = Array.from(e.childNodes).some((n) => n.nodeType === 3 && n.textContent.trim()); const ctrl = /^(BUTTON|SUMMARY|A|INPUT|LABEL|IMG|SVG)$/.test(e.tagName); if (!own && !ctrl) return; straddle.push(String(e.className).slice(0, 30)); }); const ov = q('[data-rcpt-overlap]'); return {fold, tm: b('.tm'), bench: b('.bench'), court: b('#court'), rcpt: b('#receipt'), pills: b('.hx__more'), pareto: b('[data-rcpt-pareto]'), cmp: b('[data-rcpt-cmp]'), ov: ov ? {t: Math.round(ov.getBoundingClientRect().top), b: Math.round(ov.getBoundingClientRect().bottom), h: Math.round(ov.getBoundingClientRect().height)} : null, ovOver: ov ? ov.scrollWidth - ov.clientWidth : null, wow: b('.rcpt__wow'), dday: b('[data-rcpt-dday]'), ddayVis: q('[data-rcpt-dday]') ? q('[data-rcpt-dday]').getBoundingClientRect().width > 0 : false, sw: document.documentElement.scrollWidth, iw: window.innerWidth, straddle: straddle.slice(0, 4), straddleN: straddle.length}; }""")
            # v17 — 첫 화면 폴드 주인공은 제1막 타임머신. 1440×900 · 390×844 는 타임머신 전체가 폴드 안.
            if w in (1440, 390):
                ok(d["tm"]["b"] <= h, g + str(w), f"v17 첫 화면 폴드 — 제1막 타임머신 전체가 폴드 안 — bottom {d['tm']['b']} ≤ {h}")
            else:
                ok(d["court"]["t"] < h and d["bench"]["b"] <= h, g + str(w), f"제1막 호외 마스트헤드·피고석 폴드 안 — bench bottom {d['bench']['b']} ≤ {h}")
            ok(d["straddleN"] == 0, g + str(w), f"폴드 선이 요소를 자르지 않는다 — straddle {d['straddleN']} {d['straddle']}")
            ok(d["pills"] is not None and (d["pills"]["b"] <= h or d["pills"]["t"] >= h), g + str(w), f"파레토·교체 비교 알약 줄 — 폴드 안에 온전히 또는 폴드 아래 온전히 — {d['pills']} (vh {h})")
            ok(d["pareto"]["h"] <= 40 and d["cmp"]["h"] <= 40 and abs(d["pareto"]["h"] - d["cmp"]["h"]) <= 1, g + str(w), f"두 알약 같은 높이 한 줄 — 파레토 {d['pareto']['h']}px · 교체 비교 {d['cmp']['h']}px")
            ok(d["ov"] is not None and d["ov"]["h"] <= 24 and d["ovOver"] <= 1, g + str(w), f"겹침 줄 높이 {d['ov']['h'] if d['ov'] else None}px ≤ 24 · 가로 넘침 {d['ovOver']}")
            ok(d["ddayVis"] and d["dday"]["w"] > 0 and d["wow"]["w"] > 0, g + str(w), f"점검 D-day 배지·내 OTT 변동 띠 존재(제2막 청구서 안) — dday bottom {d['dday']['b']} · wow bottom {d['wow']['b']}")
            ok(d["sw"] <= d["iw"], g + str(w), f"가로 넘침 0 — {d['sw']} ≤ {d['iw']}")
            ok(len(errs) == 0, g + str(w), f"JS 오류 0건 (발견 {errs[:2]})")
            if w == 390:
                ok(h - d["tm"]["b"] >= 16, g + str(w), f"390×844 폴드 하단 여유 ≥ 16px — {h - d['tm']['b']}px (타임머신 bottom {d['tm']['b']})")
            if w == 320:
                ok(d["bench"]["b"] <= h - 1, g + str(w), f"320×720 제1막 피고석까지 폴드 안 (하단 {h - d['bench']['b']}px 여유)")
            ctx.close()

        # I10. GenRank.com 링크 전수(실제 DOM) · SEO/JSON-LD/robots/sitemap
        g = "I10·GenRank링크SEO"
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', idx, re.S)
        parsed_ok = len(lds) >= 1
        types = []
        for raw in lds:
            try:
                j = json.loads(raw)
                types.append(j.get("@type"))
                if j.get("@context") != "https://schema.org":
                    parsed_ok = False
            except Exception:
                parsed_ok = False
        ok(parsed_ok and "ItemList" in types, g, f"JSON-LD 유효 파싱 · @context schema.org · ItemList(9편) — {types}")
        _ldj = json.loads(lds[0]) if lds else {}
        _desc_m = re.search(r'<meta name="description" content="([^"]+)"', idx)
        ok((_ldj.get("name") or "").startswith("AI 추천 청문회 — AI 6곳 추천") and (_ldj.get("description") or "").startswith("AI 추천 청문회 — GenRank.com 한국어 지수(AI 6곳) × 내 OTT 7곳") and _desc_m is not None and _ldj.get("description") == _desc_m.group(1) and (_ldj.get("image") or "").endswith("/og/home.png?v=14"), g, f"v14.1 JSON-LD name·description·image — 내 OTT 해지 영수증 기준 통일 · image {_ldj.get('image')}")
        for needle in ('<title>AI 추천 청문회 — AI 6곳 추천 × 내 OTT 7곳 낭비·교체 시뮬레이터 · OTT 해지 청구서</title>', 'property="og:title" content="AI 추천 청문회 — AI 6곳 추천은 2013년에 멈췄다 · OTT 해지 청구서·7일 편성표"', 'property="og:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"', 'name="twitter:image" content="https://layr8x.github.io/genrank-ott/og/home.png?v=14"', 'name="description" content="AI 추천 청문회', 'property="og:title"', 'property="og:description"', 'property="og:image"', 'property="og:url"', 'name="twitter:card" content="summary_large_image"', 'rel="canonical"', 'lang="ko"', '<meta name="viewport"', 'charset="utf-8"'):
            ok(needle in idx, g, f"SEO 메타 — {needle[:60]}")
        ok(idx.count("<h1") == 1 and '<header class="nav"' in idx and "<main>" in idx and '<section class="appx"' in idx and '<footer class="foot"' in idx, g, "시맨틱 — h1 1개 · header/main/section/footer")
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8") if (ROOT / "robots.txt").exists() else ""
        sm = (ROOT / "sitemap.xml").read_text(encoding="utf-8") if (ROOT / "sitemap.xml").exists() else ""
        ok("Sitemap:" in robots and "Allow: /" in robots and sm.count("<url>") == 70 and "https://layr8x.github.io/genrank-ott/" in sm, g, f"robots.txt · sitemap.xml — urls {sm.count('<url>')}")
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        pg.click("[data-appx-toggle]")
        pg.wait_for_timeout(500)
        links = js(pg, """() => Array.from(document.querySelectorAll('a[href*="genrank.com"]')).map((a) => ({href: a.href, text: a.textContent.replace(/\\s+/g, ' ').trim().slice(0, 40), target: a.getAttribute('target'), rel: a.getAttribute('rel') || ''}))""")
        hrefs = [l["href"] for l in links]
        ok(len(hrefs) >= 30 and len(set(hrefs)) >= 20 and idx.count("https://www.genrank.com/") >= 70, g, f"GenRank.com 링크 — 실 DOM {len(hrefs)}개(고유 {len(set(hrefs))}) · SSR HTML {idx.count('https://www.genrank.com/')}곳")
        ok(all(h.startswith("https://www.genrank.com/") for h in hrefs), g, f"모든 GenRank 링크 https://www.genrank.com/ — 이탈 {[h for h in hrefs if not h.startswith('https://www.genrank.com/')][:3]}")
        ok("https://www.genrank.com/ko-kr" in hrefs and any("/ko-kr/c/" in h for h in hrefs) and any("/ko-kr/e/" in h for h in hrefs), g, "홈 · 분야(/c/) · 작품(/e/) 딥링크 모두 존재")
        ext = [l for l in links if l["target"] == "_blank"]
        ok(len(ext) > 0 and all("noopener" in l["rel"] for l in ext), g, f"새 창 링크 전수 rel noopener ({len(ext)}개)")
        ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:2]})")
        ctx.close()

        # ── E. 정적 검사 ──
        g = "E·정적"
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok('id="h1"' in idx and "<h1 class=\"court__h1\" id=\"h1\">AI 추천 청문회</h1>" in idx, g, "SSR h1 「AI 추천 청문회」")
        ok('data-receipt data-mode="selected" data-demo="1"' in idx and 'data-kind="partial_waste" data-tone="danger"' in idx, g, "SSR 첫 화면 — 예시(티빙+디즈니+) · 부분 낭비(danger)")
        ok("₩84,000" in idx and "낭비" in idx and "AI 추천 0편 OTT 1곳 해지 가능" in idx, g, "SSR 영수증 — 연 ₩84,000 낭비")
        ok("data-rcpt-demo" in idx and "<b>예시 조합</b> 티빙+디즈니+ · 내 OTT를 고르면 자동 저장" in idx and "저장 안 함" not in idx and 'data-rcpt-status data-save="demo"' in idx and 'title="예시 조합은 저장하지 않고, 내 OTT를 한 곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장됩니다"' in idx, g, "SSR v13.4 저장 상태 띠 — 예시 조합 · 내 OTT를 고르면 자동 저장 (+ 실제 동작 title)")
        ok('<div class="rcpt__acts rcpt__acts--pair"><button type="button" class="rcpt__copy" id="copyOttLink" data-receipt-copy>이 판정 링크 복사</button><details class="rcpt__tools" data-rcpt-tools>' in idx, g, "SSR v13.4 액션 줄 — [이 판정 링크 복사] + [해지 실행 도구] 접이식 details 한 줄")
        ok(idx.count('data-rctool-check="') == 4 and 'data-rctool-prog aria-live="polite">확인 0/4<' in idx and 'data-rctool-target>디즈니+<' in idx and 'data-rctool-targets="disneyplus"' in idx, g, "SSR v13.4 해지 실행 도구 — 체크박스 4 · 확인 0/4 · 대상 디즈니+")
        ok('href="https://help.disneyplus.com/ko/article/disneyplus-cancel" target="_blank" rel="noopener noreferrer" data-rctool-link="disneyplus">디즈니+ 고객센터 — 멤버십 취소 안내' in idx, g, "SSR v13.4 공식 해지 안내 링크 — 디즈니+ 고객센터")
        ok('data-rctool-date value="' in idx and 'aria-label="해지 점검일"' in idx and 'data-rctool-copytext>이 판정 텍스트로 복사<' in idx and 'data-rctool-ics>캘린더 알림 .ics<' in idx, g, "SSR v13.4 점검일 입력 · 텍스트 복사 · .ics 버튼")
        ok(idx.count('data-rcpt-tools') == 1 and idx.count('rcpt__acts--pair') == 1, g, "SSR v13.4 해지 실행 도구 1개 · 페어 액션 줄 1개")
        ok("7곳 최저 유료" in idx and idx.count("7곳 최저 유료") >= 1, g, "SSR 「7곳 최저 유료」 (주간 탭 요약) 유지")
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
        ok('class="hx hx--act2"' in idx and 'id="heroMoment"' in idx and 'id="ottChips"' in idx, g, "SSR 제2막 히어로 · 상황 문구 · 7개 OTT 칩")
        # v13.1 — 공짜 점수 2개 복원(출처 클릭 링크 · AI 6곳 키워드) · 교체 처방 · 파레토 6단계
        ok('<title>AI 추천 청문회 — AI 6곳 추천 × 내 OTT 7곳 낭비·교체 시뮬레이터 · OTT 해지 청구서</title>' in idx, g, "SSR <title> — v17 AI 추천 청문회 · OTT 해지 청구서")
        ok('name="description" content="AI 추천 청문회 — GenRank.com 한국어 지수(AI 6곳) × 내 OTT 7곳.' in idx and "해지 시뮬레이터·중복 구독(겹침)·교체 비교" in idx, g, "SSR meta description — v17 청문회 + GenRank.com 한국어 지수(AI 6곳) × 내 OTT 7곳 + 해지 시뮬레이터·중복 구독(겹침)·교체 비교")
        ok('brand__strong">AI 추천 청문회</b>' in idx and 'og:site_name" content="AI 추천 청문회 — AI 추천 감사 · OTT 해지 청구서"' in idx, g, "SSR 헤더 워드마크·og:site_name — v17 청문회 정체성")
        ok('<b>01</b> 판정 근거 44편<span class="appx__tabe"> (영수증 커버 원천)</span></button>' in idx and '<b>02</b> AI 6곳 산출 내역</button>' in idx and '<b>03</b> 주간 변동 데이터<span class="appx__tabe"> (WoW)</span></button>' in idx and '<b>04</b> 데이터 출처 · API</button>' in idx, g, "SSR v13.2 부록 탭 라벨 4개 (Y1 괄호 설명은 .appx__tabe)")
        ok('id="appxTitle">판정 근거 데이터 (심사·검증용 원본)</h2>' in idx and '영수증 숫자의 감사 근거' in idx and '원본 검증용' in idx, g, "SSR v13.2 부록 제목·요약 — 심사·검증용 원본")
        ok('id="heroMoment">구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에 확인하세요.</p>' in idx, g, "SSR h1 아래 부제에 「AI 6곳」 · v17.1 완결문")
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
        "version": "v14.0", "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "passed": passed, "total": total,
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
