#!/usr/bin/env python3
"""v11 — 🧾 구독 영수증·손해 계산기 Playwright 자동 감사.

로컬 HTTP 서버(contests/genrank-ott)를 띄워 실제 배포 번들(assets/bundle/genrank.js)과
빌드된 index.html 을 검사한다:
  A. 6해상도(320/360/390/768/1024/1440) 가로 넘침 0px · JS 오류 0 · 실패 요청 0
  B. 영수증 수치가 scripts/receipt.py 결과와 DOM 에서 0원/0편 일치 (7개 상태)
  C. 칩 클릭 → 즉시 재계산 · 예시 버튼 · ?ott= URL · localStorage · 링크 복사
  D. 기존 강점 유지: 3×3 그리드 · 01~04 섹션 · 드로어(GenRank 원문/검색) · 봤어요/찜
  E. 모바일 390: 영수증이 844 폴드 안에 · 48px 접힘 필터 바 · 패널 열기
  F. 공유 PNG/사진 저장 버튼 0건 · 라프텔 표기 오타 0건
결과: docs/screenshots/audit-v11-report.json · 통과 수/전체 출력, 실패 시 exit 1.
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
from playwright.sync_api import sync_playwright  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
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
    pg.wait_for_timeout(300)
    return pg


def dom_receipt(pg) -> dict:
    return pg.evaluate(
        """() => {
        const q = (s) => document.querySelector(s);
        const txt = (s) => { const e = q(s); return e ? e.textContent.replace(/\\s+/g, ' ').trim() : null; };
        const r = q('[data-receipt]');
        return {
          mode: r ? r.dataset.mode : null,
          monthly: txt('[data-rcpt-monthly]'),
          yearly: txt('[data-rcpt-yearly]'),
          coverage: txt('[data-rcpt-metric="coverage"] dd'),
          perTitle: txt('[data-rcpt-metric="per-title"] dd'),
          classic: txt('[data-rcpt-metric="classic"] dd'),
          rx: txt('[data-rcpt-rx] b'),
          items: Array.from(document.querySelectorAll('[data-rcpt-item]')).map((el) => ({
            key: el.dataset.rcptItem, waste: el.dataset.waste, text: el.textContent.replace(/\\s+/g, ' ').trim()
          })),
          stamps: document.querySelectorAll('[data-rcpt-stamp]').length,
          copy: !!q('[data-receipt-copy]'),
          empty: !!q('[data-rcpt-empty]'),
          src: txt('.rcpt__src'), fine: txt('.rcpt__fine'),
        };
      }"""
    )


def main() -> int:
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/"
    with sync_playwright() as p:
        b = p.chromium.launch()

        # ── A. 6해상도 넘침 0 · 오류 0 ──
        for w, h in ((320, 720), (360, 800), (390, 844), (768, 1024), (1024, 768), (1440, 900)):
            ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            errs, bad = [], []
            pg = open_page(ctx, base + "?ott=netflix", errs, bad)
            m = pg.evaluate(
                """() => {
                const de = document.documentElement;
                const rect = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.right), Math.round(r.width)]; };
                const wide = [];
                document.querySelectorAll('#heroApp *, .rcpt *').forEach((e) => {
                  const r = e.getBoundingClientRect();
                  if (r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1)) {
                    const cs = getComputedStyle(e);
                    if (cs.position !== 'fixed') wide.push([e.className && String(e.className).slice(0, 40), Math.round(r.left), Math.round(r.right)]);
                  }
                });
                return {sw: de.scrollWidth, cw: de.clientWidth, iw: window.innerWidth, wide: wide.slice(0, 6), rcpt: rect('#receipt'), chips: document.querySelectorAll('#ottChips .astryx-toggle-button').length};
              }"""
            )
            g = f"A·{w}px"
            ok(m["sw"] <= m["cw"] and m["sw"] <= m["iw"], g, f"가로 넘침 0px (scrollWidth {m['sw']} ≤ {m['iw']})")
            ok(len(m["wide"]) == 0, g, f"화면 밖으로 나간 히어로·영수증 요소 0 (발견 {m['wide'][:3]})")
            ok(len(errs) == 0, g, f"JS 오류 0건 (발견 {errs[:3]})")
            ok(len(bad) == 0, g, f"HTTP ≥400 요청 0건 (발견 {bad[:3]})")
            ok(m["chips"] == 8, g, f"히어로 OTT 칩 8개(7곳+구독 없음) — {m['chips']}")
            ok(m["rcpt"] is not None and m["rcpt"][2] > 200, g, f"영수증 카드 렌더 폭 {m['rcpt']}")
            if w == 390:
                rcbox = pg.evaluate("() => { const r = document.querySelector('#receipt').getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom)}; }")
                ok(rcbox["bottom"] <= h, g, f"390×844 첫 화면에 영수증 전체가 들어옴 (top {rcbox['top']} · bottom {rcbox['bottom']} ≤ {h})")
                mbar = pg.evaluate("() => { const e = document.querySelector('.mbar'); const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return {h: Math.round(r.height), disp: cs.display}; }")
                ok(mbar["disp"] != "none" and 46 <= mbar["h"] <= 50, g, f"모바일 48px 접힘 필터 바 (display {mbar['disp']} · 높이 {mbar['h']})")
            ctx.close()

        # ── B. 영수증 수치 — 7개 상태 × receipt.py 대조 ──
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
            else:
                ok(f"{exp['monthly']:,}" in (d["monthly"] or ""), g, f"월 총액 ₩{exp['monthly']:,} — {d['monthly']}")
                ok(f"{exp['yearly']:,}" in (d["yearly"] or ""), g, f"연 총액 ₩{exp['yearly']:,} — {d['yearly']}")
                ok(f"/ {exp['top1_total']} · 못 봄 {exp['top1_miss']}" in (d["coverage"] or ""), g, f"커버 {exp['coverage']}/{exp['top1_total']} · 못 봄 {exp['top1_miss']} — {d['coverage']}")
                if exp["mode"] == "none":
                    ok("구독료 ₩0" in (d["perTitle"] or ""), g, f"구독 없음 편당 구독료 표시 — {d['perTitle']}")
                    ok((d["classic"] or "").strip().startswith("—"), g, f"구독 없음 고전 착시 표시 — {d['classic']}")
                elif exp["cost_per_title"] is None:
                    ok("∞" in (d["perTitle"] or "") and "전액 낭비" in (d["perTitle"] or ""), g, f"편당 ∞ · 전액 낭비 — {d['perTitle']}")
                else:
                    ok(f"{exp['cost_per_title']:,}" in (d["perTitle"] or ""), g, f"편당 ₩{exp['cost_per_title']:,} — {d['perTitle']}")
                if exp["mode"] != "none":
                    if exp["classic"]:
                        c = exp["classic"]
                        ok(f"{c['avg_age']:.1f}년" in (d["classic"] or "") and f"{c['recent']}편" in (d["classic"] or ""), g, f"고전 착시 평균 {c['avg_age']:.1f}년 · 2020년 이후 {c['recent']}편 — {d['classic']}")
                    else:
                        ok("볼 수 있는 1위 0편" in (d["classic"] or ""), g, f"고전 착시 — {d['classic']}")
                ok(d["rx"] == exp["prescription"], g, f"처방 1줄 — {d['rx']}")
                ok(d["stamps"] == len(exp["waste_keys"]), g, f"낭비 경고 스탬프 {d['stamps']} == {len(exp['waste_keys'])}")
                ok(len(d["items"]) == (1 if exp["mode"] == "none" else len(exp["items"])), g, f"품목 {len(d['items'])}개")
                for it in exp["items"]:
                    row = next((x for x in d["items"] if x["key"] == it["key"]), None)
                    ok(row is not None and f"{it['fee']:,}" in row["text"] and f"AI 1위 {it['top1']}" in row["text"] and f"전체 {it['all']}" in row["text"], g, f"{it['name']} 품목: ₩{it['fee']:,} · AI 1위 {it['top1']}/{exp['top1_total']} · 전체 {it['all']}/{exp['all_total']}")
                ok(d["copy"], g, "이 판정 링크 복사 버튼 있음")
            ok("출처: GenRank.com" in (d["src"] or ""), g, f"출처·요금 기준일 — {d['src']}")
            ok("2027-01-01" in (d["src"] or "") and "최저 유료" in (d["src"] or ""), g, "요금 확인일 2027-01-01 · 최저 유료 기준 표기")
            ok("쿠팡플레이" in (d["fine"] or "") and "0원" in (d["fine"] or ""), g, "쿠팡플레이 일반 회원 0원 각주")
            ctx.close()

        # ── C. 상호작용: 예시 버튼 → 칩 토글 → URL/localStorage → 링크 복사 ──
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce", permissions=["clipboard-read", "clipboard-write"])
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "C·상호작용"
        ok(pg.locator("[data-rcpt-example]").is_visible(), g, "미선택 영수증에 예시 버튼 노출")
        pg.click("[data-rcpt-example]")
        pg.wait_for_timeout(350)
        d = dom_receipt(pg)
        ok(d["mode"] == "selected" and len(d["items"]) == 2 and d["items"][0]["key"] == "tving" and d["items"][1]["key"] == "disneyplus", g, "예시 버튼 → 티빙 + 디즈니+ 선택")
        ok(d["rx"] == "디즈니+는 AI 추천 0편 — 해지하면 연 ₩84,000 절약", g, f"예시 처방 — {d['rx']}")
        ok("ott=tving,disneyplus" in pg.url, g, f"URL ?ott= 반영 — {pg.url.split('?')[-1]}")
        saved = pg.evaluate("() => localStorage.getItem('gr-ott:otts')")
        ok(saved == '["tving","disneyplus"]', g, f"localStorage gr-ott:otts — {saved}")
        pressed = pg.evaluate("() => Array.from(document.querySelectorAll('#ottChips .astryx-toggle-button')).filter((b) => b.getAttribute('data-is-pressed') === 'true' || b.getAttribute('aria-pressed') === 'true').length")
        ok(pressed == 2, g, f"눌린 칩 2개 — {pressed}")
        # 티빙 끄기
        pg.click('#ottChips button[aria-label="티빙"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok([x["key"] for x in d["items"]] == ["disneyplus"] and d["stamps"] == 1, g, "티빙 끄기 → 디즈니+만 · 낭비 경고 1")
        # 디즈니 끄기 → 미선택
        pg.click('#ottChips button[aria-label="디즈니+"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok(d["mode"] == "empty" and "ott=" not in pg.url, g, "마지막 칩 끄기 → 전체(미선택) 복귀 · URL ?ott 제거")
        # 넷플릭스 켜고 링크 복사
        pg.click('#ottChips button[aria-label="넷플릭스"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok(d["mode"] == "selected" and d["rx"].startswith("넷플릭스 하나만으로 전체 44편 중 25편(56.8%) 커버"), g, f"넷플릭스 → {d['rx']}")
        pg.click("[data-receipt-copy]")
        pg.wait_for_timeout(250)
        ok("복사했어요" in pg.inner_text("[data-receipt-copy]"), g, "링크 복사 → 버튼 「복사했어요」 피드백")
        clip = pg.evaluate("() => navigator.clipboard.readText().catch(() => '')")
        ok(clip.endswith("?ott=netflix") or "ott=netflix" in clip, g, f"클립보드 ?ott=netflix — {clip}")
        # 구독 없음
        pg.click('#ottChips button[aria-label="구독 없음"]')
        pg.wait_for_timeout(300)
        d = dom_receipt(pg)
        ok(d["mode"] == "none" and "구독 없음" in d["rx"] and "ott=none" in pg.url, g, f"구독 없음 → {d['rx']}")
        ok(len(errs) == 0 and len(bad) == 0, g, f"상호작용 중 오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── D. 기존 강점 유지 — 3×3 그리드 · 01~04 · 드로어 · 봤어요/찜 ──
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base, errs, bad)
        g = "D·기존 강점"
        ok(pg.locator("#topGrid .pcard").count() == 9, g, "1위 9편 3×3 포스터 그리드")
        grid = pg.evaluate("() => { const c = getComputedStyle(document.querySelector('#topGrid')); return c.gridTemplateColumns.split(' ').length; }")
        ok(grid == 3, g, f"데스크톱 3열 그리드 ({grid}열)")
        body = pg.inner_text("body")
        for n, t in (("01", "전체 목록"), ("02", "하나만 더 고른다면?"), ("03", "AI 사각지대 진단"), ("04", "데이터 출처")):
            ok(t in body and pg.locator(f'#{ {"01":"allworks","02":"addone","03":"insights","04":"data"}[n] }').count() == 1, g, f"{n} {t} 섹션 유지")
        ok("사진 저장" not in body and "공유 PNG" not in body and "이미지 저장" not in body, g, "사진 저장·공유 PNG 버튼 0건")
        ok(TYPO not in pg.content(), g, "라프텔 표기 오타 0건")
        # 드로어 열기 — 첫 카드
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
        st = pg.evaluate("() => ({w: localStorage.getItem('gr-ott:watched'), s: localStorage.getItem('gr-ott:wishlist')})")
        ok(st["w"] and len(st["w"]) > 2, g, f"봤어요 localStorage — {st['w']}")
        ok(st["s"] and len(st["s"]) > 2, g, f"찜 localStorage — {st['s']}")
        ok(errs == [] and bad == [], g, f"D 단계 오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── E. 모바일 390 — 접힘 바 → 펼침 · 영수증 접힘 없음 ──
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, reduced_motion="reduce")
        errs, bad = [], []
        pg = open_page(ctx, base + "?ott=disneyplus", errs, bad)
        g = "E·모바일"
        ok(pg.locator("[data-receipt]").is_visible() and pg.locator("[data-rcpt-stamp]").count() == 1, g, "모바일에서도 영수증 보임 · 낭비 경고 1")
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
        ok(errs == [] and bad == [], g, f"모바일 오류 0 (errs {errs[:2]} · bad {bad[:2]})")
        ctx.close()

        # ── F. 정적 — 빌드 산출물 전체 오타 0 · 가짜 공유 버튼 0 ──
        g = "F·정적"
        hits = []
        for f in [ROOT / "index.html", ROOT / "assets/bundle/genrank.js", ROOT / "assets/bundle/genrank.css", ROOT / "scripts/build_site.py", ROOT / "web/src/HomeApp.jsx", ROOT / "web/src/InsightsApp.jsx"]:
            if TYPO in f.read_text(encoding="utf-8"):
                hits.append(f.name)
        ok(len(hits) == 0, g, f"라프텔 표기 오타 0건 — 빌드 HTML·JS·CSS·소스 전수 (발견 {hits})")
        idx = (ROOT / "index.html").read_text(encoding="utf-8")
        ok('id="receipt"' in idx and "이달의 OTT 판정 영수증" in idx, g, "SSR index.html 에 영수증 카드 포함(노스크립트·첫 페인트)")
        ok("dash__in dash__in--v11" in idx and 'class="chips" id="ottChips"' in idx, g, "SSR 히어로에 7개 OTT 칩")
        b.close()
    httpd.shutdown()

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    failed = [r for r in results if not r["ok"]]
    out = {
        "version": "v11", "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "passed": passed, "total": total,
        "failed": [f"{r['group']} · {r['msg']}" for r in failed], "results": results,
    }
    rep_path = ROOT / "docs/screenshots/audit-v11-report.json"
    rep_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"audit_v11: {passed}/{total} checks")
    for r in failed:
        print("  FAIL", r["group"], "·", r["msg"])
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
