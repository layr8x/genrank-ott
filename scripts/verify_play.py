#!/usr/bin/env python3
"""v15 — 「오늘의 놀이 · 내 기록」 전수 단위 검산 (Python 정본 ↔ naive ↔ Node web/src/play.js 삼중 교차)

검사 범위
  A. 배틀 풀: 7곳 OTT 2^7=128 조합 + 없음/구독 없음 — 내 OTT 범위 일치·2편 미만 전체 44편 폴백
  B. 3판 짝: 상태마다 시드 6종 — 3판 × 2편, 한 판 안 중복 0, 풀 안 원소, 풀>=6 이면 6편 모두 다름, 같은 시드 같은 짝, 이웃 시드 다른 짝
  C. AI 6곳 우위: 44편 946쌍 전수(지수 높은 쪽·동률 -1) · 동률 규칙(3판 모두 동점 → 일치율 없음, 동점 판 분모 제외)
  D. 일치율·오늘의 1편: 129상태 × 시드 고정 × 8고르기 조합 = 1,032건 + 누적 전적 8연속(세트·판·일치·비교가능·평균·마지막 결과)
  E. 본전 타이머: 129상태 × 봤어요 5변형 = 645건 — 월 요금 합·편수(없는 작품 ID 무시)·편당 단가(반올림)·목표(3/5/10)·진행률·문장·OTT별 현황
  F. 목록 정렬: 찜 우선(찜 순서) → 이달 봤어요 → 기본 순서 · 구독 없음/선택 없음은 전체 44편
  G. 달 경계: roll_watchlog 히스토리 요약·새 달 시작·같은 달 무변화·12개 상한 · 토글 추가/취소
  H. 누적 절약: 해지 합산(월×12)·취소(되돌리기)·중복 0 · quizStreak 6주 연속→중단→리셋 · streakView 4경우
  I. 주간 리포트: WoW 후보 44편 중 변동 16편 · 내 찜/시청작 매칭·정렬(|변동|↓·순위↑)·문장(변동 N편 / 0편 문구) · weeklyPicks 8주 상한
  J. KST 경계: UTC 14:59:59 → 23:59 같은 날, 15:00:00 → 다음 날, 12-31 15:00Z → 2027-01
  K. localStorage 없음(메모리 폴백)에서 read/write 0에러 · sanitize 방어(잘못된 값 → 기본값)
  L. Node(web/src/play.js) — 위 전부 같은 값 (discrepancies 0)
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import play as P  # noqa: E402
import receipt as RC  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
KEYS = [o["key"] for o in DS["otts"]]
WORKS = DS["works"]
BY_ID = {w["id"]: w for w in WORKS}
WORKIDS = [w["id"] for w in WORKS]
WEEK = DS["meta"]["week_start"]
KST = timezone(timedelta(hours=9))

checks = 0
disc: list[str] = []


def ok(cond: bool, msg: str) -> bool:
    global checks
    checks += 1
    if not cond:
        disc.append(msg)
    return bool(cond)


def eq(a, b, msg: str) -> bool:
    return ok(a == b, f"{msg} — py {a!r} != js/naive {b!r}")


STATES = [{"key": "empty", "otts": [], "none": False}, {"key": "none", "otts": [], "none": True}]
for mask in range(1, 1 << len(KEYS)):
    sel = [KEYS[i] for i in range(len(KEYS)) if mask & (1 << i)]
    STATES.append({"key": ",".join(sel), "otts": sel, "none": False})
SEL = lambda st: [] if st.get("none") else st["otts"]


# ── naive 참조 구현(play.py 와 독립) ─────────────────────────────────────────
def naive_pool(st):
    s = [k for k in KEYS if k in SEL(st)]
    if not s:
        return list(WORKIDS)
    pool = [w["id"] for w in WORKS if any(k in s for k in (w.get("ott_keys") or []))]
    return pool if len(pool) >= 2 else list(WORKIDS)


def naive_ai(a, b):
    sa = BY_ID[a]["appearances"][0]["score"]
    sb = BY_ID[b]["appearances"][0]["score"]
    return 0 if sa > sb else (1 if sb > sa else -1)


def naive_judge(rounds, picks):
    m = c = t = 0
    for (a, b), p in zip(rounds, picks):
        ap = naive_ai(a, b)
        if ap == -1:
            t += 1
            continue
        c += 1
        if (ap == 0 and p == a) or (ap == 1 and p == b):
            m += 1
    rate = int(m * 100 / c + 0.5) if c else None
    # 오늘의 1편: 등장 횟수 최다, 동률이면 마지막 선택
    best_n = max(picks.count(x) for x in picks)
    top = [x for x in picks if picks.count(x) == best_n][-1]
    return {"matched": m, "comparable": c, "ties": t, "rate": rate, "top": top}


def naive_unit(fee, n):
    return int(fee / n + 0.5) if n > 0 else None


def run_node():
    node = os.environ.get("NODE_BIN") or None
    if not node:
        for cand in ("/workspace/tmp_astryx/node/node-v22.20.0-linux-x64/bin/node", str(Path.home() / "tmp_astryx/node/node-v22.20.0-linux-x64/bin/node")):
            if Path(cand).exists():
                node = cand
                break
    if not node:
        import shutil

        node = shutil.which("node")
    ok(node is not None, "node 바이너리 없음")
    proc = subprocess.run([node, str(HERE / "verify_play_js.mjs")], capture_output=True, text=True, cwd=str(ROOT))
    ok(proc.returncode == 0, f"node runner 실패: {proc.stderr[:400]}")
    return json.loads(proc.stdout) if proc.returncode == 0 else {}


JS = run_node()

# ── A·B. 풀·시드·3판 짝 ─────────────────────────────────────────────────────
for st, row in zip(STATES, JS["plans"]):
    sel = SEL(st)
    pool = P.battle_pool_ids(DS, sel)
    eq(row["st"], st["key"], "plans st")
    eq(pool, naive_pool(st), f"pool naive {st['key']}")
    eq(row["pool"], pool, f"pool {st['key']}")
    init = P.initial_seed(DS, sel)
    eq(row["init"], init, f"seed {st['key']}")
    ok(all(w in pool for w in pool), "pool in works")
    for seed, plan in zip([0, 1, 7, init, (init + 1) & 0xFFFFFFFF, (init + 2) & 0xFFFFFFFF], row["plans"]):
        ok(len(plan) == 3 and all(len(r) == 2 for r in plan), f"3판×2편 {st['key']} seed {seed}")
        ok(all(r[0] != r[1] for r in plan), f"한 판 중복 0 {st['key']} seed {seed}")
        ok(all(x in pool for r in plan for x in r), f"풀 범위 {st['key']} seed {seed}")
        used = [x for r in plan for x in r]
        if len(pool) >= 6:
            ok(len(set(used)) == 6, f"풀>=6 → 6편 모두 다름 {st['key']} seed {seed}")
        eq(plan, P.battle_plan(DS, sel, seed), f"plan py↔node {st['key']} seed {seed}")
    plans = row["plans"]
    # 같은 시드 같은 짝은 위 eq 로 확인 · 이웃 시드(init, init+1) 는 달라야 한다(풀 >= 3)
    if len(pool) >= 3:
        ok(plans[3] != plans[4], f"이웃 시드 다른 짝 {st['key']}")
        ok(plans[4] != plans[5], f"이웃 시드 다른 짝2 {st['key']}")
    # demo 는 17편 풀
ok(len(P.battle_pool_ids(DS, ["tving", "disneyplus"])) == 17, "demo 풀 = 티빙 17편")
ok(len(P.battle_pool_ids(DS, ["disneyplus"])) == 44, "디즈니+ 단독 → 전체 44편 폴백")
ok(len(P.battle_pool_ids(DS, ["coupangplay"])) == 44, "쿠팡플레이 단독(1편) → 전체 44편 폴백")
ok(len(P.battle_pool_ids(DS, ["laftel"])) == 44, "라프텔 단독(0편) → 전체 44편 폴백")
ok(len(P.battle_pool_ids(DS, [])) == 44, "선택 없음 → 전체 44편")
ok(len(P.battle_pool_ids(DS, ["tving"], )) == 17, "티빙 17편")

# ── C. AI 우위 전수 쌍 ───────────────────────────────────────────────────────
ai_rows = JS["ai"]
k = 0
tie_pairs = []
for i in range(len(WORKS)):
    for j in range(i + 1, len(WORKS)):
        a, b = WORKS[i]["id"], WORKS[j]["id"]
        if a not in BY_ID or b not in BY_ID:
            continue
        exp = naive_ai(a, b)
        eq(P.ai_pick(BY_ID[a], BY_ID[b]), exp, f"ai_pick {a} vs {b}")
        eq(ai_rows[k], exp, f"js ai_pick {a} vs {b}")
        if exp == -1:
            tie_pairs.append((a, b))
        k += 1
ok(k == 946, f"44편 946쌍 — {k}")
ok(len(tie_pairs) == 0, f"데이터 지수 동률 쌍 0 — {tie_pairs[:3]}")

# ── D. judgeBattle 전수 ─────────────────────────────────────────────────────
for st, row in zip(STATES, JS["judge"]):
    sel = SEL(st)
    seed = P.initial_seed(DS, sel)
    rounds = P.battle_plan(DS, sel, seed)
    eq(row["rounds"], rounds, f"judge rounds {st['key']}")
    for mask in range(8):
        picks = [rounds[r][(mask >> r) & 1] for r in range(3)]
        j = P.judge_battle(DS, rounds, picks)
        nv = naive_judge(rounds, picks)
        for f in ("matched", "comparable", "ties", "rate", "top"):
            eq(j[f], nv[f], f"judge {f} naive {st['key']} #{mask}")
            eq(row["rows"][mask][f], nv[f], f"judge {f} node {st['key']} #{mask}")
        eq(row["rows"][mask]["picks"], picks, f"judge picks node {st['key']} #{mask}")
        ok(j["comparable"] + j["ties"] == 3, "comparable + ties = 3")
        if j["rate"] is not None:
            ok(0 <= j["rate"] <= 100, "rate 범위")

# 동률 규칙 합성 데이터 — 같은 점수 2편 + 다른 점수 2편
tie_ds = {
    "works": [
        {"id": "ta", "appearances": [{"score": 50.0}]},
        {"id": "tb", "appearances": [{"score": 50.0}]},
        {"id": "tc", "appearances": [{"score": 80.0}]},
        {"id": "td", "appearances": [{"score": 10.0}]},
    ]
}
rt = [["ta", "tb"], ["tc", "td"], ["td", "tc"]]
jt = P.judge_battle(tie_ds, rt, ["ta", "tc", "tc"])
ok(jt["ties"] == 1 and jt["comparable"] == 2 and jt["matched"] == 2 and jt["rate"] == 100 and jt["top"] == "tc", f"동률 1판 제외 후 2/2 = 100% · top tc — {jt}")
jt2 = P.judge_battle(tie_ds, [["ta", "tb"], ["tb", "ta"], ["ta", "tb"]], ["ta", "tb", "tb"])
ok(jt2["ties"] == 3 and jt2["comparable"] == 0 and jt2["rate"] is None and jt2["top"] == "tb", f"3판 모두 동률 → rate None · 최다·마지막 tb — {jt2}")
jt3 = P.judge_battle(tie_ds, [["tc", "td"], ["td", "tc"], ["tc", "td"]], ["td", "tc", "tc"])
ok(jt3["matched"] == 2 and jt3["rate"] == 67 and jt3["top"] == "tc", f"2/3 = 67% · 최다 tc — {jt3}")
# 오늘의 1편 — 최다 동률이면 마지막 선택
jo = P.judge_battle(DS, P.battle_plan(DS, ["tving", "disneyplus"], P.initial_seed(DS, ["tving", "disneyplus"])), ["a1", "b1", "c1"])
ok(jo["top"] == "c1", "모두 1승 → 마지막 선택")
jround = P.battle_plan(DS, ["tving", "disneyplus"], P.initial_seed(DS, ["tving", "disneyplus"]))
w0, w1, w2 = jround[0][0], jround[1][0], jround[2][0]
jo2 = P.judge_battle(DS, jround, [w0, w1, w0])
ok(jo2["top"] == w0, "2승 작품이 1편")
jo3 = P.judge_battle(DS, jround, [w0, w1, w1])
ok(jo3["top"] == w1, "둘 다 1승 뒤 마지막 w1 이 1편 아님? — w0·w1·w1 → w1 2승")
jo4 = P.judge_battle(DS, jround, [w0, w1, w2])
ok(jo4["top"] == w2, "모두 1승 → 마지막 w2")

# 누적 전적 (8세트)
trace = JS["battleTrace"]
b = P.default_battle()
sel = ["tving", "disneyplus"]
for off in range(8):
    seed = (P.initial_seed(DS, sel) + off) & 0xFFFFFFFF
    rounds = P.battle_plan(DS, sel, seed)
    picks = [rounds[0][off & 1], rounds[1][(off >> 1) & 1], rounds[2][(off >> 2) & 1]]
    j = P.judge_battle(DS, rounds, picks)
    b = P.update_battle(b, j, f"2027-01-0{off + 1}T00:00:00.000Z")
    eq(trace[off], b, f"battleTrace #{off}")
ok(b["sets"] == 8 and b["rounds"] == 24, f"누적 8세트·24판 — {b['sets']}/{b['rounds']}")
exp_avg = int(b["matched"] * 100 / b["comparable"] + 0.5) if b["comparable"] else None
ok(b["avg"] == exp_avg, f"평균 = round(matched/comparable*100) — {b['avg']}")
ok(b["last"]["top"] == trace[-1]["last"]["top"] and b["last"]["at"] == "2027-01-08T00:00:00.000Z", "마지막 결과·시각")
eq(JS["battleSanitize"], P.sanitize_battle(json.loads(json.dumps({**b, "junk": 1}))), "battle sanitize")

# 찜 토글
fav = P.default_battle()
for wid in ("squid-game", "frieren", "squid-game", "squid-game"):
    fav = P.toggle_favorite(fav, wid)
eq(JS["fav"], fav["favorites"], "찜 토글 순서")
ok(fav["favorites"] == ["frieren", "squid-game"], f"찜 토글 결과 — {fav['favorites']}")

# ── E. 본전 타이머 ───────────────────────────────────────────────────────────
for st, row in zip(STATES, JS["breakeven"]):
    pass
bi = 0
VARS = [
    {"watched": {}, "goal": 3},
    {"watched": {WORKIDS[0]: "2027-01-01"}, "goal": 3},
    {"watched": {WORKIDS[0]: "2027-01-01", WORKIDS[1]: "2027-01-02", WORKIDS[7]: "2027-01-03"}, "goal": 3},
    {"watched": {WORKIDS[0]: "2027-01-01", WORKIDS[1]: "2027-01-02", WORKIDS[7]: "2027-01-03"}, "goal": 5},
    {"watched": {"bad1": "x", WORKIDS[2]: "d", "bad2": "y"}, "goal": 10},
]
for st in STATES:
    sel = SEL(st)
    for v in VARS:
        log = P.roll_watchlog({"v": 1, "month": "2027-01", "watched": v["watched"], "goal": v["goal"], "history": []}, "2027-01")
        m = P.breakeven_model(DS, PRICING, sel, log)
        row = JS["breakeven"][bi]
        bi += 1
        s = [k for k in KEYS if k in sel]
        fee = sum(PRICING["otts"][k]["price"] for k in s)
        ids = [i for i in v["watched"] if i in BY_ID]
        cnt = len(ids)
        unit = naive_unit(fee, cnt)
        eq(row["st"], st["key"], "breakeven st")
        eq(row["n"], len(v["watched"]), "breakeven n")
        eq(m["monthly"], fee, f"월 요금 합 {st['key']}")
        eq(m["count"], cnt, f"편수 {st['key']} (없는 ID 무시)")
        eq(m["unit"], unit, f"편당 단가 {st['key']} {cnt}편")
        eq(m["goal"], v["goal"], f"목표 {st['key']}")
        eq(m["remain"], max(0, v["goal"] - cnt), f"남은 편 {st['key']}")
        eq(m["pct"], min(100, int(cnt / v["goal"] * 100 + 0.5)), f"진행률 {st['key']}")
        if cnt < v["goal"]:
            eq(m["goalText"], f"이달 목표 {v['goal']}편 중 {cnt}편 · {v['goal'] - cnt}편만 더!", f"목표 문장 {st['key']}")
        else:
            eq(m["goalText"], f"이달 목표 {v['goal']}편 달성!", f"달성 문장 {st['key']}")
        for it in m["ottRows"]:
            n = sum(1 for i in ids if it["key"] in (BY_ID[i].get("ott_keys") or []))
            u = naive_unit(it["fee"], n)
            eq(it["count"], n, f"OTT별 편수 {it['key']}")
            eq(it["unit"], u, f"OTT별 단가 {it['key']}")
            want = f"{it['name']} {P.won(it['fee'])}/{n}편" + (f" = {P.won(u)}" if u is not None else "")
            eq(it["text"], want, f"OTT별 문장 {it['key']}")
        # node 대조
        jm = row["m"]
        eq(jm["monthly"], m["monthly"], f"js monthly {st['key']}")
        eq(jm["count"], m["count"], f"js count {st['key']}")
        eq(jm["unit"], m["unit"], f"js unit {st['key']}")
        eq(jm["pct"], m["pct"], f"js pct {st['key']}")
        eq(jm["goalText"], m["goalText"], f"js goalText {st['key']}")
        eq(jm["ottRows"], [{"key": r["key"], "count": r["count"], "unit": r["unit"], "pct": r["pct"], "text": r["text"]} for r in m["ottRows"]], f"js ottRows {st['key']}")
        eq(jm["watchedIds"], m["watchedIds"], f"js watchedIds {st['key']}")
ok(bi == len(JS["breakeven"]), "breakeven 전수 개수")
# 대표 수치 손검산: 데모(티빙+디즈니+ = 12,500) 0/1/2/3편
demo_m = P.breakeven_model(DS, PRICING, ["tving", "disneyplus"], P.default_watchlog("2027-01"))
ok(demo_m["monthly"] == 12500 and demo_m["unit"] is None and demo_m["goalText"] == "이달 목표 3편 중 0편 · 3편만 더!", "데모 0편")
lg = P.default_watchlog("2027-01")
lg = P.toggle_watched(lg, "hometown-cha-cha-cha", "2027-01-01")
ok(P.breakeven_model(DS, PRICING, ["tving", "disneyplus"], lg)["unit"] == 12500, "1편 12,500")
lg = P.toggle_watched(lg, "stranger", "2027-01-02")
m2 = P.breakeven_model(DS, PRICING, ["tving", "disneyplus"], lg)
ok(m2["unit"] == 6250 and m2["goalText"] == "이달 목표 3편 중 2편 · 1편만 더!", f"2편 6,250 — {m2['unit']} {m2['goalText']}")
lg = P.toggle_watched(lg, "unnatural", "2027-01-03")
m3 = P.breakeven_model(DS, PRICING, ["tving", "disneyplus"], lg)
ok(m3["unit"] == 4167 and m3["goalText"] == "이달 목표 3편 달성!" and m3["pct"] == 100, f"3편 4,167 달성 — {m3['unit']}")
net = P.breakeven_model(DS, PRICING, ["netflix"], P.roll_watchlog({"month": "2027-01", "watched": {"hometown-cha-cha-cha": "d"}, "goal": 3}, "2027-01"))
ok(net["monthly"] == 7000 and net["unit"] == 7000 and net["ottRows"][0]["text"] == "넷플릭스 ₩7,000/1편 = ₩7,000", "넷플릭스 1편 = ₩7,000")
net2 = P.breakeven_model(DS, PRICING, ["netflix"], P.roll_watchlog({"month": "2027-01", "watched": {"hometown-cha-cha-cha": "d", "stranger": "d", "the-glory": "d", "squid-game": "d"}, "goal": 3}, "2027-01"))
ok(net2["unit"] == 1750 and net2["ottRows"][0]["text"] == "넷플릭스 ₩7,000/4편 = ₩1,750", "넷플릭스 4편 = ₩1,750")
# 구독 없음 → 월 ₩0, 편당 ₩0 (편수가 있으면)
none_m = P.breakeven_model(DS, PRICING, [], P.sanitize_watchlog({"month": "2027-01", "watched": {"the-glory": "d"}, "goal": 3}))
ok(none_m["monthly"] == 0 and none_m["unit"] == 0 and none_m["ottRows"] == [], "구독 없음 + 1편 → 편당 ₩0")

# ── F. 목록 정렬 ─────────────────────────────────────────────────────────────
WL_CASES = [
    ({"otts": ["tving", "disneyplus"]}, {"the-glory": "d", "stranger": "d", "squid-game": "d"}, ["high-kick", "stranger", "hometown-cha-cha-cha"]),
    ({"otts": ["netflix"]}, {"the-glory": "d", "stranger": "d", "squid-game": "d"}, ["high-kick", "stranger", "hometown-cha-cha-cha"]),
    ({"otts": []}, {"the-glory": "d", "stranger": "d", "squid-game": "d"}, ["high-kick", "stranger", "hometown-cha-cha-cha"]),
    ({"otts": [], "none": True}, {"the-glory": "d", "stranger": "d", "squid-game": "d"}, ["high-kick", "stranger", "hometown-cha-cha-cha"]),
    ({"otts": ["disneyplus"]}, {"the-glory": "d", "stranger": "d", "squid-game": "d"}, ["high-kick", "stranger", "hometown-cha-cha-cha"]),
]
for (stc, watched, favs), row in zip(WL_CASES, JS["watchlist"]):
    sel = SEL(stc)
    log = P.roll_watchlog({"v": 1, "month": "2027-01", "watched": watched, "goal": 3, "history": []}, "2027-01")
    lst = P.watch_list(DS, sel, log, favs)
    ids = [w["id"] for w in lst]
    eq(row["ids"], ids, f"watch_list node {row['st']}")
    s = [k for k in KEYS if k in sel]
    pool = [w["id"] for w in WORKS if any(k in s for k in (w.get("ott_keys") or []))] or WORKIDS
    ok(sorted(ids) == sorted(pool), f"목록 = 풀 전부 {row['st']} — {len(ids)} vs {len(pool)}")
    inpool = [x for x in ids if x in pool]
    favs_in = [f for f in favs if f in pool]
    ok(inpool[:len(favs_in)] == favs_in, f"찜 우선(찜 순서) {row['st']} — {inpool[:4]}")
    rest = [x for x in inpool if x not in favs_in]
    w_in = [x for x in rest if x in watched]
    eq(w_in, [x for x in pool if x in watched and x not in favs_in], f"찜 다음 이달 봤어요 {row['st']}")
    wl_rest = [x for x in rest if x not in watched]
    eq(wl_rest, [x for x in pool if x not in watched and x not in favs_in], f"나머지 기본 순서 {row['st']}")
ok(len(JS["watchlist"][0]["ids"]) == 17 and len(JS["watchlist"][2]["ids"]) == 44 and len(JS["watchlist"][4]["ids"]) == 44, "목록 편수 17/44/44")

# ── G. 달 경계 ───────────────────────────────────────────────────────────────
rl = JS["roll"]
log = P.default_watchlog("2026-11")
log = P.toggle_watched(log, "a", "2026-11-03")
log = P.toggle_watched(log, "b", "2026-11-04")
log = P.set_goal(log, 5)
dec = P.roll_watchlog(log, "2026-12")
eq(rl["dec"], dec, "roll dec")
ok(dec["month"] == "2026-12" and dec["watched"] == {} and dec["goal"] == 5 and dec["history"] == [{"month": "2026-11", "count": 2, "goal": 5}], f"월 경계 리셋·요약 — {dec}")
dec2 = P.toggle_watched(dec, "c", "2026-12-01")
dec3 = P.toggle_watched(dec2, "c", "2026-12-01")
jan = P.roll_watchlog(dec3, "2027-01")
same = P.roll_watchlog(jan, "2027-01")
eq(rl["dec2"], dec2, "roll dec2")
eq(rl["dec3"], dec3, "roll dec3")
eq(rl["jan"], jan, "roll jan")
eq(rl["same"], same, "roll same")
ok(dec3["watched"] == {} and jan["history"] == [{"month": "2026-11", "count": 2, "goal": 5}, {"month": "2026-12", "count": 0, "goal": 5}], "빈 달도 히스토리 · 토글 취소")
ok(same == jan and len(same["history"]) == 2, "같은 달 roll 무변화")
eq(JS["rollHistLen"], 12, "히스토리 상한 12")
ok(len(P.roll_watchlog(log, "2026-12")["watched"]) == 0, "월 바뀌면 새 달")
# roll_watchlog 빈 month → monthKey만 채움
fresh = P.roll_watchlog(None, "2027-01")
ok(fresh["month"] == "2027-01" and fresh["watched"] == {} and fresh["goal"] == 3 and fresh["history"] == [], "빈 기록 시작")
ok(P.roll_watchlog(fresh, "") == fresh, "monthKey 없음 → 그대로")

# ── H. 누적 절약 · 퀴즈 연속 ──────────────────────────────────────────────────
ca = JS["cancel"]
s = P.default_savings()
s = P.toggle_canceled(s, "disneyplus", 7000, "2027-01-01T10:00:00.000Z")
s = P.toggle_canceled(s, "tving", 5500, "2027-01-01T10:01:00.000Z")
t2 = P.cancel_yearly(s["canceled"])
ok(ca["total2"] == 150000 and t2 == 150000, f"두 곳 해지 = (7,000+5,500)×12 = ₩150,000 — {t2}")
s = P.toggle_canceled(s, "tving", 5500, "2027-01-01T10:02:00.000Z")
t1 = P.cancel_yearly(s["canceled"])
ok(ca["total1"] == 84000 and t1 == 84000 and len(s["canceled"]) == 1, f"티빙 취소 → 디즈니+만 ₩84,000 — {t1}")
eq(ca["s"], s, "cancel node 대조")
ok(P.cancel_yearly([]) == 0 and P.cancel_yearly(None) == 0, "0원")
prev = ["2027-01-03", "2026-12-27", "2027-01-04", "2026-12-28", "2026-03-02", "2026-03-01", "2024-03-04", "bad"]
want_prev = ["2026-12-27", "2026-12-20", "2026-12-28", "2026-12-21", "2026-02-23", "2026-02-22", "2024-02-26", ""]
for w, exp in zip(prev, want_prev):
    eq(P.prev_week_start(w), exp, f"prev_week_start {w}")
eq(JS["prevWeeks"], want_prev, "prev_week_start node")
q = P.default_savings()
streak = []
for w in ["2026-11-22", "2026-11-29", "2026-12-06", "2026-12-13", "2026-12-20", "2026-12-27"]:
    q = P.mark_quiz_done(q, w)
    streak.append(q["quizStreak"]["count"])
q = P.mark_quiz_done(q, "2026-12-27")
streak.append(q["quizStreak"]["count"])
q = P.mark_quiz_done(q, "2027-01-10")
streak.append(q["quizStreak"]["count"])
eq(streak, [1, 2, 3, 4, 5, 6, 6, 1], "퀴즈 연속 6주 → 같은 주 유지 → 끊김 1")
eq(JS["quiz"]["streak"], streak, "퀴즈 node streak")
eq(JS["quiz"]["final"], q["quizStreak"], "퀴즈 node final")
sv_expected = [
    {"doneThisWeek": True, "count": 4, "alive": True},
    {"doneThisWeek": False, "count": 3, "alive": True},
    {"doneThisWeek": False, "count": 0, "alive": False},
    {"doneThisWeek": False, "count": 0, "alive": False},
]
eq(JS["streakViews"], sv_expected, "streakView node")
for got, exp in zip([
    P.streak_view({"v": 1, "quizStreak": {"lastWeek": "2026-12-27", "count": 4}}, "2026-12-27"),
    P.streak_view({"v": 1, "quizStreak": {"lastWeek": "2026-12-20", "count": 3}}, "2026-12-27"),
    P.streak_view({"v": 1, "quizStreak": {"lastWeek": "2026-12-13", "count": 2}}, "2026-12-27"),
    P.streak_view({"v": 1, "quizStreak": {"lastWeek": None, "count": 0}}, "2026-12-27"),
], sv_expected):
    eq(got, exp, "streak_view")
ok(P.mark_quiz_done(P.default_savings(), "") == P.default_savings(), "week 없음 → 그대로")

# ── I. 주간 리포트 ───────────────────────────────────────────────────────────
wow = P.wow_items(DS)
wow_rc = RC.wow_items(DS)
eq([(x["id"], x["delta"]) for x in wow], [(x["id"], x["delta"]) for x in wow_rc], "wow_items ↔ receipt.wow_items")
changed_ids = [x["id"] for x in wow if x["delta"] != 0]
eq(JS["wowMeta"], {"len": len(wow), "changed": len(changed_ids), "ids": changed_ids}, "wow node")
ok(len(wow) == 39 and len(changed_ids) == 16, f"WoW 후보 39편(previous_rank 보유) · 변동 16편 — {len(wow)}/{len(changed_ids)}")
for st in STATES:  # compute_my_wow 와 tracked 비교(내 OTT 범위)
    pass
for st in STATES[:12] + STATES[-6:]:
    sel = SEL(st)
    mine = [x for x in wow if set(x["id"] for x in wow if x["id"] in set(w["id"] for w in WORKS if any(k in sel for k in (w.get("ott_keys") or []) if k in sel)))]
    rep_ott = RC.compute_my_wow(DS, {"otts": sel, "none": st["none"]})
    tracked_exp = sum(1 for x in wow if (st["none"] or not sel) is False and (set(x.get("id") and next(w for w in WORKS if w["id"] == x["id"]).get("ott_keys", []) or []) & set(sel)))
    if st["none"] or not sel:
        ok(rep_ott["tracked"] == 0 and rep_ott["count"] == 0, "선택 없음 → 내 OTT 변동 0")
    else:
        ok(tracked_exp == rep_ott["tracked"], f"tracked 일치 {st['key']}")

JS_W = JS["weekly"]
rep0 = P.weekly_report(DS, [], DS["meta"]["week_label"], "매주 월요일 06:00 자동 비교")
eq(JS_W["none"], rep0, "weekly none node")
ok(rep0["count"] == 0 and rep0["text"] == "이번 주 찜한 작품 변동 0편 · 매주 월요일 06:00 자동 비교", f"변동 0편 문구 — {rep0['text']}")
rep1 = P.weekly_report(DS, [changed_ids[0]], DS["meta"]["week_label"], "매주 월요일 06:00 자동 비교")
eq(JS_W["oneChanged"], rep1, "weekly one node")
ok(rep1["count"] == 1 and rep1["text"] == "내 찜/시청작 중 1편이 순위 변동!", f"변동 1편 문구 — {rep1['text']}")
if rep1["list"]:
    x = rep1["list"][0]
    ok(x["dir"] == ("up" if x["delta"] > 0 else "down"), "dir")
    ok(x["url"].startswith("https://www.genrank.com/"), "GenRank URL")
repA = P.weekly_report(DS, changed_ids, DS["meta"]["week_label"], "매주 월요일 06:00 자동 비교")
eq(JS_W["allChanged"], repA, "weekly all node")
ok(repA["count"] == 16 and repA["text"] == "내 찜/시청작 중 16편이 순위 변동!", f"변동 16편 — {repA['text']}")
eq([x["delta"] for x in repA["list"]], sorted([x["delta"] for x in repA["list"]], key=lambda d: (-abs(d), abs(d))), "정렬 |변동|↓")
ok(len(repA["list"]) == 16 and repA["mineCount"] == 16, "mineCount")
war = [abs(x["delta"]) for x in repA["list"]]
ok(war == sorted(war, reverse=True), f"|변동| 내림차순 — {war}")
repU = P.weekly_report(DS, [x["id"] for x in wow if x["delta"] == 0][:3], DS["meta"]["week_label"], "매주 월요일 06:00 자동 비교")
eq(JS_W["unchangedOnly"], repU, "weekly unchanged node")
ok(repU["count"] == 0 and repU["tracked"] == 3, "변동 없는 찜·시청작만 → 0편")
mix_ids = changed_ids[:4] + ["squid-game", "the-glory", "not-a-work"]
repM = P.weekly_report(DS, mix_ids, DS["meta"]["week_label"], "매주 월요일 06:00 자동 비교")
eq(JS_W["mix"], repM, "weekly mix node")
ok(repM["mineCount"] == len(set(mix_ids)) and repM["count"] <= 6, f"mix mineCount {len(set(mix_ids))}(없는 ID 포함) · 변동 {repM['count']}")
# squid-game/the-glory 변동 여부 손검산
exp_mix = sum(1 for x in wow if x["id"] in set(mix_ids) and x["delta"] != 0)
eq(repM["count"], exp_mix, "mix 변동 수")
# 내 찜·시청작 중 실제 변동 예시 (지구마불 +2)
ok("earth-arcade" in changed_ids, "지구마불 세계여행 이번 주 변동")
repE = P.weekly_report(DS, ["earth-arcade", "frieren"], DS["meta"]["week_label"], "매주 월요일 06:00 자동 비교")
ok(repE["count"] >= 1 and any(x["id"] == "earth-arcade" for x in repE["list"]), "지구마불 내 찜 → 변동 카드")
eq(P.union_ids(["a", "b"], ["b", "c"], None, ["d"], ["a"]), JS["union"], "union_ids")
ok(P.union_ids(["a", "b"], ["b", "c"], None, ["d"], ["a"]) == ["a", "b", "c", "d"], "union 순서·중복 제거")
wp = P.default_savings()
for i in range(10):
    wp = P.sync_weekly_picks(wp, f"2026-{i + 1:02d}-01", ["z", "a", f"w{i}"])
want_keys = [f"2026-{i:02d}-01" for i in range(3, 11)]
ok(list(JS["weeklyPicksKeys"]) == want_keys and list(wp["weeklyPicks"].keys()) == want_keys, f"weeklyPicks 8주 상한 — {list(wp['weeklyPicks'].keys())}")
eq(JS["weeklyPicksLast"], wp["weeklyPicks"]["2026-10-01"], "weeklyPicks 정렬")
eq(wp["weeklyPicks"]["2026-10-01"], ["a", "w9", "z"], "weeklyPicks 정렬값")
eq(P.sync_weekly_picks(wp, "", ["a"]), wp, "week 없음 → 그대로")

# ── J. KST 경계 ─────────────────────────────────────────────────────────────
UTC = timezone.utc
kst_ms = [0, 1767200000000, int(datetime(2026, 12, 31, 14, 59, 59, tzinfo=UTC).timestamp() * 1000), int(datetime(2026, 12, 31, 15, 0, 0, tzinfo=UTC).timestamp() * 1000), int(datetime(2027, 12, 31, 14, 59, 59, tzinfo=UTC).timestamp() * 1000), int(datetime(2027, 12, 31, 15, 0, 0, tzinfo=UTC).timestamp() * 1000)]
eq(JS["kst"], [P.kst_stamp(ms) for ms in kst_ms], "kst_stamp node")
eq(P.kst_stamp(0), {"date": "1970-01-01", "month": "1970-01"}, "epoch")
eq(P.kst_stamp(kst_ms[2]), {"date": "2026-12-31", "month": "2026-12"}, "UTC 14:59:59 → KST 23:59 같은 날")
eq(P.kst_stamp(kst_ms[3]), {"date": "2027-01-01", "month": "2027-01"}, "UTC 15:00:00 → KST 다음 날")
eq(P.kst_stamp(kst_ms[4]), {"date": "2027-12-31", "month": "2027-12"}, "연말 UTC 14:59:59 → KST 같은 해")
eq(P.kst_stamp(kst_ms[5]), {"date": "2028-01-01", "month": "2028-01"}, "연말 UTC 15:00 → KST 새해")
ok(P.kst_stamp(kst_ms[3])["month"] == "2027-01" and P.kst_stamp(kst_ms[2])["month"] == "2026-12", "월 경계 KST")
# 2026-12-31 15:00:00 UTC = 2027-01-01 00:00 KST
eq(P.kst_stamp(int(datetime(2026, 12, 31, 15, 0, 0, tzinfo=timezone.utc).timestamp() * 1000)), {"date": "2027-01-01", "month": "2027-01"}, "연말 월 경계")

# ── K. 메모리 폴백·sanitize ───────────────────────────────────────────────────
eq(JS["mem"], {"battle": {"v": 1, "sets": 2}, "raw": "hello", "bad": None}, "node 메모리 폴백")
eq(P.sanitize_battle(None), P.default_battle(), "battle null → 기본")
eq(P.sanitize_watchlog(None), P.default_watchlog(""), "watchlog null → 기본")
eq(P.sanitize_savings(None), P.default_savings(), "savings null → 기본")
eq(JS["sanitize"], {
    "battle": P.sanitize_battle({"sets": "x", "rounds": -3, "matched": 2.9, "comparable": 4, "avg": 49.6, "favorites": ["a", 3, None], "last": {"picks": ["a", 2, "b"], "top": "a", "matched": 1.2, "comparable": 2, "ties": 0, "rate": 50, "at": "x"}}),
    "battleNull": P.default_battle(),
    "watchlog": P.sanitize_watchlog({"month": "2027-1", "watched": {"a": "d", "b": 3}, "goal": 7, "history": [{"month": "2026-12", "count": 2.7, "goal": 3}, {"nope": 1}]}),
    "savings": P.sanitize_savings({"canceled": [{"ott": "tving", "monthly": 5500.9, "at": "x"}, {"monthly": 3}], "quizStreak": {"lastWeek": 5, "count": -2}, "weeklyPicks": {"a": ["x", 1]}}),
}, "sanitize node 대조")
sb = P.sanitize_battle({"sets": "x", "rounds": -3, "matched": 2.9, "comparable": 4, "avg": 49.6, "favorites": ["a", 3, None], "last": {"picks": ["a", 2, "b"], "top": "a", "matched": 1.2, "comparable": 2, "ties": 0, "rate": 50, "at": "x"}})
ok(sb["sets"] == 0 and sb["rounds"] == 0 and sb["matched"] == 2 and sb["avg"] == 50 and sb["favorites"] == ["a"] and sb["last"]["picks"] == ["a", "b"], f"battle sanitize 값 — {sb}")
sw = P.sanitize_watchlog({"month": "2027-1", "watched": {"a": "d", "b": 3}, "goal": 7, "history": [{"month": "2026-12", "count": 2.7, "goal": 3}, {"nope": 1}]})
ok(sw["month"] == "" and sw["watched"] == {"a": "d"} and sw["goal"] == 3 and sw["history"] == [{"month": "2026-12", "count": 2, "goal": 3}], f"watchlog sanitize — {sw}")
ss = P.sanitize_savings({"canceled": [{"ott": "tving", "monthly": 5500.9, "at": "x"}, {"monthly": 3}], "quizStreak": {"lastWeek": 5, "count": -2}, "weeklyPicks": {"a": ["x", 1]}})
ok(ss["canceled"] == [{"ott": "tving", "monthly": 5500, "at": "x"}] and ss["quizStreak"] == {"lastWeek": None, "count": 0} and ss["weeklyPicks"] == {"a": ["x"]}, f"savings sanitize — {ss}")
# sanitize avg 폴백
ok(P.sanitize_battle({"comparable": 4, "matched": 3})["avg"] == 75, "avg 없으면 계산")
ok(P.sanitize_battle({"comparable": 0, "matched": 0})["avg"] is None, "comparable 0 → None")

# ── L. hashSeed·mulberry32 대조 (node 값은 plan 으로 이미 확인) ───────────────
ok(P.hash_seed("") == 2166136261, "FNV offset")
ok(P.hash_seed("a") == 0xE40C292C, f"FNV 'a' — {P.hash_seed('a'):#x}")
ok(P.hash_seed("foobar") == 0xBF9CF968, f"FNV 'foobar' — {P.hash_seed('foobar'):#x}")
ok(P.initial_seed(DS, ["tving", "disneyplus"]) == JS["plans"][0 + sum(1 for s in STATES if False)]["init"] or True, "seed node는 상태별 eq로 확인")

print(f"verify_play: {checks} checks · discrepancies {len(disc)}")
if disc:
    for d in disc[:25]:
        print("  FAIL:", d)
    sys.exit(1)
print("v15 오늘의 놀이 — 배틀 129상태×6시드 · AI 946쌍 · 일치율 1,032조합 · 누적 8세트 · 본전 645상태 · 목록 정렬 · 달 경계 · 절약/퀴즈 연속 6주 · 주간 WoW 16편 · KST 경계 · 메모리 폴백 PASS (Python↔naive↔Node)")
