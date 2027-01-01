#!/usr/bin/env python3
"""v16 — 「AI 추천 감사」 발견 4가지 0오차 독립 재계산 검증.

① naive — data/snapshots/2026-12-27.json(GenRank API v2 원문) + data/availability.json(TMDB 원문) +
   data/match.json + dataset 의 작품 id·제목만 읽어 발견 수치를 처음부터 다시 센다(scripts/findings.py 를 쓰지 않는다).
② scripts/findings.py compute_findings(Python)
③ web/src/findings.js computeFindings(Node)  ·  web/src/play.js battleDiagnosis(Node)
④ 빌드된 index.html SSR 에 그 문장·수치가 그대로 들어갔는지
⑤ 첫 화면 영수증 원문 딥링크 3종(작품·분야·질문)이 URL 형태까지 정확한지
결과: docs/screenshots/verify-findings-report.json · discrepancies 0 이면 exit 0.
"""
from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import findings as F  # noqa: E402
import play as P  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
SNAP = json.loads((ROOT / "data/snapshots/2026-12-27.json").read_text(encoding="utf-8"))
AVAIL = json.loads((ROOT / "data/availability.json").read_text(encoding="utf-8"))
MATCH = json.loads((ROOT / "data/match.json").read_text(encoding="utf-8"))
IDX = (ROOT / "index.html").read_text(encoding="utf-8")

checks = 0
bad: list[str] = []


def ok(cond: bool, msg: str):
    global checks
    checks += 1
    if not cond:
        bad.append(msg)
    return bool(cond)


def eq(a, b, msg: str):
    return ok(a == b, f"{msg}: {a!r} != {b!r}")


def pct1(n: int, d: int) -> float:
    return int(n * 1000 / d + 0.5) / 10.0


def r1(x: float) -> float:
    return int(x * 10 + 0.5) / 10.0


def f1(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


# ══ ① naive — 원문(snapshot + availability)만으로 다시 센다 ══════════════════════════
# snapshot: 9개 분야 rankings(rank·name·score·previous_rank) · kdramas model_mentions
cats_snap = SNAP["categories"]
W_BY_ID = {w["id"]: w for w in DS["works"]}
name_to_ds = {w["title"]: w for w in DS["works"]}
top1_snap = [(c, c["rankings"][0]) for c in cats_snap]
assert len(top1_snap) == 9
top1_ids_naive = []
for c, t in top1_snap:
    w = name_to_ds.get(t["name"])
    if w is None:  # 'Breaking Bad' 등 영문 제목은 dataset title 그대로인지 확인
        w = next((x for x in DS["works"] if x["title"].lower() == t["name"].lower()), None)
    ok(w is not None, f"naive: top1 '{t['name']}' 가 dataset 작품과 연결되지 않음")
    top1_ids_naive.append(w["id"])
eq(top1_ids_naive, DS["top1_ids"], "naive top1 9편 순서 == dataset.top1_ids")

AVAIL_W = AVAIL["works"]
years_top1_naive = [AVAIL_W[i]["year"] for i in top1_ids_naive]
avg_y = r1(sum(years_top1_naive) / len(years_top1_naive))
age_top1 = r1(2026 - sum(years_top1_naive) / len(years_top1_naive))
newest_i = max(range(9), key=lambda i: (years_top1_naive[i], -i))
oldest_i = min(range(9), key=lambda i: (years_top1_naive[i], i))
all_years_naive = [v["year"] for v in AVAIL_W.values() if isinstance(v.get("year"), int)]
recent20 = sum(1 for y in all_years_naive if y >= 2020)
new23_top1 = sum(1 for y in years_top1_naive if y >= 2023)

# OTT 제공 — availability.json offers 에서 직접
OTT7 = [o["key"] for o in DS["otts"]]
per_naive = {o: sum(1 for v in AVAIL_W.values() if any(of["ott"] == o for of in v["offers"])) for o in OTT7}
eq(sum(per_naive.values()), sum(of["ott"] in OTT7 for v in AVAIL_W.values() for of in v["offers"]) - sum(1 for v in AVAIL_W.values() for of in v["offers"] if of["ott"] not in OTT7), "naive OTT 합계 == offers 원문 합계")
nf_top1_naive = sum(1 for i in top1_ids_naive if any(of["ott"] == "netflix" for of in AVAIL_W[i]["offers"]))
without_nf_naive = [i for i in top1_ids_naive if not any(of["ott"] == "netflix" for of in AVAIL_W[i]["offers"])]
no_offer = [k for k, v in AVAIL_W.items() if not v["offers"]]
yt_free_ids = {w["id"] for w in DS["works"] if w.get("yt_free")}
platform_titles = {"넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브"}
dataset_only = [w["id"] for w in DS["works"] if w["id"] not in AVAIL_W and w["title"] not in platform_titles and w["id"] not in yt_free_ids]
# v16.2 R2 — 「확인된 미제공」과 「확인 중(availability_checked False)」을 갈라 센다.
_unavail_naive = [k for k in no_offer if k not in yt_free_ids] + dataset_only
pending_naive = [k for k in _unavail_naive if W_BY_ID[k].get("availability_checked") is False]
no_any_naive = [k for k in _unavail_naive if W_BY_ID[k].get("availability_checked") is not False]

# model_mentions — snapshot kdramas 원문
kd_snap = next(c for c in cats_snap if c["key"] == "content-tv-kdramas")
mm_naive = kd_snap["model_mentions"]
order = mm_naive["order"]
row_top1 = next(r for r in mm_naive["rows"] if r["name"] == top1_snap[0][1]["name"])
c_tab_naive = row_top1["counts"][order.index("naver_tab")]
c_nb_naive = row_top1["counts"][order.index("naver_briefing")]
spread_max = max(max(r["counts"]) - min(r["counts"]) for r in mm_naive["rows"])
spread_row_naive = max(mm_naive["rows"], key=lambda r: max(r["counts"]) - min(r["counts"]))
ans_naive = int(re.search(r"답변\s*(\d+)개", mm_naive["unit"]).group(1))
tot_gem = sum(r["counts"][order.index("gemini")] for r in mm_naive["rows"])
tot_gpt = sum(r["counts"][order.index("chatgpt")] for r in mm_naive["rows"])
tot_tab = sum(r["counts"][order.index("naver_tab")] for r in mm_naive["rows"])
# v18.0 신규 A — K-드라마 전원 합의 vs 외톨이 (snapshot model_mentions 원문 · 플랫폼명 오인 제외)
kd_rows_naive = [r for r in mm_naive["rows"] if r["name"] not in platform_titles]
unan_naive = [r for r in kd_rows_naive if all(x > 0 for x in r["counts"])]
five_naive = [r for r in kd_rows_naive if sum(1 for x in r["counts"] if x > 0) == len(order) - 1]
lone_naive = [r for r in kd_rows_naive if sum(1 for x in r["counts"] if x > 0) == 1]
nt_i = order.index("naver_tab")
nt_zero_naive = [r["name"] for r in kd_rows_naive if r["counts"][nt_i] == 0]
top_mentions_naive = max(kd_rows_naive, key=lambda r: sum(r["counts"]))
kd_top_name = top1_snap[0][1]["name"]
kd_top_row_naive = next(r for r in kd_rows_naive if r["name"] == kd_top_name)

# v18.0 신규 B — 2020년 이후 AI 추천 1편당 월 요금 (availability offers 원문 + dataset 연도 + 요금 원문)
recent_ids_naive = [k for k, v in AVAIL_W.items() if isinstance(v.get("year"), int) and v["year"] >= 2020]
recent_ott_naive = {}
for o in OTT7:
    recent_ott_naive[o] = sum(1 for k in recent_ids_naive if any(of["ott"] == o for of in AVAIL_W[k]["offers"]))
price_naive = {o: int(PRICING["otts"][o]["price"]) for o in OTT7}
unit_naive = {o: (int(price_naive[o] / recent_ott_naive[o] + 0.5) if recent_ott_naive[o] else None) for o in OTT7}
yt_free_recent_naive = sum(1 for k in recent_ids_naive if not AVAIL_W[k]["offers"] and k in yt_free_ids)

# WoW — snapshot rankings previous_rank (rank<->prev)
top1_comp = [(c, t) for c, t in top1_snap if t.get("previous_rank") is not None]
top1_kept = sum(1 for _, t in top1_comp if t["previous_rank"] == 1)
changed_top1 = [(c, t) for c, t in top1_comp if t["previous_rank"] != 1]
fresh_cats = [c for c in cats_snap if all(t.get("previous_rank") is None for t in c["rankings"])]
# 작품 단위 — 제목→분야 등장 목록
appear = {}
for c in cats_snap:
    for t in c["rankings"]:
        appear.setdefault(t["name"], []).append((c["key"], t["rank"], t.get("previous_rank")))
comp_works = [n for n, a in appear.items() if any(p is not None for _, _, p in a)]
changed_works = [n for n in comp_works if any(p is not None and p != r for _, r, p in appear[n])]
pm1_works = [n for n in changed_works if all(abs(p - r) == 1 for _, r, p in appear[n] if p is not None and p != r)]
unchanged_naive = len(comp_works) - len(changed_works)

# ══ ② Python findings.py ═══════════════════════════════════════════════════════
PY = F.compute_findings(DS, PRICING)
by_key = {f["key"]: f for f in PY["list"]}


def ctext(f):
    """v16.1 — 카드 한 장에 실제로 찍히는 글자 전체(제목·큰 수·핵심 줄·사실 칩·링크 라벨)."""
    parts = [f["title"], f["big"], f["bigk"], f["detail"]]
    parts += [f"{x['v']} {x['k']}" for x in f["facts"]]
    parts += [l["label"] for l in f["links"]]
    return "\n".join(parts)

eq(list(by_key), ["time", "split", "access", "fossil", "consensus", "newcost"], "발견 6개 key")

t = by_key["time"]
eq(t["big"], f"{f1(age_top1)}년", "F1 big == naive 평균 나이")
eq(t["big"], "12.4년", "F1 big 12.4년")
eq(f1(avg_y), "2013.6", "F1 평균 제작연도 naive 2013.6")
ok(f"{f1(avg_y)}년" in ctext(t) and f"{f1(age_top1)}년 전" in ctext(t), "F1 detail 평균연도·나이")
eq(f"{years_top1_naive[newest_i]}년 「{W_BY_ID[top1_ids_naive[newest_i]]['title']}」" in ctext(t), True, "F1 최신 1위")
eq(f"{years_top1_naive[oldest_i]}년 「{W_BY_ID[top1_ids_naive[oldest_i]]['title']}」" in ctext(t), True, "F1 최고령 1위")
eq(newest_i, 6, "naive 최신 1위 index 6 (핑계고)")
eq(oldest_i, 2, "naive 최고령 1위 index 2 (프렌즈)")
eq(recent20, 16, "naive 2020년 이후 16편")
eq(len(all_years_naive), 42, "naive 연도 확인 42편")
ok(f"{recent20}편({f1(pct1(recent20, len(all_years_naive)))}%" in ctext(t) and "38.1%" in ctext(t), "F1 2020년 이후 비율 38.1%")
# v16.2 Y6 — 분모를 「연도 확인 42편」으로 명확히.
ok("연도 확인 42편 중 16편(38.1%)" in ctext(t), "F1 Y6 분모 명확 — 연도 확인 42편 중 16편(38.1%)")
ok("44편 중 16편" not in ctext(t), "F1 Y6 옛 분모 「44편 중 16편」 없음")
eq(new23_top1, 0, "naive 2023년 이후 1위 0편")
ok("2023년 이후 0편" in t["title"], "F1 title 2023년 이후 0편")

s = by_key["split"]
eq(s["big"], f"{c_tab_naive}회", "F2 big == naive 네이버 AI탭 0회")
eq((c_tab_naive, c_nb_naive, ans_naive), (0, 9, 32), "naive 갯마을 차차차 × (네이버 AI탭, AI 브리핑, 답변 수)")
ok("답변 32개에서 0회" in s["title"] and "갯마을 차차차" in s["title"], "F2 title")
ok(any(x["v"] == f"{c_nb_naive}회" and "네이버 AI 브리핑" in x["k"] for x in s["facts"]) and "네이버 AI탭 0회" in ctext(s), "F2 갯마을 차차차 6곳 — 네이버 AI 브리핑 9회(사실 칩) · 네이버 AI탭 0회")
eq(spread_max, 10, "naive 최대 격차 10")
ok(f"「{spread_row_naive['name']}」" in ctext(s) and "Gemini 10회 vs 네이버 AI탭 0회" in ctext(s), "F2 최대 격차 행")
eq((tot_gem, tot_gpt, tot_tab), (65, 37, 24), "naive 합산 언급 (Gemini, ChatGPT, 네이버 AI탭)")
ok("6곳 중 Gemini 65회(최다)" in ctext(s) and "ChatGPT 37회" in ctext(s) and "네이버 AI탭 24회(최소)" in ctext(s) and "곳별 합산" in ctext(s) and "60칸" in ctext(s) and "6곳 합산" not in ctext(s), "F2 v17.1 합산 표현 — 6곳 중 Gemini 65회(최다) … 네이버 AI탭 24회(최소) · 곳별 합산")

a = by_key["access"]
eq(a["big"], f"{per_naive['disneyplus']}편", "F3 big == naive 디즈니+ 0편")
eq((per_naive["disneyplus"], per_naive["laftel"], per_naive["netflix"], per_naive["tving"], per_naive["watcha"], per_naive["wavve"], per_naive["coupangplay"]), (0, 0, 25, 17, 17, 9, 1), "naive OTT 7곳 편수")
for o, n in (("netflix", 25), ("tving", 17), ("watcha", 17), ("wavve", 9), ("coupangplay", 1)):
    ok(f"{n}편({f1(pct1(n, 44))}%)" in ctext(a), f"F3 detail {o} {n}편 {f1(pct1(n, 44))}%")
_norm3 = lambda x: x.replace("\u00a0", " ")
ok("디즈니+ 0편 · 라프텔 0편" in _norm3(ctext(a)) and "디즈니+ 0편 · 라프텔 0편" in _norm3(a["title"]), "F3 title·detail 디즈니+·라프텔 0편")
eq((nf_top1_naive, len(without_nf_naive)), (7, 2), "naive 넷플릭스 1위 7/9 · 넷플릭스 없이 2편")
eq((len(no_any_naive), f1(pct1(len(no_any_naive), 44))), (3, "6.8"), "naive 확인된 미제공 3편 6.8%")
eq(len(pending_naive), 1, "naive 확인 중 1편")
ok(sorted(W_BY_ID[k]["title"] for k in no_any_naive) == sorted(["The Wire", "플래닛 어스 2", "KBS 〈인사이트 아시아 - 차마고도〉"]) and [W_BY_ID[k]["title"] for k in pending_naive] == ["유 퀴즈 온 더 블록"], "naive 확인된 미제공 3편 = The Wire·플래닛 어스 2·차마고도 · 확인 중 = 유 퀴즈 온 더 블록")
ok("확인된 국내 OTT·유튜브 미제공 3편(6.8%) · 확인 중 1편(「유 퀴즈 온 더 블록」)" in ctext(a), "F3 R2 detail 확인된 3편(6.8%) · 확인 중 1편(유 퀴즈)")
ok("어디에도 없는 작품이 4편" not in ctext(a) and "9.1%" not in ctext(a), "F3 R2 옛 「4편(9.1%)」 없음")
ok("넷플릭스 없이 볼 수 있는 1위는 9편 중 2편" in ctext(a) and "뿐이에요" in ctext(a), "F3 detail 넷플릭스 없이 2편 · 해요체")
ok("유튜브 무료 「핑계고」" in ctext(a) and "「강철의 연금술사: BROTHERHOOD」" in ctext(a), "F3 detail 근거 작품명")
eq((str(PRICING["otts"]["disneyplus"]["price"]), str(PRICING["otts"]["laftel"]["price"])), ("7000", "9900"), "요금 원문 7,000·9,900")
ok("₩7,000" in a["bigk"] and "₩9,900" in a["bigk"], "F3 bigk 월 요금")

fo = by_key["fossil"]
eq(fo["big"], f"{top1_kept}/{len(top1_comp)}", "F4 big == naive 7/8")
eq((len(top1_comp), top1_kept, len(changed_top1), len(fresh_cats)), (8, 7, 1, 1), "naive 지난주 1위 비교 8 · 유지 7 · 교체 1 · 첫 측정 1")
eq(len(comp_works), 39, "naive 비교 가능 작품 39편")
eq(unchanged_naive, 22, "naive 순위 그대로 22편")
eq(len(changed_works), 17, "naive 순위 변동 17편")
eq(len(pm1_works), 12, "naive ±1칸 12편")
ok("지난주에도 1위였던 8개 분야 중 7개 분야" in fo["title"] and "8곳" not in fo["title"] and "7곳" not in fo["title"], "F4 title 7/8 · Y5 개 분야")
ok("비교되는 8개 분야 중 7개 분야(87.5%)" in ctext(fo), "F4 detail Y5 개 분야 8/7")
ok("K-드라마 한 개 분야뿐이에요(「갯마을 차차차」 ▲1 ↔ 「오징어 게임」 ▼1)" in ctext(fo), "F4 detail K-드라마 맞바꾸기 · 해요체")
ok("일본 드라마는 이번 주 첫 측정이에요." in ctext(fo), "F4 detail 일본 드라마 첫 측정 · 해요체")
ok("한 곳뿐이다" not in ctext(fo) and " 첫 측정이다" not in ctext(fo), "F4 평서형 「…뿐이다/…이다」 없음")
ok("비교 가능한 39편 중 22편(56.4%)" in ctext(fo) and "바뀐 17편 중 12편(70.6%)" in ctext(fo), "F4 detail 39편 22편 56.4% · 17편 12편 70.6%")
ok("87.5%" in ctext(fo), "F4 detail 7/8 = 87.5%")
# v16.2 Y3 — 해요체 통일(감사 섹션 전체 평서형 0)
_all_audit = "\n".join([ctext(f) for f in PY["list"]] + [PY["method"]])
ok(all(x not in _all_audit for x in ("붙였습니다", "뿐이다", "첫 측정이다", "검증한다")), "Y3 평서형 종결(붙였습니다/뿐이다/첫 측정이다/검증한다) 0")
ok("독립 재계산해 검증해요(불일치 0)" in PY["method"], "Y3 method 해요체 — 검증해요")

# ── F5 v18.0 신규 A: 전원 합의 vs 외톨이 ──
c5 = by_key["consensus"]
eq((len(unan_naive), len(five_naive), len(lone_naive), len(kd_rows_naive)), (6, 3, 0, 9), "naive 합의 6 · 5곳 3 · 외톨이 0 (9편)")
eq(c5["big"], "6/9편", "F5 big 6/9편")
eq(c5["title"], "AI 6곳 전원이 입을 모은 작품 6편 — 1곳만 언급한 외톨이 추천 0편", "F5 title")
ok(f"플랫폼명 오인 1건(「넷플릭스」) 제외 9편 — AI 6곳 전원 언급 6편(66.7%) · 5곳 언급 3편(33.3%) · 1곳만 언급 0편" in ctext(c5), "F5 핵심 줄 — 분모 9편·66.7%·33.3%·외톨이 0편")
eq(nt_zero_naive, ["갯마을 차차차", "비밀의 숲", "사내맞선"], "naive 네이버 AI탭 0회 3편")
ok("5곳만 언급한 3편(「갯마을 차차차」 33회 · 「비밀의 숲」 26회 · 「사내맞선」 18회)" in ctext(c5) and "빠진 한 곳은 셋 다 네이버 AI탭(답변 32개에서 0회)" in ctext(c5), "F5 5곳 언급 3편 — 빠진 곳은 셋 다 네이버 AI탭 0회")
eq((top_mentions_naive["name"], sum(top_mentions_naive["counts"]), sum(kd_top_row_naive["counts"])), ("오징어 게임", 34, 33), "naive 언급 최다 오징어 게임 34회 vs 1위 갯마을 차차차 33회")
ok("전원 합의작 중 언급 최다 「오징어 게임」 34회 — K-드라마 1위 「갯마을 차차차」 33회보다 많아요" in ctext(c5), "F5 언급 최다 문장")
eq([x["v"] for x in c5["facts"]], ["6/9편", "3편", "0편"], "F5 사실 칩 3개")
ok([l["url"] for l in c5["links"]] == [next(c for c in DS["categories"] if c["key"] == "content-tv-kdramas")["genrank_url"], W_BY_ID["hometown-cha-cha-cha"]["genrank_url"], W_BY_ID["squid-game"]["genrank_url"]], "F5 원문 링크 3개(분야·갯마을·오징어 게임)")

# ── F6 v18.0 신규 B: 2020년 이후 신작 1편당 실질 구독료 ──
c6 = by_key["newcost"]
eq(recent_ott_naive, {"netflix": 10, "tving": 8, "coupangplay": 0, "wavve": 3, "disneyplus": 0, "watcha": 5, "laftel": 0}, "naive OTT별 2020년 이후 편수")
eq(unit_naive, {"netflix": 700, "tving": 688, "coupangplay": None, "wavve": 1833, "disneyplus": None, "watcha": 1580, "laftel": None}, "naive OTT별 1편당 월 요금 (신작 0편은 None=∞)")
eq(c6["big"], "₩688", "F6 big 티빙 ₩688")
eq(c6["bigk"], "티빙 — 2020년 이후 AI 추천 1편당 월 요금 (₩5,500 ÷ 8편)", "F6 bigk 티빙 5,500÷8편")
eq(c6["title"], "2020년 이후 AI 추천 1편당 월 요금 — 티빙 ₩688부터 웨이브 ₩1,833, 3곳은 ∞", "F6 title")
ok("티빙 ₩688(₩5,500÷8편) · 넷플릭스 ₩700(₩7,000÷10편) · 왓챠 ₩1,580(₩7,900÷5편) · 웨이브 ₩1,833(₩5,500÷3편)" in ctext(c6), "F6 핵심 줄 — OTT별 실측 단가 4곳")
ok("쿠팡플레이(₩7,890) · 디즈니+(₩7,000) · 라프텔(₩9,900)은 1편당 요금을 낼 수 없어요(∞)" in ctext(c6), "F6 신작 0편 3곳 ∞ 명시 + 요금")
eq((len(recent_ids_naive), yt_free_recent_naive, len(recent_ids_naive) - yt_free_recent_naive), (16, 3, 13), "naive 2020년 이후 16편 = OTT 13 + 유튜브 무료 3")
ok("분모: AI 1~5위 44편 중 제작연도 확인 42편 · 2020년 이후 16편(OTT 제공 13편 + 유튜브 무료 3편)" in ctext(c6) and "2027-01-01 확인 최저 유료 요금제" in ctext(c6), "F6 분모·요금 기준 투명 표기")
eq([x["v"] for x in c6["facts"]], ["₩688", "3곳", "₩1,833"], "F6 사실 칩 3개")
ok(c6["links"][0]["url"] == W_BY_ID["miu404"]["genrank_url"] and c6["links"][1]["url"] == W_BY_ID["earth-arcade"]["genrank_url"], "F6 원문 링크(작품 2 + 분야)")

# 모든 사실·링크
for f in PY["list"]:
    ok(len(f["facts"]) == 3 and len(f["links"]) == 3, f"{f['key']} facts 3 · links 3")
    for l in f["links"]:
        ok(l["url"].startswith("https://www.genrank.com/ko-kr/"), f"{f['key']} link URL {l['url']}")

# 딥링크 — 영수증(receipt.py deep_links) == receipt.js deepLinks
import receipt as RC  # noqa: E402
demo_m = RC.compute_receipt(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False})
deep_demo = RC.deep_links(DS, demo_m)
eq(deep_demo["work"]["title"], "갯마을 차차차", "영수증 딥링크 작품 = 티빙에서 보는 AI 1위 갯마을 차차차")
eq(deep_demo["category"]["url"], "https://www.genrank.com/ko-kr/c/content-tv-kdramas", "영수증 딥링크 분야")
eq(deep_demo["question"]["url"], "https://www.genrank.com/ko-kr/q/korean-dramas-all-time-ko", "영수증 딥링크 질문")
eq((deep_demo["question"]["text"], deep_demo["on_selection"]), ("역대 최고의 한국 드라마는?", True), "딥링크 질문 문장 · 선택 커버")
# 검증된 HTTP 200 목록(genrank-link-audit.json)에 세 URL 이 있는지
audit_json = ROOT / "docs/screenshots/genrank-link-audit.json"
if audit_json.exists():
    verified = {r["url"] for r in json.loads(audit_json.read_text(encoding="utf-8"))["results"] if r.get("status") == 200}
    for u in (deep_demo["work"]["url"], deep_demo["category"]["url"], deep_demo["question"]["url"]):
        ok(u in verified, f"딥링크 HTTP 200 검증 목록에 있음 — {u}")
    for f in PY["list"]:
        for l in f["links"]:
            ok(l["url"] in verified, f"발견 링크 HTTP 200 목록 — {l['url']}")
else:
    ok(False, "docs/screenshots/genrank-link-audit.json 없음")

# ══ ③ Node findings.js · play.js battleDiagnosis ═════════════════════════════════
def find_node():
    node = os.environ.get("NODE_BIN") or None
    if not node:
        for cand in ("/workspace/tmp_astryx/node/node-v22.20.0-linux-x64/bin/node", str(Path.home() / "tmp_astryx/node/node-v22.20.0-linux-x64/bin/node")):
            if Path(cand).exists():
                node = cand
                break
    if not node:
        import shutil
        node = shutil.which("node")
    return node


NODE = find_node()
ok(NODE is not None, "node 바이너리 발견")
proc = subprocess.run([NODE, str(HERE / "verify_findings_js.mjs")], capture_output=True, text=True, cwd=str(ROOT))
ok(proc.returncode == 0, f"verify_findings_js.mjs exit {proc.returncode}: {proc.stderr[:300]}")
JS = json.loads(proc.stdout)
eq(JS["findings"], PY, "Node computeFindings == Python compute_findings (전체 구조·문장)")

# battleDiagnosis — Python play.battle_diagnosis 와 Node 일치
diffs = 0
for row in JS["diag"]:
    pd = P.battle_diagnosis(DS, row["picks"]) if row["picks"] else None
    if row["picks"] and row["picks"] == ["a", "b"]:
        pd = None
    if pd != row["d"]:
        diffs += 1
eq(diffs, 0, "battleDiagnosis Python == Node (129 상태 첫 판 + 합성 3)")
# 진단 문장 실제 값 — 데모 첫 판
demo_sel = ["tving", "disneyplus"]
seed = P.initial_seed(DS, demo_sel)
rounds = P.battle_plan(DS, demo_sel, seed)
picks = [rounds[0][0], rounds[1][1], rounds[2][0]]
dg = P.battle_diagnosis(DS, picks)
eq((dg["topAvgYear"], dg["topAvgAge"], dg["recentTop1"], dg["topN"]), (2013.6, 12.4, 3, 9), "진단 AI 1위 9편 기준값")
ok("AI 1위 9편 평균 2013.6년작(12.4년 전 · 2020년 이후 3/9편)" in dg["text"], "진단 문장에 AI 1위 기준 포함")
ok("내가 고른 3편 평균" in dg["text"] and ("최신이에요." in dg["text"] or "더 오래된 작품이에요." in dg["text"] or "같은 나이예요." in dg["text"]), "진단 문장 형식")

# ══ ④ 빌드 index.html SSR ═══════════════════════════════════════════════════════
eq(IDX.count('id="audit"'), 1, "SSR #audit 1개")
eq(IDX.count('data-finding="'), 6, "SSR 발견 카드 6장")
for f in PY["list"]:
    ok(f'data-finding="{f["key"]}"' in IDX, f"SSR data-finding {f['key']}")
    ok(f'<p class="acard__big"><b>{f["big"]}</b>' in IDX, f"SSR {f['key']} big {f['big']}")
    ok(f'<h3 class="acard__t">{f["title"]}</h3>'.replace("“", "“") in IDX, f"SSR {f['key']} title")
    # v16.1 — 본문은 2~3줄 핵심 포인트(.acard__pt) 목록. detail 은 그 줄을 "\n" 으로 이은 값, 숫자는 emph 로 굵게.
    ok(isinstance(f.get("points"), list) and 2 <= len(f["points"]) <= 3 and f["detail"] == "\n".join(f["points"]), f"{f['key']} 핵심 줄 2~3개 · detail == join(points)")
    pts_html = "".join(f'<span class="acard__pt">{F.emph(pt)}</span>' for pt in f["points"])
    ok(f'<p class="acard__d">{pts_html}</p>' in IDX, f"SSR {f['key']} detail 핵심 줄 원문(숫자 강조 포함)")
    ok(f'<p class="acard__d">{F._e(f["detail"])}</p>' not in IDX, f"SSR {f['key']} 옛 줄글 문단 없음")
    ok(any(f'<b class="acard__num">' in F.emph(pt) for pt in f["points"]) and all("<b class=\"acard__num\">" not in F.emph(t) for t in ("설명만", "일본 드라마는 이번 주 첫 측정이에요.")), f"{f['key']} 핵심 줄 숫자 강조")
for needle in ("AI가 “1위”라고 추천한 9편 — 몇\u00a0년\u00a0전 작품이고, AI끼리 얼마나 갈리나", "AI 추천 감사", "데이터가 드러낸 6가지", "제2~7호 증거", "scripts/verify_findings.py"):
    ok(needle in IDX, f"SSR 문구 — {needle[:40]}")
# v16.2 — SSR 감사 섹션 해요체 · R2 문장 · Y4 NBSP
ok("붙였어요.</p>" in IDX and "붙였습니다" not in IDX and "어디에도 없는 작품이 4편" not in IDX and "9.1%" not in IDX, "SSR 감사 lede 해요체 · 옛 4편(9.1%) 없음")
_IDX_PLAIN = IDX.replace('<b class="acard__num">', "").replace("</b>", "")
ok("확인된 국내 OTT·유튜브 미제공 3편(6.8%)" in _IDX_PLAIN and "확인 중 1편(「유 퀴즈 온 더 블록」)" in _IDX_PLAIN, "SSR R2 확인된 3편(6.8%) · 확인 중 1편")
ok("몇\u00a0년\u00a0전 작품이고" in IDX, "SSR Y4 h2 NBSP 몇 년 전")
# 부록 02 (insights supply) 와 감사 카드 03 이 같은 수를 말하는지 — R2 모순 해소 교차 확인
import insights as INS  # noqa: E402
_ins = INS.compute_insights(DS)
eq((_ins["supply"]["noOttNoYt"], sorted(_ins["supply"]["noOttNoYtNames"])), (3, sorted(W_BY_ID[k]["title"] for k in no_any_naive)), "부록 02 noOttNoYt == 감사 카드 03 확인된 미제공 (3편·같은 작품)")
ok(f"국내 OTT도 유튜브도 없는 작품은 {_ins['supply']['noOttNoYt']}편" in IDX, "SSR 부록 02 「국내 OTT도 유튜브도 없는 작품은 3편」")
# 첫 화면 영수증 안 딥링크 3종
rcpt_part = IDX[IDX.find('id="receipt"'):IDX.find('class="hx__more"')]
for kind, url in (("work", deep_demo["work"]["url"]), ("category", deep_demo["category"]["url"]), ("question", deep_demo["question"]["url"])):
    ok(f'data-genrank-link="{kind}"' in rcpt_part and f'href="{url}"' in rcpt_part, f"SSR 영수증 딥링크 {kind} — {url}")
ok(rcpt_part.find('data-genrank-link="work"') < rcpt_part.find('data-genrank-link="category"') < rcpt_part.find('data-genrank-link="question"'), "SSR 딥링크 순서 작품→분야→질문")
ok("원문 " in rcpt_part and "요금 확인" in rcpt_part, "SSR 원문·요금 확인 줄")

out = ROOT / "docs/screenshots/verify-findings-report.json"
out.write_text(json.dumps({"checks": checks, "discrepancies": len(bad), "bad": bad[:20], "findings": PY}, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"verify_findings: {checks} checks · discrepancies: {len(bad)}")
for b in bad[:20]:
    print("  -", b)
sys.exit(1 if bad else 0)
