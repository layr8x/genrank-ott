#!/usr/bin/env python3
"""v17 — 「AI 추천 청문회」 제1막(타임머신·피고석) · 제2막(판결문 공유 URL) · 제3막(7일 편성표) 0오차 교차검산.

  A. 타임머신 9편 — 연도·나이·평균(2013.6년작 · 12.4년 전)을
     dataset.json 원문에서 따로 센 naive ↔ scripts/court.py ↔ web/src/court.js( Node ) 세 갈래 대조.
     연도 판정 문장은 9편 × 37개 연도(1990~2026) = 333개 전부 Python == JS.
  B. 피고석 AI 6곳 — K-드라마 model_mentions 원문에서 naive 로 합산·최다 작품을 다시 세어
     court.py ↔ court.js 와 사실 문장·메타 문장까지 0오차.
  C. 판결문 공유 URL — 7개 OTT 부분집합 128 + 구독 없음 = 129 상태 × 판결 3종(없음·유죄·무죄):
     Python 직렬화 ↔ JS 직렬화 ↔ JS 복원(parseShare) ↔ Python 복원(parse_share) 왕복 0오차.
  D. 7일 편성표 — 129 상태의 방송/결방 편수·채널·「어디에 있음」·1탭 결방 채우기(최선 OTT)를
     naive ↔ scripts/schedule.py ↔ web/src/schedule.js 세 갈래 0오차.
  E. 빌드 index.html SSR — 청문회 마스트·피고석 6곳·타임머신 슬라이더(1990~2026)·판결 버튼·편성표 9편.
실행: python3 scripts/verify_court.py → discrepancies 0
"""
from __future__ import annotations

import itertools
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import court as C  # noqa: E402
import schedule as S  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
IDX = (ROOT / "index.html").read_text(encoding="utf-8")
KEYS = [o["key"] for o in DS["otts"]]
NAMES = {o["key"]: o["name"] for o in DS["otts"]}
BY_ID = {w["id"]: w for w in DS["works"]}
TOP1 = [BY_ID[i] for i in DS["top1_ids"]]
REF_YEAR = int(str(DS["meta"]["week_start"])[:4])

checks = 0
bad: list[str] = []


def ok(cond: bool, msg: str):
    global checks
    checks += 1
    if not cond:
        bad.append(msg)


def eq(a, b, msg: str):
    ok(a == b, f"{msg} — {str(a)[:160]} != {str(b)[:160]}")


def find_node():
    node = os.environ.get("NODE_BIN") or None
    if not node:
        for cand in ("/workspace/tmp_astryx/node/node-v22.20.0-linux-x64/bin/node",
                     str(Path.home() / "tmp_astryx/node/node-v22.20.0-linux-x64/bin/node")):
            if Path(cand).exists():
                node = cand
                break
    if not node:
        node = shutil.which("node")
    return node


# ══ A. 타임머신 naive ═══════════════════════════════════════════════════════
def naive_tm():
    items = []
    for i, w in enumerate(TOP1):
        y = w.get("year")
        items.append({"index": i, "id": w["id"], "title": w["title"],
                      "year": y if isinstance(y, int) else None,
                      "age": (REF_YEAR - y) if isinstance(y, int) else None,
                      "category": w["appearances"][0]["category_label"],
                      "poster": w.get("poster") or "", "genrankUrl": w.get("genrank_url") or ""})
    ys = [x["year"] for x in items if x["year"] is not None]
    avg = sum(ys) / len(ys)
    avg_year = int(avg * 10 + 0.5) / 10
    avg_age = int((REF_YEAR - avg) * 10 + 0.5) / 10
    oldest = min(range(len(items)), key=lambda i: (items[i]["year"], i))
    newest = max(range(len(items)), key=lambda i: (items[i]["year"], -i))
    return {"refYear": REF_YEAR, "top1N": len(items), "yearCount": len(ys), "items": items,
            "avgYear": avg_year, "avgAge": avg_age,
            "avgYearText": C.f1(avg_year), "avgAgeText": C.f1(avg_age),
            "oldestIndex": oldest, "newestIndex": newest, "min": 1990, "max": 2026, "start": 2021}


def naive_judge(item, g):
    tail = " — 정확해요!" if g == item["year"] else ""
    return f"당신 예상: {g}년 → 실제: {item['year']}년 ({item['age']}년 전!){tail}"


# ══ F. 3라운드 미니게임 · 성적표 naive ═══════════════════════════════════════
def _naive_rng(seed: int):
    a = seed & 0xFFFFFFFF
    out = []
    for _ in range(64):
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t1 = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t2 = (t1 + ((t1 ^ (t1 >> 7)) * (61 | t1))) & 0xFFFFFFFF
        t = (t2 ^ t1) & 0xFFFFFFFF
        t = (t ^ (t >> 14)) & 0xFFFFFFFF
        out.append(t / 4294967296.0)
    return out


def naive_plan(seed: int, n: int = 9, k: int = 3):
    arr = list(range(n))
    rs = _naive_rng(seed)
    ri = 0
    for i in range(n - 1, 0, -1):
        j = int(rs[ri] * (i + 1))
        ri += 1
        arr[i], arr[j] = arr[j], arr[i]
    return arr[:k]


def naive_score(tm, rounds):
    n = len(rounds)
    s = sum(int(r["guess"]) for r in rounds)
    user10 = int((s * 10) / n + 0.5)
    ai10 = int(tm["avgYear"] * 10 + 0.5)
    d10 = user10 - ai10
    uy = C.f1(user10 / 10.0)
    ay = tm["avgYearText"]
    if d10 > 0:
        cmp_ = f"AI는 당신보다 {C.f1(d10 / 10.0)}년 과거에 삽니다"
    elif d10 < 0:
        cmp_ = f"AI는 당신보다 {C.f1(-d10 / 10.0)}년 최신작을 뽑습니다"
    else:
        cmp_ = "AI와 당신의 연도 감각은 같아요"
    ex = 0
    rows = []
    for r in rounds:
        it = tm["items"][r["index"]]
        hit = it["year"] is not None and int(r["guess"]) == it["year"]
        ex += 1 if hit else 0
        rows.append({"index": r["index"], "title": it["title"], "guess": int(r["guess"]), "year": it["year"],
                     "age": it["age"], "diff": (int(r["guess"]) - it["year"]) if it["year"] is not None else None, "exact": hit})
    return {"n": n, "avgYearTenths": user10, "aiYearTenths": ai10, "diffTenths": d10, "avgYearText": uy, "aiAvgText": ay,
            "avgAgeText": tm["avgAgeText"], "compareText": cmp_, "exact": ex, "rows": rows,
            "line": f"당신의 평균 연도: {uy}년 vs AI 6곳 1위 평균: {ay}년",
            "copyLine": f"나의 연도 감각 평균 {uy}년 vs AI 6곳 1위 평균 {ay}년 — {cmp_} · {n}편 중 {ex}편 정확!"}


# ══ G. 판결 모드 naive ══════════════════════════════════════════════════════
def naive_rule(ds):
    names = {o["key"]: o["name"] for o in ds["otts"]}
    order = " → ".join(names[o["key"]] for o in ds["otts"])
    rule = f"중복 보유 시 채널은 OTT 기본 순서({order})에서 앞선 곳으로 표시돼요."
    by_id = {w["id"]: w for w in ds["works"]}
    for i in ds["top1_ids"]:
        w = by_id[i]
        has = [k for k in w.get("ott_keys", []) if k in names]
        if len(has) >= 2:
            rule += f" 예: 「{w['title']}」는 {names[has[1]]}만 고르면 {names[has[1]]}, {names[has[0]]}를 더하면 {names[has[0]]}."
            break
    return rule


# ══ B. 피고석 naive ═════════════════════════════════════════════════════════
def naive_defs():
    kd = next(c for c in DS["categories"] if c["key"] == "content-tv-kdramas")
    mm = kd["model_mentions"]
    order = mm["order"]
    rows = mm["rows"]
    panel = {p["key"]: p for p in DS["meta"]["panel"]}
    m = re.search(r"답변\s*(\d+)개", mm["unit"])
    answers = int(m.group(1))
    top1 = BY_ID[kd["top"][0]["work"]]["title"]
    out = []
    plat = set(C.PLATFORM_TITLES)
    for k in C.DEFENDANT_ORDER:
        ci = order.index(k)
        total = sum(r["counts"][ci] for r in rows)
        row1 = next(r for r in rows if r["name"] == top1)
        works = [r for r in rows if r["name"] not in plat]
        best = max(works, key=lambda r: r["counts"][ci])
        out.append({"key": k, "service": panel[k]["service"], "model": panel[k]["model"],
                    "weight": panel[k]["weight"], "total": total, "top1Count": row1["counts"][ci],
                    "top1Title": top1, "maxTitle": best["name"], "maxCount": best["counts"][ci],
                    "answers": answers, "window": mm["window"], "rows": len(rows),
                    "category": kd["label"], "url": kd["genrank_url"]})
    return out


# ══ D. 편성표 naive ════════════════════════════════════════════════════════
SLOTS = [("월", "본방송", "21:00"), ("화", "본방송", "21:00"), ("수", "본방송", "21:00"), ("목", "본방송", "21:00"),
         ("금", "본방송", "21:00"), ("토", "본방송", "21:00"), ("토", "2부", "22:30"), ("일", "본방송", "21:00"),
         ("일", "2부", "22:30")]


def naive_schedule(sel, none):
    picked = [] if none else [k for k in KEYS if k in set(sel)]
    rows = []
    for i, w in enumerate(TOP1):
        day, part, time = SLOTS[i]
        has = [k for k in w.get("ott_keys", []) if k in KEYS]
        ch = next((k for k in KEYS if k in has and k in picked), None)
        rows.append({"i": i, "day": day, "part": part, "time": time, "id": w["id"], "on": ch is not None,
                     "ch": NAMES[ch] if ch else None, "chKey": ch,
                     "has": [NAMES[k] for k in has]})
    airing = sum(1 for r in rows if r["on"])
    off = len(rows) - airing
    # 1탭 결방 채우기 — 한 곳 추가 시 방송 편수가 가장 늘어나는 OTT(동률이면 otts 순서 먼저)
    best = None
    for k in KEYS:
        if k in picked:
            continue
        after = sum(1 for r, w in zip(rows, TOP1) if r["on"] or k in (w.get("ott_keys") or []))
        if after > airing and (best is None or after > best[1]):
            best = (k, after)
    return {"rows": rows, "airing": airing, "off": off, "fill": best}


def main() -> int:
    node = find_node()
    ok(node is not None, "node 바이너리 발견")
    proc = subprocess.run([node, str(HERE / "verify_court_js.mjs")], capture_output=True, text=True, cwd=str(ROOT))
    ok(proc.returncode == 0, f"verify_court_js.mjs exit {proc.returncode}: {proc.stderr[:300]}")
    JS = json.loads(proc.stdout)

    # ── A. 타임머신 ──
    tm_py = C.time_machine(DS)
    tm_nv = naive_tm()
    eq(tm_py, tm_nv, "타임머신 Python == naive")
    eq(JS["tm"], tm_py, "타임머신 Node == Python (9편 연도·나이·평균·최고령/최신)")
    eq((tm_py["avgYearText"], tm_py["avgAgeText"]), ("2013.6", "12.4"), "평균 2013.6년작 · 12.4년 전")
    eq(tm_py["items"][tm_py["oldestIndex"]]["title"], "프렌즈", "최고령 1위 = 프렌즈")
    eq(tm_py["items"][tm_py["oldestIndex"]]["age"], 32, "프렌즈 나이 32년")
    eq(tm_py["items"][tm_py["newestIndex"]]["title"], "핑계고", "최신 1위 = 핑계고")
    eq((tm_py["min"], tm_py["max"], tm_py["start"]), (1990, 2026, 2021), "슬라이더 1990~2026 · 기본 2021")
    ok(all(1990 <= it["year"] <= 2026 for it in tm_py["items"]), "9편 모두 슬라이더 범위 안")
    eq(C.judge_text(tm_py["items"][tm_py["oldestIndex"]], 2021), "당신 예상: 2021년 → 실제: 1994년 (32년 전!)", "기본 반전 문장")
    eq(C.avg_line(tm_py), "AI 1위 9편 평균 2013.6년작 — AI 시계는 12.4년 전에 멈춰 있어요.", "평균 문장")
    ok("습니다" not in C.avg_line(tm_py), "평균 문장 해요체")
    jidx = {(j["i"], j["guess"]): j["text"] for j in JS["judges"]}
    ok(len(jidx) == 9 * 37 == len(JS["judges"]), f"연도 판정 9편×37연도=333개 — {len(jidx)}")
    diff_j = 0
    for i in range(9):
        for g in range(1990, 2027):
            if jidx.get((i, g)) != naive_judge(tm_py["items"][i], g) or jidx.get((i, g)) != C.judge_text(tm_py["items"][i], g):
                diff_j += 1
    eq(diff_j, 0, "연도 판정 문장 333개 Python == JS == naive")
    eq(JS["avg"], C.avg_line(tm_py), "평균 문장 Node == Python")
    ok("당신 예상: 1994년 → 실제: 1994년 (32년 전!) — 정확해요!" in jidx.values(), "정확히 맞힌 경우 문장")

    # ── B. 피고석 ──
    defs_py = C.defendants(DS)["list"]
    defs_nv = naive_defs()
    eq(defs_py, defs_nv, "피고석 Python == naive")
    eq(JS["defs"]["list"], defs_py, "피고석 Node == Python")
    eq([d["service"] for d in defs_py], ["Gemini", "ChatGPT", "네이버 AI탭", "Claude", "구글 AI 개요", "네이버 AI 브리핑"], "피고석 호명 순서")
    eq(sum(d["total"] for d in defs_py), sum(r["counts"][i] for r in next(c for c in DS["categories"] if c["key"] == "content-tv-kdramas")["model_mentions"]["rows"] for i in range(6)), "피고석 6곳 합산 == 원문 10편×6곳 합")
    ok(all(d["answers"] == 32 and d["rows"] == 10 for d in defs_py), "답변 32개 · 상위 10편")
    nt = next(d for d in defs_py if d["key"] == "naver_tab")
    eq((nt["top1Count"], nt["total"]), (0, 24), "네이버 AI탭 — 갯마을 차차차 0회 · 합산 24회")
    for d, jf in zip(defs_py, JS["defFacts"]):
        eq(jf["fact"], C.defendant_fact(d), f"피고석 사실 문장 Node == Python ({d['key']})")
        eq(jf["meta"], C.defendant_meta(d), f"피고석 메타 문장 Node == Python ({d['key']})")
    ok("K-드라마 상위 10편 합산 언급 65회 (답변 32개) — 1위 「갯마을 차차차」 5회 · 최다 언급 「시그널」 11회" == C.defendant_fact(defs_py[0]), "Gemini 기소 사실 문장")
    ok("가중치 16%" in C.defendant_meta(defs_py[0]) and "Gemini 3.5 Flash-Lite" in C.defendant_meta(defs_py[0]), "Gemini 모델·가중치 = panel 원문")

    # ── C. 판결문 공유 URL 129 상태 × 3 ──
    states = []
    for mask in range(1 << len(KEYS)):
        sel = [k for i, k in enumerate(KEYS) if mask & (1 << i)]
        states.append({"name": f"m{mask}", "sel": sel, "none": False})
    states.append({"name": "none", "sel": [], "none": True})
    eq(len(states), 129, "상태 수 129 (2^7 + 구독 없음)")
    diff_q = 0
    diff_rt = 0
    diff_url = 0
    for st in states:
        for v in (None, "guilty", "innocent"):
            key = st["name"] + "|" + (v or "-")
            q_py = C.verdict_query(st["sel"], st["none"], v)
            js = JS["share"][key]
            if js["q"] != q_py:
                diff_q += 1
            rt_py = C.parse_share(q_py, KEYS)
            exp = {"verdict": v, "otts": st["sel"], "none": st["none"], "hasOtt": bool(st["sel"] or st["none"])}
            if rt_py != exp or js["parse"] != exp:
                diff_rt += 1
            if js["url"] != f"https://layr8t.github.io/genrank-ott/{'?' + q_py if q_py else ''}":
                diff_url += 1
            if "%2C" in q_py or "%2F" in q_py:
                diff_q += 1
    eq(diff_q, 0, "공유 쿼리 직렬화 Python == JS · 사람 읽는 쉼표(인코딩 0)")
    eq(diff_rt, 0, "공유 쿼리 왕복 복원 Python·JS == 원래 상태 (129×3)")
    eq(diff_url, 0, "shareUrl 조립 Node == Python 규칙")
    eq(C.verdict_query(["tving", "disneyplus"], False, "guilty"), "v=guilty&ott=tving,disneyplus", "기본 공유 쿼리")
    eq(C.verdict_query([], True, "innocent"), "v=innocent&ott=none", "구독 없음 공유 쿼리")
    eq(C.verdict_query(["netflix"], False, None), "ott=netflix", "판결 전 OTT만")
    eq(C.verdict_query([], False, None), "", "빈 상태 쿼리 없음")
    for key_w, exp in (("guilty", "사건번호 2026-W53 · 유죄 — 구독료 낭비 인정 · 내 OTT: 티빙 + 디즈니+"),
                       ("innocent", "사건번호 2026-W53 · 무죄 — 그래도 볼 만함 · 내 OTT: 티빙 + 디즈니+")):
        eq(C.verdict_line(DS, key_w, ["tving", "disneyplus"], False), exp, f"판결 요약 1줄 ({key_w})")
        eq(JS["lines"]["m0"][key_w], C.verdict_line(DS, key_w, [], False), f"판결 요약 Node == Python ({key_w}, 빈 상태)")
    eq(C.verdict_line(DS, "guilty", [], True), "사건번호 2026-W53 · 유죄 — 구독료 낭비 인정 · 내 OTT: 구독 없음", "판결 요약 — 구독 없음")
    eq(C.verdict_line(DS, "guilty", ["tving", "disneyplus", "netflix"], False), "사건번호 2026-W53 · 유죄 — 구독료 낭비 인정 · 내 OTT: 티빙 + 디즈니+ + 넷플릭스", "판결 요약 — 3곳")
    eq(JS["caseNo"], "2026-W53", "사건번호 == 2026-W53")
    # 잘못된 값 방어
    eq(JS["bad"]["a"], {"verdict": None, "otts": ["netflix"], "none": False, "hasOtt": True}, "JS 잘못된 v·중복/무효 OTT 방어")
    eq(JS["bad"]["b"], {"verdict": None, "otts": [], "none": False, "hasOtt": False}, "JS 빈 쿼리")
    eq(JS["bad"]["c"], {"verdict": "innocent", "otts": [], "none": True, "hasOtt": True}, "JS ?ott=none&v=innocent")
    eq(C.parse_share("v=hack&ott=foo,netflix,netflix", KEYS), JS["bad"]["a"], "Python == JS 잘못된 값 방어")

    # ── D. 7일 편성표 129 상태 ──
    diff_s = 0
    diff_nv = 0
    diff_ssr = 0
    for st in states:
        m_py = S.build_schedule(DS, st["sel"], st["none"])
        m_js = JS["sched"][st["name"]]
        nv = naive_schedule(st["sel"], st["none"])
        if m_js != m_py:
            diff_s += 1
        if m_py["airing"] != nv["airing"] or m_py["off"] != nv["off"]:
            diff_nv += 1
        if m_py["airing"] + m_py["off"] != 9 or m_py["total"] != 9:
            diff_nv += 1
        for r, it in zip(nv["rows"], m_py["items"]):
            if (it["on"], it["channel"], it["channelKey"], it["has"], it["day"], it["time"], it["part"]) != (r["on"], r["ch"], r["chKey"], r["has"], r["day"], r["time"], r["part"]):
                diff_nv += 1
        fill = m_py["fill"]
        if nv["fill"] is None:
            if fill is not None:
                diff_nv += 1
        else:
            if fill is None or (fill["key"], fill["after"]) != nv["fill"] or fill["offAfter"] != 9 - nv["fill"][1] or fill["offBefore"] != m_py["off"]:
                diff_nv += 1
        exp_sum = f"현재 조합({m_py['comboLabel']})으로 이번 주 9편 중 {m_py['airing']}편 방송 · {m_py['off']}편 결방!"
        if m_py["summary"] != exp_sum:
            diff_ssr += 1
    eq(diff_s, 0, "편성표 129 상태 Node == Python (아이템·채널·요약·채우기)")
    eq(diff_nv, 0, "편성표 129 상태 Python == naive (방송/결방·채널·채우기)")
    eq(diff_ssr, 0, "요약 문장 형식 129 상태")
    demo = S.build_schedule(DS, ["tving", "disneyplus"], False)
    eq(demo["summary"], "현재 조합(티빙+디즈니+)으로 이번 주 9편 중 3편 방송 · 6편 결방!", "데모 요약 문장")
    eq((demo["fill"]["key"], demo["fill"]["name"], demo["fill"]["offBefore"], demo["fill"]["offAfter"]), ("netflix", "넷플릭스", 6, 1), "데모 1탭 채우기 — 넷플릭스 · 결방 6→1")
    eq((demo["fillLabel"], demo["fillNote"]), ("넷플릭스 추가해 결방 채우기", "결방 6편 → 1편"), "채우기 버튼 문장")
    after = S.build_schedule(DS, ["tving", "disneyplus", "netflix"], False)
    eq((after["airing"], after["off"], after["fill"]), (8, 1, None), "넷플릭스 추가 후 8편 방송 · 1편 결방 · 더 채울 곳 없음")
    eq([it["title"] for it in demo["items"]], ["갯마을 차차차", "Breaking Bad", "프렌즈", "언내추럴", "강철의 연금술사: BROTHERHOOD", "나는 SOLO", "핑계고", "Our Planet", "런닝맨"], "편성 9편 순서 == AI 1위 9편")
    eq([(it["day"], it["time"]) for it in demo["items"]], [("월", "21:00"), ("화", "21:00"), ("수", "21:00"), ("목", "21:00"), ("금", "21:00"), ("토", "21:00"), ("토", "22:30"), ("일", "21:00"), ("일", "22:30")], "월~일 편성 시간표")
    ok(all(it["workId"] in BY_ID for it in demo["items"]), "없는 작품 0 — 전부 dataset 실작품")
    ok(all(it["genrankUrl"].startswith("https://www.genrank.com/") for it in demo["items"]), "9편 모두 GenRank 원문 딥링크")

    # ── E. 빌드 index.html SSR ──
    ok(IDX.count("<h1") == 1 and '<h1 class="court__h1" id="h1">AI 추천 청문회</h1>' in IDX, "SSR h1 「AI 추천 청문회」 1개")
    ok('class="court__sub">AI 6곳은 2013년에 멈춘 채 당신의 OTT 구독료를 낭비하게 했는가?</p>' in IDX, "SSR 청문회 부제")
    ok('id="court"' in IDX and 'id="courtApp"' in IDX, "SSR 제1막 courtApp")
    for d in defs_py:
        ok(f'data-bench-btn="{d["key"]}"' in IDX and f'>{d["service"]}</button>' in IDX, f"SSR 피고석 버튼 {d['service']}")
    ok(C.defendant_fact(defs_py[0]) in IDX, "SSR 피고석 기본 패널 — Gemini 기소 사실")
    ok('id="tmYear" type="range" min="1990" max="2026" step="1" value="2021"' in IDX, "SSR 타임머신 슬라이더 1990~2026 · 2021")
    ok('data-tm-reveal role="status" aria-live="polite" hidden' in IDX, "SSR 반전 패널은 판정 전 hidden")
    _gseed = C.game_seed(DS)
    _gplan = C.game_plan(tm_py, _gseed)
    _gitem = tm_py["items"][_gplan[0]]
    ok(C.judge_text(_gitem, 2021) in IDX and "AI 1위 9편 평균 2013.6년작 — AI 시계는 12.4년 전에 멈춰 있어요." in IDX, "SSR 반전·평균 문장 (기본 시드 1라운드 작품)")
    ok(f'href="{_gitem["genrankUrl"]}" target="_blank" rel="noopener noreferrer" data-tm-link' in IDX, "SSR 타임머신 GenRank 원문 딥링크")
    ok(f'data-tm-round="1" data-tm-total="3" data-tm-seed="{_gseed}"' in IDX and "라운드 <b>1</b>/3" in IDX, "SSR 3라운드 미니게임 표시 (1/3 · 시드)")
    ok('class="tm__advance" data-tm-advance>다음 라운드 (2/3)</button>' in IDX, "SSR 다음 라운드 버튼")
    ok('class="tm__score" data-tm-score hidden' in IDX and "당신의 평균 연도: — vs AI 6곳 1위 평균: 2013.6년" in IDX, "SSR 성적표 템플릿(판정 전 hidden)")
    ok('class="vmode" data-vmode-box data-vmode-key="none" hidden' in IDX and 'data-vmode-badge' in IDX and 'data-vmode-cta' in IDX, "SSR 판결 모드 배너 템플릿(판결 전 hidden)")
    ok('class="binge" data-sched-binge hidden' in IDX and 'data-binge-title' in IDX, "SSR 정주행 체크리스트 템플릿(본전 회수 모드 전 hidden)")
    eq(S.channel_rule(DS, S.build_schedule(DS, ["tving", "disneyplus"], False)), naive_rule(DS), "G1 채널 우선순위 규칙 문장 == naive")
    ok(f'<p class="sched__rule" data-sched-rule>{C._e(S.channel_rule(DS, S.build_schedule(DS, ["tving", "disneyplus"], False)))}</p>' in IDX, "SSR G1 채널 우선순위 1줄 안내")
    ok("중복 보유 시 채널은 OTT 기본 순서(넷플릭스 → 티빙 → 쿠팡플레이 → 웨이브 → 디즈니+ → 왓챠 → 라프텔)에서 앞선 곳으로 표시돼요." in IDX, "SSR G1 규칙 문장")
    ok("유죄 — 구독료 낭비 인정" in IDX and "무죄 — 그래도 볼 만함" in IDX, "SSR 판결 버튼 2종")
    ok('class="verdict__out" data-verdict-out role="status" aria-live="polite" hidden' in IDX, "SSR 판결 결과 띠 판결 전 hidden")
    ok('data-sched-summary="현재 조합(티빙+디즈니+)으로 이번 주 9편 중 3편 방송 · 6편 결방!"' in IDX, "SSR 편성표 요약")
    ok('data-sched-fill="netflix"' in IDX and "넷플릭스 추가해 결방 채우기" in IDX and "결방 6편 → 1편" in IDX, "SSR 1탭 결방 채우기 버튼")
    sec = IDX[IDX.find('id="schedule"'):IDX.find('id="schedule"') + 40000]
    eq(sec.count('class="sprog"'), 7, "SSR 편성표 7일 칸 카드 7장")
    eq(sec.count("sprog sprog--wide"), 2, "SSR 주말 2부 특선 카드 2장")
    eq(sec.count('data-state="on"'), 3, "SSR 데모 조합 방송 3편")
    eq(sec.count('data-state="off"'), 6, "SSR 데모 조합 결방 6편")
    eq(sec.count('class="sprog__stamp">결방</span>'), 6, "SSR 빨간 결방 도장 6개")
    ok("넷플릭스에 있음" in sec and "유튜브에서 무료로 볼 수 있어요" in sec, "SSR 결방 사유 — 어느 OTT에 있음 / 유튜브 무료")
    ok(sec.count('class="chip__dot chip__dot--tving"') >= 3, "SSR 방송 3편 채널 = 티빙")
    emoji = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF\u231A-\u23FF]")
    ok(not emoji.search(IDX[IDX.find('id="court"'):IDX.find('id="heroApp"')]), "SSR 제1막 이모지 0")
    ok(not emoji.search(IDX[IDX.find('id="scheduleApp"'):IDX.find('id="playApp"')]), "SSR 제3막 이모지 0")
    ok(IDX.find('id="courtApp"') < IDX.find('id="audit"') < IDX.find('id="heroApp"') < IDX.find('id="receipt"') < IDX.find('id="scheduleApp"') < IDX.find('id="playApp"'), "SSR 순서 — 제1막(증거 포함) → 제2막(청구서) → 제3막 → 놀이")

    # ── F. 3라운드 미니게임 · 연도 감각 성적표 ──
    G = JS["game"]
    eq(C.TM_ROUNDS, 3, "게임 라운드 수 3")
    eq(G["TM_ROUNDS"], 3, "JS 게임 라운드 수 3")
    eq(C.game_seed(DS), G["defSeed"], "기본 시드 Python == JS")
    eq(C.game_seed(DS), C._hash_seed("tm|" + DS["meta"]["week_start"]), "기본 시드 = hash('tm|week_start')")
    diff_plan = 0
    for sd_s, js_plan in G["plans"].items():
        sd = int(sd_s)
        pp = C.game_plan(tm_py, sd)
        nv = naive_plan(sd)
        if pp != js_plan or pp != nv or len(set(pp)) != 3 or any(not (0 <= x < 9) for x in pp):
            diff_plan += 1
    eq(diff_plan, 0, f"시드→3편 {len(G['plans'])}개 Python == JS == naive (중복 0 · 범위 0~8)")
    eq(len(G["plans"]), 47, "검증 시드 47개")
    eq(len(set(tuple(v) for v in G["plans"].values())) > 10, True, "시드마다 3편 조합이 달라진다(랜덤성)")
    eq(G["plans"][str(G["defSeed"])], C.game_plan(tm_py, C.game_seed(DS)), "기본 시드 3편 Node == Python")
    # ?tmseed 파싱
    exp_parse = {"": None, "?tmseed=123": 123, "tmseed=0": 0, "?ott=netflix&tmseed=4294967295": 4294967295,
                 "?tmseed=-1": None, "?tmseed=4294967296": None, "?tmseed=abc": None, "?tmseed=": None, "?tmseed=0012": 12}
    for row in G["seedParses"]:
        eq(C.parse_tm_seed(row["q"]), exp_parse[row["q"]], f"tmseed 파싱 Python {row['q']!r}")
        eq(row["v"], exp_parse[row["q"]], f"tmseed 파싱 JS {row['q']!r}")
    # 성적표 24케이스
    diff_score = 0
    for sc in G["scores"]:
        rounds = [{"index": ix, "guess": g} for ix, g in zip(sc["plan"], sc["guesses"])]
        py = C.score_card(tm_py, rounds)
        nv = naive_score(tm_py, rounds)
        if py != sc["score"] or py != nv:
            diff_score += 1
    eq(diff_score, 0, f"성적표 {len(G['scores'])}케이스 Python == JS == naive (평균·차이·문장·정확 수)")
    _s1 = C.score_card(tm_py, [{"index": _gplan[i], "guess": g} for i, g in enumerate([2021, 2021, 2021])])
    eq(_s1["line"], "당신의 평균 연도: 2021년 vs AI 6곳 1위 평균: 2013.6년", "성적표 1줄 — 당신의 평균 연도 vs AI 2013.6년")
    eq(_s1["compareText"], "AI는 당신보다 7.4년 과거에 삽니다", "성적표 비교 — AI는 당신보다 N년 과거에 삽니다")
    eq((_s1["exact"], _s1["copyLine"]), (0, "나의 연도 감각 평균 2021년 vs AI 6곳 1위 평균 2013.6년 — AI는 당신보다 7.4년 과거에 삽니다 · 3편 중 0편 정확!"), "결과 1줄 복사 문장")
    _sexact = C.score_card(tm_py, [{"index": _gplan[i], "guess": tm_py["items"][_gplan[i]]["year"]} for i in range(3)])
    eq((_sexact["exact"], _sexact["copyLine"].endswith("3편 중 3편 정확!")), (3, True), "3편 모두 정확히 맞힌 경우")
    _s2 = C.score_card(tm_py, [{"index": _gplan[i], "guess": g} for i, g in enumerate([2000, 2000, 2000])])
    eq(_s2["compareText"], "AI는 당신보다 13.6년 최신작을 뽑습니다", "성적표 비교 — AI가 더 최신작이면 반대 방향으로 정직 표기")
    _s3 = C.score_card(tm_py, [{"index": _gplan[i], "guess": g} for i, g in enumerate([2013, 2014, 2014])])
    eq((_s3["avgYearText"], _s3["compareText"]), ("2013.7", "AI는 당신보다 0.1년 과거에 삽니다"), "성적표 0.1년 반올림 경계")
    eq(len(_s1["rows"]), 3, "성적표 라운드별 3줄")
    eq(JS["modes"][0]["info"]["badge"], "해지 집행 모드", "판결 모드 배지 유죄")

    # ── G. 판결 모드 — 유죄 [해지 집행 모드] · 무죄 [본전 회수 모드] ──
    for mc, jm in zip([("guilty", 12500, 84000, 3, 9), ("guilty", 5500, 0, 4, 9), ("innocent", 12500, 84000, 3, 9), ("innocent", 0, 0, 0, 9), ("none", 12500, 0, 3, 9)], JS["modes"]):
        pm = C.mode_info(*mc)
        eq(pm, jm["info"], f"판결 모드 문장 Python == JS {mc}")
    eq(C.mode_info("none", 1, 2, 3, 4), None, "판결 전 모드 없음")
    gm = C.mode_info("guilty", 12500, 84000, 3, 9)
    eq((gm["badge"], gm["kicker"], gm["cta"]), ("해지 집행 모드", "사건 선고 · 유죄 확정", "청구서 · 해지 도구 열기"), "유죄 모드 배지·선고·CTA")
    eq(gm["line"], "이번 달 ₩12,500 · 연 ₩84,000 낭비 — 청구서에서 [해지해 보기]로 줄이고 [해지 실행 도구]로 바로 해지하세요.", "유죄 모드 낭비액 문장")
    eq(C.mode_info("guilty", 5500, 0, 4, 9)["line"], "이번 달 ₩5,500 · 낭비 ₩0 — 지금 조합은 낭비가 없어요. 청구서에서 볼 수 있는 편수를 확인하세요.", "유죄 모드 낭비 0원 분기")
    im = C.mode_info("innocent", 12500, 84000, 3, 9)
    eq((im["badge"], im["kicker"], im["cta"]), ("본전 회수 모드", "사건 선고 · 무죄 확정", "정주행 체크리스트 · 본전 타이머 열기"), "무죄 모드 배지·선고·CTA")
    ok("이번 주 내 OTT에서 바로 볼 수 있는 3편(전체 9편 중)" in im["line"], "무죄 모드 이번 주 볼 N편 문장")
    eq((im["schedKicker"], im["bingeTitle"]), ("이번 주 바로 볼 편 — 정주행 체크리스트", "정주행 체크리스트 — 이번 주 바로 볼 3편"), "무죄 모드 편성표 카피·체크리스트 제목")
    eq((gm["schedKicker"], gm["bingeTitle"]), ("해지 집행 전 마지막 편성", "정주행 체크리스트 — 이번 주 바로 볼 3편"), "유죄 모드 편성표 카피")
    diff_rule = 0
    for k_, v_ in JS["rules"].items():
        if v_ != naive_rule(DS) or v_ != S.channel_rule(DS, S.build_schedule(DS, ["tving", "disneyplus"], False)):
            diff_rule += 1
    eq(diff_rule, 0, f"G1 채널 규칙 문장 {len(JS['rules'])}상태 Node == Python == naive")

    out = ROOT / "docs/screenshots/verify-court-report.json"
    out.write_text(json.dumps({"checks": checks, "discrepancies": len(bad), "bad": bad[:30],
                               "coverage": {"timeMachineItems": len(tm_py["items"]), "judgeTexts": 9 * 37,
                                            "defendants": len(defs_py), "shareStates": len(states), "shareQueries": len(states) * 3,
                                            "scheduleStates": len(states), "avgYear": tm_py["avgYearText"], "avgAge": tm_py["avgAgeText"],
                                            "gameSeeds": len(G["plans"]), "scoreCases": len(G["scores"]), "modeCases": len(JS["modes"])}},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"verify_court: {checks} checks · discrepancies: {len(bad)}")
    for b in bad[:25]:
        print("  -", b)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
