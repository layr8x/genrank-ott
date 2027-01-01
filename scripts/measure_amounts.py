#!/usr/bin/env python3
"""v13.3 — 금액(₩) 표시 셀렉터 전수 실측 + 200% 확대 크롭 캡처.

로컬 HTTP 서버(contests/genrank-ott)에서 실제 빌드(assets/bundle/genrank.js · index.html)를 열어
금액·숫자가 찍히는 모든 요소의 computed font-family · font-size · font-weight · letter-spacing ·
word-spacing · font-variant-numeric 과 요소 폭/높이/한 줄 여부를 JSON 으로 남긴다.
같은 요소를 device_scale_factor=2(=200% 확대)로 잘라 docs/screenshots/v133-amount-zoom-<tag>-*.png 로 저장한다.

  python3 scripts/measure_amounts.py --tag before   # docs/screenshots/v133-amount-metrics-before.json + v133-amount-zoom-before-*.png
  python3 scripts/measure_amounts.py --tag after    # docs/screenshots/v133-amount-metrics-after.json  + v133-amount-zoom-after-*.png
"""
from __future__ import annotations

import argparse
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
SERVE_ROOT = ROOT
CROP_DIR = ROOT / "docs/screenshots"
sys.path.insert(0, str(HERE))
from playwright.sync_api import sync_playwright  # noqa: E402

ALL7 = "netflix,tving,coupangplay,wavve,disneyplus,watcha,laftel"

# 장면(시나리오)별로 잴 금액·숫자 셀렉터. (selector, 설명)
SCENES = [
    {
        "key": "demo-1440", "w": 1440, "h": 900, "url": "/", "actions": [],
        "crops": [
            ("hero", ".rcpt__hero"), ("status", ".rcpt__status"), ("strip", ".rcpt__strip"),
            ("items", ".rcpt__items"), ("totals-rx", ".rcpt__totals, .rcpt__rx"),
        ],
        "sels": [
            (".rcpt__hlead", "헤드라인 앞 단어 「연」"),
            (".rcpt__hval", "헤드라인 금액 ₩84,000"),
            (".rcpt__htail", "헤드라인 뒤 단어 「낭비」"),
            (".rcpt__saved", "저장 비교 줄"),
            (".rcpt__wow", "이번 주 내 OTT 변동 띠"),
            (".rcpt__cv", "3칸 스트립 값 (첫 칸)"),
            ("[data-rcpt-metric=\"per-title\"] .rcpt__cv", "3칸 스트립 편당 가격 ₩735"),
            ("[data-rcpt-metric=\"per-title\"] .rcpt__cs", "3칸 스트립 「/편」"),
            (".rcpt__fee", "품목 월 요금 (티빙 ₩5,500/월)"),
            (".rcpt__totm", "합계 월 ₩12,500/월"),
            (".rcpt__totm--year", "합계 연 ₩150,000/년"),
            (".rcpt__rx", "1줄 처방 (연 ₩84,000 절약)"),
            (".rcpt__swapgain b[data-swap-save]", "교체 처방 절약액 연 ₩66,000 절약"),
            (".rcpt__swapgain b[data-swap-add]", "교체 처방 +8편"),
            (".rcpt__swapgain span[data-swap-top1]", "교체 처방 AI 1위 +4편"),
            (".rcpt__swaptxt", "교체 처방 문장 전체"),
        ],
    },
    {
        "key": "sim-1440", "w": 1440, "h": 900, "url": "/", "actions": ["sim:disneyplus"],
        "crops": [("sim", ".rcpt__sim")],
        "sels": [
            (".rcpt__sim .rcpt__hval", "해지 시뮬 절약액 연 ₩84,000"),
            (".rcpt__simrow dd b", "잃는 AI 1위 0편"),
            ("[data-sim-after]", "해지 후 요금 월 ₩5,500 · 연 ₩66,000"),
            ("[data-sim-all]", "전체 44편 17편 → 17편"),
            (".rcpt__simrow dd", "해지 시뮬 행 값 전체"),
        ],
    },
    {
        "key": "pareto-1440", "w": 1440, "h": 900, "url": "/", "actions": ["pareto"],
        "crops": [("pareto", ".rcpt__pareto")],
        "sels": [
            (".rcpt__pareto-chain", "파레토 연결 문장 (₩0 … ₩25,900)"),
            (".rcpt__pccost", "파레토 단계 월 요금 (첫 칸 ₩0)"),
            (".rcpt__pc:nth-child(2) .rcpt__pccost", "파레토 단계 월 요금 ₩5,500"),
            (".rcpt__pc:nth-child(3) .rcpt__pccost", "파레토 단계 월 요금 ₩7,000"),
            (".rcpt__pc:nth-child(4) .rcpt__pccost", "파레토 단계 월 요금 ₩12,500"),
            (".rcpt__pccount", "파레토 단계 편수 17/44편"),
            (".rcpt__pcmeta", "파레토 단계 메타 AI 1위 3/9"),
        ],
    },
    {
        "key": "all7-1440", "w": 1440, "h": 900, "url": "/?ott=" + ALL7, "actions": [],
        "crops": [("savefirst", ".rcpt__savefirst")],
        "sels": [
            (".rcpt__savefirst", "해지 절약 우선 (연 ₩297,480 절약)"),
            (".rcpt__totm", "전체 7곳 합계 월 ₩50,690/월"),
            (".rcpt__totm--year", "전체 7곳 합계 연 ₩608,280/년"),
            (".rcpt__rx", "전체 7곳 처방 (연 ₩202,800 절약)"),
        ],
    },
    {
        "key": "demo-390", "w": 390, "h": 844, "url": "/", "actions": [],
        "crops": [("m-hero", ".rcpt__hero"), ("m-strip", ".rcpt__strip"), ("m-totals", ".rcpt__totals"), ("m-swap", ".rcpt__swap")],
        "sels": [
            (".rcpt__hval", "모바일 헤드라인 ₩84,000"),
            (".rcpt__saved", "모바일 저장 비교 줄"),
            (".rcpt__wow", "모바일 내 OTT 변동 띠"),
            ("[data-rcpt-metric=\"per-title\"] .rcpt__cv", "모바일 편당 가격 ₩735"),
            (".rcpt__fee", "모바일 품목 월 요금"),
            (".rcpt__totm", "모바일 합계 월"),
            (".rcpt__totm--year", "모바일 합계 연"),
            (".rcpt__rx", "모바일 처방"),
            (".rcpt__swapgain b[data-swap-save]", "모바일 교체 처방 절약액"),
        ],
    },
    {
        "key": "demo-320", "w": 320, "h": 720, "url": "/", "actions": [],
        "crops": [("s-hero", ".rcpt__hero"), ("s-strip", ".rcpt__strip"), ("s-totals", ".rcpt__totals"), ("s-swap", ".rcpt__swap")],
        "sels": [
            (".rcpt__hval", "320 헤드라인 ₩84,000"),
            (".rcpt__saved", "320 저장 비교 줄"),
            (".rcpt__wow", "320 내 OTT 변동 띠"),
            ("[data-rcpt-metric=\"per-title\"] .rcpt__cv", "320 편당 가격 ₩735"),
            (".rcpt__fee", "320 품목 월 요금"),
            (".rcpt__totm", "320 합계 월"),
            (".rcpt__rx", "320 처방"),
            (".rcpt__swapgain b[data-swap-save]", "320 교체 처방 절약액"),
        ],
    },
    {
        "key": "appx-weekly-1440", "w": 1440, "h": 900, "url": "/", "actions": ["appx", "tab:weekly", "quiz-reveal"],
        "crops": [("appx-wow", "#wow"), ("appx-wsum", "#weekSummary"), ("appx-quiz", "#quiz")],
        "sels": [
            (".wsum__cv", "이번 주 한눈에 12.4년"),
            ("[data-wsum=\"changed\"] .wsum__cv", "지난주 대비 변동 16편"),
            ("[data-wsum=\"checked\"] .wsum__cv", "요금 기준일 2027-01-01"),
            (".quiz__a b", "반전 퀴즈 정답 숫자 (27.6년 전)"),
            (".quiz__asub", "반전 퀴즈 보조 (1998.4년작)"),
            (".wow__pos b", "WoW 순위 2위"),
            (".wow__delta b", "WoW 변동 ▲ 202"),
            (".wow__meta", "WoW 모집단 문장 (39편 중 16편)"),
        ],
    },
    {
        "key": "appx-bias-1440", "w": 1440, "h": 900, "url": "/", "actions": ["appx", "tab:bias"],
        "crops": [("appx-bias", "#appxPanel-bias")],
        "sels": [
            ("table.bias td b", "OTT 편향 지수 % (ChatGPT 티빙 75%)"),
            ("table.bias td small", "OTT 편향 지수 n/den 15/20"),
            ("table.bias tbody th", "OTT 편향 지수 AI 이름"),
            (".supbars b", "공급 편중 막대 수치"),
            (".ins-fact", "사각지대 사실 문장"),
            ("table.bias td[data-ott=\"tving\"] b", "ChatGPT×티빙 75.0%"),
        ],
    },
    {
        "key": "appx-proof-1440", "w": 1440, "h": 900, "url": "/", "actions": ["appx", "tab:proof"],
        "crops": [],
        "sels": [
            (".pcard__rank", "포스터 카드 순위 01"),
            (".rowshead__n", "이번 주 1위 9편"),
        ],
    },
    {
        "key": "appx-source-1440", "w": 1440, "h": 900, "url": "/", "actions": ["appx", "tab:source"],
        "crops": [("appx-source", "#appxPanel-source")],
        "sels": [
            (".fresh__v", "데이터 신선도 날짜"),
            (".qa__a", "데이터 출처 Q&A 본문 (숫자 포함)"),
        ],
    },
]

MEASURE_JS = """(sels) => {
  const out = [];
  for (const [sel, label] of sels) {
    const e = document.querySelector(sel);
    if (!e) { out.push({sel, label, missing: true}); continue; }
    const cs = getComputedStyle(e);
    const r = e.getBoundingClientRect();
    const txt = (e.innerText || e.textContent || '').replace(/\\s+/g, ' ').trim();
    const fs = parseFloat(cs.fontSize);
    const ls = cs.letterSpacing === 'normal' ? 0 : parseFloat(cs.letterSpacing);
    const ws = cs.wordSpacing === 'normal' ? 0 : parseFloat(cs.wordSpacing);
    out.push({
      sel, label, text: txt.slice(0, 80), fontFamily: cs.fontFamily.split(',')[0].replace(/["']/g, ''),
      fontSize: +fs.toFixed(2), fontWeight: cs.fontWeight,
      letterSpacing: +ls.toFixed(3), letterSpacingEm: +(ls / fs).toFixed(4), wordSpacing: +ws.toFixed(3),
      wordSpacingEm: +(ws / fs).toFixed(4), fontVariantNumeric: cs.fontVariantNumeric || 'normal',
      width: Math.round(r.width), height: Math.round(r.height),
      singleLine: r.height <= fs * 1.65,
      overflows: e.scrollWidth > e.clientWidth + 1,
      color: cs.color, bg: cs.backgroundColor,
    });
  }
  return out;
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(SERVE_ROOT))
    socketserver.TCPServer.allow_reuse_address = True

    class T(socketserver.ThreadingMixIn, socketserver.TCPServer):
        daemon_threads = True

    httpd = T(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def run_scene(b, base, sc, tag, shot_dir):
    """장면 하나를 열어 금액 셀렉터 실측 + 200%(device_scale_factor=2) 크롭 캡처."""
    ctx = b.new_context(viewport={"width": sc["w"], "height": sc["h"]}, reduced_motion="reduce", device_scale_factor=2)
    errs = []
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(base.rstrip("/") + sc["url"], wait_until="networkidle")
    pg.wait_for_selector("[data-receipt]", timeout=8000)
    pg.wait_for_timeout(400)
    for act in sc["actions"]:
        if act.startswith("sim:"):
            pg.click('#receipt [data-sim-toggle="' + act.split(":", 1)[1] + '"]')
        elif act == "pareto":
            pg.click(".rcpt__pareto-sum")
        elif act == "appx":
            pg.click("[data-appx-toggle]")
        elif act.startswith("tab:"):
            pg.click('[data-appx-tab="' + act.split(":", 1)[1] + '"]')
        elif act == "quiz-reveal":
            pg.click("#quiz [data-quiz-reveal]")
        pg.wait_for_timeout(600)
    rows = pg.evaluate(MEASURE_JS, [[s, l] for s, l in sc["sels"]])
    crops = []
    for name, sel in sc.get("crops", []):
        el = pg.query_selector(sel.split(",")[0].strip())
        if el is None:
            crops.append({"name": name, "sel": sel, "missing": True})
            continue
        path = shot_dir / f"v133-amount-zoom-{tag}-{name}.png"
        # 요소 상자를 8px 넓혀 크롭 — 글리프 왼쪽 베어링(₩)이 잘리지 않게. device_scale_factor=2 → 200% 확대.
        box = pg.evaluate("(e) => { e.scrollIntoView({block: 'center'}); const r = e.getBoundingClientRect(); return {x: r.left + window.scrollX, y: r.top + window.scrollY, w: r.width, h: r.height}; }", el)
        pad = 8
        clip = {"x": max(0, box["x"] - pad), "y": max(0, box["y"] - pad), "width": box["w"] + pad * 2, "height": box["h"] + pad * 2}
        pg.screenshot(path=str(path), clip=clip, full_page=True)
        crops.append({"name": name, "sel": sel, "path": str(path.relative_to(CROP_DIR.parent.parent)) if str(path).startswith(str(ROOT)) else str(path)})
    ctx.close()
    return {"key": sc["key"], "viewport": [sc["w"], sc["h"]], "url": sc["url"], "actions": sc["actions"],
            "errors": errs, "rows": rows, "crops": crops}


def main() -> int:
    global SERVE_ROOT, CROP_DIR
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True, help="before | after")
    ap.add_argument("--out", default="")
    ap.add_argument("--root", default="", help="서빙할 사이트 루트(기본: 이 저장소)")
    ap.add_argument("--crop-dir", default="", help="크롭 PNG 저장 폴더(기본: ROOT/docs/screenshots)")
    args = ap.parse_args()
    if args.root:
        SERVE_ROOT = pathlib.Path(args.root).resolve()
    if args.crop_dir:
        CROP_DIR = pathlib.Path(args.crop_dir).resolve()
    CROP_DIR.mkdir(parents=True, exist_ok=True)
    shot_dir = CROP_DIR
    out_path = pathlib.Path(args.out) if args.out else shot_dir / f"v133-amount-metrics-{args.tag}.json"
    httpd, port = serve()
    base = f"http://127.0.0.1:{port}/"
    scenes = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for sc in SCENES:
            scenes.append(run_scene(b, base, sc, args.tag, shot_dir))
        b.close()
    httpd.shutdown()
    doc = {"tag": args.tag, "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "scenes": scenes}
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(s["rows"]) for s in scenes)
    print(f"measure_amounts [{args.tag}]: {len(scenes)} scenes · {n} elements → {out_path}")
    for s in scenes:
        miss = [r["sel"] for r in s["rows"] if r.get("missing")]
        if s["errors"] or miss:
            print("  WARN", s["key"], "errors", s["errors"][:2], "missing", miss[:3])
    return 0


if __name__ == "__main__":
    sys.exit(main())
