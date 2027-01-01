#!/usr/bin/env python3
"""v15 — 「오늘의 놀이 · 내 기록」 순수 계산 (Python 정본 · SSR 렌더 포함)

web/src/play.js 와 같은 규칙·같은 반올림. scripts/verify_play.py 가 둘을 교차 검산한다.
  ① 10초 블라인드 배틀 — 내 OTT 풀에서 3판 짝(중복 없음) · AI 6곳 우위(GenRank 지수) · 일치율(동률 판 제외) · 오늘의 1편
  ② 본전 타이머 — 월 구독료 합 ÷ 이번 달 봤어요 편수 · 목표 게이지 · OTT별 본전 · 달 경계 히스토리
  ③ 누적 절약 · 주간 리포트 — 해지 확정 합산/취소 · WoW 내 찜·시청작 · 퀴즈 연속 주차
  v16 — UI 이모지 0: 탭 아이콘은 단색 라인 SVG(ICONS · web/src/icons.jsx 와 같은 path).
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BATTLE_KEY = "gr-ott:battle_v1"
WATCHLOG_KEY = "gr-ott:watchlog_v1"
SAVINGS_KEY = "gr-ott:savings_v1"
LEGACY_WISH_KEY = "gr-ott:wishlist"
LEGACY_WATCHED_KEY = "gr-ott:watched"
GOAL_OPTIONS = [3, 5, 10]
DEFAULT_GOAL = 3
REFRESH_LABEL = "매주 월요일 06:00 자동 비교"
KST = timezone(timedelta(hours=9))
PLATFORM_TITLES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")


def won(n: int) -> str:
    return "₩" + format(int(n), ",")


def round_half(x: float) -> int:
    return int(math.floor(x + 0.5))


# ── KST 시각 ─────────────────────────────────────────────────────────────────
def kst_stamp(now_ms: int) -> dict:
    dt = datetime.fromtimestamp(now_ms / 1000.0, tz=KST)
    return {"date": dt.strftime("%Y-%m-%d"), "month": dt.strftime("%Y-%m")}


# ── 결정적 난수 — JS(hashSeed · mulberry32) 와 비트 단위로 같은 값 ─────────────
def hash_seed(s: str) -> int:
    h = 2166136261
    for ch in s:
        h ^= ord(ch) & 0xFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def _imul(a: int, b: int) -> int:
    return ((a & 0xFFFFFFFF) * (b & 0xFFFFFFFF)) & 0xFFFFFFFF


def mulberry32(seed: int):
    a = seed & 0xFFFFFFFF
    while True:
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t1 = _imul(a ^ (a >> 15), 1 | a)
        t2 = (t1 + _imul(t1 ^ (t1 >> 7), 61 | t1)) & 0xFFFFFFFF
        t = (t2 ^ t1) & 0xFFFFFFFF
        t = (t ^ (t >> 14)) & 0xFFFFFFFF
        yield t / 4294967296.0


# ── ① 배틀 ──────────────────────────────────────────────────────────────────
def default_battle() -> dict:
    return {"v": 1, "sets": 0, "rounds": 0, "matched": 0, "comparable": 0, "avg": None, "last": None, "favorites": []}


def _int0(x) -> int:
    return int(math.floor(x)) if isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) and x >= 0 else 0


def sanitize_battle(obj) -> dict:
    out = default_battle()
    if not isinstance(obj, dict):
        return out
    out["sets"] = _int0(obj.get("sets"))
    out["rounds"] = _int0(obj.get("rounds"))
    out["matched"] = _int0(obj.get("matched"))
    out["comparable"] = _int0(obj.get("comparable"))
    avg = obj.get("avg")
    if isinstance(avg, (int, float)) and not isinstance(avg, bool) and math.isfinite(avg):
        out["avg"] = round_half(avg)
    elif out["comparable"]:
        out["avg"] = round_half(out["matched"] * 100 / out["comparable"])
    fav = obj.get("favorites")
    out["favorites"] = [x for x in fav if isinstance(x, str)] if isinstance(fav, list) else []
    l = obj.get("last")
    if isinstance(l, dict) and isinstance(l.get("picks"), list) and isinstance(l.get("top"), str):
        rate = l.get("rate")
        out["last"] = {
            "picks": [x for x in l["picks"] if isinstance(x, str)][:3],
            "matched": _int0(l.get("matched")),
            "comparable": _int0(l.get("comparable")),
            "ties": _int0(l.get("ties")),
            "rate": round_half(rate) if isinstance(rate, (int, float)) and not isinstance(rate, bool) and math.isfinite(rate) else None,
            "top": l["top"],
            "at": l.get("at") if isinstance(l.get("at"), str) else "",
        }
    return out


def sel_of(ds: dict, sel) -> list[str]:
    keys = [o["key"] for o in ds["otts"]]
    raw = list(sel or [])
    return [k for k in keys if k in raw]


def battle_pool_ids(ds: dict, sel) -> list[str]:
    """내 OTT 에서 볼 수 있는 작품 ID(데이터 순서). 선택이 없거나 2편 미만이면 전체 작품."""
    s = sel_of(ds, sel)
    all_ids = [w["id"] for w in ds["works"]]
    if not s:
        return all_ids
    pool = [w["id"] for w in ds["works"] if any(k in s for k in (w.get("ott_keys") or []))]
    return pool if len(pool) >= 2 else all_ids


def sel_key(ds: dict, sel) -> str:
    s = sel_of(ds, sel)
    return ",".join(s) if s else "all"


def initial_seed(ds: dict, sel) -> int:
    return hash_seed(f"{ds['meta'].get('week_start') or ''}|{sel_key(ds, sel)}")


def battle_plan(ds: dict, sel, seed: int) -> list[list[str]]:
    arr = battle_pool_ids(ds, sel)
    rng = mulberry32(seed & 0xFFFFFFFF)
    for i in range(len(arr) - 1, 0, -1):
        j = int(next(rng) * (i + 1))
        arr[i], arr[j] = arr[j], arr[i]
    rounds = []
    for r in range(3):
        rounds.append([arr[(2 * r) % len(arr)], arr[(2 * r + 1) % len(arr)]])
    return rounds


def ai_pick(wa: dict, wb: dict) -> int:
    """AI 6곳 우위 — GenRank 지수(appearances[0].score) 높은 쪽. 0=a, 1=b, -1=동률."""
    sa = float(wa["appearances"][0]["score"])
    sb = float(wb["appearances"][0]["score"])
    if sa > sb + 1e-9:
        return 0
    if sb > sa + 1e-9:
        return 1
    return -1


def judge_battle(ds: dict, rounds, picks) -> dict:
    by_id = {w["id"]: w for w in ds["works"]}
    matched = comparable = ties = 0
    for i, (a, b) in enumerate(rounds):
        p = picks[i] if i < len(picks) else None
        if p != a and p != b:
            continue
        ap = ai_pick(by_id[a], by_id[b])
        if ap < 0:
            ties += 1
            continue
        comparable += 1
        if p == (a if ap == 0 else b):
            matched += 1
    rate = round_half(matched * 100 / comparable) if comparable else None
    cnt: dict[str, int] = {}
    for p in picks:
        cnt[p] = cnt.get(p, 0) + 1
    top = picks[-1]
    best = cnt.get(top, 0)
    for p in reversed(picks):
        if cnt.get(p, 0) > best:
            best = cnt[p]
            top = p
    return {"picks": list(picks), "rounds": [list(r) for r in rounds], "matched": matched, "comparable": comparable, "ties": ties, "rate": rate, "top": top}


def _fmt1(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


def battle_diagnosis(ds: dict, picks) -> dict | None:
    """v16 — 배틀 결과 → AI 편향 진단 (내 선택 3편 vs AI 1위 9편의 제작연도).
    web/src/play.js battleDiagnosis 와 같은 규칙·같은 문장."""
    if not picks:
        return None
    by_id = {w["id"]: w for w in ds.get("works") or []}
    meta = ds.get("meta") or {}
    ref_year = int(str(meta.get("week_start") or meta.get("edition_date") or "2026")[:4])
    ys = [by_id[i]["year"] for i in picks if i in by_id and isinstance(by_id[i].get("year"), int)]
    if not ys:
        return None
    top1 = [by_id[i] for i in (ds.get("top1_ids") or []) if i in by_id and isinstance(by_id[i].get("year"), int)]
    if not top1:
        return None
    pick_avg_raw = sum(ys) / len(ys)
    top_avg_raw = sum(w["year"] for w in top1) / len(top1)
    pick_avg_year = round_half(pick_avg_raw * 10) / 10.0
    top_avg_year = round_half(top_avg_raw * 10) / 10.0
    pick_avg_age = round_half((ref_year - pick_avg_raw) * 10) / 10.0
    top_avg_age = round_half((ref_year - top_avg_raw) * 10) / 10.0
    diff = round_half((pick_avg_raw - top_avg_raw) * 10) / 10.0
    recent = sum(1 for y in ys if y >= 2020)
    recent_top1 = sum(1 for w in top1 if w["year"] >= 2020)
    n = len(picks)
    mine = f"내가 고른 {n}편 평균 {_fmt1(pick_avg_year)}년작({_fmt1(pick_avg_age)}년 전 · 2020년 이후 {recent}/{n}편)"
    ai = f"AI 1위 {len(top1)}편 평균 {_fmt1(top_avg_year)}년작({_fmt1(top_avg_age)}년 전 · 2020년 이후 {recent_top1}/{len(top1)}편)"
    if diff > 0:
        text = f"{mine} — {ai}보다 {_fmt1(diff)}년 최신이에요."
    elif diff < 0:
        text = f"{mine} — {ai}보다 {_fmt1(-diff)}년 더 오래된 작품이에요."
    else:
        text = f"{mine} — {ai}와 같은 나이예요."
    detail = f"AI 일치율은 내가 AI와 같은 쪽을 고른 비율, 이 진단은 내가 고른 편들이 AI의 구작 편향(1위 9편 평균 {_fmt1(top_avg_age)}년 전)에서 얼마나 벗어났는지를 보여 줘요."
    return {"n": n, "nYear": len(ys), "pickAvgYear": pick_avg_year, "pickAvgAge": pick_avg_age, "topAvgYear": top_avg_year,
            "topAvgAge": top_avg_age, "diff": diff, "recent": recent, "recentTop1": recent_top1, "topN": len(top1),
            "refYear": ref_year, "text": text, "detail": detail}


def update_battle(battle, judged: dict, now_iso: str = "") -> dict:
    b = sanitize_battle(battle)
    b["sets"] += 1
    b["rounds"] += len(judged["picks"])
    b["matched"] += judged["matched"]
    b["comparable"] += judged["comparable"]
    b["avg"] = round_half(b["matched"] * 100 / b["comparable"]) if b["comparable"] else None
    b["last"] = {
        "picks": list(judged["picks"]),
        "matched": judged["matched"],
        "comparable": judged["comparable"],
        "ties": judged["ties"],
        "rate": judged["rate"],
        "top": judged["top"],
        "at": now_iso or "",
    }
    return b


def toggle_favorite(battle, work_id: str) -> dict:
    b = sanitize_battle(battle)
    if work_id in b["favorites"]:
        b["favorites"] = [x for x in b["favorites"] if x != work_id]
    else:
        b["favorites"] = b["favorites"] + [work_id]
    return b


# ── ② 본전 타이머 ────────────────────────────────────────────────────────────
def default_watchlog(month: str = "") -> dict:
    return {"v": 1, "month": month or "", "watched": {}, "goal": DEFAULT_GOAL, "history": []}


def sanitize_watchlog(obj) -> dict:
    out = default_watchlog("")
    if not isinstance(obj, dict):
        return out
    m = obj.get("month")
    if isinstance(m, str) and len(m) == 7 and m[4] == "-" and m[:4].isdigit() and m[5:].isdigit():
        out["month"] = m
    w = obj.get("watched")
    if isinstance(w, dict):
        for k, v in w.items():
            if isinstance(v, str):
                out["watched"][k] = v
    g = obj.get("goal")
    out["goal"] = g if g in GOAL_OPTIONS else DEFAULT_GOAL
    hist = []
    if isinstance(obj.get("history"), list):
        for h in obj["history"]:
            if isinstance(h, dict) and isinstance(h.get("month"), str):
                hist.append({"month": h["month"], "count": _int0(h.get("count")), "goal": h["goal"] if h.get("goal") in GOAL_OPTIONS else DEFAULT_GOAL})
    out["history"] = hist[-12:]
    return out


def roll_watchlog(log, month_key: str) -> dict:
    out = sanitize_watchlog(log)
    if not month_key:
        return out
    if not out["month"]:
        out["month"] = month_key
        return out
    if out["month"] == month_key:
        return out
    out["history"] = (out["history"] + [{"month": out["month"], "count": len(out["watched"]), "goal": out["goal"]}])[-12:]
    out["month"] = month_key
    out["watched"] = {}
    return out


def toggle_watched(log, work_id: str, date_iso: str) -> dict:
    out = sanitize_watchlog(log)
    watched = dict(out["watched"])
    if work_id in watched:
        del watched[work_id]
    else:
        watched[work_id] = date_iso or ""
    out["watched"] = watched
    return out


def set_goal(log, goal) -> dict:
    out = sanitize_watchlog(log)
    out["goal"] = goal if goal in GOAL_OPTIONS else DEFAULT_GOAL
    return out


def breakeven_model(ds: dict, pricing: dict, sel, log) -> dict:
    s = sel_of(ds, sel)
    names = {p["key"]: p["name"] for p in ds["providers"]}
    by_id = {w["id"]: w for w in ds["works"]}
    items = []
    for k in s:
        info = pricing["otts"].get(k, {})
        items.append({"key": k, "name": names.get(k, k), "plan": info.get("plan", ""), "fee": int(info.get("price", 0) or 0)})
    fee = sum(it["fee"] for it in items)
    ids = [i for i in out_watched_keys(log) if i in by_id]
    count = len(ids)
    unit = round_half(fee / count) if count > 0 else None
    goal = sanitize_watchlog(log)["goal"]
    remain = max(0, goal - count)
    pct = min(100, round_half(count / goal * 100))
    goal_text = f"이달 목표 {goal}편 중 {count}편 · {remain}편만 더!" if remain > 0 else f"이달 목표 {goal}편 달성!"
    rows = []
    for it in items:
        n = sum(1 for i in ids if it["key"] in (by_id[i].get("ott_keys") or []))
        u = round_half(it["fee"] / n) if n > 0 else None
        txt = f"{it['name']} {won(it['fee'])}/{n}편" + (f" = {won(u)}" if u is not None else "")
        rows.append({"key": it["key"], "name": it["name"], "fee": it["fee"], "count": n, "unit": u, "text": txt, "pct": min(100, round_half(n / goal * 100))})
    return {"sel": s, "items": items, "monthly": fee, "count": count, "unit": unit, "goal": goal, "remain": remain, "pct": pct, "goalText": goal_text, "ottRows": rows, "watchedIds": ids}


def out_watched_keys(log) -> list[str]:
    return list(sanitize_watchlog(log)["watched"].keys())


def watch_list(ds: dict, sel, log, favorites) -> list[dict]:
    s = sel_of(ds, sel)
    fav = list(favorites or [])
    log = sanitize_watchlog(log)
    pool = [w for w in ds["works"] if any(k in s for k in (w.get("ott_keys") or []))]
    if not pool:
        pool = list(ds["works"])
    idx = {w["id"]: i for i, w in enumerate(ds["works"])}

    def rank(w):
        if w["id"] in fav:
            return (0, fav.index(w["id"]))
        if w["id"] in log["watched"]:
            return (1, idx[w["id"]])
        return (2, idx[w["id"]])

    return sorted(pool, key=lambda w: (rank(w)[0], rank(w)[1]))


# ── ③ 누적 절약 · 주간 리포트 ────────────────────────────────────────────────
def default_savings() -> dict:
    return {"v": 1, "canceled": [], "quizStreak": {"lastWeek": None, "count": 0}, "weeklyPicks": {}}


def sanitize_savings(obj) -> dict:
    out = default_savings()
    if not isinstance(obj, dict):
        return out
    c = obj.get("canceled")
    if isinstance(c, list):
        out["canceled"] = [
            {"ott": x["ott"], "monthly": _int0(x.get("monthly")), "at": x.get("at") if isinstance(x.get("at"), str) else ""}
            for x in c if isinstance(x, dict) and isinstance(x.get("ott"), str)
        ]
    qs = obj.get("quizStreak")
    if isinstance(qs, dict):
        out["quizStreak"] = {"lastWeek": qs.get("lastWeek") if isinstance(qs.get("lastWeek"), str) else None, "count": _int0(qs.get("count"))}
    wp = obj.get("weeklyPicks")
    if isinstance(wp, dict):
        for k in sorted(wp.keys())[-8:]:
            if isinstance(wp[k], list):
                out["weeklyPicks"][k] = [x for x in wp[k] if isinstance(x, str)]
    return out


def cancel_yearly(canceled) -> int:
    return sum(int(c.get("monthly") or 0) * 12 for c in (canceled or []))


def toggle_canceled(savings, ott: str, monthly: int, now_iso: str) -> dict:
    s = sanitize_savings(savings)
    if any(c["ott"] == ott for c in s["canceled"]):
        s["canceled"] = [c for c in s["canceled"] if c["ott"] != ott]
    else:
        s["canceled"] = s["canceled"] + [{"ott": ott, "monthly": max(0, int(monthly or 0)), "at": now_iso or ""}]
    return s


def prev_week_start(week_start: str) -> str:
    try:
        d = datetime.strptime(str(week_start or ""), "%Y-%m-%d").date() - timedelta(days=7)
        return d.strftime("%Y-%m-%d")
    except Exception:
        return ""


def mark_quiz_done(savings, week_start: str) -> dict:
    s = sanitize_savings(savings)
    if not week_start:
        return s
    q = s["quizStreak"]
    if q["lastWeek"] == week_start:
        return s
    cont = bool(q["lastWeek"]) and prev_week_start(week_start) == q["lastWeek"] and q["count"] > 0
    s["quizStreak"] = {"lastWeek": week_start, "count": (q["count"] + 1) if cont else 1}
    return s


def sync_weekly_picks(savings, week_start: str, ids) -> dict:
    s = sanitize_savings(savings)
    if not week_start:
        return s
    s["weeklyPicks"][week_start] = sorted(list(ids or []))
    keys = sorted(s["weeklyPicks"].keys())
    if len(keys) > 8:
        for k in keys[: len(keys) - 8]:
            del s["weeklyPicks"][k]
    return s


def union_ids(*lists) -> list[str]:
    seen = set()
    out = []
    for l in lists:
        for x in (l or []):
            if isinstance(x, str) and x not in seen:
                seen.add(x)
                out.append(x)
    return out


def wow_items(ds: dict) -> list[dict]:
    by_id = {w["id"]: w for w in ds["works"]}
    items = []
    for ci, c in enumerate(ds["categories"]):
        for ti, t in enumerate(c.get("top") or []):
            if t.get("previous_rank") is None:
                continue
            w = by_id.get(t["work"])
            if not w:
                continue
            if str(w.get("title") or "").strip() in PLATFORM_TITLES:
                continue
            items.append({
                "id": w["id"], "title": w["title"], "cat": c["label"],
                "prev": int(t["previous_rank"]), "rank": int(t["rank"]), "delta": int(t["previous_rank"]) - int(t["rank"]),
                "url": w.get("genrank_url") or c["genrank_url"], "ci": ci, "ti": ti,
            })
    return items


def weekly_report(ds: dict, ids, week_label: str, refresh_label: str = REFRESH_LABEL) -> dict:
    mine = set(ids or [])
    all_items = wow_items(ds)
    tracked = [x for x in all_items if x["id"] in mine]
    changed = [x for x in tracked if x["delta"] != 0]
    changed.sort(key=lambda x: (-abs(x["delta"]), x["rank"], x["ci"], x["ti"]))
    lst = [dict(x, dir=("up" if x["delta"] > 0 else "down")) for x in changed]
    count = len(lst)
    text = f"내 찜/시청작 중 {count}편이 순위 변동!" if count > 0 else f"이번 주 찜한 작품 변동 0편 · {refresh_label}"
    return {"mineCount": len(mine), "tracked": len(tracked), "count": count, "text": text, "list": lst, "weekLabel": week_label or ""}


def streak_view(savings, week_start: str) -> dict:
    q = sanitize_savings(savings)["quizStreak"]
    done = bool(week_start) and q["lastWeek"] == week_start and q["count"] > 0
    alive = bool(q["lastWeek"]) and (q["lastWeek"] == week_start or prev_week_start(week_start) == q["lastWeek"])
    return {"doneThisWeek": done, "count": q["count"] if alive else 0, "alive": alive}


if __name__ == "__main__":
    d = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
    p = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
    st = {"otts": ["tving", "disneyplus"], "none": False}
    print("pool(demo):", len(battle_pool_ids(d, st["otts"])), "seed:", initial_seed(d, st["otts"]))
    print("rounds:", battle_plan(d, st["otts"], initial_seed(d, st["otts"])))
    print("breakeven:", breakeven_model(d, p, st["otts"], default_watchlog("2027-01")))
    print("diag:", battle_diagnosis(d, [r[0] for r in battle_plan(d, st["otts"], initial_seed(d, st["otts"]))])["text"])


# ══════════════════════════════════════════════════════════════════════════
# SSR — web/src/PlayApp.jsx 와 같은 DOM·문장(첫 화면: 배틀 탭 활성 · 빈 기록)
# ══════════════════════════════════════════════════════════════════════════
def _esc(s) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def _fmt_score(x) -> str:
    return f"{float(x):.1f}"


def _dots(n: int) -> str:
    return " ".join("●" if i < n else "○" for i in range(3))


# v16 — web/src/icons.jsx 와 같은 라인 아이콘 path (16×16 · stroke 1.5 · currentColor)
ICONS = {
    "battle": '<rect x="1.8" y="3.2" width="5.2" height="9.6" rx="1.1"/><rect x="9" y="3.2" width="5.2" height="9.6" rx="1.1"/><path d="M8 2.2v11.6" stroke-dasharray="1.4 1.7"/>',
    "timer": '<circle cx="8" cy="9.1" r="5.1"/><path d="M8 9.1V6.3M8 2.1v1.9M6.1 2.1h3.8M12.4 5.2l1.1-1.1"/>',
    "coins": '<ellipse cx="8" cy="4.1" rx="4.7" ry="2.2"/><path d="M3.3 4.1v3.7c0 1.2 2.1 2.2 4.7 2.2s4.7-1 4.7-2.2V4.1"/><path d="M3.3 7.8v3.7c0 1.2 2.1 2.2 4.7 2.2s4.7-1 4.7-2.2V7.8"/>',
    "flame": '<path d="M8 14.2c2.7 0 4.5-1.9 4.5-4.4 0-2.6-2.2-4.1-3.3-6-.5 1.2-1 1.9-2 2.5-.3-1.3-.9-2.6-.9-4-1.4 1.7-2.8 3.7-2.8 7 0 2.9 1.8 4.9 4.5 4.9z"/><path d="M8 14.2c1.4 0 2.3-1 2.3-2.3 0-1.3-1.1-2.1-1.6-3.1-.3.8-.7 1.1-1.2 1.4-.4-.3-.7-.8-.8-1.3-.6.9-1 1.9-1 3 0 1.3.9 2.3 2.3 2.3z"/>',
    "check": '<path d="M2.9 8.4l3.4 3.3L13.1 4.4"/>',
    "retry": '<path d="M13.2 8a5.2 5.2 0 1 1-1.6-3.8"/><path d="M13.4 2.6v2.9h-2.9"/>',
}


def ico(name: str, size: int = 15) -> str:
    sw = ' stroke-width="1.8"' if name == "check" else ""
    return (f'<svg class="ico" viewBox="0 0 16 16" width="{size}" height="{size}" fill="none" stroke="currentColor" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"{sw} aria-hidden="true" focusable="false">{ICONS[name]}</svg>')


def play_ssr(ds: dict, pricing: dict, st: dict | None = None) -> str:
    st = st or {"otts": ["tving", "disneyplus"], "none": False}
    sel = sel_of(ds, st.get("otts"))
    names = {p["key"]: p["name"] for p in ds["providers"]}
    by_id = {w["id"]: w for w in ds["works"]}
    seed = initial_seed(ds, sel)
    rounds = battle_plan(ds, sel, seed)
    pair = rounds[0]
    dots_sel = sel

    def card(wid, side):
        w = by_id[wid]
        p = w["appearances"][0]
        od = [k for k in (w.get("ott_keys") or []) if k in dots_sel]
        media = (
            f'<img src="{_esc(w["poster"])}" alt="「{_esc(w["title"])}」 포스터" width="250" height="375" loading="lazy" decoding="async" draggable="false"/>'
            if w.get("poster")
            else f'<span class="todayplay__posterph" aria-hidden="true">{_esc(p["category_label"])}</span>'
        )
        year = f' · {w["year"]}' if w.get("year") else ""
        odots = ""
        if od:
            ds_ = "".join(f'<span class="todayplay__cot"><i class="chip__dot chip__dot--{_esc(k)}" aria-hidden="true"></i>{_esc(names.get(k, k))}</span>' for k in od)
            odots = f'<span class="todayplay__cdots">{ds_}</span>'
        aria = f'{w["title"]} — {p["category_label"]}{(" " + str(w["year"])) if w.get("year") else ""} · 이 작품 고르기'
        return (
            f'<button type="button" class="todayplay__card" data-play-card="{side}" data-work="{_esc(wid)}" aria-label="{_esc(aria)}">'
            f'<span class="todayplay__poster">{media}</span>'
            f'<span class="todayplay__ctitle">{_esc(w["title"])}</span>'
            f'<span class="todayplay__cmeta">{_esc(p["category_label"])}{_esc(year)}</span>'
            f"{odots}</button>"
        )

    battle_body = (
        '<p class="todayplay__hint">AI 점수 가렸어요 · 끌리는 쪽 3번만 탭!</p>'
        '<p class="todayplay__dots" data-play-dots="0" aria-label="3판 중 0판"><span aria-hidden="true">'
        + _dots(0)
        + '</span><span class="todayplay__dotsn" aria-hidden="true">1/3</span></p>'
        '<div class="todayplay__cards">'
        + card(pair[0], "a")
        + card(pair[1], "b")
        + '<span class="todayplay__vs" aria-hidden="true">VS</span></div>'
    )

    log = default_watchlog("")
    tm = breakeven_model(ds, pricing, sel, log)
    if tm["count"] > 0:
        unit_html = f'<p class="todayplay__big"><b data-play-unit>{won(tm["unit"])}</b></p>'
        unit_sub = f'월 {won(tm["monthly"])} ÷ {tm["count"]}편'
    else:
        unit_html = '<p class="todayplay__big todayplay__big--empty" data-play-unit-empty><b>아직 본 작품 없음</b></p>'
        unit_sub = f'1편 보면 {won(tm["monthly"])}' if tm["monthly"] > 0 else "구독 중인 OTT가 없어요 · 월 ₩0"
    goals = "".join(
        f'<button type="button" class="todayplay__goalbtn{" is-on" if tm["goal"] == g else ""}" data-play-goal="{g}" aria-pressed="{"true" if tm["goal"] == g else "false"}">{g}편</button>'
        for g in GOAL_OPTIONS
    )
    ott_rows = ""
    if tm["ottRows"]:
        rows = "".join(
            f'<li data-play-ottrow="{_esc(r["key"])}"><span class="todayplay__ottname"><i class="chip__dot chip__dot--{_esc(r["key"])}" aria-hidden="true"></i>{_esc(r["text"])}</span>'
            f'<span class="todayplay__ottbar" aria-hidden="true"><i style="width:{r["pct"]}%"></i></span></li>'
            for r in tm["ottRows"]
        )
        ott_rows = f'<hr class="todayplay__rule"/><p class="todayplay__subk">OTT별 본전 현황</p><ul class="todayplay__ottlist">{rows}</ul>'
    else:
        ott_rows = '<p class="todayplay__note">위에서 내 OTT를 고르면 OTT별 본전을 계산해요.</p>'
    wl = watch_list(ds, sel, log, [])
    wrows = []
    for w in wl:
        p = w["appearances"][0]
        thumb = (
            f'<img class="todayplay__wthumb" src="{_esc(w["poster"])}" alt="" width="32" height="48" loading="lazy" decoding="async"/>'
            if w.get("poster")
            else '<span class="todayplay__wthumb todayplay__posterph" aria-hidden="true"></span>'
        )
        yr = f' · {w["year"]}' if w.get("year") else ""
        wrows.append(
            f'<li class="todayplay__wrow" data-play-wrow="{_esc(w["id"])}">{thumb}'
            f'<span class="todayplay__wmeta"><b>{_esc(w["title"])}</b><i>{_esc(p["category_label"])}{_esc(yr)}</i></span>'
            f'<button type="button" class="todayplay__seenbtn" data-play-watch="{_esc(w["id"])}" aria-pressed="false" aria-label="{_esc(w["title"])} 봤어요 표시">봤어요</button></li>'
        )
    timer_body = (
        '<p class="todayplay__k">이달 편당 단가</p>'
        + unit_html
        + f'<p class="todayplay__bigsub" data-play-unitsub>{_esc(unit_sub)}</p>'
        + f'<div class="todayplay__goal"><span class="todayplay__goalk">본전 목표</span><div class="todayplay__goalopts" role="group" aria-label="본전 목표 편수">{goals}</div></div>'
        + f'<div class="todayplay__bar" role="progressbar" aria-valuemin="0" aria-valuemax="{tm["goal"]}" aria-valuenow="0" aria-label="이달 본전 목표 진행" data-play-progress="{tm["pct"]}"><i style="width:{tm["pct"]}%"></i></div>'
        + f'<p class="todayplay__goaltext" data-play-goaltext>{_esc(tm["goalText"])}</p>'
        + ott_rows
        + f'<hr class="todayplay__rule"/><p class="todayplay__subk">내 OTT 작품 <b class="todayplay__subc">{len(wl)}편</b></p>'
        + ('' if wl else '<p class="todayplay__note" data-play-empty="watch">고른 OTT가 없어요 — 위 OTT 칩에서 내 OTT를 고르면 여기에 떠요. <a class="todayplay__linkbtn" href="#top" data-play-goto-ott>내 OTT 고르기 ↑</a></p>')
        + f'<ul class="todayplay__wlist">{"".join(wrows)}</ul>'
    )

    targets = [] if st.get("none") else list(sel)
    if targets:
        crows = "".join(
            f'<li class="todayplay__crow" data-play-crow="{_esc(k)}"><span class="todayplay__cinfo"><b>{_esc(names.get(k, k))}</b>'
            f'<i>월 {won(int(pricing["otts"][k]["price"]))} · 연 {won(int(pricing["otts"][k]["price"]) * 12)}</i></span>'
            f'<button type="button" class="todayplay__cbtn" data-play-cancel="{_esc(k)}">해지했어요</button></li>'
            for k in targets if k in pricing.get("otts", {})
        )
        clist = f'<ul class="todayplay__clist">{crows}</ul>'
    else:
        clist = '<p class="todayplay__note">지금 고른 OTT가 없어요 · 위에서 내 OTT를 고르면 여기에 떠요.</p>'
    wk = ds["meta"].get("week_label") or ""
    rep_empty = f"이번 주 찜한 작품 변동 0편 · {REFRESH_LABEL}"
    savings_body = (
        '<p class="todayplay__bigtext" data-play-saved-empty>해지한 OTT가 아직 없어요 — 위 영수증에서 해지 후 체크!</p>'
        + clist
        + '<hr class="todayplay__rule"/><div class="todayplay__weekly" data-play-weekly>'
        + f'<p class="todayplay__subk">주간 내 기록 리포트 · {_esc(wk)}<span class="todayplay__subc" data-play-mine="0">내 찜·시청작 0편</span></p>'
        + f'<p class="todayplay__wowline" data-play-wowline="0">{_esc(rep_empty)}</p>'
        + '<div class="todayplay__streak" data-play-streak="0"><a class="todayplay__quizgo" href="#quiz" data-play-quizgo>이번 주 퀴즈 풀러 가기 →</a></div>'
        + "</div>"
    )

    tabs = "".join(
        f'<button type="button" role="tab" id="playTab-{k}" class="todayplay__tab{" is-on" if i == 0 else ""}" aria-selected="{"true" if i == 0 else "false"}" aria-controls="playPanel-{k}" tabindex="{"0" if i == 0 else "-1"}" data-play-tab="{k}">{ico(icon)}<span class="todayplay__tabl">{lb}</span></button>'
        for i, (k, lb, icon) in enumerate((("battle", "10초 배틀", "battle"), ("timer", "본전 타이머", "timer"), ("savings", "누적 절약", "coins")))
    )
    panels = (
        f'<div class="todayplay__panel" role="tabpanel" id="playPanel-battle" aria-labelledby="playTab-battle" data-play-panel="battle"><div class="todayplay__paper todayplay__paper--battle">{battle_body}</div></div>'
        f'<div class="todayplay__panel" role="tabpanel" id="playPanel-timer" aria-labelledby="playTab-timer" data-play-panel="timer" hidden><div class="todayplay__paper todayplay__paper--timer">{timer_body}</div></div>'
        f'<div class="todayplay__panel" role="tabpanel" id="playPanel-savings" aria-labelledby="playTab-savings" data-play-panel="savings" hidden><div class="todayplay__paper todayplay__paper--savings">{savings_body}</div></div>'
    )
    return (
        '<section class="todayplay" id="play" aria-labelledby="playTitle"><div class="wrap todayplay__in">'
        '<div class="todayplay__head"><p class="todayplay__eyebrow"><span class="todayplay__eyeno">매일 10초</span>3가지 놀이 · 내 기록</p>'
        '<h2 class="todayplay__title" id="playTitle">오늘의 놀이 · 내 기록</h2>'
        '<p class="todayplay__lede">설명 0줄 — 톡톡 누르면 내 숫자가 바뀌어요.</p></div>'
        f'<div class="todayplay__tabs" role="tablist" aria-label="오늘의 놀이 탭">{tabs}</div>'
        + panels
        + "</div></section>\n"
    )
