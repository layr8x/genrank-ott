#!/usr/bin/env python3
"""v12 — AI 반전 퀴즈 3문항 · 주간 급변(WoW) 미니 보드 독립 검산.

1) data/dataset.json 만으로 viral.py 를 쓰지 않은 순진한 구현으로 퀴즈 3문항의
   핵심 수치(27.6년 전 / ChatGPT 75% vs 네이버 AI탭 25%, 3배 / 슈츠 204→2 +202)와
   WoW 상승·하락 항목을 다시 계산해 대조한다.
2) 같은 계산을 Node 로 web/src/viral.js 에 넣어 Python 결과와 전수 교차 비교한다.
3) 빌드된 index.html 에 SSR 퀴즈·WoW·수치가 박혔는지 확인한다.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import viral  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
checks = 0
diffs: list[str] = []


def ok(cond: bool, msg: str):
    global checks
    checks += 1
    if not cond:
        diffs.append(msg)


def pct1(n: int, d: int) -> float:
    return ((2000 * n + d) // (2 * d)) / 10.0 if d else 0.0


def r1(x: float) -> float:
    return int(x * 10 + 0.5) / 10.0


def fmt(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


def main() -> int:
    out = viral.compute_viral(DS)
    quiz = {q["key"]: q for q in out["quiz"]}
    wow = out["wow"]

    works = DS["works"]
    by_id = {w["id"]: w for w in works}
    by_title = {w["title"]: w for w in works}
    ref_year = int(str(DS["meta"]["week_start"])[:4])
    panel = {p["key"]: p for p in DS["meta"]["panel"]}

    # 1) 시간 왜곡 — 분야별 1~5위 평균 나이
    ages = []
    for c in DS["categories"]:
        ys = [by_id[t["work"]]["year"] for t in c["top"] if isinstance(by_id[t["work"]].get("year"), int)]
        if ys:
            av = sum(ys) / len(ys)
            ages.append({"label": c["label"], "avg_year": r1(av), "avg_age": r1(ref_year - av), "url": c["genrank_url"]})
    old = max(ages, key=lambda x: (x["avg_age"], x["avg_year"]))
    new = min(ages, key=lambda x: (x["avg_age"], x["avg_year"]))
    ok(old["label"] == "코미디 시리즈" and old["avg_age"] == 27.6 and old["avg_year"] == 1998.4, f"가장 오래된 분야 — {old}")
    ok(new["label"] == "리얼리티 TV" and new["avg_age"] == 5.6 and new["avg_year"] == 2020.4, f"가장 최근 분야 — {new}")
    q = quiz["time"]
    ok(q["answer"] == "27.6년 전" and q["answer_sub"] == "1998.4년작", f"퀴즈1 정답 — {q['answer']} / {q['answer_sub']}")
    ok("코미디 시리즈 1~5위" in q["question"] and "5.6년 전" in q["detail"] and "2020.4년작" in q["detail"], f"퀴즈1 문장 — {q['question']} / {q['detail']}")
    ok(q["url"] == old["url"] and q["src_label"] == "GenRank 코미디 시리즈 원문 ↗", f"퀴즈1 근거 링크 — {q['url']}")

    # 2) AI 편향 — K-드라마 티빙 언급 비중
    kd = next(c for c in DS["categories"] if c.get("model_mentions"))
    mm = kd["model_mentions"]
    order, rows = mm["order"], mm["rows"]
    mapped = [r for r in rows if r["name"] in by_title and (by_title[r["name"]].get("ott_keys") or [])]
    tv = []
    for i, k in enumerate(order):
        den = sum(r["counts"][i] for r in mapped)
        n = sum(r["counts"][i] for r in mapped if "tving" in (by_title[r["name"]].get("ott_keys") or []))
        tv.append({"key": k, "service": panel[k]["service"], "n": n, "den": den, "pct": pct1(n, den)})
    hi = max(tv, key=lambda x: x["pct"])
    lo = min(tv, key=lambda x: x["pct"])
    ratio = r1(hi["pct"] / lo["pct"])
    ok((hi["service"], hi["pct"], hi["n"], hi["den"]) == ("ChatGPT", 75.0, 15, 20), f"티빙 최고 — {hi}")
    ok((lo["service"], lo["pct"], lo["n"], lo["den"]) == ("네이버 AI탭", 25.0, 3, 12), f"티빙 최저 — {lo}")
    ok(ratio == 3.0 and fmt(ratio) == "3", f"티빙 비중 배수 — {ratio}")
    q = quiz["bias"]
    ok(q["answer"] == "ChatGPT 75% vs 네이버 AI탭 25%" and q["answer_sub"] == "3배 차이", f"퀴즈2 정답 — {q['answer']} / {q['answer_sub']}")
    ok("15/20" in q["detail"] and "3/12" in q["detail"] and "5편" in q["detail"], f"퀴즈2 근거 — {q['detail']}")
    ok(q["url"] == kd["genrank_url"], f"퀴즈2 근거 링크 — {q['url']}")

    # 3) WoW — previous_rank 기반
    tracked = changed = 0
    ups, downs = [], []
    for c in DS["categories"]:
        for t in c["top"]:
            if t.get("previous_rank") is None:
                continue
            tracked += 1
            w = by_id[t["work"]]
            delta = int(t["previous_rank"]) - int(t["rank"])
            rec = {"id": w["id"], "title": w["title"], "cat": c["label"], "prev": int(t["previous_rank"]), "rank": int(t["rank"]), "delta": delta,
                   "url": w["genrank_url"], "caturl": c["genrank_url"]}
            if delta > 0:
                changed += 1
                ups.append(rec)
            elif delta < 0:
                changed += 1
                downs.append(rec)
    ups.sort(key=lambda x: (-x["delta"], x["rank"], x["title"]))
    downs.sort(key=lambda x: (x["delta"], x["rank"], x["title"]))
    ok(tracked == 40 and changed == 17, f"WoW 모집단 — tracked {tracked} · changed {changed}")
    # sort tie는 Python/JS 공통 (ci,ti) — 값 집합 검증
    ok(len(ups) == 10 and len(downs) == 7, f"WoW 상승/하락 수 — {len(ups)}/{len(downs)}")
    ok(max(ups, key=lambda x: x["delta"])["title"] == "슈츠" and ups[0]["prev"] == 204 and ups[0]["rank"] == 2 and ups[0]["delta"] == 202, f"WoW 최대 상승 — {ups[0]}")
    ok(wow["ups"][0]["title"] == "슈츠" and wow["ups"][0]["delta"] == 202, f"viral WoW 상승 1위 — {wow['ups'][0]}")
    ok({x["title"] for x in wow["ups"]} == {"슈츠", "넷플릭스", "Better Call Saul"}, f"WoW 상승 TOP3 — {[x['title'] for x in wow['ups']]}")
    ok([x["title"] for x in wow["downs"]] == ["오징어 게임", "The Wire"], f"WoW 하락 TOP2 — {[x['title'] for x in wow['downs']]}")
    q = quiz["wow"]
    ok(q["answer"] == "「슈츠」" and q["answer_sub"] == "+202계단", f"퀴즈3 정답 — {q['answer']} / {q['answer_sub']}")
    ok("지난주 204위" in q["question"] and "2위" in q["question"] and "2026-53주" in q["question"], f"퀴즈3 질문 — {q['question']}")
    ok(q["url"] == "https://www.genrank.com/ko-kr/e/슈츠" and q["src_label"] == "GenRank 「슈츠」 원문 ↗", f"퀴즈3 근거 링크 — {q['url']}")
    ok(wow["refresh"] == "매주 월요일 06:00 자동 갱신 — 다음 주 순위 변동도 확인하세요", f"WoW 갱신 문구 — {wow['refresh']}")

    # 4) Python vs Node(web/src/viral.js) 전체 JSON 동일
    node = os.environ.get("NODE_BIN") or shutil.which("node")
    if not node:
        for cand in ("/workspace/tmp_astryx/node/node-v22.20.0-linux-x64/bin/node", str(Path.home() / "tmp_astryx/node/node-v22.20.0-linux-x64/bin/node")):
            if Path(cand).exists():
                node = cand
                break
    ok(node is not None, "node 바이너리를 찾지 못해 JS 교차검산 불가")
    if node:
        runner = HERE / "verify_viral_js.mjs"
        proc = subprocess.run([node, str(runner)], capture_output=True, text=True, cwd=str(ROOT))
        ok(proc.returncode == 0, f"node runner 실패: {proc.stderr[:400]}")
        if proc.returncode == 0:
            js = json.loads(proc.stdout)
            ok(js == out, "Python compute_viral == Node computeViral (전체 JSON)")

    # 5) index.html SSR 반영
    text = re.sub(r"<[^>]+>", "", HTML)
    ok('id="quiz"' in HTML and QUIZ_FIRST(quiz) in text, "SSR 첫 반전 퀴즈 질문")
    ok('id="wow"' in HTML and "지난주보다 <b>17편</b>" in HTML, "SSR WoW 제목 17편")
    ok("「슈츠」" in HTML and "204위" in HTML and "▲ 202" in HTML, "SSR WoW 슈츠 204→2 +202")
    ok("지난주와 비교 가능한 40편 중" in text and "매주 월요일 06:00 자동 갱신" in text, "SSR WoW 모집단 40편 · 갱신 문구")
    ok("「오징어 게임」" in HTML and "The Wire" in HTML and "Better Call Saul" in HTML, "SSR WoW 하락·상승 항목")

    print(f"verify_viral: {checks} checks · discrepancies: {len(diffs)}")
    for d in diffs:
        print("  DISCREPANCY:", d)
    return 1 if diffs else 0


def QUIZ_FIRST(quiz: dict) -> str:
    q = quiz["time"]
    return q["question"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    sys.exit(main())
