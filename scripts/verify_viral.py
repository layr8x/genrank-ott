#!/usr/bin/env python3
"""v12 — AI 반전 퀴즈 3문항 · 주간 급변(WoW) 미니 보드 독립 검산.

1) data/dataset.json 만으로 viral.py 를 쓰지 않은 순진한 구현으로 퀴즈 3문항의
   핵심 수치(27.6년 전 / ChatGPT 75% vs 네이버 AI탭 25%, 3배 / 슈츠 204→2 +202)와
   WoW 상승·하락 항목을 다시 계산해 대조한다.
2) 같은 계산을 Node 로 web/src/viral.js 에 넣어 Python 결과와 전수 교차 비교한다.
3) 빌드된 index.html 에 SSR 퀴즈·WoW·수치가 박혔는지 확인한다.
4) v12.1 — WoW 목록에 OTT 플랫폼명 0건(「넷플릭스」 제외 · 실제 작품 39편 중 16편 변동 · 하락 TOP 3),
   플랫폼명 규칙이 04 데이터 출처 Q4 와 같은 집합인지, 「이번 주 한눈에」 요약 수치를 검산한다.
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
    # v12.1 — 플랫폼명(작품이 아닌 OTT 서비스 이름)은 WoW 모집단에서 제외한다.
    # 04 데이터 출처 Q4 와 같은 규칙 — verify 쪽은 독립으로 목록을 다시 적는다.
    PLAT = {"넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브"}
    tracked = changed = 0
    cats_tracked = []
    excluded = []
    ups, downs = [], []
    for c in DS["categories"]:
        cat_prev = False
        for t in c["top"]:
            if t.get("previous_rank") is None:
                continue
            cat_prev = True
            w = by_id[t["work"]]
            if w["title"].strip() in PLAT:
                excluded.append(w["title"])
                continue
            tracked += 1
            delta = int(t["previous_rank"]) - int(t["rank"])
            rec = {"id": w["id"], "title": w["title"], "cat": c["label"], "prev": int(t["previous_rank"]), "rank": int(t["rank"]), "delta": delta,
                   "url": w["genrank_url"], "caturl": c["genrank_url"]}
            if delta > 0:
                changed += 1
                ups.append(rec)
            elif delta < 0:
                changed += 1
                downs.append(rec)
        if cat_prev:
            cats_tracked.append(c["label"])
    ups.sort(key=lambda x: (-x["delta"], x["rank"], x["title"]))
    downs.sort(key=lambda x: (x["delta"], x["rank"], x["title"]))
    ok(tracked == 39 and changed == 16, f"WoW 모집단(플랫폼명 제외 후) — tracked {tracked} · changed {changed}")
    ok(excluded == ["넷플릭스"], f"WoW 제외된 플랫폼명 — {excluded}")
    ok(wow["tracked"] == 39 and wow["changed"] == 16, f"viral WoW tracked/changed — {wow['tracked']}/{wow['changed']}")
    ok(wow["excluded"] == ["넷플릭스"], f"viral WoW excluded — {wow.get('excluded')}")
    ok(wow["cats"] == len(cats_tracked) == 8 and wow["no_prev_cats"] == ["일본 드라마"], f"viral WoW 비교 분야 {wow.get('cats')} · 지난주 순위 없는 분야 {wow.get('no_prev_cats')}")
    ok(len(ups) == 9 and len(downs) == 7, f"WoW 상승/하락 수 — {len(ups)}/{len(downs)}")
    ok(max(ups, key=lambda x: x["delta"])["title"] == "슈츠" and ups[0]["prev"] == 204 and ups[0]["rank"] == 2 and ups[0]["delta"] == 202, f"WoW 최대 상승 — {ups[0]}")
    ok(wow["ups"][0]["title"] == "슈츠" and wow["ups"][0]["delta"] == 202, f"viral WoW 상승 1위 — {wow['ups'][0]}")
    ok([x["title"] for x in wow["ups"]] == ["슈츠", "Better Call Saul", "유 퀴즈 온 더 블록"], f"WoW 상승 TOP3 — {[x['title'] for x in wow['ups']]}")
    ok([x["title"] for x in wow["downs"]] == ["오징어 게임", "The Wire", "짠한형 신동엽"], f"WoW 하락 TOP3 — {[x['title'] for x in wow['downs']]}")
    ok(len(wow["ups"]) == 3 and len(wow["downs"]) == 3, f"WoW 상승/하락 TOP 3 대 3 대칭 — {len(wow['ups'])}/{len(wow['downs'])}")
    # v12.1 필수 — WoW 목록(상승·하락·급상승)에 플랫폼명 0건
    wow_titles = [x["title"] for x in wow["ups"] + wow["downs"] + ([wow["surge"]] if wow.get("surge") else [])]
    plat_hits = [t for t in wow_titles if t.strip() in PLAT]
    ok(len(plat_hits) == 0, f"WoW 목록에 플랫폼명 0건 (발견 {plat_hits})")
    ok("넷플릭스" not in wow_titles and all(x["id"] != "넷플릭스" for x in wow["ups"] + wow["downs"]), "WoW 목록에 「넷플릭스」 항목 0건")
    # 04 데이터 출처 Q4 플랫폼명 규칙과 같은 집합인지 — viral.py · build_site.py · insights.py · logic.js
    ok(tuple(viral.PLATFORM_TITLES) == ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브"), f"viral.PLATFORM_TITLES — {viral.PLATFORM_TITLES}")
    def _titles_from(src: str) -> set:
        return set(re.findall(r'["\']([^"\']+)["\']', src))
    bs = (ROOT / "scripts/build_site.py").read_text(encoding="utf-8")
    m = re.search(r'^PLATFORM_TITLES = \((.*?)\)', bs, re.M)
    ok(m is not None and _titles_from(m.group(1)) == PLAT, f"build_site.PLATFORM_TITLES == viral 플랫폼 목록 ({m.group(1) if m else None})")
    ins = (ROOT / "scripts/insights.py").read_text(encoding="utf-8")
    m = re.search(r'platform_titles = \((.*?)\)', ins)
    ok(m is not None and _titles_from(m.group(1)) == PLAT, f"insights.py platform_titles == viral 플랫폼 목록")
    lg = (ROOT / "web/src/logic.js").read_text(encoding="utf-8")
    m = re.search(r"platformTitles = \[(.*?)\]", lg)
    ok(m is not None and _titles_from(m.group(1)) == PLAT, f"logic.js platformTitles == viral 플랫폼 목록")
    q = quiz["wow"]
    ok(q["answer"] == "「슈츠」" and q["answer_sub"] == "+202계단", f"퀴즈3 정답 — {q['answer']} / {q['answer_sub']}")
    ok("지난주 204위" in q["question"] and "2위" in q["question"] and "2026-53주" in q["question"], f"퀴즈3 질문 — {q['question']}")
    ok(q["url"] == "https://www.genrank.com/ko-kr/e/슈츠" and q["src_label"] == "GenRank 「슈츠」 원문 ↗", f"퀴즈3 근거 링크 — {q['url']}")
    ok(wow["refresh"] == "매주 월요일 06:00 자동 갱신 — 다음 주 순위 변동도 확인하세요", f"WoW 갱신 문구 — {wow['refresh']}")
    # v12.1 — 「이번 주 한눈에」 요약(1위 평균 나이 · 변동 편수) 실측
    ws = out.get("week_summary", {})
    ok(ws.get("top1_n") == 9 and ws.get("avg_year") == 2013.6 and ws.get("avg_age") == 12.4, f"week_summary 1위 9편 평균 — {ws}")
    ok(ws.get("changed") == 16 and ws.get("tracked") == 39 and ws.get("week") == "2026-53주", f"week_summary 변동 편수 — {ws}")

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
    ok('id="wow"' in HTML and "지난주보다 <b>16편</b>의 순위가 바뀌었어요" in HTML, "SSR WoW 제목 「16편의 순위가 바뀌었어요」")
    ok("「슈츠」" in HTML and "204위" in HTML and "▲ 202" in HTML, "SSR WoW 슈츠 204→2 +202")
    ok("지난주와 비교 가능한 실제 작품 39편(8개 분야 1~5위) 중 16편 변동" in text and "매주 월요일 06:00 자동 갱신" in text, "SSR WoW 모집단 실제 작품 39편 · 갱신 문구")
    ok("작품이 아니라 OTT 플랫폼명으로 잡힌 1건(넷플릭스)은 제외" in text and "일본 드라마는 지난주 순위 미제공" in text, "SSR WoW 플랫폼명 1건 제외 각주 · 일본 드라마 미제공 각주")
    wow_html = HTML[HTML.index('id="wow"'):HTML.index('id="wow"') + 12000]
    ok('「넷플릭스」' not in wow_html and 'data-work="넷플릭스"' not in wow_html, "SSR WoW 보드에 「넷플릭스」 항목 0건")
    ok("「오징어 게임」" in HTML and "The Wire" in HTML and "짠한형 신동엽" in HTML and "유 퀴즈 온 더 블록" in HTML and "Better Call Saul" in HTML, "SSR WoW 상승·하락 TOP 3 항목")
    ok('하락 TOP 3' in HTML and '상승 TOP 3' in HTML, "SSR WoW 상승 3 · 하락 3 대칭")
    ok('id="weekSummary"' in HTML and "이번 주 한눈에" in text and "12.4년" in text and "16편" in text and "2027-01-01" in HTML, "SSR 「이번 주 한눈에」 요약 바")

    print(f"verify_viral: {checks} checks · discrepancies: {len(diffs)}")
    for d in diffs:
        print("  DISCREPANCY:", d)
    return 1 if diffs else 0


def QUIZ_FIRST(quiz: dict) -> str:
    q = quiz["time"]
    return q["question"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    sys.exit(main())
