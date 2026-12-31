#!/usr/bin/env python3
"""v12.1 — 영수증 위계 역전 + AI 반전 퀴즈 + 주간 급변(WoW) Playwright 감사.

로컬 HTTP 서버(contests/genrank-ott)로 실제 빌드 번들(assets/bundle/genrank.js)과
index.html 을 검사한다.

  A. 6해상도(320/360/390/768/1024/1440): 가로 넘침 0px · JS 오류 0 · 실패 요청 0
     · .dash__score 중복 DOM 0건 · 히어로 2단(좌: 퀴즈 / 우: 영수증)
     · v12.1 모바일 320/360/390 카드 9장: 연도 4자리 통째로 보임 · ↗ 원과 BoundingBox 겹침 0건
  B. 영수증 v12.1: 헤드라인 위계 역전 · 3칸 스트립 · 품목/합계/처방/출처/복사 버튼이 receipt.py 실측값과 일치 (7개 상태)
     · v12.1 헤드라인 lead↔value↔tail 간격(숫자·단어 붙음 0) · 부제·처방 공백 실제 폭 · 원문 공백 그대로
  C. AI 반전 퀴즈 3문항 실제 클릭: 답 보기 → 정답·근거·GenRank 원문 ↗ → 다음 반전 →
     탭 전환 → 3문항 모두 실측값(viral.py)과 일치 · 답 숨김 초기 상태
  D. WoW 미니 보드: 16편의 순위가 바뀌었어요 · 실제 작품 39편(8개 분야) · 플랫폼명 0건 · 상승 3/하락 3 대칭 · 매주 월요일 06:00 자동 갱신
  E. 기존 강점 유지: 3×3 그리드 · 01~04 섹션 · 드로어 · 봤어요/찜 · 칩 토글/예시/URL/localStorage/복사
  F. 모바일 390: 영수증 폴드 안 · 48px 접힘 필터 바 · 패널 열기
  H. v12.1: 모바일 390 외톨이 줄바꿈 0건 · 요금 확인일 한 줄 · 데스크톱 히어로 좌우 균형 · 「이번 주 한눈에」 요약 바
  G. 정적: 사진 저장/공유 PNG/다운로드 0건 · 라프텔 오타 0건 · SSR에 퀴즈·WoW·헤드라인·요약 바 ·
     .dash__score 0건
결과: docs/screenshots/audit-v12-report.json · 실패 시 exit 1.
"""
from __future__ import annotations

import functools
import http.server
import json
import os
import pathlib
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
    pg.wait_for_selector("[data-quiz]", timeout=8000)
    pg.wait_for_timeout(300)
    return pg


def dom_receipt(pg) -> dict:
    return pg.evaluate(
        """() => {
        const q = (s) => document.querySelector(s);
        const txt = (s) => { const e = q(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
        const r = q('[data-receipt]');
        const hero = q('[data-rcpt-headline]');
        const cell = (k) => {
          const e = q('[data-rcpt-metric="' + k + '"]');
          return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null;
        };
        // v12.1 — 글자 단위 Range 로 실제 공백 폭·헤드라인 간격을 잰다
        const textRects = (el) => {
          const out = [];
          if (!el) return out;
          const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
          let n;
          while ((n = walker.nextNode())) {
            for (let i = 0; i < n.textContent.length; i++) {
              const rg = document.createRange(); rg.setStart(n, i); rg.setEnd(n, i + 1);
              const b = rg.getBoundingClientRect();
              out.push({ch: n.textContent[i], l: b.left, r: b.right, t: b.top, w: b.width});
            }
          }
          return out;
        };
        const minSpace = (el) => {
          const sp = textRects(el).filter((x) => x.ch === ' ' || x.ch === '\\u00a0');
          if (!sp.length) return null;
          return +Math.min(...sp.map((x) => x.w)).toFixed(2);
        };
        const spaceCount = (el) => { if (!el) return null; const t = el.textContent; return (t.match(/ /g) || []).length; };
        const hlGaps = (() => {
          const lead = q('.rcpt__hlead'), val = q('.rcpt__hval'), tail = q('.rcpt__htail');
          if (!val) return null;
          const box = (e) => e.getBoundingClientRect();
          const lastCharRight = (e) => { const tr = textRects(e); return tr.length ? +tr[tr.length - 1].r.toFixed(2) : null; };
          const firstCharLeft = (e) => { const tr = textRects(e); return tr.length ? +tr[0].l.toFixed(2) : null; };
          return {
            leadValBox: lead ? +(box(val).left - box(lead).right).toFixed(2) : null,
            valTailBox: tail ? +(box(tail).left - box(val).right).toFixed(2) : null,
            leadValGlyph: lead ? +(firstCharLeft(val) - lastCharRight(lead)).toFixed(2) : null,
            valTailGlyph: tail ? +(firstCharLeft(tail) - lastCharRight(val)).toFixed(2) : null,
          };
        })();
        return {
          mode: r ? r.dataset.mode : null,
          kind: hero ? hero.dataset.kind : null,
          tone: hero ? hero.dataset.tone : null,
          head: q('.rcpt__hl') ? Array.from(q('.rcpt__hl').children).map((e) => e.textContent.trim()).filter(Boolean).join(' ') : null,
          headSub: txt('.rcpt__hsub'),
          rawSub: q('.rcpt__hsub') ? q('.rcpt__hsub').textContent : null,
          rawRx: q('[data-rcpt-rx] b') ? q('[data-rcpt-rx] b').textContent : null,
          rawSrc: q('.rcpt__src') ? q('.rcpt__src').textContent : null,
          hlGaps,
          subMinSpace: minSpace(q('.rcpt__hsub')),
          rxMinSpace: minSpace(q('[data-rcpt-rx] b')),
          subSpaces: spaceCount(q('.rcpt__hsub')),
          rxSpaces: spaceCount(q('[data-rcpt-rx] b')),
          headline: hero ? hero.textContent.replace(/\\s+/g, ' ').trim() : null,
          coverage: cell('coverage'),
          perTitle: cell('per-title'),
          classic: cell('classic'),
          monthly: txt('[data-rcpt-monthly]'),
          yearly: txt('[data-rcpt-yearly]'),
          rx: txt('[data-rcpt-rx] b'),
          items: Array.from(document.querySelectorAll('[data-rcpt-item]')).map((el) => ({
            key: el.dataset.rcptItem, waste: el.dataset.waste, text: el.textContent.replace(/\\s+/g, ' ').trim()
          })),
          stamps: document.querySelectorAll('[data-rcpt-stamp]').length,
          copy: !!q('[data-receipt-copy]'),
          empty: !!q('[data-rcpt-empty]'),
          src: txt('.rcpt__src'), fine: txt('.rcpt__fine'),
          hvalSize: q('.rcpt__hval') ? parseFloat(getComputedStyle(q('.rcpt__hval')).fontSize) : null,
          hvalColor: q('.rcpt__hval') ? getComputedStyle(q('.rcpt__hval')).color : null,
          feeSize: q('.rcpt__fee') ? parseFloat(getComputedStyle(q('.rcpt__fee')).fontSize) : null,
        };
      }"""
    )


def dom_quiz(pg) -> dict:
    return pg.evaluate(
        """() => {
        const q = (s) => document.querySelector(s);
        const txt = (s) => { const e = q(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
        const ans = q('[data-quiz-answer]');
        const src = q('[data-quiz-src]');
        return {
          count: txt('[data-quiz-count]'),
          panel: q('[data-quiz-panel]') ? q('[data-quiz-panel]').dataset.quizPanel : null,
          key: q('[data-quiz-panel]') ? q('[data-quiz-panel]').dataset.quizKey : null,
          question: txt('[data-quiz-q]'),
          revealed: !!ans,
          answer: txt('[data-quiz-aval]'),
          sub: txt('[data-quiz-asub]'),
          detail: txt('[data-quiz-detail]'),
          srcText: src ? src.textContent.replace(/\\s+/g, ' ').trim() : null,
          srcHref: src ? src.href : null,
          tabs: Array.from(document.querySelectorAll('[data-quiz-tab]')).map((b) => ({text: b.textContent.trim(), on: b.getAttribute('aria-selected') === 'true'})),
        };
      }"""
    )


def dom_wow(pg) -> dict:
    return pg.evaluate(
        """() => {
        const box = document.querySelector('#wow');
        if (!box) return null;
        const txt = (e) => e ? e.textContent.replace(/\\s+/g, ' ').trim() : null;
        const cols = Array.from(box.querySelectorAll('.wow__col')).map((c) => {
          const b = c.getBoundingClientRect();
          return {w: +b.width.toFixed(1), l: +b.left.toFixed(1), r: +b.right.toFixed(1), t: +b.top.toFixed(1), b: +b.bottom.toFixed(1), n: c.querySelectorAll('.wow__item').length, k: txt(c.querySelector('.wow__colk'))};
        });
        return {
          title: txt(box.querySelector('#wowTitle')),
          meta: txt(box.querySelector('.wow__meta')),
          note: txt(box.querySelector('.wow__note')),
          refresh: txt(box.querySelector('.wow__refresh')),
          cols,
          src: box.querySelector('.wow__src') ? {text: txt(box.querySelector('.wow__src')), href: box.querySelector('.wow__src').href} : null,
          items: Array.from(box.querySelectorAll('.wow__item')).map((li) => ({
            kind: li.dataset.wow, work: li.dataset.work, prev: li.dataset.prev, rank: li.dataset.rank, delta: li.dataset.delta,
            text: txt(li),
          })),
        };
      }"""
    )


def main() -> int:
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/"
    with sync_playwright() as p:
        b = p.chromium.launch()

        # ── A. 6해상도: 넘침 0 · 오류 0 · .dash__score 0 · 2단 구성 ──
        for w, h in ((320, 720), (360, 800), (390, 844), (768, 1024), (1024, 768), (1440, 900)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + "?ott=netflix", errs, bad)
            m = pg.evaluate(
                """() => {
                const de = document.documentElement;
                const rect = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {left: Math.round(r.left), right: Math.round(r.right), top: Math.round(r.top), bottom: Math.round(r.bottom), width: Math.round(r.width), height: Math.round(r.height)}; };
                const wide = [];
                document.querySelectorAll('#heroApp *, #wow *, .quiz *, .rcpt *').forEach((e) => {
                  const r = e.getBoundingClientRect();
                  if (r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1)) {
                    const cs = getComputedStyle(e);
                    if (cs.position !== 'fixed') wide.push([e.className && String(e.className).slice(0, 50), Math.round(r.left), Math.round(r.right)]);
                  }
                });
                return {
                  sw: de.scrollWidth, cw: de.clientWidth, iw: window.innerWidth, wide: wide.slice(0, 6),
                  scoreCount: document.querySelectorAll('.dash__score').length,
                  scoreInfo: document.querySelectorAll('#verdictGauge, #verdictBig, [class*="dash__score"]').length,
                  rcpt: rect('#receipt'), quiz: rect('#quiz'), chips: document.querySelectorAll('#ottChips .astryx-toggle-button').length,
                  hlFits: (() => { const a = document.querySelector('.rcpt__hl'), p = document.querySelector('.rcpt__paper'); if (!a || !p) return null; const ar = a.getBoundingClientRect(), pr = p.getBoundingClientRect(); return ar.right <= pr.right + 1 && ar.left >= pr.left - 1; })(),
                };
              }"""
            )
            g = f"A·{w}px"
            ok(m["sw"] <= m["cw"] and m["sw"] <= m["iw"], g, f"가로 넘침 0px (scrollWidth {m['sw']} ≤ {m['iw']})")
            ok(len(m["wide"]) == 0, g, f"화면 밖으로 나간 히어로·퀴즈·WoW 요소 0 (발견 {m['wide'][:3]})")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:3]})")
            ok(len(bad) == 0, g, f"HTTP ≥400 요청 0건 (발견 {bad[:3]})")
            ok(m["scoreCount"] == 0 and m["scoreInfo"] == 0, g, f"가운데 중복 .dash__score DOM 0건 ({m['scoreCount']} / {m['scoreInfo']})")
            ok(m["chips"] == 8, g, f"히어로 OTT 칩 8개(7곳+구독 없음) — {m['chips']}")
            ok(m["rcpt"] is not None and m["rcpt"]["width"] > 200, g, f"영수증 카드 렌더 폭 {m['rcpt']['width'] if m['rcpt'] else None}")
            ok(m["quiz"] is not None and m["quiz"]["width"] > 200, g, f"반전 퀴즈 카드 렌더 폭 {m['quiz']['width'] if m['quiz'] else None}")
            ok(m["hlFits"] is True, g, "영수증 헤드라인이 감열지 안쪽에 머문다")
            if w == 1440:
                ok(m["quiz"]["right"] <= m["rcpt"]["left"], g, f"데스크톱 2단 — 왼쪽 퀴즈({m['quiz']['right']}) ≤ 오른쪽 영수증({m['rcpt']['left']})")
                ok(380 <= m["rcpt"]["width"] <= 420, g, f"데스크톱 영수증 폭 380~420px — {m['rcpt']['width']}")
                ok(m["quiz"]["top"] < m["rcpt"]["bottom"] and m["quiz"]["left"] < m["rcpt"]["left"], g, "데스크톱 영수증이 히어로 오른쪽 주인공")
            if w == 390:
                rcbox = m["rcpt"]
                ok(rcbox["bottom"] <= h, g, f"390×844 첫 화면에 영수증 전체가 들어옴 (bottom {rcbox['bottom']} ≤ {h})")
                ok(m["rcpt"]["bottom"] <= m["quiz"]["top"], g, f"모바일 순서: 제목·칩 → 영수증({m['rcpt']['bottom']}) → 반전 퀴즈({m['quiz']['top']})")
                mbar = pg.evaluate("() => { const e = document.querySelector('.mbar'); const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return {h: Math.round(r.height), disp: cs.display}; }")
                ok(mbar["disp"] != "none" and 46 <= mbar["h"] <= 50, g, f"모바일 48px 접힘 필터 바 (display {mbar['disp']} · 높이 {mbar['h']})")
            if w <= 390:
                # v12.1 ③ — 모바일 포스터 카드 9장: 연도 4자리 통째로 보임 · ↗ 원과 제목/분야·연도 BoundingBox 겹침 0건
                cards = pg.evaluate(
                    """() => {
                    const overlap = (a, b) => !(a.r <= b.left || a.l >= b.right || a.b <= b.top || a.t >= b.bottom);
                    const rangeRects = (el) => { const rg = document.createRange(); rg.selectNodeContents(el); return Array.from(rg.getClientRects()).map((b) => ({l: b.left, r: b.right, t: b.top, b: b.bottom})); };
                    return Array.from(document.querySelectorAll('#topGrid .pcard')).map((c) => {
                      const q2 = (s) => c.querySelector(s);
                      const go = q2('.pcard__go');
                      const meta = q2('.pcard__meta');
                      const year = q2('.pcard__year');
                      const title = q2('.pcard__title');
                      const gr = go ? go.getBoundingClientRect() : null;
                      const mr = meta.getBoundingClientRect();
                      const yr = year ? year.getBoundingClientRect() : null;
                      const yearText = year ? year.textContent.trim() : null;
                      const tR = rangeRects(title), mR = rangeRects(meta);
                      const goBox = gr ? {left: gr.left, right: gr.right, top: gr.top, bottom: gr.bottom} : null;
                      return {
                        rank: c.dataset.rank, work: c.dataset.work,
                        yearText, yearOk: /^\\d{4}$/.test(yearText || ''),
                        yearInMeta: yr ? (yr.width > 0 && yr.right <= mr.right + 0.5 && yr.left >= mr.left - 0.5) : false,
                        yearOverlapGo: gr && yr ? overlap({l: yr.left, r: yr.right, t: yr.top, b: yr.bottom}, goBox) : false,
                        metaOverlapGo: gr ? mR.some((x) => overlap(x, goBox)) : false,
                        titleOverlapGo: gr ? tR.some((x) => overlap(x, goBox)) : false,
                        titleText: title.textContent, metaText: meta.textContent.replace(/\\s+/g, ' ').trim(),
                        metaClipped: meta.scrollWidth > meta.clientWidth + 0.5,
                        titleClipped: title.scrollWidth > title.clientWidth + 1,
                      };
                    });
                  }"""
                )
                ok(len(cards) == 9, g, f"모바일 카드 9장 (발견 {len(cards)})")
                bad_year = [c["rank"] for c in cards if not (c["yearOk"] and c["yearInMeta"])]
                ok(len(bad_year) == 0, g, f"카드 9장 전부 연도 4자리 통째로 보임 — 잘림 {bad_year} · {[(c['rank'], c['yearText']) for c in cards]}")
                bad_ov = [c["rank"] for c in cards if c["yearOverlapGo"] or c["metaOverlapGo"] or c["titleOverlapGo"]]
                ok(len(bad_ov) == 0, g, f"카드 9장 전부 ↗ 원과 제목·분야·연도 BoundingBox 겹침 0건 — 겹침 {bad_ov}")
                if w == 390:
                    ok(all(not c["metaClipped"] for c in cards), g, f"390px 카드 9장 분야·연도 말줄임 0건 — 잘린 카드 {[c['rank'] for c in cards if c['metaClipped']]} · {[c['metaText'] for c in cards]}")
                    ok(all(not c["titleClipped"] for c in cards), g, f"390px 카드 9장 제목 잘림 0건 — 잘린 카드 {[c['rank'] for c in cards if c['titleClipped']]}")
            ctx.close()

        # ── B. 영수증 v12 — 7개 상태 × receipt.py 대조 + 위계/색 ──
        states = [
            ("empty", {"otts": [], "none": False}, ""),
            ("netflix", {"otts": ["netflix"], "none": False}, "?ott=netflix"),
            ("disneyplus", {"otts": ["disneyplus"], "none": False}, "?ott=disneyplus"),
            ("tving+disneyplus", {"otts": ["tving", "disneyplus"], "none": False}, "?ott=tving,disneyplus"),
            ("netflix+tving", {"otts": ["netflix", "tving"], "none": False}, "?ott=netflix,tving"),
            ("all7", {"otts": KEYS, "none": False}, "?ott=" + ",".join(KEYS)),
            ("none", {"otts": [], "none": True}, "?ott=none"),
        ]
        for label, st, qs in states:
            exp = rc.compute_receipt(DS, PRICING, st)
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + qs, errs, bad)
            d = dom_receipt(pg)
            g = f"B·{label}"
            ok(d["mode"] == exp["mode"], g, f"mode {d['mode']} == {exp['mode']}")
            if exp["mode"] == "empty":
                ok(d["empty"] and not d["copy"], g, "미선택: 안내 블록 + 예시 버튼, 복사 버튼 숨김")
                ok("아직 고른 OTT가 없어요" in pg.inner_text("#receipt"), g, "미선택 안내 문구")
                ok("예시로 보기 — 티빙 + 디즈니+" in pg.inner_text("#receipt"), g, "미선택 예시 버튼 문구")
            else:
                hl = exp["headline"]
                ok(d["kind"] == hl["kind"] and d["tone"] == hl["tone"], g, f"헤드라인 kind/tone {d['kind']}/{d['tone']} == {hl['kind']}/{hl['tone']}")
                ok(hl["lead"] in (d["head"] or "") and hl["value"] in (d["head"] or ""), g, f"헤드라인 문구 — {d['head']}")
                ok(hl["sub"] == d["headSub"], g, f"헤드라인 부제 — {d['headSub']}")
                # v12.1 ② — 부제 원문 공백 그대로 · 실제 공백 폭 ≥ 3px (10.5px 글씨에서 1.9px 공백이 사라지지 않게 word-spacing)
                ok(d["rawSub"] == hl["sub"] and d["subSpaces"] == hl["sub"].count(" "), g, f"부제 원문 공백 — 「{d['rawSub']}」")
                ok(d["subMinSpace"] is not None and d["subMinSpace"] >= 3.0, g, f"부제 공백 실제 폭 {d['subMinSpace']}px ≥ 3.0 (공백 {d['subSpaces']}개)")
                # v12.1 ② — 헤드라인 lead ↔ value ↔ tail 사이 명확한 간격 (숫자·단어 붙음 0)
                gaps = d["hlGaps"] or {}
                if hl["lead"]:
                    ok(gaps.get("leadValBox") is not None and gaps["leadValBox"] >= 6.5, g, f"헤드라인 「{hl['lead']} ↔ {hl['value']}」 간격 {gaps.get('leadValBox')}px ≥ 6.5")
                if hl["tail"]:
                    ok(gaps.get("valTailBox") is not None and gaps["valTailBox"] >= 6.5, g, f"헤드라인 「{hl['value']} ↔ {hl['tail']}」 간격 {gaps.get('valTailBox')}px ≥ 6.5")
                    ok(gaps.get("valTailGlyph") is not None and gaps["valTailGlyph"] >= 4.5, g, f"헤드라인 숫자 끝↔단어 첫 글자 사이 {gaps.get('valTailGlyph')}px ≥ 4.5 (겹침 0)")
                # v12.1 — 작은 글씨 공백이 붙어 보이지 않게 (처방 박스)
                ok(d["rawRx"] == exp["prescription"], g, f"처방 원문 그대로(줄바꿈 방지 nbsp 포함) — {d['rawRx']}")
                ok(d["rxMinSpace"] is None or d["rxMinSpace"] >= 2.8, g, f"처방 문장 공백 실제 폭 {d['rxMinSpace']}px ≥ 2.8")
                if hl["tone"] == "danger":
                    rgb = (d["hvalColor"] or "").replace(" ", "")
                    ok(rgb == "rgb(179,38,30)", g, f"낭비 헤드라인 빨간 잉크 {d['hvalColor']}")
                else:
                    ok((d["hvalColor"] or "").replace(" ", "") == "rgb(20,20,22)", g, f"무낭비 헤드라인 짙은 잉크 {d['hvalColor']}")
                if exp["mode"] == "selected":
                    ok(d["hvalSize"] is not None and d["hvalSize"] >= 34, g, f"헤드라인 수치 ≥ 34px (실제 {d['hvalSize']}px)")
                    ok(d["feeSize"] is not None and d["hvalSize"] >= d["feeSize"] * 2.2, g, f"헤드라인 {d['hvalSize']}px ≫ 품목 요금 {d['feeSize']}px (위계 역전)")
                # 3칸 스트립
                cov = f'AI 1위{exp["coverage"]}/{exp["top1_total"]}못 봄 {exp["top1_miss"]}'
                ok(d["coverage"] == cov, g, f"스트립 AI 1위 — {d['coverage']} (기대 {cov})")
                if exp["mode"] == "none":
                    ok("—" in (d["perTitle"] or "") and "구독료 ₩0" in (d["perTitle"] or ""), g, f"스트립 편당 가격 — {d['perTitle']}")
                elif exp["cost_per_title"] is None:
                    ok("∞" in (d["perTitle"] or "") and "전액 낭비" in (d["perTitle"] or ""), g, f"스트립 편당 ∞ · 전액 낭비 — {d['perTitle']}")
                else:
                    ok(f"{exp['cost_per_title']:,}" in (d["perTitle"] or ""), g, f"스트립 편당 가격 — {d['perTitle']}")
                if exp["classic"]:
                    c = exp["classic"]
                    ok(f"{c['avg_age']:.1f}년" in (d["classic"] or "") and f"신작 {c['recent']}편" in (d["classic"] or ""), g, f"스트립 1위 평균 나이/신작 — {d['classic']}")
                else:
                    ok("—" in (d["classic"] or "") and "1위 0편" in (d["classic"] or ""), g, f"스트립 평균 나이 없음 — {d['classic']}")
                # 금액·품목·처방·스탬프
                ok(f"{exp['monthly']:,}" in (d["monthly"] or ""), g, f"월 합계 ₩{exp['monthly']:,} — {d['monthly']}")
                ok(f"{exp['yearly']:,}" in (d["yearly"] or ""), g, f"연 합계 ₩{exp['yearly']:,} — {d['yearly']}")
                ok(d["rx"] == exp["prescription"].replace("\u00a0", " "), g, f"처방 1줄 — {d['rx']}")
                ok(d["stamps"] == len(exp["waste_keys"]), g, f"낭비 경고 스탬프 {d['stamps']} == {len(exp['waste_keys'])}")
                ok(len(d["items"]) == (1 if exp["mode"] == "none" else len(exp["items"])), g, f"품목 {len(d['items'])}개")
                for it in exp["items"]:
                    row = next((x for x in d["items"] if x["key"] == it["key"]), None)
                    ok(row is not None and f"{it['fee']:,}" in row["text"] and f"AI 1위 {it['top1']}" in row["text"] and f"전체 {it['all']}" in row["text"], g, f"{it['name']} 품목: ₩{it['fee']:,} · AI 1위 {it['top1']}/{exp['top1_total']} · 전체 {it['all']}/{exp['all_total']}")
                ok(d["copy"], g, "이 판정 링크 복사 버튼 있음")
            ok("출처: GenRank.com" in (d["src"] or ""), g, f"출처·요금 기준일 — {d['src']}")
            ok("2027-01-01" in (d["src"] or "") and "최저 유료" in (d["src"] or ""), g, "요금 확인일 2027-01-01 · 최저 유료 기준 표기")
            ok("쿠팡플레이" in (d["fine"] or "") and "0원" in (d["fine"] or ""), g, "쿠팡플레이 일반 회원 0원 각주")
            ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 (errs {errs[:2]} · bad {bad[:2]})")
            ctx.close()

        # ── C. 반전 퀴즈 3문항 — 실제 클릭 · 실측값 대조 ──
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=netflix", errs, bad)
        g = "C·반전퀴즈"
        d = dom_quiz(pg)
        ok(d["revealed"] is False and d["question"] == QUIZ[0]["question"], g, f"첫 문항 질문 · 답 숨김 — {d['question']}")
        ok(d["count"] == "01 / 03" and d["key"] == "time", g, f"카운터/키 — {d['count']} / {d['key']}")
        ok(len(d["tabs"]) == 3 and d["tabs"][0]["on"], g, f"3문항 탭 — {[t['text'] for t in d['tabs']]}")
        ok("27.6" not in (pg.inner_text("#quiz")), g, "답 보기 전 정답 숫자 비노출")
        ok(pg.locator("[data-quiz-reveal]").is_visible(), g, "「답 보기」 버튼 노출")

        for i in range(3):
            q = QUIZ[i]
            if i > 0:
                ok(d["question"] == q["question"] and d["revealed"] is False, g, f"문항 {i + 1} 질문 — {d['question']}")
            pg.click("[data-quiz-reveal]")
            pg.wait_for_timeout(220)
            d = dom_quiz(pg)
            ok(d["revealed"] is True, g, f"문항 {i + 1}: 답 보기 → 정답 영역 열림")
            ok(d["answer"] == q["answer"] and d["sub"] == q["answer_sub"], g, f"문항 {i + 1} 실측 정답 — {d['answer']} · {d['sub']}")
            ok(d["detail"] == q["detail"], g, f"문항 {i + 1} 근거 문장 — {d['detail']}")
            ok(d["srcText"] == q["src_label"] and d["srcHref"].startswith("https://www.genrank.com/ko-kr/"), g, f"문항 {i + 1} GenRank 원문 링크 — {d['srcText']} · {d['srcHref']}")
            ok(pg.locator("[data-quiz-next]").inner_text().strip() == "다음 반전 →", g, f"문항 {i + 1}: 「다음 반전 →」 버튼")
            pg.click("[data-quiz-next]")
            pg.wait_for_timeout(220)
            d = dom_quiz(pg)
            ok(d["revealed"] is False, g, f"문항 {i + 1}: 다음 반전 → 답 다시 숨김")
            if i < 2:
                ok(d["count"] == f"0{i + 2} / 03" and d["question"] == QUIZ[i + 1]["question"], g, f"다음 문항 {i + 2} — {d['count']} · {d['question']}")
            else:
                ok(d["count"] == "01 / 03" and d["question"] == QUIZ[0]["question"], g, f"3문항 뒤 처음으로 순환 — {d['count']}")
        # 탭 직접 전환
        pg.click('[data-quiz-tab="2"]')
        pg.wait_for_timeout(220)
        d = dom_quiz(pg)
        ok(d["key"] == "wow" and d["count"] == "03 / 03" and d["question"] == QUIZ[2]["question"], g, f"탭 전환 → 이번 주 급변 문항 — {d['question']}")
        ok(d["tabs"][2]["on"] and not d["tabs"][0]["on"], g, "탭 활성 표시가 3번째로 이동")
        pg.click('[data-quiz-tab="1"]')
        pg.wait_for_timeout(220)
        d = dom_quiz(pg)
        ok(d["key"] == "bias" and d["question"] == QUIZ[1]["question"], g, f"탭 전환 → AI 편향 문항 — {d['question']}")
        pg.click("[data-quiz-reveal]")
        pg.wait_for_timeout(220)
        d = dom_quiz(pg)
        ok("ChatGPT 75%" in (d["answer"] or "") and "네이버 AI탭 25%" in (d["answer"] or "") and d["sub"] == "3배 차이", g, f"AI 편향 실측 정답 — {d['answer']} · {d['sub']}")
        anim = pg.evaluate("() => { const e = document.querySelector('.quiz__answer'); return e ? getComputedStyle(e).animationName : null; }")
        ok(anim == "none", g, f"prefers-reduced-motion 존중 (animation {anim})")
        ok(len(errs) == 0 and len(bad) == 0, g, f"퀴즈 상호작용 오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── D. WoW 미니 보드 — 실측 항목·순서·갱신 안내 ──
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "/", errs, bad)
        g = "D·WoW"
        w = dom_wow(pg)
        ok(w is not None, g, "#wow 미니 보드 렌더")
        if w:
            ok(w["title"] == f'지난주보다 {WOW["changed"]}편의 순위가 바뀌었어요', g, f"제목 — {w['title']}")
            ok("편이 순위" not in (w["title"] or "") and "16편의" in (w["title"] or ""), g, f"제목 조사 「편의」 — {w['title']}")
            ok(f"지난주와 비교 가능한 실제 작품 {WOW['tracked']}편({WOW['cats']}개 분야 1~5위) 중 {WOW['changed']}편 변동" in w["meta"] and WOW["week"] in w["meta"], g, f"메타 — {w['meta']}")
            ok(WOW["tracked"] == 39 and WOW["changed"] == 16 and "40편" not in w["meta"] and "17편" not in (w["title"] or ""), g, f"변동 편수 정직 표기 — 실제 작품 39편 중 16편")
            ok(w["note"] is not None and "OTT 플랫폼명으로 잡힌 1건(넷플릭스)은 제외" in w["note"] and "일본 드라마는 지난주 순위 미제공" in w["note"], g, f"플랫폼명 1건 제외 각주 — {w['note']}")
            ok(WOW["refresh"] in (w["refresh"] or "") and "매주 월요일 06:00 자동 갱신" in w["refresh"], g, f"재방문 이유 — {w['refresh']}")
            exp_items = [("up", x) for x in WOW["ups"]] + [("down", x) for x in WOW["downs"]]
            ok(len(w["items"]) == len(exp_items) == 6, g, f"상승 3 + 하락 3 = 6줄 카드 ({len(w['items'])})")
            for got, (kind, x) in zip(w["items"], exp_items):
                ok(got["kind"] == kind and got["work"] == x["id"] and got["prev"] == str(x["prev"]) and got["rank"] == str(x["rank"]) and got["delta"] == str(x["delta"]), g, f"WoW {kind} {x['title']} {x['prev']}→{x['rank']} ({x['delta']:+d})")
                ok(f"「{x['title']}」" in got["text"] and f"지난주 {x['prev']}위" in got["text"] and f"{abs(x['delta'])}" in got["text"], g, f"WoW 카드 문구 — {got['text']}")
            ok("「슈츠」" in w["items"][0]["text"] and "204위" in w["items"][0]["text"] and "▲ 202" in w["items"][0]["text"], g, "최대 급상승 「슈츠」 204→2 (+202계단)")
            ok("「Better Call Saul」" in w["items"][1]["text"] and "▲ 6" in w["items"][1]["text"], g, "상승 2위 「Better Call Saul」 11→5 (+6계단)")
            ok("「유 퀴즈 온 더 블록」" in w["items"][2]["text"] and "▲ 2" in w["items"][2]["text"] and "예능 프로그램" in w["items"][2]["text"], g, "상승 3위 「유 퀴즈 온 더 블록」 6→4 (+2계단)")
            ok("오징어 게임" in w["items"][3]["text"] and "▼ 1" in w["items"][3]["text"], g, "하락 1위 오징어 게임 -1계단")
            ok("The Wire" in w["items"][4]["text"] and "▼ 1" in w["items"][4]["text"], g, "하락 2위 The Wire -1계단")
            ok("짠한형 신동엽" in w["items"][5]["text"] and "▼ 1" in w["items"][5]["text"] and "토크쇼" in w["items"][5]["text"], g, "하락 3위 짠한형 신동엽 -1계단")
            # v12.1 ① — WoW 목록에 플랫폼명 0건 (「넷플릭스」가 작품처럼 노출되지 않는다)
            PLAT_NAMES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")
            plat_rows = [it["work"] for it in w["items"] if any(f"「{p}」" in it["text"] for p in PLAT_NAMES)]
            ok(len(plat_rows) == 0, g, f"WoW 목록에 플랫폼명 0건 (발견 {plat_rows})")
            ok(all(it["work"] != "넷플릭스" for it in w["items"]) and "「넷플릭스」" not in pg.inner_text("#wow"), g, "WoW 카드에 「넷플릭스」 작품 0건 (각주에만 등장)")
            # v12.1 ④ — 상승 3 · 하락 3 같은 폭 2열 대칭
            cols = w["cols"]
            ok(len(cols) == 2 and cols[0]["n"] == 3 and cols[1]["n"] == 3, g, f"상승·하락 열 3:3 대칭 — {[(c['k'], c['n']) for c in cols]}")
            ok(len(cols) == 2 and abs(cols[0]["w"] - cols[1]["w"]) <= 1.0 and abs((cols[0]["b"] - cols[0]["t"]) - (cols[1]["b"] - cols[1]["t"])) <= 1.0, g, f"두 열 폭·높이 같음 — {[(c['w'], round(c['b'] - c['t'], 1)) for c in cols]}")
            ok(len(cols) == 2 and cols[1]["r"] <= cols[0]["r"] + 600 and cols[1]["t"] == cols[0]["t"], g, "상승(왼)·하락(오른) 나란한 2열 · 오른쪽 빈 구멍 없음")
            ok(w["src"] is not None and "GenRank 「슈츠」 원문 ↗" == w["src"]["text"] and w["src"]["href"].startswith("https://www.genrank.com/ko-kr/e/"), g, f"WoW GenRank 원문 링크 — {w['src']}")
            pos = pg.evaluate("() => { const a=document.querySelector('#allworks').getBoundingClientRect(), b=document.querySelector('#wow').getBoundingClientRect(); return {wowBottom: b.bottom, allTop: a.top, wowTop: b.top, boardBottom: document.querySelector('#list').getBoundingClientRect().bottom}; }")
            ok(pos["wowTop"] >= pos["boardBottom"] - 2 and pos["wowBottom"] <= pos["allTop"] + 2, g, f"배치: 1위 그리드 아래 · 01 전체 목록 바로 위 ({pos})")
        ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── E. 기존 강점 + 상호작용 ──
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", permissions=["clipboard-read", "clipboard-write"])
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "E·기존강점·상호작용"
        ok(pg.locator("[data-rcpt-example]").is_visible(), g, "미선택 영수증에 예시 버튼 노출")
        pg.click("[data-rcpt-example]")
        pg.wait_for_timeout(350)
        d = dom_receipt(pg)
        ok(d["mode"] == "selected" and len(d["items"]) == 2 and d["items"][0]["key"] == "tving" and d["items"][1]["key"] == "disneyplus", g, "예시 버튼 → 티빙 + 디즈니+ 선택")
        ok(d["kind"] == "partial_waste" and d["head"] == "연 ₩84,000 낭비" and d["headSub"] == "AI 추천 0편 OTT 1곳 해지 가능", g, f"예시 헤드라인 — {d['head']} / {d['headSub']}")
        ok("ott=tving,disneyplus" in pg.url, g, f"URL ?ott= 반영 — {pg.url.split('?')[-1]}")
        saved = pg.evaluate("() => localStorage.getItem('gr-ott:otts')")
        ok(saved == '["tving","disneyplus"]', g, f"localStorage gr-ott:otts — {saved}")
        pressed = pg.evaluate("() => Array.from(document.querySelectorAll('#ottChips .astryx-toggle-button')).filter((b) => b.getAttribute('data-is-pressed') === 'true' || b.getAttribute('aria-pressed') === 'true').length")
        ok(pressed == 2, g, f"눌린 칩 2개 — {pressed}")
        pg.click('#ottChips button[aria-label="티빙"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok([x["key"] for x in d["items"]] == ["disneyplus"] and d["stamps"] == 1, g, "티빙 끄기 → 디즈니+만 · 낭비 경고 1")
        ok(d["kind"] == "full_waste" and d["head"] == "연 ₩84,000 전액 낭비", g, f"디즈니+ 단독 헤드라인 — {d['head']}")
        pg.click('#ottChips button[aria-label="디즈니+"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok(d["mode"] == "empty" and "ott=" not in pg.url, g, "마지막 칩 끄기 → 미선택 복귀 · URL ?ott 제거")
        pg.click('#ottChips button[aria-label="넷플릭스"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok(d["kind"] == "value" and d["head"] == "편당 ₩280" and d["headSub"] == "월 ₩7,000으로 전체 44편 중 25편(56.8%) 커버", g, f"넷플릭스 헤드라인 — {d['head']} / {d['headSub']}")
        pg.click("[data-receipt-copy]")
        pg.wait_for_timeout(250)
        ok("복사했어요" in pg.inner_text("[data-receipt-copy]"), g, "링크 복사 → 버튼 「복사했어요」 피드백")
        clip = pg.evaluate("() => navigator.clipboard.readText().catch(() => '')")
        ok(clip.endswith("?ott=netflix") or "ott=netflix" in clip, g, f"클립보드 ?ott=netflix — {clip}")
        pg.click('#ottChips button[aria-label="구독 없음"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok(d["mode"] == "none" and d["kind"] == "none" and d["head"] == "월 ₩0 · 무료 1편" and "구독 없이 유튜브 무료작만 시청" == d["headSub"], g, f"구독 없음 헤드라인 — {d['head']} / {d['headSub']}")
        ok("구독 없음" in d["rx"] and "ott=none" in pg.url, g, f"구독 없음 처방/URL — {d['rx']}")

        ok(pg.locator("#topGrid .pcard").count() == 9, g, "1위 9편 3×3 포스터 그리드")
        grid = pg.evaluate("() => { const c = getComputedStyle(document.querySelector('#topGrid')); return c.gridTemplateColumns.split(' ').length; }")
        ok(grid == 3, g, f"데스크톱 3열 그리드 ({grid}열)")
        body = pg.inner_text("body")
        for n, t in (("01", "전체 목록"), ("02", "하나만 더 고른다면?"), ("03", "AI 사각지대 진단"), ("04", "데이터 출처")):
            ok(t in body and pg.locator(f'#{ {"01":"allworks","02":"addone","03":"insights","04":"data"}[n] }').count() == 1, g, f"{n} {t} 섹션 유지")
        ok("사진 저장" not in body and "공유 PNG" not in body and "이미지 저장" not in body, g, "사진 저장·공유 PNG 버튼 0건")
        ok(pg.locator("[download]").count() == 0, g, "download 속성 0건 — URL 복사만 유지")
        ok(TYPO not in pg.content(), g, "라프텔 표기 오타 0건")
        pg.click("#topGrid .pcard:first-child .pcard__open")
        pg.wait_for_selector("dialog[open]", timeout=5000)
        pg.wait_for_timeout(350)
        dlg = pg.inner_text("dialog[open]")
        ok("GenRank 원문" in dlg, g, "드로어에 GenRank 원문 링크")
        ok("검색" in dlg or "바로보기" in dlg, g, "드로어에 검색 열기/바로보기 링크")
        link_href = pg.evaluate("() => { const a = Array.from(document.querySelectorAll('dialog[open] a')).find((x) => x.textContent.includes('GenRank 원문')); return a ? a.href : ''; }")
        ok("genrank.com/ko-kr" in link_href, g, f"GenRank 원문 href — {link_href}")
        pg.click('[data-mark="watched"]')
        pg.click('[data-mark="wish"]')
        pg.wait_for_timeout(250)
        lc = pg.evaluate("() => ({w: localStorage.getItem('gr-ott:watched'), s: localStorage.getItem('gr-ott:wishlist')})")
        ok(lc["w"] and len(lc["w"]) > 2, g, f"봤어요 localStorage — {lc['w']}")
        ok(lc["s"] and len(lc["s"]) > 2, g, f"찜 localStorage — {lc['s']}")
        ok(errs == [] and bad == [], g, f"E 단계 오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── F. 모바일 390 — 접힘 바 → 펼침 · 영수증 · 퀴즈 클릭 ──
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=disneyplus", errs, bad)
        g = "F·모바일"
        ok(pg.locator("[data-receipt]").is_visible() and pg.locator("[data-rcpt-stamp]").count() == 1, g, "모바일에서도 영수증 보임 · 낭비 경고 1")
        ok(dom_receipt(pg)["kind"] == "full_waste", g, "모바일 디즈니+ 전액 낭비 헤드라인")
        panel_h = pg.evaluate("() => Math.round(document.querySelector('#mFilterPanel').getBoundingClientRect().height)")
        ok(panel_h <= 2, g, f"필터 패널 접힘 (높이 {panel_h})")
        pg.click("#mFilterToggle")
        pg.wait_for_timeout(450)
        opened = pg.evaluate("() => { const e = document.querySelector('#mFilterPanel'); return {h: Math.round(e.getBoundingClientRect().height), vis: getComputedStyle(e.querySelector('.mpanel__in')).visibility}; }")
        ok(opened["h"] > 80 and opened["vis"] == "visible", g, f"48px 바 탭 → 빠른 필터 패널 펼침 (높이 {opened['h']})")
        ok(pg.locator("#quickFilter .astryx-segmented-control-item").count() >= 6, g, "펼친 패널에 빠른 필터 6개")
        pg.click("#mDone")
        pg.wait_for_timeout(400)
        ok(pg.evaluate("() => document.querySelector('#mFilterPanel').getBoundingClientRect().height") <= 2, g, "완료 → 패널 다시 접힘")
        ok(pg.locator("#topGrid .pcard").count() == 9, g, "모바일 1위 9편 카드")
        # 모바일 퀴즈 보기/답
        pg.locator("#quiz").scroll_into_view_if_needed()
        pg.wait_for_timeout(250)
        pg.click("[data-quiz-reveal]")
        pg.wait_for_timeout(260)
        ok(dom_quiz(pg)["revealed"] and dom_quiz(pg)["answer"] == QUIZ[0]["answer"], g, f"모바일 퀴즈 답 보기 — {dom_quiz(pg)['answer']}")
        ok(errs == [] and bad == [], g, f"모바일 오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── H. v12.1 — 모바일 외톨이 줄바꿈 0건 · 날짜 안 잘림 · 데스크톱 히어로 좌우 균형 ──
        LINE_JS = """() => {
            const lineInfo = (el) => {
              if (!el) return null;
              const cs = Array.from(el.querySelectorAll('*'));
              const chars = [];
              const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
              let n;
              while ((n = walker.nextNode())) {
                for (let i = 0; i < n.textContent.length; i++) {
                  const rg = document.createRange(); rg.setStart(n, i); rg.setEnd(n, i + 1);
                  const r = rg.getBoundingClientRect();
                  if (r.width === 0 && r.height === 0) continue;
                  chars.push({ch: n.textContent[i], t: Math.round(r.top)});
                }
              }
              if (!chars.length) return null;
              const tops = [];
              chars.forEach((c) => { if (!tops.some((t) => Math.abs(t - c.t) <= 4)) tops.push(c.t); });
              tops.sort((a, b) => a - b);
              const lastTop = tops[tops.length - 1];
              const lastText = chars.filter((c) => Math.abs(c.t - lastTop) <= 4).map((c) => c.ch).join('').trim();
              const firstText = chars.filter((c) => Math.abs(c.t - tops[0]) <= 4).map((c) => c.ch).join('').trim();
              return {lines: tops.length, last: lastText, lastLen: lastText.replace(/\\s+/g, '').length, first: firstText};
            };
            const rx = document.querySelector('[data-rcpt-rx] b');
            const src = document.querySelector('.rcpt__src');
            const nw = document.querySelector('.rcpt__src .nw');
            return {
              rx: lineInfo(rx), src: lineInfo(src),
              dateRects: nw ? nw.getClientRects().length : null, dateText: nw ? nw.textContent : null,
            };
          }"""
        for qs in ("", "?ott=netflix", "?ott=disneyplus", "?ott=tving,disneyplus", "?ott=none", "?ott=" + ",".join(KEYS)):
            ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + qs, errs, bad)
            d = pg.evaluate(LINE_JS)
            g = f"H·390·{qs or 'empty'}"
            if d["rx"]:
                ok(d["rx"]["lastLen"] >= 4, g, f"처방 마지막 줄 외톨이 없음 — 「{d['rx']['last']}」 ({d['rx']['lastLen']}자 · {d['rx']['lines']}줄)")
            ok(d["src"] is not None and d["src"]["lastLen"] >= 4, g, f"출처 마지막 줄 외톨이 없음 — 「{d['src']['last'] if d['src'] else None}」 ({d['src']['lastLen'] if d['src'] else None}자 · {d['src']['lines'] if d['src'] else None}줄)")
            ok(d["dateRects"] == 1 and d["dateText"] == "2027-01-01", g, f"출처 요금 확인일 2027-01-01 한 줄에 통째로 (rect {d['dateRects']}개)")
            ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 (errs {errs[:2]} · bad {bad[:2]})")
            ctx.close()

        # v12.1 ⑤ — 데스크톱 히어로 좌우 균형: 전체 7개여도 왼쪽 아래 빈 구멍이 크지 않다
        for qs, limit in (("?ott=" + ",".join(KEYS), 220), ("?ott=netflix", 40), ("?ott=disneyplus", 40), ("?ott=tving,disneyplus", 40), ("?ott=none", 40)):
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + qs, errs, bad)
            d = pg.evaluate("""() => {
                const col = document.querySelector('.dash__col').getBoundingClientRect();
                const rc = document.querySelector('#receipt').getBoundingClientRect();
                const ws = document.querySelector('#weekSummary');
                const wsr = ws ? ws.getBoundingClientRect() : null;
                const wsCells = Array.from(document.querySelectorAll('.wsum__cell')).map((c) => ({k: c.querySelector('.wsum__cl').textContent, v: c.querySelector('.wsum__cv').textContent, clip: c.querySelector('.wsum__cs') ? c.querySelector('.wsum__cs').scrollWidth > c.querySelector('.wsum__cs').clientWidth + 1 : null, vclip: c.querySelector('.wsum__cv').scrollWidth > c.querySelector('.wsum__cv').clientWidth + 1}));
                const qz = document.querySelector('#quiz').getBoundingClientRect();
                return {colBottom: Math.round(col.bottom), rcptBottom: Math.round(rc.bottom), ws: wsr ? {h: Math.round(wsr.height), top: Math.round(wsr.top), w: Math.round(wsr.width)} : null, wsCells, gapAfterQuiz: wsr ? Math.round(wsr.top - qz.bottom) : null};
              }""")
            g = f"H·1440·{qs}"
            gap = d["rcptBottom"] - d["colBottom"]
            ok(-limit <= gap <= limit, g, f"히어로 좌우 균형 — 영수증 아래끝 − 왼쪽 아래끝 = {gap}px (허용 ±{limit})")
            ok(d["ws"] is not None and d["ws"]["h"] >= 44 and d["gapAfterQuiz"] == 12, g, f"「이번 주 한눈에」 요약 바 — 퀴즈 아래 12px · 높이 {d['ws']['h'] if d['ws'] else None}px")
            ok(len(d["wsCells"]) == 3 and all(not c["clip"] and not c["vclip"] for c in d["wsCells"]), g, f"요약 3칸 잘림 0 — {[(c['k'], c['v']) for c in d['wsCells']]}")
            ok(len(errs) == 0 and len(bad) == 0, g, f"오류 0 (errs {errs[:2]} · bad {bad[:2]})")
            ctx.close()

        # ── G. 정적 — 빌드 산출물 전수 ──
        g = "G·정적"
        hits = []
        files = [ROOT / "index.html", ROOT / "assets/bundle/genrank.js", ROOT / "assets/bundle/genrank.css", ROOT / "assets/style.css",
                 ROOT / "scripts/build_site.py", ROOT / "web/src/HomeApp.jsx", ROOT / "web/src/InsightsApp.jsx"]
        for f in files:
            if TYPO in f.read_text(encoding="utf-8"):
                hits.append(f.name)
        ok(len(hits) == 0, g, f"라프텔 표기 오타 0건 — 빌드 HTML·JS·CSS·소스 전수 (발견 {hits})")
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok('id="receipt"' in idx and "이달의 OTT 판정 영수증" in idx, g, "SSR index.html 에 영수증 카드 포함(노스크립트·첫 페인트)")
        ok("dash__in dash__in--v12" in idx and 'class="chips" id="ottChips"' in idx, g, "SSR 히어로 v12 2단 + 7개 OTT 칩")
        ok('class="dash__score"' not in idx and "dash__score" not in idx, g, "SSR index.html 에 .dash__score 0건")
        ok('data-receipt data-mode="empty"' in idx and 'data-rcpt-empty' in idx and '예시로 보기 — 티빙 + 디즈니+' in idx, g, "SSR 기본 상태 — 미선택 영수증 + 예시 버튼(숫자 지어내지 않음)")
        ok('data-quiz' in idx and 'data-quiz-reveal' in idx and 'data-quiz-tab="2"' in idx, g, "SSR index.html 에 반전 퀴즈 3탭·답 보기 포함")
        ok('id="wow"' in idx and "이번 주 AI 순위 급변 · WoW" in idx and "「슈츠」" in idx, g, "SSR index.html 에 WoW 실측 보드 포함")
        ok("매주 월요일 06:00 자동 갱신" in idx, g, "SSR 에 주간 갱신(재방문 이유) 문구")
        ok('id="weekSummary"' in idx and "이번 주 한눈에" in idx and "12.4년" in idx and "실제 작품 39편 중" in idx and "2027-01-01" in idx, g, "SSR index.html 에 「이번 주 한눈에」 요약 바(1위 평균 나이 · 순위 변동 · 요금 기준일)")
        _wow = idx[idx.index('id="wow"'):idx.index('id="wow"') + 12000]
        ok('wow__note' in _wow and "OTT 플랫폼명으로 잡힌 1건(넷플릭스)은 제외" in _wow and "지난주보다 <b>16편</b>의 순위가 바뀌었어요" in _wow, g, "SSR WoW — 「16편의」 · 플랫폼명 제외 각주")
        ok('「넷플릭스」' not in _wow and 'data-work="넷플릭스"' not in _wow and _wow.count('data-wow="up"') == 3 and _wow.count('data-wow="down"') == 3, g, "SSR WoW — 플랫폼명 항목 0건 · 상승 3/하락 3")
        ok('class="pcard__catsuf"' in idx and 'class="pcard__year"' in idx, g, "SSR 포스터 카드 — 분야 접미/연도 분리 마크업")
        ok('class="rcpt__src"' in idx and 'class="nw"' in idx, g, "SSR 출처 — 요금 확인일 nowrap")
        bjs = (ROOT / "assets/bundle/genrank.js").read_text(encoding="utf-8")
        bcss = (ROOT / "assets/style.css").read_text(encoding="utf-8")
        ok('data-rcpt-headline' in bjs and 'data-quiz-reveal' in bjs and 'wow__item' in bjs, g, "빌드 번들에 v12 헤드라인·반전 퀴즈·WoW 컴포넌트 포함")
        ok('.rcpt__strip' in bcss and '.quiz__answer' in bcss and '.wow__box' in bcss, g, "스타일시트에 v12 영수증 스트립·퀴즈·WoW 스타일 포함")
        ok("dash__score" not in (ROOT / "scripts/build_site.py").read_text(encoding="utf-8") and "dash__score" not in (ROOT / "web/src/HomeApp.jsx").read_text(encoding="utf-8"), g, "소스(build_site.py·HomeApp.jsx)에 .dash__score 0건")
        b.close()
    httpd.shutdown()

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    failed = [r for r in results if not r["ok"]]
    out = {
        "version": "v12.1", "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "passed": passed, "total": total,
        "failed": [f"{r['group']} · {r['msg']}" for r in failed], "results": results,
    }
    rep_path = ROOT / "docs/screenshots/audit-v12-report.json"
    rep_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"audit_v12: {passed}/{total} checks")
    for r in failed:
        print("  FAIL", r["group"], "·", r["msg"])
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
