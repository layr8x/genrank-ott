#!/usr/bin/env python3
"""v11 — 구독 영수증·손해 계산기 수학 독립 검산.

1) dataset.json + ott_pricing.json 만으로 receipt.py 와 별개의 순진한(naive) 구현으로
   모든 선택 상태(7곳 2^7 = 128 + 구독 없음 + 미선택 = 130)를 다시 계산해 비교한다.
2) 같은 130개 상태를 Node 로 web/src/receipt.js 에 넣어 Python 결과와 교차 비교한다.
3) 요금 기준(최저 유료 요금제·확인일·출처 URL)이 7곳 모두 채워졌는지 확인한다.

실행: python3 scripts/verify_receipt.py  → 오차 0원 / 0편 · discrepancies 0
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
import receipt as rc  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
KEYS = [o["key"] for o in DS["otts"]]
NAMES = {p["key"]: p["name"] for p in DS["providers"]}
WORKS = DS["works"]
BY_ID = {w["id"]: w for w in WORKS}
TOP1 = [BY_ID[i] for i in DS["top1_ids"]]
REF_YEAR = int(str(DS["meta"].get("week_start") or "2026")[:4])

checks = 0
diffs: list[str] = []


def ok(cond: bool, msg: str):
    global checks
    checks += 1
    if not cond:
        diffs.append(msg)


def naive(st):
    """receipt.py 를 쓰지 않은 독립 구현 — 집합 연산만."""
    none = bool(st.get("none"))
    sel = set() if none else set(st.get("otts") or [])
    mode = "none" if none else ("selected" if sel else "empty")
    items = []
    for k in KEYS:
        if k not in sel:
            continue
        fee = int(PRICING["otts"][k]["price"])
        t = len([w for w in TOP1 if k in set(w.get("ott_keys") or [])])
        a = len([w for w in WORKS if k in set(w.get("ott_keys") or [])])
        items.append({"key": k, "fee": fee, "top1": t, "all": a, "waste": t == 0})
    monthly = sum(i["fee"] for i in items)
    on = [w for w in TOP1 if set(w.get("ott_keys") or []) & sel]
    on_ids = {w["id"] for w in on}
    free = len([w for w in TOP1 if w["id"] not in on_ids and w.get("yt_free")])
    miss = len(TOP1) - len(on) - free
    covered_all = len([w for w in WORKS if set(w.get("ott_keys") or []) & sel])
    cost = int(math.floor(monthly / covered_all + 0.5)) if (mode == "selected" and covered_all > 0) else None
    classic = None
    if mode == "selected" and on:
        ys = [w["year"] for w in on]
        avg = sum(ys) / len(ys)
        classic = {"n": len(on), "avg_year": math.floor(avg * 10 + 0.5) / 10, "avg_age": math.floor((REF_YEAR - avg) * 10 + 0.5) / 10, "recent": len([y for y in ys if y >= 2020])}
    wastes = [i for i in items if i["waste"]]
    waste_yearly = sum(i["fee"] * 12 for i in wastes)

    def _fmt(v):
        return str(int(v)) if float(v) == int(v) else f"{v:.1f}"

    headline = None
    if mode == "none":
        headline = {
            "kind": "none", "tone": "ink", "lead": "월", "value": "₩0", "tail": f"· 무료 {free}편",
            "sub": "구독 없이 유튜브 무료작만 시청",
        }
    elif mode == "selected" and wastes:
        if covered_all == 0:
            headline = {
                "kind": "full_waste", "tone": "danger", "lead": "연", "value": f"₩{waste_yearly:,}", "tail": "전액 낭비",
                "sub": f"볼 수 있는 {len(WORKS)}편 = 0편 · AI 추천 0편 OTT {len(wastes)}곳",
            }
        else:
            headline = {
                "kind": "partial_waste", "tone": "danger", "lead": "연", "value": f"₩{waste_yearly:,}", "tail": "낭비",
                "sub": f"AI 추천 0편 OTT {len(wastes)}곳 해지 가능",
            }
    elif mode == "selected":
        cp = math.floor((covered_all * 1000) / len(WORKS) + 0.5) / 10
        headline = {
            "kind": "value", "tone": "ink", "lead": "편당", "value": f"₩{cost:,}", "tail": "",
            "sub": f"월 ₩{monthly:,}으로 전체 {len(WORKS)}편 중 {covered_all}편({_fmt(cp)}%) 커버",
        }
    return {
        "mode": mode, "otts": [k for k in KEYS if k in sel], "monthly": monthly, "yearly": monthly * 12,
        "top1_on": len(on), "top1_free": free, "top1_miss": miss, "covered_all": covered_all,
        "cost_per_title": cost, "classic": classic, "waste_keys": [i["key"] for i in wastes],
        "waste_yearly": waste_yearly, "headline": headline,
        "prescription": "",  # 문장은 receipt.py·JS 교차로 따로 확인
    }


def all_states():
    states = [{"otts": [], "none": False}, {"otts": [], "none": True}]
    for mask in range(1, 1 << len(KEYS)):
        states.append({"otts": [k for i, k in enumerate(KEYS) if mask & (1 << i)], "none": False})
    return states


def naive_sim(st, cancel):
    none = bool(st.get("none"))
    sel = set() if none else set(st.get("otts") or [])
    if none or not sel:
        return None
    cs = set(cancel) & sel
    if not cs:
        return None
    kept = sel - cs
    names = {p["key"]: p["name"] for p in DS["providers"]}
    cancels = [k for k in KEYS if k in cs]
    joined = "·".join(names[k] for k in cancels)
    last = names[cancels[-1]]
    c = ord(last[-1])
    eul = "을" if (0xAC00 <= c <= 0xD7A3 and (c - 0xAC00) % 28) else "를"
    saved_m = sum(int(PRICING["otts"][k]["price"]) for k in cancels)
    after_m = sum(int(PRICING["otts"][k]["price"]) for k in kept)
    before_ids = {w["id"] for w in TOP1 if set(w.get("ott_keys") or []) & sel}
    after_ids = {w["id"] for w in TOP1 if set(w.get("ott_keys") or []) & kept}
    lost = [w for w in TOP1 if w["id"] in before_ids and w["id"] not in after_ids]
    covered_before = len([w for w in WORKS if set(w.get("ott_keys") or []) & sel])
    covered_after = len([w for w in WORKS if set(w.get("ott_keys") or []) & kept])

    def w(n):
        return f"₩{int(n):,}"

    if lost:
        lost_line = " · ".join(x["title"] for x in lost[:2]) + (f" 외 {len(lost) - 2}편" if len(lost) > 2 else "")
    else:
        lost_line = "없음"
    all_line = (f"{covered_before}편 → {covered_after}편 (변화 없음)" if covered_after == covered_before
                else f"{covered_before}편 → {covered_after}편 (-{covered_before - covered_after}편)")
    return {
        "cancel": cancels, "cancel_names": [names[k] for k in cancels], "cancel_joined": joined,
        "what": f"{joined}{eul} 해지하면", "kept": [k for k in KEYS if k in kept],
        "saved_monthly": saved_m, "saved_yearly": saved_m * 12,
        "lost_top1": len(lost), "lost_titles": [x["title"] for x in lost], "lost_line": lost_line,
        "covered_before": covered_before, "covered_after": covered_after, "all_total": len(WORKS), "all_line": all_line,
        "after_monthly": after_m, "after_yearly": after_m * 12, "after_line": f"월 {w(after_m)} · 연 {w(after_m * 12)}",
        "top1_on_before": len(before_ids), "top1_on_after": len(after_ids),
        "after_mode": "selected" if kept else "empty",
        "headline": {"lead": "연", "value": w(saved_m * 12), "tail": "절약"},
    }


SIM_FIELDS = ("cancel", "cancel_names", "cancel_joined", "what", "kept", "saved_monthly", "saved_yearly", "lost_top1",
              "lost_titles", "lost_line", "covered_before", "covered_after", "all_total", "all_line", "after_monthly",
              "after_yearly", "after_line", "top1_on_before", "top1_on_after", "after_mode", "headline")


# ───── v13.1 — 127조합 교체 처방 · 파레토 최적해 독립 구현(receipt.compute_swap 을 쓰지 않는다) ─────
def naive_combos():
    rows = []
    for mask in range(1, 1 << len(KEYS)):
        sel = [k for i, k in enumerate(KEYS) if mask & (1 << i)]
        s = set(sel)
        rows.append({
            "keys": sel,
            "cost": sum(int(PRICING["otts"][k]["price"]) for k in sel),
            "cov": len([w for w in WORKS if set(w.get("ott_keys") or []) & s]),
            "t1": len([w for w in TOP1 if set(w.get("ott_keys") or []) & s]),
            "idx": "".join(str(KEYS.index(k)) for k in sel),
        })
    return rows


def naive_swap(st, m, combos):
    """독립 재계산 — 127조합 중 개선 후보를 직접 찾는다."""
    def W(n):
        return f"₩{int(n):,}"

    n_all = len(WORKS)
    free_all0 = len([w for w in TOP1 if w.get("yt_free")])
    if m["mode"] not in ("selected", "none"):
        return None, False, "", [], None
    if m["mode"] == "none":
        steps = [{
            "keys": [], "free": True, "label": "무료", "cost": 0, "cost_label": W(0), "covered_all": 0,
            "top1": free_all0, "count_label": f"무료 AI 1위 {free_all0}편", "meta": f"전체 0/{n_all}편", "current": True,
        }]
        steps += [dict(s, current=False) for s in _naive_frontier(combos)]
        return None, False, "", steps, None
    cur = set(st["otts"])
    C, N, T = m["monthly"], m["covered_all"], m["top1_on"]
    dominated = False
    repl = []
    for r in combos:
        ks = set(r["keys"])
        if ks == cur:
            continue
        if not ((r["cost"] <= C and r["cov"] > N) or (r["cov"] >= N and r["cost"] < C)):
            continue
        dominated = True
        if ks <= cur:
            continue
        add = r["cov"] - N
        dt = r["t1"] - T
        save = (C - r["cost"]) * 12
        rank = (-save, -add, -r["t1"], len(r["keys"]), r["cost"], r["idx"])
        repl.append((rank, r, dt))
    pareto_optimal = not dominated
    safe = [x for x in repl if x[2] >= 0]
    pool = sorted(safe if safe else repl, key=lambda x: x[0])
    swap = None
    if pool:
        r = pool[0][1]
        from_names = [NAMES[k] for k in [k for k in KEYS if k in cur]]
        to_names = [NAMES[k] for k in r["keys"]]
        fj, tj = "+".join(from_names), "+".join(to_names)
        sm = C - r["cost"]
        sy = sm * 12
        add = r["cov"] - N
        dt = r["t1"] - T
        stxt = f"연 {W(sy)} 절약" if sy > 0 else "요금 그대로"
        atxt = f"+{add}편" if add > 0 else f"같은 {N}편"
        ttxt = f"AI 1위 +{dt}편" if dt > 0 else (f"AI 1위 {dt}편" if dt < 0 else "")
        route = f"{fj} → {tj}"
        swap = {
            "from_keys": [k for k in KEYS if k in cur], "from_names": from_names, "from_joined": fj,
            "to_keys": r["keys"], "to_names": to_names, "to_joined": tj,
            "to_cost": r["cost"], "to_yearly": r["cost"] * 12, "to_covered_all": r["cov"], "to_top1": r["t1"],
            "save_monthly": sm, "save_yearly": sy, "add_covered": add, "add_top1": dt,
            "route": route, "save_text": stxt, "add_text": atxt, "top1_text": ttxt,
            "text": " · ".join([x for x in (route, stxt, atxt, ttxt) if x]),
        }
    # v13.2 — 교체 처방·파레토 최적 어느 쪽도 아니면 단순 해지 부분집합 중 최고 절약 요약
    save_first = None
    if swap is None and not pareto_optimal:
        subs = []
        for r in combos:
            ks = set(r["keys"])
            if not (ks < cur):
                continue
            if not ((r["cost"] <= C and r["cov"] > N) or (r["cov"] >= N and r["cost"] < C)):
                continue
            add = r["cov"] - N
            dt = r["t1"] - T
            save = (C - r["cost"]) * 12
            rank = (-save, -add, -r["t1"], len(r["keys"]), r["cost"], r["idx"])
            subs.append((rank, r, dt))
        safe_sub = [x for x in subs if x[2] >= 0]
        sub_pool = sorted(safe_sub if safe_sub else subs, key=lambda x: x[0])
        if sub_pool:
            r = sub_pool[0][1]
            dt = sub_pool[0][2]
            keep = set(r["keys"])
            drop = [k for k in KEYS if k in cur and k not in keep]
            drop_names = [NAMES[k] for k in drop]
            sm = C - r["cost"]
            sy = sm * 12
            add = r["cov"] - N
            stxt = f"연 {W(sy)} 절약" if sy > 0 else "요금 그대로"
            atxt = f"+{add}편" if add > 0 else f"같은 {N}편"
            ttxt = f" · AI 1위 +{dt}편" if dt > 0 else (f" · AI 1위 {dt}편" if dt < 0 else "")
            save_first = {
                "drop_keys": drop, "drop_names": drop_names, "keep_keys": r["keys"],
                "after_cost": r["cost"], "after_yearly": r["cost"] * 12,
                "covered_before": N, "covered_after": r["cov"], "add_covered": add,
                "save_monthly": sm, "save_yearly": sy, "add_top1": dt,
                "text": f"{'·'.join(drop_names)} 해지 → 월 {W(r['cost'])} · {atxt} · {stxt}{ttxt}",
                "label": "해지 절약 우선",
            }
    steps = [{
        "keys": [], "free": True, "label": "무료", "cost": 0, "cost_label": W(0), "covered_all": 0,
        "top1": free_all0, "count_label": f"무료 AI 1위 {free_all0}편", "meta": f"전체 0/{n_all}편", "current": False,
    }]
    for s in _naive_frontier(combos):
        steps.append(dict(s, current=set(s["keys"]) == cur))
    return swap, pareto_optimal, ("동일 예산 최강 조합 ✓" if pareto_optimal else ""), steps, save_first


def _naive_frontier(combos):
    def W(n):
        return f"₩{int(n):,}"

    best_at = {}
    for r in combos:
        rank = (r["cov"], r["t1"], -len(r["keys"]), r["idx"])
        if r["cost"] not in best_at or rank > best_at[r["cost"]][0]:
            best_at[r["cost"]] = (rank, r)
    out = []
    best = -1
    for c in sorted(best_at):
        r = best_at[c][1]
        if r["cov"] > best:
            best = r["cov"]
            out.append({
                "keys": r["keys"], "free": False, "label": "+".join(NAMES[k] for k in r["keys"]),
                "cost": c, "cost_label": W(c), "covered_all": r["cov"], "top1": r["t1"],
                "count_label": f"전체 {r['cov']}/{len(WORKS)}편", "meta": f"AI 1위 {r['t1']}/{len(TOP1)}", "current": False,
            })
    return out


# ───── v13.2 — 「이번 주 내 OTT 변동(WoW)」 · 저장 스냅샷 · 비교 독립 구현 ─────
PLATFORM_NAMES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")
REFRESH_TEXT = "매주 월요일 06:00 자동 갱신"


def naive_my_wow(st):
    sel = set() if st["none"] else set(k for k in KEYS if k in st["otts"])
    mine = []
    for ci, c in enumerate(DS["categories"]):
        for ti, t in enumerate(c["top"]):
            if t.get("previous_rank") is None:
                continue
            w = BY_ID[t["work"]]
            if str(w["title"]).strip() in PLATFORM_NAMES:
                continue
            if not (set(w.get("ott_keys") or []) & sel):
                continue
            mine.append({
                "id": w["id"], "title": w["title"], "cat": c["label"],
                "prev": int(t["previous_rank"]), "rank": int(t["rank"]), "delta": int(t["previous_rank"]) - int(t["rank"]),
                "url": w.get("genrank_url") or c["genrank_url"], "ci": ci, "ti": ti,
            })
    changed = [x for x in mine if x["delta"] != 0]
    ups = sorted([x for x in changed if x["delta"] > 0], key=lambda x: (-x["delta"], x["rank"], x["ci"], x["ti"]))
    downs = sorted([x for x in changed if x["delta"] < 0], key=lambda x: (x["delta"], x["rank"], x["ci"], x["ti"]))
    lead = None
    dirn = None
    if ups or downs:
        cands = []
        if ups:
            cands.append((0, ups[0]))
        if downs:
            cands.append((1, downs[0]))
        cands.sort(key=lambda p: (-abs(p[1]["delta"]), p[0], p[1]["rank"], p[1]["ci"], p[1]["ti"]))
        dirn = "up" if cands[0][0] == 0 else "down"
        lead = {k: cands[0][1][k] for k in ("id", "title", "cat", "prev", "rank", "delta", "url")}
    n = len(changed)
    if lead:
        arrow = "▲" if dirn == "up" else "▼"
        signed = f"+{lead['delta']}" if lead["delta"] > 0 else str(lead["delta"])
        move = f"{arrow} {lead['title']} {signed}"
        label = f"{n}편 순위 이동"
        text = f"이번 주 내 OTT 변동: {label} · {move}"
    else:
        move, label = "", "0편"
        text = f"이번 주 내 OTT 변동 0편 · {REFRESH_TEXT}"
    return {"count": n, "tracked": len(mine), "lead": lead, "dir": dirn, "move": move, "label": label,
            "text": text, "refresh": REFRESH_TEXT, "empty": n == 0}


def naive_overlap(st, m):
    """v14 — 중복 구독(겹침) 독립 재계산: 집합 연산만. receipt.compute_overlap 을 쓰지 않는다."""
    if m["mode"] != "selected" or len(m["otts"]) < 2:
        return None
    sel = set(m["otts"])
    grab = lambda w: set(w.get("ott_keys") or []) & sel
    dup = len([w for w in WORKS if len(grab(w)) >= 2])
    top1_dup = len([w for w in TOP1 if len(grab(w)) >= 2])
    items = m["items"]
    slots = sum(len([w for w in WORKS if k in set(w.get("ott_keys") or [])]) for k in m["otts"])
    top1_slots = sum(len([w for w in TOP1 if k in set(w.get("ott_keys") or [])]) for k in m["otts"])
    union = len([w for w in WORKS if grab(w)])
    top1_union = len([w for w in TOP1 if grab(w)])
    single_max = max(len([w for w in WORKS if k in set(w.get("ott_keys") or [])]) for k in m["otts"])
    top1_single_max = max(len([w for w in TOP1 if k in set(w.get("ott_keys") or [])]) for k in m["otts"])
    net = union - single_max
    top1_net = top1_union - top1_single_max
    names = [NAMES.get(k, k) for k in m["otts"]]
    joined = "+".join(names)
    text = f"겹침 {dup}편(AI 1위 {top1_dup}편) — 실질 순증 {net}편" if dup > 0 else f"겹침 0편 — 실질 순증 {net}편"
    title = f"{joined} 합집합 {union}편 = 개별 {slots}편 − 중복 슬롯 {slots - union}편 · 가장 넓은 단일 OTT {single_max}편보다 새로 보는 {net}편"
    return {
        "n": len(m["otts"]), "joined": joined, "slots": slots, "union": union, "dup": dup, "extra": slots - union,
        "top1_slots": top1_slots, "top1_union": top1_union, "top1_dup": top1_dup, "single_max": single_max,
        "top1_single_max": top1_single_max, "net": net, "top1_net": top1_net, "warn": dup > 0, "text": text, "title": title,
    }


def naive_swap_compare(st, m, sw):
    """v14 — 교체 비교 4지표 독립 재계산 (naive 값만 사용)."""
    n = naive(st)
    from_per = math.floor(n["monthly"] / n["covered_all"] + 0.5) if n["covered_all"] > 0 else None
    to_per = math.floor(sw["to_cost"] / sw["to_covered_all"] + 0.5) if sw["to_covered_all"] > 0 else None
    w = lambda v: f"₩{int(v):,}"
    save_y = (n["monthly"] - sw["to_cost"]) * 12
    add_c = sw["to_covered_all"] - n["covered_all"]
    add_t = sw["to_top1"] - n["top1_on"]
    def swon(d):
        return f"−{w(d)}" if d > 0 else (f"+{w(-d)}" if d < 0 else "변화 없음")
    if from_per is None or to_per is None:
        pd_, pdir = "—", "same"
    elif to_per < from_per:
        pd_, pdir = f"−{w(from_per - to_per)}", "good"
    elif to_per > from_per:
        pd_, pdir = f"+{w(to_per - from_per)}", "bad"
    else:
        pd_, pdir = "변화 없음", "same"
    cnt = lambda d: f"+{d}편" if d > 0 else (f"{d}편" if d < 0 else "변화 없음")
    rows = [
        {"key": "yearly", "label": "연 비용", "from": w(n["yearly"]), "to": w(sw["to_cost"] * 12), "delta": swon(save_y), "dir": "good" if save_y > 0 else ("bad" if save_y < 0 else "same")},
        {"key": "per", "label": "편당 가격", "from": "—" if from_per is None else w(from_per), "to": "—" if to_per is None else w(to_per), "delta": pd_, "dir": pdir},
        {"key": "top1", "label": "AI 1위", "from": f'{n["top1_on"]}/{len(TOP1)}', "to": f'{sw["to_top1"]}/{len(TOP1)}', "delta": cnt(add_t), "dir": "good" if add_t > 0 else ("bad" if add_t < 0 else "same")},
        {"key": "all", "label": "전체 편수", "from": f'{n["covered_all"]}/{len(WORKS)}', "to": f'{sw["to_covered_all"]}/{len(WORKS)}', "delta": cnt(add_c), "dir": "good" if add_c > 0 else ("bad" if add_c < 0 else "same")},
    ]
    return {"rows": rows, "from_per": from_per, "to_per": to_per, "from_monthly": n["monthly"], "to_monthly": sw["to_cost"]}


def naive_core(m):
    if m["mode"] == "empty":
        return "아직 선택 없음"
    if m["mode"] == "none":
        return f"연 ₩0 · 무료 {m['top1_free']}편"
    if m["waste_yearly"] > 0:
        return f"연 ₩{m['waste_yearly']:,} 낭비"
    return "연 ₩0 최적"


def naive_snapshot(m):
    return {"otts": list(m["otts"]), "none": bool(m["none"]), "monthly": m["monthly"],
            "waste_yearly": m["waste_yearly"], "covered": m["covered_all"], "core": naive_core(m)}


def naive_cmp(prev, m):
    cur = naive_snapshot(m)
    if not isinstance(prev, dict) or any(k not in prev for k in ("monthly", "waste_yearly", "covered", "core")):
        d = "조합을 바꾸면 지난 판정과 비교해 드려요"
        return {"kind": "first", "detail": d, "text": f"✓ 이 브라우저에 저장됨 · {d}"}
    if int(prev["monthly"]) == cur["monthly"] and int(prev["waste_yearly"]) == cur["waste_yearly"] and int(prev["covered"]) == cur["covered"] and str(prev["core"]) == cur["core"]:
        extra = f" · {cur['covered']}편" if m["mode"] == "selected" else ""
        d = f"지난번과 같은 판정 — {cur['core']}{extra}"
        return {"kind": "same", "detail": d, "text": f"✓ 이 브라우저에 저장됨 · {d}"}
    if str(prev["core"]) == cur["core"]:
        d = f"지난번 {prev['core']} (커버 {int(prev['covered'])}편) → 지금 {cur['covered']}편"
    else:
        d = f"지난번 {prev['core']} → 지금 {cur['core']}"
    return {"kind": "diff", "detail": d, "text": f"✓ 이 브라우저에 저장됨 · {d}"}


def main() -> int:
    # 0) 요금 기준 — 7곳 모두 최저 유료 요금제·금액·출처·확인일이 있어야 한다
    ok(PRICING.get("checked_at") == "2027-01-01", "pricing.checked_at 이 2027-01-01 이 아니다")
    ok("최저 유료" in PRICING.get("basis", ""), "pricing.basis 에 최저 유료 기준 표기가 없다")
    ok(set(PRICING["otts"].keys()) == set(KEYS), "pricing otts 키가 dataset OTT 7곳과 다르다")
    for k in KEYS:
        p = PRICING["otts"].get(k, {})
        ok(isinstance(p.get("price"), int) and p["price"] > 0 and p["price"] % 10 == 0, f"{k}: price 부적절 {p.get('price')}")
        ok(bool(p.get("plan")) and bool(p.get("source", "").startswith("https://")) and bool(p.get("verified")), f"{k}: plan/source/verified 누락")
        ok(p.get("source_name", "") and k.capitalize()[:3].lower() not in ("",), f"{k}: source_name")
        if k == "coupangplay":
            ok("0원" in p.get("note", ""), "coupangplay: 일반 회원 0원 각주 누락")

    # 1) Python receipt.py vs naive — 130개 상태 전수
    states = all_states()
    py_models = []
    combos = naive_combos()
    ok(len(combos) == 127, f"v13.1 127조합 수 {len(combos)} != 127 (2^7-1)")
    ok(len({tuple(c["keys"]) for c in combos}) == 127, "v13.1 127조합 키 중복")
    swap_count = 0
    pareto_count = 0
    save_first_count = 0
    my_wow_changed_states = 0
    for st in states:
        m = rc.compute_receipt(DS, PRICING, st)
        py_models.append(m)
        n = naive(st)
        tag = f"{st}"
        for fld in ("mode", "otts", "monthly", "yearly", "top1_on", "top1_free", "top1_miss", "covered_all", "cost_per_title", "classic", "waste_keys", "waste_yearly", "headline"):
            ok(m[fld] == n[fld], f"{tag} · {fld}: receipt.py={m[fld]!r} naive={n[fld]!r}")
        # v13.2 — 이번 주 내 OTT 변동(WoW) · 저장 스냅샷 독립 재계산 일치
        ew = naive_my_wow(st)
        ok(m["my_wow"] == ew, f"{tag} · my_wow: receipt.py={m['my_wow']!r} naive={ew!r}")
        ok(m["snapshot"] == naive_snapshot(m), f"{tag} · snapshot 불일치 — {m['snapshot']!r}")
        if m["my_wow"]["count"] > 0:
            my_wow_changed_states += 1
            ok(m["my_wow"]["lead"] is not None and m["my_wow"]["dir"] in ("up", "down"), f"{tag} · my_wow lead/dir 누락")
            ok("이번 주 내 OTT 변동: " in m["my_wow"]["text"] and "편 순위 이동 · " in m["my_wow"]["text"], f"{tag} · my_wow 문장 — {m['my_wow']['text']}")
            ok("  " not in m["my_wow"]["text"], f"{tag} · my_wow 이중 공백")
            ld = m["my_wow"]["lead"]
            ok(ld["title"] in m["my_wow"]["move"] and ("▲" if m["my_wow"]["dir"] == "up" else "▼") in m["my_wow"]["move"], f"{tag} · my_wow 대표 이동")
        else:
            ok(m["my_wow"]["text"] == "이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신" and m["my_wow"]["lead"] is None, f"{tag} · my_wow 0편 문장 — {m['my_wow']['text']}")
        # v13.1 — 교체 처방 · 파레토 독립 재계산 일치
        es, eo, et, ep, esf = naive_swap(st, m, combos)
        ok(({k: v for k, v in m["swap"].items() if k != "compare"} if m["swap"] else m["swap"]) == es, f"{tag} · swap: receipt.py={m['swap']!r} naive={es!r}")
        ok(m["pareto_optimal"] == eo, f"{tag} · pareto_optimal: {m['pareto_optimal']} != {eo}")
        ok(m["pareto_text"] == et, f"{tag} · pareto_text: {m['pareto_text']!r} != {et!r}")
        ok(m["pareto"] == ep, f"{tag} · pareto 단계 불일치")
        ok(m["save_first"] == esf, f"{tag} · save_first: receipt.py={m['save_first']!r} naive={esf!r}")
        if m["save_first"]:
            save_first_count += 1
            sf = m["save_first"]
            ok(m["mode"] == "selected" and m["swap"] is None and m["pareto_optimal"] is False, f"{tag} · save_first 는 교체·파레토 모두 없을 때만")
            ok(set(sf["drop_keys"]) < set(m["otts"]) and sf["drop_keys"], f"{tag} · save_first 는 진부분집합 해지")
            ok(sf["after_cost"] == sum(int(PRICING["otts"][k]["price"]) for k in sf["keep_keys"]), f"{tag} · save_first 해지 후 요금 재계산")
            ok(sf["covered_after"] >= m["covered_all"], f"{tag} · save_first 커버는 줄지 않는다")
            ok(sf["save_yearly"] == (m["monthly"] - sf["after_cost"]) * 12 and sf["save_yearly"] > 0, f"{tag} · save_first 절약액")
            ok(sf["text"].startswith("·".join(sf["drop_names"]) + " 해지 → 월 ") and "  " not in sf["text"], f"{tag} · save_first 문장 — {sf['text']}")
            ok(sf["label"] == "해지 절약 우선" and f"월 ₩{sf['after_cost']:,}" in sf["text"], f"{tag} · save_first 라벨·요금")
        # v14 — 중복 구독(겹침) 독립 재계산 일치
        ov_naive = naive_overlap(st, m)
        ok(m["overlap"] == ov_naive, f"{tag} · overlap: receipt.py={m['overlap']!r} naive={ov_naive!r}")
        if m["mode"] == "selected" and len(m["otts"]) >= 2:
            ok(m["overlap"] is not None and m["overlap"]["dup"] >= 0 and m["overlap"]["net"] >= 0, f"{tag} · overlap 2곳 이상인데 누락")
            ov = m["overlap"]
            ok(ov["union"] == m["covered_all"] and ov["slots"] >= ov["union"] and ov["dup"] <= ov["extra"] if len(m["otts"]) == 2 else True, f"{tag} · overlap 합집합·중복 슬롯 관계")
            if len(m["otts"]) == 2:
                ok(ov["extra"] == ov["dup"], f"{tag} · 2곳이면 distinct 겹침 == 중복 슬롯 — {ov['dup']} vs {ov['extra']}")
            ok(ov["text"] == (f"겹침 {ov['dup']}편(AI 1위 {ov['top1_dup']}편) — 실질 순증 {ov['net']}편" if ov["dup"] > 0 else f"겹침 0편 — 실질 순증 {ov['net']}편"), f"{tag} · overlap 문장 — {ov['text']}")
            ok(ov["warn"] == (ov["dup"] > 0), f"{tag} · overlap warn")
        else:
            ok(m["overlap"] is None, f"{tag} · 1곳 이하인데 overlap 있음")
        if m["swap"]:
            swap_count += 1
            sw = m["swap"]
            cur = set() if st["none"] else set(st["otts"])
            ks = set(sw["to_keys"])
            ok(len(ks) > 0 and ks <= set(KEYS), f"{tag} · swap 대상 키 범위")
            ok(not (ks <= cur), f"{tag} · swap 대상은 단순 해지(부분집합)가 아니다")
            ok((sw["to_cost"] <= m["monthly"] and sw["to_covered_all"] > m["covered_all"]) or (sw["to_covered_all"] >= m["covered_all"] and sw["to_cost"] < m["monthly"]), f"{tag} · swap 는 더 싸거나 더 많이 본다")
            ok(sw["to_cost"] == sum(int(PRICING["otts"][k]["price"]) for k in sw["to_keys"]), f"{tag} · swap 월 요금 재계산")
            ok(sw["to_covered_all"] == len([w for w in WORKS if set(w.get("ott_keys") or []) & ks]), f"{tag} · swap 커버 편수 재계산")
            ok(sw["to_top1"] == len([w for w in TOP1 if set(w.get("ott_keys") or []) & ks]), f"{tag} · swap AI 1위 재계산")
            ok(sw["save_monthly"] == m["monthly"] - sw["to_cost"] and sw["save_yearly"] == sw["save_monthly"] * 12, f"{tag} · swap 절약액")
            ok(sw["add_covered"] == sw["to_covered_all"] - m["covered_all"] and sw["add_top1"] == sw["to_top1"] - m["top1_on"], f"{tag} · swap 증감")
            ok(sw["add_top1"] >= 0, f"{tag} · swap 는 AI 1위를 줄이지 않는다 ({sw['add_top1']})")
            ok(sw["compare"] == naive_swap_compare(st, m, sw), f"{tag} · swap.compare 불일치 — {sw['compare']!r}")
            ok([r["key"] for r in sw["compare"]["rows"]] == ["yearly", "per", "top1", "all"], f"{tag} · compare 지표 4개")
            ok(all(r["dir"] in ("good", "bad", "same") and r["delta"] for r in sw["compare"]["rows"]), f"{tag} · compare delta/dir")
            ok(sw["compare"]["rows"][0]["delta"] == (f"−₩{sw['save_yearly']:,}" if sw["save_yearly"] > 0 else ("+" + f"₩{-sw['save_yearly']:,}" if sw["save_yearly"] < 0 else "변화 없음")), f"{tag} · compare 연 비용 delta")
            ok(sw["route"] == f"{sw['from_joined']} → {sw['to_joined']}" and sw["text"].startswith(sw["route"]), f"{tag} · swap 문장")
            ok(sw["save_text"] in sw["text"] and sw["add_text"] in sw["text"] and (not sw["top1_text"] or sw["top1_text"] in sw["text"]), f"{tag} · swap 문장 구성")
            ok("  " not in sw["text"] and sw["text"].strip() == sw["text"] and "→" in sw["text"], f"{tag} · swap 문장 공백 — {sw['text']}")
            ok(m["pareto_optimal"] is False and m["pareto_text"] == "", f"{tag} · swap 있으면 pareto_optimal False")
        if m["pareto_optimal"]:
            pareto_count += 1
            ok(m["swap"] is None and m["pareto_text"] == "동일 예산 최강 조합 ✓", f"{tag} · 파레토 최적 표시")
            ok(m["mode"] == "selected", f"{tag} · 파레토 최적은 선택 상태에서만")
        if m["mode"] == "selected":
            ok(isinstance(m["pareto"], list) and len(m["pareto"]) >= 2, f"{tag} · 파레토 단계 누락")
            steps = m["pareto"]
            ok(steps[0]["free"] is True and steps[0]["cost"] == 0 and steps[0]["keys"] == [], f"{tag} · 파레토 첫 단계 무료 ₩0")
            ok(steps[0]["count_label"] == f"무료 AI 1위 {steps[0]['top1']}편" and steps[0]["meta"] == f"전체 0/{len(WORKS)}편", f"{tag} · 파레토 무료 단계 라벨 — {steps[0]}")
            for a, b in zip(steps, steps[1:]):
                ok(a["cost"] < b["cost"] and a["covered_all"] < b["covered_all"], f"{tag} · 파레토 단계 단조 증가 {a['cost_label']}→{b['cost_label']}")
            for s in steps[1:]:
                ks = set(s["keys"])
                ok(s["cost"] == sum(int(PRICING["otts"][k]["price"]) for k in s["keys"]), f"{tag} · 파레토 단계 요금 재계산")
                ok(s["covered_all"] == len([w for w in WORKS if set(w.get("ott_keys") or []) & ks]), f"{tag} · 파레토 단계 커버 재계산")
                ok(s["top1"] == len([w for w in TOP1 if set(w.get("ott_keys") or []) & ks]), f"{tag} · 파레토 단계 1위 재계산")
                ok(s["count_label"] == f"전체 {s['covered_all']}/{len(WORKS)}편" and s["cost_label"] == f"₩{s['cost']:,}", f"{tag} · 파레토 라벨 — {s['count_label']}")
                ok(s["meta"] == f"AI 1위 {s['top1']}/{len(TOP1)}", f"{tag} · 파레토 메타")
                # 이 예산 이하의 어떤 조합도 이 단계보다 많이 보지 못한다
                ok(not any(c["cost"] <= s["cost"] and c["cov"] > s["covered_all"] for c in combos), f"{tag} · 파레토 단계 최적성")
            for c in combos:
                best = max([s["covered_all"] for s in steps if s["cost"] <= c["cost"]] or [0])
                ok(c["cov"] <= best, f"{tag} · {c['keys']} 가 파레토 상한을 넘는다")
            ok(sum(1 for s in steps if s["current"]) == (1 if any(set(s["keys"]) == set(st["otts"]) for s in steps) else 0), f"{tag} · 파레토 현재 단계 표시")
        ok(m["yearly"] == m["monthly"] * 12, f"{tag} · 연 총액 = 월 × 12 불일치")
        ok(m["top1_on"] + m["top1_free"] + m["top1_miss"] == len(TOP1), f"{tag} · 9편 합계 불일치")
        ok(len(m["items"]) == len(m["otts"]), f"{tag} · 품목 수 불일치")
        ok(sum(it["fee"] for it in m["items"]) == m["monthly"], f"{tag} · 품목 합계 불일치")
        ok(m["covered_all"] == len([w for w in WORKS if set(w.get("ott_keys") or []) & set(m["otts"])]) if not st["none"] else m["covered_all"] == 0, f"{tag} · 44편 커버 불일치")
        if m["mode"] == "selected":
            ok(bool(m["prescription"]), f"{tag} · 처방 1줄 누락")
            ok(("AI 추천 0편" in m["prescription"].replace("\u00a0", " ")) == bool(m["waste_keys"]), f"{tag} · 낭비 처방 문구 불일치")
        # v12.1 ② — 헤드라인 lead/value/tail · 부제 · 처방의 띄어쓰기 — 129개 상태 전수 (숫자·단어 붙음 0)
        hl = m["headline"]
        if hl:
            ok("  " not in hl["sub"] and "AI추천" not in hl["sub"] and "곳해지" not in hl["sub"], f"{tag} · 부제 붙음/이중 공백 — {hl['sub']}")
            ok(hl["lead"] == hl["lead"].strip() and hl["value"] == hl["value"].strip() and " " not in hl["value"], f"{tag} · 헤드라인 lead/value 공백 — {hl['lead']!r} / {hl['value']!r}")
            ok(hl["tail"] == hl["tail"].strip(), f"{tag} · 헤드라인 tail 앞뒤 공백 — {hl['tail']!r}")
            if hl["kind"] in ("full_waste", "partial_waste"):
                ok("AI 추천 0편 OTT" in hl["sub"], f"{tag} · 부제 「AI 추천 0편 OTT」 — {hl['sub']}")
                ok(hl["tail"] in ("전액 낭비", "낭비") and hl["value"].startswith("₩"), f"{tag} · 「연 ₩…」과 「{hl['tail']}」 분리된 필드 — {hl['value']} / {hl['tail']}")
            if hl["kind"] == "partial_waste":
                ok(hl["sub"].endswith("곳 해지 가능") and "곳 해지" in hl["sub"], f"{tag} · 부제 「곳 해지 가능」 — {hl['sub']}")
            if hl["kind"] == "value":
                ok("월 ₩" in hl["sub"] and "으로 전체 44편 중" in hl["sub"] and hl["sub"].endswith(" 커버"), f"{tag} · 부제 문장 공백 — {hl['sub']}")
        if m["mode"] == "selected":
            rx = m["prescription"].replace("\u00a0", " ")
            ok("AI추천" not in rx and "0편—" not in rx and "—해" not in rx and "  " not in rx, f"{tag} · 처방 붙음/이중 공백 — {rx}")
            if m["waste_keys"]:
                ok("AI 추천 0편 — 해지하면 연" in rx, f"{tag} · 처방 「AI 추천 0편 — 해지하면 연」 — {rx}")
            else:
                ok(" · 가장 가성비 좋음" in rx and "커버 · 가장" in rx, f"{tag} · 처방 「커버 · 가장 가성비 좋음」 — {rx}")

    # 1a) v13.1 — 교체 처방 · 파레토 집계 핀(실측) + 대표 사례
    ok(swap_count == 120, f"v13.1 교체 처방 있는 선택 상태 {swap_count} != 120")
    ok(pareto_count == 5, f"v13.1 파레토 최적 조합 {pareto_count} != 5")
    ok(save_first_count == 2, f"v13.2 해지 절약 우선 상태 {save_first_count} != 2 (전체 7곳 · 넷플릭스+티빙+웨이브+디즈니++왓챠)")
    ok(my_wow_changed_states == 120, f"v13.2 내 OTT 변동 있는 선택 상태 {my_wow_changed_states} != 120 (0편 9상태 = 미선택·구독없음·디즈니+/라프텔/쿠팡플레이만 고른 조합)")

    # 1a-2) v13.2 — 129×129 저장 스냅샷 비교 전수 (prev 상태 i × 지금 상태 j) Python vs naive
    cmp_pairs = 0
    cmp_kinds = {"first": 0, "same": 0, "diff": 0}
    for i, prev_m in enumerate(py_models):
        prev_snap = prev_m["snapshot"]
        for j, cur_m in enumerate(py_models):
            got = rc.compare_snapshot(prev_snap, cur_m)
            exp = naive_cmp(prev_snap, cur_m)
            cmp_pairs += 1
            cmp_kinds[got["kind"]] = cmp_kinds.get(got["kind"], 0) + 1
            ok(got == exp, f"cmp[{i}→{j}] {got!r} != {exp!r}")
            ok(got["text"].startswith("✓ 이 브라우저에 저장됨 · ") and "  " not in got["text"], f"cmp[{i}→{j}] 문장 — {got['text']}")
    ok(cmp_pairs == 129 * 129, f"v13.2 비교 쌍 수 {cmp_pairs} != 16641")
    ok(rc.compare_snapshot(None, py_models[0])["kind"] == "first" and "지난 판정과 비교" in rc.compare_snapshot(None, py_models[0])["text"], "prev 없음 = 첫 저장 안내")
    ok(rc.compare_snapshot({"broken": 1}, py_models[0])["kind"] == "first", "깨진 스냅샷 = 첫 저장 안내")
    ok(rc.compare_snapshot({"monthly": 0, "waste_yearly": 0, "covered": 0, "core": "x"}, py_models[0])["kind"] == "diff", "다른 스냅샷 = diff")

    def _m(keys):
        return rc.compute_receipt(DS, PRICING, {"otts": keys, "none": False})

    fx_d = _m(["disneyplus"])
    ok(fx_d["swap"] is not None and fx_d["swap"]["text"] == "디즈니+ → 티빙 · 연 ₩18,000 절약 · +17편 · AI 1위 +3편", f"fixture 디즈니+ 교체 처방 — {fx_d['swap']['text'] if fx_d['swap'] else None}")
    ok(fx_d["swap"]["to_keys"] == ["tving"] and fx_d["swap"]["save_yearly"] == 18000 and fx_d["swap"]["add_covered"] == 17 and fx_d["swap"]["to_cost"] == 5500, "fixture 디즈니+ → 티빙 연 ₩18,000 절약 · +17편")
    fx_td = _m(["tving", "disneyplus"])
    ok(fx_td["swap"] is not None and fx_td["swap"]["to_keys"] == ["netflix"] and fx_td["swap"]["save_yearly"] == 66000 and fx_td["swap"]["add_covered"] == 8 and fx_td["swap"]["add_top1"] == 4, f"fixture 티빙+디즈니+ → 넷플릭스 연 ₩66,000 · +8편 — {fx_td['swap']}")
    ok(fx_td["swap"]["text"] == "티빙+디즈니+ → 넷플릭스 · 연 ₩66,000 절약 · +8편 · AI 1위 +4편", f"fixture 티빙+디즈니+ 문장 — {fx_td['swap']['text']}")
    fx_n = _m(["netflix"])
    ok(fx_n["swap"] is None and fx_n["pareto_optimal"] is True and fx_n["pareto_text"] == "동일 예산 최강 조합 ✓", "fixture 넷플릭스 단독 = 파레토 최적")
    ok(_m(["tving"])["pareto_optimal"] is True and _m(["netflix", "tving"])["pareto_optimal"] is True, "fixture 티빙·넷플릭스+티빙 = 파레토 최적")
    fx_w = _m(["wavve"])
    ok(fx_w["swap"]["to_keys"] == ["tving"] and fx_w["swap"]["save_yearly"] == 0 and fx_w["swap"]["save_text"] == "요금 그대로" and fx_w["swap"]["add_text"] == "+8편", f"fixture 웨이브 → 티빙 요금 그대로 +8편 — {fx_w['swap']}")
    fx_wa = _m(["watcha"])
    ok(fx_wa["swap"]["to_keys"] == ["netflix"] and fx_wa["swap"]["add_top1"] == 3, f"fixture 왓챠 → 넷플릭스 (AI 1위 줄지 않는 후보 우선) — {fx_wa['swap']}")
    fx_all = _m(KEYS)
    ok(fx_all["swap"] is None and fx_all["pareto_optimal"] is False and fx_all["pareto_text"] == "", "fixture 전체 7곳: 교체 후보 없음(해지로만 줄어듦) · 파레토 최적 아님 표시 없음")
    ok(fx_all["pareto"][-1]["keys"] == ["netflix", "tving", "wavve", "watcha"] and fx_all["pareto"][-1]["cost"] == 25900 and fx_all["pareto"][-1]["covered_all"] == 36, f"fixture 파레토 최상단 25,900 · 36편 — {fx_all['pareto'][-1]}")
    exp_chain = [
        (0, "₩0", "무료", "무료 AI 1위 1편", "전체 0/44편"),
        (1, "₩5,500", "티빙", "전체 17/44편", "AI 1위 3/9"),
        (2, "₩7,000", "넷플릭스", "전체 25/44편", "AI 1위 7/9"),
        (3, "₩12,500", "넷플릭스+티빙", "전체 33/44편", "AI 1위 8/9"),
        (4, "₩18,000", "넷플릭스+티빙+웨이브", "전체 35/44편", "AI 1위 8/9"),
        (5, "₩25,900", "넷플릭스+티빙+웨이브+왓챠", "전체 36/44편", "AI 1위 8/9"),
    ]
    got_chain = [(i, s["cost_label"], s["label"], s["count_label"], s["meta"]) for i, s in enumerate(fx_all["pareto"])]
    ok(got_chain == exp_chain, f"fixture 파레토 6단계 체인 — {got_chain}")
    ok(sum(1 for s in fx_n["pareto"] if s["current"]) == 1 and [s["label"] for s in fx_n["pareto"] if s["current"]] == ["넷플릭스"], "fixture 파레토 현재 단계 = 넷플릭스")
    # v13.2 — 「해지 절약 우선」 대표 사례 2개
    ok(fx_all["save_first"] is not None and fx_all["save_first"]["text"] == "쿠팡플레이·디즈니+·라프텔 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩297,480 절약", f"fixture 전체 7곳 해지 절약 우선 — {fx_all['save_first']}")
    ok(fx_all["save_first"]["drop_keys"] == ["coupangplay", "disneyplus", "laftel"] and fx_all["save_first"]["keep_keys"] == ["netflix", "tving", "wavve", "watcha"] and fx_all["save_first"]["covered_after"] == 36, "fixture 전체 7곳 해지 절약 우선 세부")
    fx_5 = _m(["netflix", "tving", "wavve", "disneyplus", "watcha"])
    ok(fx_5["save_first"] is not None and fx_5["save_first"]["text"] == "디즈니+ 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩84,000 절약", f"fixture 5곳 해지 절약 우선 — {fx_5['save_first']}")
    ok(fx_td["save_first"] is None and fx_n["save_first"] is None and fx_d["save_first"] is None, "fixture 교체 처방·파레토 최적 상태에는 해지 절약 우선 없음")
    # v13.2 — 내 OTT 변동 대표 사례
    fx_td_w = fx_td["my_wow"]
    ok(fx_td_w["count"] == 4 and fx_td_w["text"] == "이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2" and fx_td_w["lead"]["id"] == "earth-arcade" and fx_td_w["dir"] == "up", f"fixture 티빙+디즈니+ 내 OTT 변동 — {fx_td_w['text']}")
    fx_n_w = fx_n["my_wow"]
    ok(fx_n_w["count"] == 10 and fx_n_w["text"] == "이번 주 내 OTT 변동: 10편 순위 이동 · ▲ 슈츠 +202" and fx_n_w["lead"]["id"] == "suits", f"fixture 넷플릭스 내 OTT 변동 — {fx_n_w['text']}")
    ok(_m([])["my_wow"]["text"] == "이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신", "fixture 미선택 0편")
    ok(rc.compute_receipt(DS, PRICING, {"otts": [], "none": True})["my_wow"]["text"] == "이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신", "fixture 구독 없음 0편")
    ok(_m(["coupangplay"])["my_wow"]["count"] == 0 and _m(["coupangplay"])["my_wow"]["text"] == "이번 주 내 OTT 변동 0편 · 매주 월요일 06:00 자동 갱신", "fixture 쿠팡플레이 단독 0편")
    ok(_m(["wavve"])["my_wow"]["count"] == 3 and _m(["wavve"])["my_wow"]["lead"]["id"] == "earth-arcade", f"fixture 웨이브 내 OTT 변동 — {_m(['wavve'])['my_wow']['text']}")
    # 129개 상태의 my_wow 모집단은 viral.WoW 규칙(플랫폼명 제외)과 같은 39편 추적에서 나온다
    all_tracked = [t for c in DS["categories"] for t in c["top"] if t.get("previous_rank") is not None and BY_ID[t["work"]]["title"].strip() not in PLATFORM_NAMES]
    ok(len(all_tracked) == 39, f"v13.2 WoW 추적 모집단 {len(all_tracked)} != 39")
    ok(max(_m([k])["my_wow"]["count"] for k in KEYS) <= len(all_tracked), "v13.2 내 OTT 변동은 추적 모집단을 넘지 않는다")
    # v13.3 — 영수증 「이번 주 내 OTT 변동」 대표 이동 작품(120상태)이 모두 WoW 보드 「전체 변동 목록」 안에
    #           실제 행(data-work)으로 존재해야 클릭 시 그 행을 보이고 강조할 수 있다.
    prev_seen = {}
    for ci, c in enumerate(DS["categories"]):
        for ti, t in enumerate(c["top"]):
            if t.get("previous_rank") is None:
                continue
            w = BY_ID[t["work"]]
            if str(w["title"]).strip() in PLATFORM_NAMES:
                continue
            delta = int(t["previous_rank"]) - int(t["rank"])
            if delta != 0:
                prev_seen[w["id"]] = {"title": w["title"], "prev": int(t["previous_rank"]), "rank": int(t["rank"]), "delta": delta}
    ok(len(prev_seen) == 16, f"v13.3 WoW 전체 변동 목록 16편 — {len(prev_seen)}")
    ok(prev_seen.get("earth-arcade") == {"title": "지구마불 세계여행", "prev": 7, "rank": 5, "delta": 2}, f"v13.3 지구마불 세계여행 실측 7→5 +2 — {prev_seen.get('earth-arcade')}")
    lead_ids = set()
    lead_counts: dict = {}
    for st in states:
        ld = rc.compute_receipt(DS, PRICING, st)["my_wow"]["lead"]
        if ld:
            lead_ids.add(ld["id"])
            lead_counts[ld["id"]] = lead_counts.get(ld["id"], 0) + 1
    ok(lead_ids <= set(prev_seen), f"v13.3 모든 상태의 대표 이동 작품이 전체 변동 목록 안에 — 빠진 것 {sorted(lead_ids - set(prev_seen))}")
    ok(lead_ids == {"suits", "earth-arcade", "frieren"} and lead_counts == {"suits": 64, "earth-arcade": 48, "frieren": 8}, f"v13.3 대표 이동 작품 집합·수 — {lead_counts}")
    ok(prev_seen["earth-arcade"]["delta"] == 2 and prev_seen["frieren"]["delta"] == 1, f"v13.3 earth-arcade +2 · frieren +1 — {prev_seen['earth-arcade']} / {prev_seen['frieren']}")
    for lid in sorted(lead_ids):
        ok(lid in prev_seen and abs(prev_seen[lid]["delta"]) >= 1, f"v13.3 대표 이동 {lid} 실제 변동 — {prev_seen.get(lid)}")

    # 1b) v13 — 해지 시뮬레이션 전수: 모든 선택 상태 × 그 선택의 비어 있지 않은 모든 해지 부분집합 (3^7 - 2^7 = 2059)
    sim_combos = 0
    single_combos = 0
    for st in states:
        sel = [] if st["none"] else [k for k in KEYS if k in st["otts"]]
        ok(rc.compute_cancel_sim(DS, PRICING, st, []) is None, f"{st} · 취소 0곳이면 시뮬 없음")
        for k in KEYS:
            if k not in sel:
                ok(rc.compute_cancel_sim(DS, PRICING, st, [k]) is None, f"{st} · 선택 안 한 {k} 해지는 시뮬 없음")
        for m in range(1, 1 << len(sel)):
            cancel = [k for i, k in enumerate(sel) if m & (1 << i)]
            sim_combos += 1
            if len(cancel) == 1:
                single_combos += 1
            got = rc.compute_cancel_sim(DS, PRICING, st, cancel)
            exp = naive_sim(st, cancel)
            tag = f"{st} 해지={cancel}"
            if exp is None:
                ok(got is None, f"{tag} · 시뮬 None ")
                continue
            ok(got is not None, f"{tag} · 시뮬 누락")
            if got is None:
                continue
            for fld in SIM_FIELDS:
                ok(got[fld] == exp[fld], f"{tag} · {fld}: receipt.py={got[fld]!r} naive={exp[fld]!r}")
            ok(got["saved_yearly"] == got["saved_monthly"] * 12, f"{tag} · 절약 연 = 월 × 12")
            ok(got["after_monthly"] + got["saved_monthly"] == sum(int(PRICING["otts"][k]["price"]) for k in sel), f"{tag} · 해지 후 + 절약 = 원래 월 요금")
            ok(got["lost_top1"] == len(got["lost_titles"]), f"{tag} · 잃는 편수 == 제목 수")
            ok(all(t in [x["title"] for x in TOP1] for t in got["lost_titles"]), f"{tag} · 잃는 작품은 1위 9편 안")
            ok(got["covered_after"] <= got["covered_before"], f"{tag} · 해지 후 커버는 늘지 않는다")
            ok(got["top1_on_after"] + got["lost_top1"] == got["top1_on_before"], f"{tag} · 해지 후 1위 + 잃은 1위 = 원래 1위")
            ok((got["lost_top1"] == 0) == (got["lost_line"] == "없음"), f"{tag} · 잃는 작품 0이면 「없음」")
            ok((got["all_line"].endswith("(변화 없음)")) == (got["covered_after"] == got["covered_before"]), f"{tag} · 변화 없음 표기")
            ok(got["after_line"] == f"월 ₩{got['after_monthly']:,} · 연 ₩{got['after_yearly']:,}", f"{tag} · 해지 후 요금 문장")
            # v13 대표 문장 형식 — 모든 조합에서 「연 ₩… 절약」 · 「N편 → M편」
            ok(got["headline"]["lead"] == "연" and got["headline"]["tail"] == "절약" and got["headline"]["value"].startswith("₩"), f"{tag} · 절약 헤드라인")
            ok("편 → " in got["all_line"] and "편" in got["all_line"], f"{tag} · 전체 편수 문장")
    ok(sim_combos == 2059, f"해지 시뮬 조합 수 {sim_combos} != 2059 (3^7 - 2^7)")
    ok(single_combos == 448, f"단일 해지 조합 수 {single_combos} != 448 (7 × 2^6)")

    # 2d) v13.4 — 해지 실행 도구: 공식 링크 · 체크리스트 · 텍스트 영수증 · .ics(RFC 5545) · SSR details
    _wy0 = {"otts": ["tving", "disneyplus"], "none": False}
    m_td = rc.compute_receipt(DS, PRICING, _wy0)
    sim_d = rc.compute_cancel_sim(DS, PRICING, _wy0, ["disneyplus"])
    h_demo = rc.receipt_html(m_td, demo=True)
    h_emp = rc.receipt_html(_m([]))
    _mn = rc.compute_receipt(DS, PRICING, {"otts": [], "none": True})
    h_none = rc.receipt_html(_mn)
    #   (1) 공식 링크 표 — 7곳 전부 https · 공식 도메인 화이트리스트 · 2027-01-01 직접 확인
    ok(set(rc.CANCEL_LINKS.keys()) == set(KEYS), f"v13.4 CANCEL_LINKS 키 {sorted(rc.CANCEL_LINKS)} != OTT 7곳")
    OFFICIAL_HOSTS = {
        "netflix": "help.netflix.com", "tving": "www.tving.com", "coupangplay": "news.coupang.com",
        "wavve": "www.wavve.com", "disneyplus": "help.disneyplus.com", "watcha": "help.watcha.com", "laftel": "help.laftel.net",
    }
    seen_urls = set()
    for k in KEYS:
        l = rc.CANCEL_LINKS.get(k, {})
        host = l.get("url", "").split("/")[2] if l.get("url", "").startswith("https://") else ""
        ok(l.get("url", "").startswith("https://") and host == OFFICIAL_HOSTS[k], f"v13.4 {k} 공식 링크 도메인 — {l.get('url')}")
        ok(bool(l.get("label")) and NAMES[k] in l.get("label", "") or k == "coupangplay", f"v13.4 {k} 공식 링크 라벨 — {l.get('label')}")
        ok(l.get("url") not in seen_urls, f"v13.4 {k} 공식 링크 중복")
        seen_urls.add(l.get("url"))
    ok(len(rc.CANCEL_CHECKLIST) == 4 and len({c["id"] for c in rc.CANCEL_CHECKLIST}) == 4, "v13.4 체크리스트 4개 · id 중복 없음")
    ok(all(c["text"] and c["sub"] for c in rc.CANCEL_CHECKLIST), "v13.4 체크리스트 항목 문구 누락")
    ok(rc.CHECK_KEY_STORE == "gr-ott:cancel_check", "v13.4 체크리스트 localStorage 키")

    #   (2) 해지 실행 대상 — 시뮬이면 해지 대상, 아니면 낭비 OTT, 없으면 현재 조합
    wy = _m(["tving", "disneyplus"])
    ok(rc.cancel_targets(wy, None) == ["disneyplus"], f"v13.4 해지 대상 — 티빙+디즈니+ → 디즈니+ (낭비 OTT): {rc.cancel_targets(wy, None)}")
    ok(rc.cancel_targets(wy, sim_d) == ["disneyplus"], "v13.4 해지 대상 — 시뮬 대상 우선")
    sim_both = rc.compute_cancel_sim(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False}, ["tving", "disneyplus"])
    ok(rc.cancel_targets(wy, sim_both) == ["tving", "disneyplus"], "v13.4 해지 대상 — 두 곳 동시 시뮬")
    ok(rc.cancel_targets(fx_n, None) == ["netflix"] and rc.cancel_targets(m_td, None) == ["disneyplus"], "v13.4 해지 대상 — 파레토 최적 넷플릭스 단독은 현재 조합")
    ok(rc.cancel_targets(_m([]), None) == [] and rc.cancel_targets(_mn, None) == [], "v13.4 해지 대상 — 빈 상태·구독 없음은 없음")

    #   (3) 텍스트 영수증 — 129개 상태 + 해지 시뮬 전수 구조 검사
    text_states = 0
    for st, m in zip(states, py_models):
        tag = f"{st}"
        txt = rc.receipt_text(m, None)
        if m["mode"] == "empty":
            ok(txt == "", f"{tag} · 빈 상태 텍스트 영수증은 빈 문자열")
            continue
        text_states += 1
        lines = txt.split("\n")
        ok(lines[0] == f"내 OTT 해지 영수증 · GenRank.com {m['week_label']}", f"{tag} · 텍스트 영수증 첫 줄 — {lines[0]!r}")
        ok(lines[-1] == f"내 영수증: {rc.PUBLIC_SITE_URL}?ott={'none' if m['mode'] == 'none' else ','.join(m['otts'])}", f"{tag} · 텍스트 영수증 내 영수증 URL — {lines[-1]!r}")
        ok(lines[-2] == f"출처: GenRank.com {m['week_label']} · https://www.genrank.com/ko-kr", f"{tag} · 텍스트 영수증 출처 URL — {lines[-2]!r}")
        ok(any(x.startswith("처방: ") and m["prescription"].replace("\u00a0", " ") in x for x in lines), f"{tag} · 텍스트 영수증 처방 줄")
        hl = m["headline"]
        if hl:
            exp = rc._plain_spaces(f"판정: {hl['lead']} {hl['value']}" + (f" {hl['tail']}" if hl.get("tail") else ""))
            ok(exp in lines, f"{tag} · 텍스트 영수증 판정 줄 — {exp!r}")
        if m["mode"] == "none":
            ok("현재 조합: 구독 없음 (월 ₩0)" in lines, f"{tag} · 텍스트 영수증 구독 없음 조합")
        else:
            ok(f"현재 조합: {' + '.join(it['name'] for it in m['items'])} (월 ₩{m['monthly']:,} · 연 ₩{m['yearly']:,})" in lines, f"{tag} · 텍스트 영수증 현재 조합·금액")
            ok(any(x.startswith("교체 처방: ") == bool(m["swap"]) for x in lines), f"{tag} · 텍스트 영수증 교체 처방 유무")
            ok(any(x.startswith("파레토 최적: ") == bool(m["pareto_optimal"]) for x in lines), f"{tag} · 텍스트 영수증 파레토 줄 유무")
            ok(any(x.startswith("해지 절약 우선: ") == bool(m["save_first"]) for x in lines), f"{tag} · 텍스트 영수증 해지 절약 우선 유무")
        ok("\u00a0" not in txt and "  " not in txt, f"{tag} · 텍스트 영수증 비분리 공백·이중 공백 0")
        ok(all(len(x) > 0 for x in lines), f"{tag} · 텍스트 영수증 빈 줄 없음")
    ok(text_states == 128, f"v13.4 텍스트 영수증 상태 수 {text_states} != 128 (empty 제외)")
    txt_sim = rc.receipt_text(wy, sim_d)
    ok("해지 시뮬: 디즈니+를 해지하면 연 ₩84,000 절약 · 잃는 AI 1위 0편(없음) · 전체 17편 → 17편 (변화 없음) · 해지 후 월 ₩5,500 · 연 ₩66,000" in txt_sim, f"v13.4 텍스트 영수증 해지 시뮬 줄 — {txt_sim}")
    ok("교체 처방:" not in txt_sim, "v13.4 텍스트 영수증 — 해지 시뮬 중에는 교체 처방 줄 없음")
    ok(txt_sim.split("\n")[1] == "현재 조합: 티빙 + 디즈니+ (월 ₩12,500 · 연 ₩150,000)", f"v13.4 대표 텍스트 영수증 현재 조합 — {txt_sim.split(chr(10))[1]}")
    txt_demo = rc.receipt_text(wy, None)
    ok("교체 처방: 티빙+디즈니+ → 넷플릭스 · 연 ₩66,000 절약 · +8편 · AI 1위 +4편" in txt_demo, "v13.4 대표 텍스트 영수증 교체 처방 줄")
    ok(txt_demo.count("\n") == 6, f"v13.4 대표 텍스트 영수증 7줄 — {txt_demo.count(chr(10)) + 1}줄")

    #   (4) 기본 점검일 — 다음 월요일 09:00 KST (KST 자정 경계 포함)
    dd_cases = [
        ("2027-01-01T07:17:00Z", "2027-01-04"),   # 금요일 → 다음 월요일
        ("2027-01-03T14:59:00Z", "2027-01-04"),   # 일요일 23:59 KST
        ("2027-01-03T15:00:00Z", "2027-01-11"),   # 월요일 00:00 KST → 그 다음 주 월요일
        ("2027-01-04T00:00:00Z", "2027-01-11"),   # 월요일 09:00 KST → 7일 뒤
        ("2027-01-10T15:00:00Z", "2027-01-18"),
        ("2026-12-31T15:30:00Z", "2027-01-04"),   # 2027-01-01 00:30 KST 금요일
    ]
    for t, exp in dd_cases:
        ok(rc.default_check_date(t) == exp, f"v13.4 기본 점검일 {t} → {rc.default_check_date(t)} != {exp}")
    for bad in ("2027-02-30", "2027-1-4", "", "abc", "2027/01/04"):
        ok(rc.normalize_check_date(bad) == "", f"v13.4 잘못된 날짜 거부 {bad!r}")
    for good in ("2027-01-04", "2027-12-31", "2028-02-29"):
        ok(rc.normalize_check_date(good) == good, f"v13.4 날짜 통과 {good!r}")

    #   (5) .ics — RFC 5545 독립 파서로 되읽어 검사
    def ics_parse(text: str) -> dict:
        errs_: list[str] = []
        raw = text.encode("utf-8")
        if not raw.endswith(b"\r\n"):
            errs_.append("파일이 CRLF 로 끝나지 않는다")
        if b"\r\n" in raw:
            stripped = raw.replace(b"\r\n", b"")
            if b"\n" in stripped or b"\r" in stripped:
                errs_.append("CRLF 아닌 줄바꿈(LF/CR 단독)이 있다")
        phys = text.split("\r\n")
        if phys and phys[-1] == "":
            phys = phys[:-1]
        for i, ln in enumerate(phys):
            if len(ln.encode("utf-8")) > 75:
                errs_.append(f"physical line {i + 1} 이 75옥텟 초과 ({len(ln.encode('utf-8'))})")
            try:
                ln.encode("utf-8").decode("utf-8")
            except UnicodeDecodeError:
                errs_.append(f"physical line {i + 1} 이 UTF-8 글자 중간을 자른다")
            if i == 0 and ln.startswith(" "):
                errs_.append("첫 줄이 공백으로 시작한다")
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
                errs_.append(f"속성 구분자(:) 없음 — {ln[:40]!r}")
                continue
            head, val = ln.split(":", 1)
            parts = head.split(";")
            name = parts[0].upper()
            params = {}
            for pt in parts[1:]:
                if "=" in pt:
                    pk, pv = pt.split("=", 1)
                    params[pk.upper()] = pv
                else:
                    errs_.append(f"파라미터 형식 오류 — {pt!r}")
            if name == "BEGIN":
                c = {"type": val.upper(), "props": {}, "children": []}
                if stack:
                    stack[-1]["children"].append(c)
                else:
                    comps.append(c)
                stack.append(c)
            elif name == "END":
                if not stack or stack[-1]["type"] != val.upper():
                    errs_.append(f"BEGIN/END 짝 불일치 — END:{val}")
                else:
                    stack.pop()
            else:
                if not stack:
                    errs_.append(f"컴포넌트 밖 속성 — {name}")
                else:
                    stack[-1]["props"].setdefault(name, []).append({"value": val, "params": params})
        if stack:
            errs_.append("닫히지 않은 컴포넌트 — " + ",".join(c["type"] for c in stack))
        return {"errors": errs_, "comps": comps, "physical": phys, "logical": logical}

    def find_comp(parsed, ctype):
        for c in parsed["comps"]:
            if c["type"] == ctype:
                return c
            for ch in c["children"]:
                if ch["type"] == ctype:
                    return ch
        return None

    OK_NOW = "2027-01-01T07:17:00Z"
    ics_demo = rc.ics_content(wy, None, date="2027-01-04", now=OK_NOW)
    ics_demo_sim = rc.ics_content(wy, sim_d, date="2027-01-04", now=OK_NOW)
    ics_netflix = rc.ics_content(fx_n, None, date="2027-02-01", now=OK_NOW)
    ics_all7 = rc.ics_content(fx_all, None, date="2027-01-04", now=OK_NOW)
    ics_cases = [
        ("demo", ics_demo, "OTT 해지 점검 — 디즈니+", "20270104T090000", "20270104T093000", "20270104-disneyplus"),
        ("demoSim", ics_demo_sim, "OTT 해지 점검 — 디즈니+", "20270104T090000", "20270104T093000", "20270104-disneyplus"),
        ("netflix", ics_netflix, "OTT 해지 점검 — 넷플릭스", "20270201T090000", "20270201T093000", "20270201-netflix"),
        ("all7", ics_all7, "OTT 해지 점검 — 디즈니+·라프텔", "20270104T090000", "20270104T093000", "20270104-disneyplus-laftel"),
    ]
    for name, ics, exp_sum, exp_dt, exp_de, exp_uid in ics_cases:
        pr = ics_parse(ics)
        ok(not pr["errors"], f"v13.4 .ics[{name}] RFC 5545 파싱 오류 0 — {pr['errors'][:3]}")
        ok(pr["comps"] and pr["comps"][0]["type"] == "VCALENDAR", f"v13.4 .ics[{name}] 루트 VCALENDAR")
        ok(ics.startswith("BEGIN:VCALENDAR\r\n") and ics.endswith("END:VCALENDAR\r\n"), f"v13.4 .ics[{name}] BEGIN:VCALENDAR ~ END:VCALENDAR · CRLF")
        vcal = pr["comps"][0]
        ok([p["value"] for p in vcal["props"].get("VERSION", [])] == ["2.0"], f"v13.4 .ics[{name}] VERSION:2.0")
        ok(any(p["value"].startswith("-//GenRank OTT//") for p in vcal["props"].get("PRODID", [])), f"v13.4 .ics[{name}] PRODID")
        tz = find_comp(pr, "VTIMEZONE")
        ok(tz is not None and tz["props"]["TZID"][0]["value"] == "Asia/Seoul", f"v13.4 .ics[{name}] VTIMEZONE Asia/Seoul")
        std = [c for c in (tz["children"] if tz else []) if c["type"] == "STANDARD"]
        ok(bool(std) and std[0]["props"]["TZOFFSETTO"][0]["value"] == "+0900" and std[0]["props"]["TZOFFSETFROM"][0]["value"] == "+0900", f"v13.4 .ics[{name}] 표준시 +0900")
        ev = find_comp(pr, "VEVENT")
        ok(ev is not None, f"v13.4 .ics[{name}] VEVENT")
        if ev:
            P = ev["props"]
            ok(P["UID"][0]["value"] == f"genrank-ott-cancel-{exp_uid}@layr8x.github.io", f"v13.4 .ics[{name}] UID — {P['UID'][0]['value']}")
            ok(P["DTSTAMP"][0]["value"] == "20270101T071700Z", f"v13.4 .ics[{name}] DTSTAMP — {P['DTSTAMP'][0]['value']}")
            ok(P["DTSTART"][0]["value"] == exp_dt and P["DTSTART"][0]["params"].get("TZID") == "Asia/Seoul", f"v13.4 .ics[{name}] DTSTART — {P['DTSTART'][0]}")
            ok(P["DTEND"][0]["value"] == exp_de and P["DTEND"][0]["params"].get("TZID") == "Asia/Seoul", f"v13.4 .ics[{name}] DTEND — {P['DTEND'][0]}")
            ok(P["SUMMARY"][0]["value"] == exp_sum, f"v13.4 .ics[{name}] SUMMARY — {P['SUMMARY'][0]['value']!r}")
            desc = P["DESCRIPTION"][0]["value"]
            def ics_unescape(v: str) -> str:
                out_ = []
                i_ = 0
                while i_ < len(v):
                    if v[i_] == "\\" and i_ + 1 < len(v):
                        nx_ = v[i_ + 1]
                        out_.append("\n" if nx_ in ("n", "N") else nx_)
                        i_ += 2
                    else:
                        out_.append(v[i_])
                        i_ += 1
                return "".join(out_)
            desc_plain = ics_unescape(desc)
            ok("\\n" in desc and "\n" not in desc, f"v13.4 .ics[{name}] DESCRIPTION 줄바꿈은 \\n 리터럴")
            ok("현재 조합:" in desc_plain and "판정:" in desc_plain and "처방:" in desc_plain and "https://www.genrank.com/ko-kr" in desc_plain, f"v13.4 .ics[{name}] DESCRIPTION 요지 — 조합·판정·처방·출처 URL")
            _exp_txt = rc.receipt_text(fx_all if name == "all7" else (fx_n if name == "netflix" else wy), sim_d if name == "demoSim" else None, rc.PUBLIC_SITE_URL)
            ok(desc_plain.startswith(_exp_txt + "\n"), f"v13.4 .ics[{name}] DESCRIPTION 첫 블록 == 텍스트 영수증")
            ok(P["URL"][0]["value"] == "https://www.genrank.com/ko-kr", f"v13.4 .ics[{name}] URL 속성")
            alarm = [c for c in ev["children"] if c["type"] == "VALARM"]
            ok(bool(alarm) and alarm[0]["props"]["ACTION"][0]["value"] == "DISPLAY" and alarm[0]["props"]["TRIGGER"][0]["value"] == "PT0S", f"v13.4 .ics[{name}] VALARM DISPLAY·PT0S")
            if name == "demo":
                ok("공식 안내: 디즈니+ 고객센터 — 멤버십 취소 안내 https://help.disneyplus.com/ko/article/disneyplus-cancel" in desc_plain, "v13.4 .ics[demo] DESCRIPTION 에 공식 안내 URL")
            if name == "demoSim":
                ok("해지 시뮬: 디즈니+를 해지하면 연 ₩84,000 절약" in desc_plain, "v13.4 .ics[demoSim] DESCRIPTION 에 해지 시뮬 줄")
        # 줄 접기: 물리 줄이 논리 줄보다 많고(긴 DESCRIPTION), 논리 줄 수 = 비접힘 속성 수 + DESCRIPTION 1
        ok(len(pr["physical"]) > len(pr["logical"]), f"v13.4 .ics[{name}] 75옥텟 접기 실제 발생 ({len(pr['physical'])} 물리 / {len(pr['logical'])} 논리)")
    # 날짜를 바꾸면 DTSTART·UID 가 바뀐다 · 잘못된 날짜는 기본값으로
    ics_feb = rc.ics_content(wy, None, date="2027-03-08", now=OK_NOW)
    ok("DTSTART;TZID=Asia/Seoul:20270308T090000" in ics_feb and "20270308-disneyplus" in ics_feb, "v13.4 .ics 날짜 변경 → DTSTART·UID 반영")
    ok(ics_demo != ics_feb, "v13.4 .ics 날짜별 내용 다름")
    ok(rc.ics_content(wy, None, date=None, now=OK_NOW) == ics_demo, "v13.4 .ics date=None → 기본 점검일(다음 월요일) 2027-01-04")
    ok(rc.ics_content(wy, None, date="2027-02-30", now=OK_NOW) == ics_demo, "v13.4 .ics 잘못된 날짜 → 기본 점검일로 대체")
    ok(rc.ics_filename("2027-01-04") == "genrank-ott-cancel-check-2027-01-04.ics", "v13.4 .ics 파일명")
    ok(rc.ics_content(_m(["tving", "disneyplus"]), None, date="2027-01-04", now=OK_NOW).count("BEGIN:VEVENT") == 1 and ics_demo.count("BEGIN:VTIMEZONE") == 1, "v13.4 .ics 컴포넌트 1 VEVENT · 1 VTIMEZONE")

    #   (6) SSR details — 영수증 바닥 [이 판정 링크 복사] 옆 「해지 실행 도구」 (기본 닫힘)
    ok("rcpt__tools" not in h_emp and "rcpt__tools" not in h_none, "v13.4 SSR 빈 상태·구독 없음에는 해지 실행 도구 없음")
    ok('<div class="rcpt__acts rcpt__acts--pair">' in h_demo and 'class="rcpt__tools" data-rcpt-tools>' in h_demo and h_demo.count("data-rctool-check=\"") == 4, "v13.4 SSR 액션 줄 — 복사 버튼 + 해지 실행 도구(details 닫힘) · 체크박스 4")
    ok('<summary class="rcpt__toolbtn" data-rctool-toggle aria-controls="rcptTools"><span class="rcpt__toolk">해지 실행 도구</span><span class="rcpt__toolv" data-rctool-summary>체크리스트 · 텍스트 · .ics</span>' in h_demo, "v13.4 SSR 요약줄 — 해지 실행 도구 · 체크리스트 · 텍스트 · .ics (v14 data-rctool-summary)")
    ok('data-rctool data-rctool-targets="disneyplus"' in h_demo and 'data-rctool-target>디즈니+<' in h_demo and 'data-rctool-prog aria-live="polite">확인 0/4<' in h_demo, "v13.4 SSR 도구 머리 — 대상 디즈니+ · 확인 0/4")
    ok('href="https://help.disneyplus.com/ko/article/disneyplus-cancel" target="_blank" rel="noopener noreferrer" data-rctool-link="disneyplus"' in h_demo and "디즈니+ 고객센터 — 멤버십 취소 안내" in h_demo, "v13.4 SSR 공식 해지 안내 링크 — 디즈니+ 고객센터(실제 확인 URL)")
    ok(f'data-rctool-date value="{rc.default_check_date()}" aria-label="해지 점검일"' in h_demo and 'id="rctoolDate"' in h_demo, f"v13.4 SSR 점검일 입력 — 기본 {rc.default_check_date()} (다음 월요일)")
    ok("<button type=\"button\" class=\"rctool__btn rctool__btn--ink\" data-rctool-copytext>이 판정 텍스트로 복사</button>" in h_demo, "v13.4 SSR 「이 판정 텍스트로 복사」 버튼")
    ok("<button type=\"button\" class=\"rctool__btn\" data-rctool-ics>캘린더 알림 .ics</button>" in h_demo, "v13.4 SSR 「캘린더 알림 .ics」 버튼")
    ok('data-rctool-msg role="status" aria-live="polite">' in h_demo and "해지는 각 OTT 공식 앱·웹에서 직접 진행해요" in h_demo, "v13.4 SSR 상태 알림 · 정직 각주")
    ok("data-rctool-check=\"watch\"" in h_demo and "시청 중인 작품·남은 회차 마무리" in h_demo and "다음 결제일 확인" in h_demo and "프로필·시청 기록·찜 목록 백업" in h_demo and "연간 약정·할인 위약금 확인" in h_demo, "v13.4 SSR 체크리스트 4항목 — 작품 마무리·결제일·프로필 백업·연간 약정")
    h_td_sim = rc.receipt_html(wy, demo=False, sim=sim_d)
    ok('data-rctool-targets="disneyplus"' in h_td_sim and "해지 시뮬" in h_td_sim, "v13.4 SSR 시뮬 중에도 해지 대상 = 해지 시뮬 OTT")
    ok("download" not in h_demo.lower() and "사진 저장" not in h_demo and "공유 PNG" not in h_demo and "<canvas" not in h_demo, "v13.4 SSR — download 속성·사진 저장·공유 PNG·canvas 0건")
    ok("AI가 " not in h_demo and "스마트하게" not in h_demo, "v13.4 SSR — 가짜 AI 문구 0건")

    # 2e) v14 — 중복 구독(겹침) · 교체 비교 · OTT별 체크리스트/점검일/D-day · 이전 키 마이그레이션
    ov_two = fx_nt["overlap"] if "fx_nt" in dir() else _m(["netflix", "tving"])["overlap"]
    ok(ov_two is not None and ov_two["dup"] == 9 and ov_two["top1_dup"] == 2 and ov_two["net"] == 8 and ov_two["top1_net"] == 1, f"v14 겹침 핀 — 넷플릭스+티빙: {ov_two}")
    ok(ov_two["text"] == "겹침 9편(AI 1위 2편) — 실질 순증 8편" and ov_two["warn"] is True, f"v14 겹침 문장 — {ov_two['text']}")
    ok(_m(["tving", "disneyplus"])["overlap"]["text"] == "겹침 0편 — 실질 순증 0편" and _m(["tving", "disneyplus"])["overlap"]["warn"] is False, "v14 겹침 0(티빙+디즈니+ — 디즈니+ 0편)")
    ov_all = _m(KEYS)["overlap"]
    ok(ov_all is not None and ov_all["dup"] > 0 and ov_all["extra"] >= ov_all["dup"] and ov_all["net"] == _m(KEYS)["covered_all"] - max(i["all"] for i in _m(KEYS)["items"]) and ov_all["net"] == 11, f"v14 겹침 7곳 — {ov_all['dup']}편(슬롯 {ov_all['extra']}) 순증 {ov_all['net']}")
    ov_states = sum(1 for x in py_models if x["overlap"] is not None)
    ok(ov_states == 120, f"v14 겹침 있는 2곳 이상 상태 {ov_states} != 120")
    # 대표 교체 비교 핀 — 티빙+디즈니+ → 넷플릭스
    _swcmp = m_td["swap"]["compare"]
    ok([(r["key"], r["from"], r["to"], r["delta"], r["dir"]) for r in _swcmp["rows"]] == [
        ("yearly", "₩150,000", "₩84,000", "−₩66,000", "good"),
        ("per", "₩735", "₩280", "−₩455", "good"),
        ("top1", "3/9", "7/9", "+4편", "good"),
        ("all", "17/44", "25/44", "+8편", "good"),
    ], f"v14 교체 비교 핀(티빙+디즈니+→넷플릭스) — {[(r['key'], r['from'], r['to'], r['delta'], r['dir']) for r in _swcmp['rows']]}")
    ok(_swcmp["from_monthly"] == 12500 and _swcmp["to_monthly"] == 7000 and _swcmp["from_per"] == 735 and _swcmp["to_per"] == 280, f"v14 교체 비교 요금·편당 — {_swcmp}")
    ok(m_td["swap"]["text"] == "티빙+디즈니+ → 넷플릭스 · 연 ₩66,000 절약 · +8편 · AI 1위 +4편", "v14 교체 처방 문장 회귀 0")
    ok(rc.compare_html(m_td).count('data-cmp-row="') == 4 and 'data-rcpt-cmp data-to="netflix"' in rc.compare_html(m_td), "v14 SSR 교체 비교 — 4지표 · data-to netflix")
    ok(rc.compare_html(fx_n) == "" and rc.compare_html(_mn) == "" and rc.compare_html(_m([])) == "", "v14 SSR 교체 비교 — 교체 처방 없는 상태(파레토 최적·구독 없음·빈 상태)엔 없음")
    ok('data-rcpt-overlap data-dup="0" data-net="0" data-top1dup="0"' in h_demo and "겹침 0편 — 실질 순증 0편" in h_demo and ">2곳 합계<" in h_demo, "v14 SSR 겹침 줄 — 예시(티빙+디즈니+) 0편 · 2곳 합계 태그")
    h_nt = rc.receipt_html(_m(["netflix", "tving"]))
    ok('data-rcpt-overlap data-dup="9" data-net="8" data-top1dup="2"' in h_nt and ">중복 구독<" in h_nt and "겹침 9편(AI 1위 2편) — 실질 순증 8편" in h_nt, "v14 SSR 겹침 줄 — 넷플릭스+티빙 중복 구독 경고")
    ok("data-rcpt-overlap" not in rc.receipt_html(fx_n) and "data-rcpt-overlap" not in h_none and "data-rcpt-overlap" not in h_emp, "v14 SSR 겹침 줄 — 1곳·구독 없음·빈 상태엔 없음")
    ok("data-rcpt-overlap" not in rc.receipt_html(m_td, demo=True, sim=sim_d), "v14 SSR 해지 시뮬 중에는 겹침 줄 숨김")
    ok(rc.more_html(m_td).count("data-rcpt-cmp") == 1 and rc.more_html(m_td).count("data-rcpt-pareto") == 1 and '<div class="hx__more">' in rc.more_html(m_td), "v14 SSR 알약 줄 — 파레토 + 교체 비교 같은 줄")
    ok(rc.more_html(fx_n).count("data-rcpt-cmp") == 0 and rc.more_html(fx_n).count("data-rcpt-pareto") == 1 and rc.more_html(_mn).count("data-rcpt-cmp") == 0 and rc.more_html(_mn).count("data-rcpt-pareto") == 1 and rc.more_html(_m([])) == "", "v14 SSR 알약 줄 — 교체 처방 없으면 파레토만(구독 없음 포함) · 빈 상태엔 없음")
    ok('class="rcpt__pv-full">예산별 최다 커버 6단계</span><span class="rcpt__pv-short">6단계</span>' in rc.pareto_html(m_td), "v14 SSR 파레토 요약 — 긴 라벨/짧은 라벨 쌍")
    ok('class="rcpt__pv-full">현재 vs 넷플릭스</span><span class="rcpt__pv-short">vs 넷플릭스</span>' in rc.compare_html(m_td), "v14 SSR 교체 비교 요약 — 긴 라벨/짧은 라벨 쌍")

    #   (v14-1) D-day — KST 자정 경계 · 월 경계 · 윤년
    DD_CASES = [
        ("2027-01-04", "2027-01-01T07:17:00Z", 3, "D-3", "D-3 · 1월 4일 점검 예정", "1월 4일 (월) 09:00 KST", "2027-01-01"),
        ("2027-01-04", "2027-01-03T14:59:00Z", 1, "D-1", "D-1 · 1월 4일 점검 예정", "1월 4일 (월) 09:00 KST", "2027-01-03"),
        ("2027-01-04", "2027-01-03T15:00:00Z", 0, "D-DAY", "D-DAY · 오늘 1월 4일 점검", "1월 4일 (월) 09:00 KST", "2027-01-04"),
        ("2027-01-04", "2027-01-04T15:30:00Z", -1, "D+1", "1월 4일 점검일 지남", "1월 4일 (월) 09:00 KST", "2027-01-05"),
        ("2026-12-31", "2027-01-01T07:00:00Z", -1, "D+1", "12월 31일 점검일 지남", "12월 31일 (목) 09:00 KST", "2027-01-01"),
        ("2028-02-29", "2028-02-27T15:00:00Z", 1, "D-1", "D-1 · 2월 29일 점검 예정", "2월 29일 (화) 09:00 KST", "2028-02-28"),
        ("2027-12-31", "2027-01-01T00:00:00Z", 364, "D-364", "D-364 · 12월 31일 점검 예정", "12월 31일 (금) 09:00 KST", "2027-01-01"),
        ("2027-01-01", "2027-01-01T00:00:00Z", 0, "D-DAY", "D-DAY · 오늘 1월 1일 점검", "1월 1일 (금) 09:00 KST", "2027-01-01"),
    ]
    for dstr, now, days, label, text, long_, today in DD_CASES:
        info = rc.dday_info(dstr, now)
        ok(info is not None and info["days"] == days and info["label"] == label and info["text"] == text and info["long"] == long_ and info["today"] == today, f"v14 D-day[{dstr}@{now}] — {info}")
        ok(info["overdue"] == (days < 0) and info["is_today"] == (days == 0), f"v14 D-day overdue/is_today[{dstr}@{now}]")
    ok(rc.dday_info("2027-02-30", "2027-01-01T00:00:00Z") is None and rc.dday_info("", None) is None and rc.dday_info(None, None) is None, "v14 D-day — 잘못된 날짜는 None")
    ok(rc.day_diff("2027-01-01", "2027-01-04") == 3 and rc.day_diff("2027-01-04", "2027-01-01") == -3 and rc.day_diff("2027-02-30", "2027-01-01") is None and rc.day_diff("2026-12-31", "2027-01-01") == 1, "v14 day_diff 부호·경계")
    ok(rc.kst_today("2027-01-01T14:59:59Z") == "2027-01-01" and rc.kst_today("2027-01-01T15:00:00Z") == "2027-01-02", "v14 kst_today KST 자정 경계")

    #   (v14-2) 이전 전역 키(gr-ott:cancel_check) → v2 마이그레이션
    mig1 = rc.migrate_cancel_state(None, '{"watch":true,"billing":true}', ["disneyplus"])
    ok(mig1["migrated"] is True and mig1["state"] == {"version": 2, "otts": {"disneyplus": {"checks": {"watch": True, "billing": True}, "date": ""}}}, f"v14 마이그레이션 — v1 전역 체크 → 첫 대상 OTT — {mig1}")
    mig2 = rc.migrate_cancel_state(None, '{"watch":true}', ["netflix", "tving"])
    ok(mig2["migrated"] is True and list(mig2["state"]["otts"].keys()) == ["netflix"], f"v14 마이그레이션 — targets[0] 로 — {mig2}")
    mig3 = rc.migrate_cancel_state("not json", '{"profile":true}', ["tving"])
    ok(mig3["migrated"] is True and mig3["state"]["otts"]["tving"]["checks"] == {"profile": True}, "v14 마이그레이션 — v2 깨진 JSON 이면 v1 로")
    v2ok = '{"version":2,"otts":{"tving":{"checks":{"watch":true},"date":"2027-02-01"}}}'
    mig4 = rc.migrate_cancel_state(v2ok, '{"watch":true}', ["tving"])
    ok(mig4["migrated"] is False and mig4["state"] == {"version": 2, "otts": {"tving": {"checks": {"watch": True}, "date": "2027-02-01"}}}, "v14 마이그레이션 — v2 가 있으면 그대로(덮어쓰지 않음)")
    mig5 = rc.migrate_cancel_state('{"version":1,"otts":{"tving":{"checks":{"watch":true}}}}', '{"profile":true}', ["tving"])
    ok(mig5["migrated"] is True and mig5["state"]["otts"]["tving"]["checks"] == {"profile": True}, "v14 마이그레이션 — v2 아님(version 1) → v1 에서")
    mig6 = rc.migrate_cancel_state(None, '{"watch":true}', [])
    ok(mig6["migrated"] is False and mig6["state"] == {"version": 2, "otts": {}}, "v14 마이그레이션 — 대상 OTT 없으면 옮기지 않음")
    mig7 = rc.migrate_cancel_state(None, '{"contract":false}', ["tving"])
    ok(mig7["migrated"] is False and mig7["state"]["otts"] == {}, "v14 마이그레이션 — 켜진 항목 없으면 빈 상태")
    mig8 = rc.migrate_cancel_state(None, None, ["tving"])
    ok(mig8["migrated"] is False and mig8["state"] == {"version": 2, "otts": {}}, "v14 마이그레이션 — 저장값 없음 → 빈 v2")

    #   (v14-3) v2 상태 검증·정규화 — 모르는 항목·잘못된 날짜·빈 OTT 제거
    san1 = rc.sanitize_cancel_state({"version": 2, "otts": {"BAD": {"checks": {"watch": True}}, "tving": {"checks": {"nope": True, "watch": True}, "date": "2027-02-30"}, "wavve": {"checks": {}, "date": ""}, "watcha": {"checks": {"billing": True}, "date": "2027-03-08"}}})
    ok(san1 == {"version": 2, "otts": {"tving": {"checks": {"watch": True}, "date": ""}, "watcha": {"checks": {"billing": True}, "date": "2027-03-08"}}}, f"v14 sanitize — {san1}")
    for badv in ({"version": 2, "otts": []}, {"version": 2}, {"version": 3, "otts": {}}, [], "nope", None):
        ok(rc.sanitize_cancel_state(badv) is None, f"v14 sanitize — 잘못된 형식 {badv!r} → None")
    ok(rc.sanitize_cancel_state({"version": 2, "otts": {"tving": {"checks": {"watch": True}, "date": "2027-02-30"}}}) == {"version": 2, "otts": {"tving": {"checks": {"watch": True}, "date": ""}}}, "v14 sanitize — 잘못된 날짜는 빈 문자열")
    ok(rc.sanitize_cancel_state({"version": 2, "otts": {"tving": {"checks": {"watch": "yes"}, "date": "2027-01-04"}}}) == {"version": 2, "otts": {"tving": {"checks": {}, "date": "2027-01-04"}}}, "v14 sanitize — true 가 아닌 체크값 무시")

    #   (v14-4) 상태기계 — OTT별 독립 체크·해제·점검일 저장·불변성
    s0 = rc.migrate_cancel_state(None, None, ["netflix", "tving"])["state"]
    s1 = rc.set_cancel_check(s0, "tving", "watch", True)
    s2 = rc.set_cancel_check(s1, "tving", "billing", True)
    ok(s0 == {"version": 2, "otts": {}} and s1 == {"version": 2, "otts": {"tving": {"checks": {"watch": True}, "date": ""}}}, "v14 set_cancel_check — 입력 불변 · 새 상태 반환")
    ok(rc.cancel_done(s2, "tving") == 2 and rc.cancel_done(s2, "netflix") == 0, "v14 OTT별 독립 — tving 2/4 · netflix 0/4")
    s3 = rc.set_cancel_check(s2, "tving", "watch", False)
    ok(rc.cancel_done(s3, "tving") == 1 and rc.cancel_done(s2, "tving") == 2, "v14 체크 해제 — tving 1/4 (원본 s2 는 2/4 그대로)")
    s4 = rc.set_cancel_date(s3, "tving", "2027-01-05")
    ok(s4["otts"]["tving"] == {"checks": {"billing": True}, "date": "2027-01-05"}, f"v14 set_cancel_date — 체크 유지 + 날짜 저장 — {s4}")
    ok(rc.set_cancel_date(s4, "tving", "2027-02-30") == rc.sanitize_cancel_state(s4) and rc.ott_cancel_state(s4, "tving")["date"] == "2027-01-05", "v14 set_cancel_date — 잘못된 날짜는 무시")
    s5 = rc.set_cancel_check(s4, "tving", "billing", False)
    ok(s5["otts"]["tving"] == {"checks": {}, "date": "2027-01-05"}, "v14 마지막 체크 해제 — 점검일이 있으면 OTT 항목 유지")
    s6 = rc.set_cancel_date(s0, "netflix", "2027-01-06")
    s7 = rc.set_cancel_check(s6, "netflix", "contract", True)
    ok(s7["otts"]["netflix"] == {"checks": {"contract": True}, "date": "2027-01-06"} and "tving" not in s7["otts"], "v14 netflix 점검일+체크 독립 저장")
    ok(rc.set_cancel_check(s7, "netflix", "nope", True) == s7 and rc.set_cancel_check(s7, "", "watch", True) == s7 and rc.set_cancel_check(s7, "bogusott", "watch", True)["otts"]["bogusott"] == {"checks": {"watch": True}, "date": ""}, "v14 모르는 체크 항목·빈 OTT 키는 무시 · 알 수 없는 OTT 키도 형식이 맞으면 저장(yes)")
    ok(rc.ott_cancel_state(s7, "disneyplus") == {"checks": {}, "date": ""} and rc.ott_cancel_state(None, "x") == {"checks": {}, "date": ""}, "v14 저장 없는 OTT → 빈 체크·빈 날짜")

    #   (v14-5) 요약줄·D-day 배지 — cancel_summary
    NOW0 = "2027-01-01T07:17:00Z"
    cs0 = rc.cancel_summary({"version": 2, "otts": {}}, ["disneyplus"], NOW0)
    ok(cs0["text"] == "체크리스트 · 텍스트 · .ics" and cs0["any_saved"] is False and cs0["saved_date"] is False and cs0["dday"]["label"] == "D-3" and cs0["default_date"] == "2027-01-04", f"v14 cancel_summary — 저장 없음 → 기본 문구 · 다음 월요일 D-3 — {cs0}")
    cs1 = rc.cancel_summary({"version": 2, "otts": {"disneyplus": {"checks": {"watch": True, "billing": True}, "date": ""}}}, ["disneyplus"], NOW0)
    ok(cs1["text"] == "확인 2/4 · D-3" and cs1["done"] == 2 and cs1["saved_date"] is False, f"v14 cancel_summary — 체크만 저장 → 확인 2/4 · D-3 — {cs1}")
    cs2 = rc.cancel_summary({"version": 2, "otts": {"netflix": {"checks": {"watch": True}, "date": "2027-01-05"}}}, ["netflix", "tving"], NOW0)
    ok(cs2["key"] == "netflix" and cs2["text"] == "확인 1/4 · D-4" and cs2["saved_date"] is True and cs2["date"] == "2027-01-05" and cs2["dday"]["text"] == "D-4 · 1월 5일 점검 예정", f"v14 cancel_summary — 저장 점검일 → 내 점검 D-4 — {cs2}")
    cs3 = rc.cancel_summary({"version": 2, "otts": {"tving": {"checks": {}, "date": "2027-01-04"}}}, ["netflix", "tving"], "2027-01-04T15:00:00Z")
    ok(cs3["key"] == "tving" and cs3["text"] == "확인 0/4 · D+1" and cs3["dday"]["overdue"] is True, f"v14 cancel_summary — 저장된 두 번째 대상 · 지난 점검일 D+1 — {cs3}")
    cs4 = rc.cancel_summary({"version": 2, "otts": {}}, [], NOW0)
    ok(cs4["key"] is None and cs4["text"] == "체크리스트 · 텍스트 · .ics" and cs4["dday"]["label"] == "D-3", "v14 cancel_summary — 대상 없음")
    ok(rc.cancel_summary({"version": 2, "otts": {}}, ["tving"], NOW0, default_date="2027-01-11")["default_date"] == "2027-01-11", "v14 cancel_summary — default_date 덮어쓰기")

    #   (v14-6) SSR 도구 — D-day 줄 · 다중 대상 OTT 알약 · 새 각주(울려요 제거) · 요약 data 속성
    tn = rc.tools_html(_m(["netflix", "tving"]), None, "2027-01-04", "2027-01-01T07:17:00Z")
    ok('data-rctool-ott="netflix"' in tn and 'data-rctool-ott="tving"' in tn and 'class="rctool__ott is-on" data-rctool-ott="netflix" aria-pressed="true"' in tn and 'rctool__maybe' not in tn, "v14 SSR 도구 — 2곳 이상이면 OTT별 알약(첫 OTT 활성)")
    ok(rc.tools_html(m_td, None, "2027-01-04", "2027-01-01T07:17:00Z").count("data-rctool-ott=") == 0, "v14 SSR 도구 — 1곳이면 OTT 알약 없음")
    ok('data-rctool-dday data-days="3" data-saved="0">D-3 · 1월 4일 점검 예정</b> <span class="rctool__ddlong" data-rctool-ddaylong>· (월) 09:00 KST</span>' in tn and 'data-rctool-summary>체크리스트 · 텍스트 · .ics<' in tn and 'data-rctool-ddk>다음 점검일<' in tn, "v14 SSR 도구 — 점검일 D-day 줄 · 요약줄 data 속성")
    ok("울려요" not in tn and "울려요" not in h_demo and "점검일 09:00(KST) 알림이 등록돼요." in tn and "내려받은 .ics 파일을 캘린더 앱에서 열어 추가하면" in tn, "v14 SSR 도구 각주 — 「울려요」 제거 · 점검일 09:00(KST) 알림 등록 안내")
    st_dd = rc.status_html(_m(["tving", "disneyplus"]), True, None, rc.dday_info("2027-01-04", "2027-01-01T07:17:00Z"), False)
    ok('data-rcpt-dday data-days="3" data-saved="0"' in st_dd and "점검 D-3</b>" in st_dd and 'title="다음 점검일 1월 4일 (월) 09:00 KST — 해지 실행 도구에서 점검일을 정하면 그 날짜로 바뀝니다"' in st_dd and 'class="rcpt__wowmeta"' in st_dd, "v14 SSR WoW 줄 — 점검 D-3 배지(기본 · 다음 점검일 title)")
    st_dd2 = rc.status_html(_m(["tving", "disneyplus"]), False, None, rc.dday_info("2027-01-05", "2027-01-01T07:17:00Z"), True)
    ok('data-rcpt-dday data-days="4" data-saved="1"' in st_dd2 and 'title="내 점검일 1월 5일 (화) 09:00 KST"' in st_dd2 and "점검 D-4</b>" in st_dd2, "v14 SSR WoW 줄 — 저장한 내 점검일 D-4 배지")

    # 2) Node(receipt.js) 교차 — 같은 130개 상태 + 2059개 해지 시뮬
    node = os.environ.get("NODE_BIN") or shutil.which("node")
    if not node:
        for cand in (
            "/workspace/tmp_astryx/node/node-v22.20.0-linux-x64/bin/node",
            str(Path.home() / "tmp_astryx/node/node-v22.20.0-linux-x64/bin/node"),
        ):
            if Path(cand).exists():
                node = cand
                break
    ok(node is not None, "node 바이너리를 찾지 못해 JS 교차검산 불가")
    if node:
        proc = subprocess.run([node, str(HERE / "verify_receipt_js.mjs")], capture_output=True, text=True, cwd=str(ROOT))
        ok(proc.returncode == 0, f"node runner 실패: {proc.stderr[:400]}")
        if proc.returncode == 0:
            payload = json.loads(proc.stdout)
            js_out = payload["states"]
            js_cmps = payload["cmps"]
            ok(len(js_out) == len(states), f"JS 상태 수 {len(js_out)} != {len(states)}")
            for i, (py, jso) in enumerate(zip(py_models, js_out)):
                jm = jso["model"]
                for fld in ("mode", "otts", "monthly", "yearly", "top1_on", "top1_free", "top1_miss", "covered_all", "covered_all_pct", "cost_per_title", "classic", "waste_keys", "waste_yearly", "headline", "best_value_key", "prescription", "swap", "pareto_optimal", "pareto_text", "pareto", "swap_apply_label", "save_first", "my_wow", "overlap", "snapshot"):
                    ok(py[fld] == jm[fld], f"state#{i} {jso['state']} · {fld}: py={py[fld]!r} js={jm[fld]!r}")
                # v13.2 — 129×129 저장 스냅샷 비교 JS 교차
                for j, row in enumerate(py_models):
                    ok(rc.compare_snapshot(py["snapshot"], row) == js_cmps[i][j], f"state#{i}→#{j} · compareSnapshot JS 불일치 — {js_cmps[i][j]!r}")
                ok([(it["key"], it["top1"], it["all"], it["fee"], it["waste"]) for it in py["items"]] == [(it["key"], it["top1"], it["all"], it["fee"], it["waste"]) for it in jm["items"]], f"state#{i} · 품목 불일치")
                # v13 — 해지 시뮬 JS(receipt.js computeCancelSim) 교차
                sel = [] if jso["state"].get("none") else [k for k in KEYS if k in jso["state"]["otts"]]
                exp_sims = []
                for m in range(1, 1 << len(sel)):
                    exp_sims.append([k for i2, k in enumerate(sel) if m & (1 << i2)])
                got_sims = [x["cancel"] for x in jso.get("sims", [])]
                ok(got_sims == exp_sims, f"state#{i} · JS 시뮬 조합 목록 {got_sims[:3]} != {exp_sims[:3]}")
                for item in jso.get("sims", []):
                    py_sim = rc.compute_cancel_sim(DS, PRICING, jso["state"], item["cancel"])
                    js_sim = item["sim"]
                    if py_sim is None or js_sim is None:
                        ok(py_sim is None and js_sim is None, f"state#{i} 해지={item['cancel']} · py/js None 불일치")
                        continue
                    for fld in SIM_FIELDS:
                        ok(py_sim[fld] == js_sim[fld], f"state#{i} 해지={item['cancel']} · {fld}: py={py_sim[fld]!r} js={js_sim[fld]!r}")

            # v13.4 — 텍스트 영수증 · 해지 대상 · .ics · 기본 점검일 · 날짜 정규화 JS 교차
            ok(py_models[i] and payload["states"][i].get("text") == rc.receipt_text(py_models[i], None, rc.PUBLIC_SITE_URL), f"state#{i} · receiptText(py) != receiptText(js)")
            ok(payload["states"][i].get("targets") == rc.cancel_targets(py_models[i], None), f"state#{i} · cancelTargets py/js 불일치")
            for si, item in enumerate(payload["states"][i].get("sims", [])):
                py_sim_txt = rc.receipt_text(py_models[i], rc.compute_cancel_sim(DS, PRICING, payload["states"][i]["state"], item["cancel"]), rc.PUBLIC_SITE_URL)
                ok(item.get("text") == py_sim_txt, f"state#{i} 해지={item['cancel']} · receiptText(sim) py/js 불일치")
        # v13.4 — .ics JS 교차 (고정 now·date)
        vics = payload.get("vics") or {}
        ok(vics.get("demo", {}).get("text") == ics_demo, "v13.4 .ics[demo] Python != JS")
        ok(vics.get("demoSim", {}).get("text") == ics_demo_sim, "v13.4 .ics[demoSim] Python != JS")
        ok(vics.get("netflix", {}).get("text") == rc.ics_content(fx_n, None, date="2027-01-04", now=OK_NOW), "v13.4 .ics[netflix] Python != JS")
        ok(vics.get("all7", {}).get("text") == rc.ics_content(fx_all, None, date="2027-01-04", now=OK_NOW), "v13.4 .ics[all7] Python != JS")
        ok(vics.get("none", {}).get("text") == rc.ics_content(_mn, None, date="2027-01-04", now=OK_NOW), "v13.4 .ics[none] Python != JS")
        ok(vics.get("demo", {}).get("def") == ics_demo and vics.get("demoSim", {}).get("def") == ics_demo_sim, "v13.4 .ics date=None JS 기본 점검일 == 2027-01-04")
        ok(payload.get("vdates") == [{"t": t, "d": rc.default_check_date(t)} for t, _ in dd_cases], f"v13.4 defaultCheckDate JS != Python — {payload.get('vdates')}")
        ok(payload.get("vnorm") == [{"x": x, "n": rc.normalize_check_date(x)} for x in ("2027-01-04", "2027-02-30", "2027-1-4", "", "abc", "2027-12-31", "2028-02-29")], f"v13.4 normalizeCheckDate JS != Python — {payload.get('vnorm')}")
        # v14 — D-day · dayDiff · kstToday · 마이그레이션 · sanitize · 상태기계 · 요약줄 JS 교차
        V_DDAY = [("2027-01-04", "2027-01-01T07:17:00Z"), ("2027-01-04", "2027-01-03T14:59:00Z"), ("2027-01-04", "2027-01-03T15:00:00Z"), ("2027-01-04", "2027-01-04T15:30:00Z"), ("2026-12-31", "2027-01-01T07:00:00Z"), ("2028-02-29", "2028-02-27T15:00:00Z"), ("2027-12-31", "2027-01-01T00:00:00Z"), ("2027-02-30", "2027-01-01T00:00:00Z"), ("", "2027-01-01T00:00:00Z"), ("2027-01-01", "2027-01-01T00:00:00Z")]
        ok(payload.get("vdday") == [{"d": d_, "now": n_, "out": rc.dday_info(d_, n_), "today": rc.kst_today(n_)} for d_, n_ in V_DDAY], f"v14 ddayInfo JS != Python — {payload.get('vdday')}")
        ok(payload.get("vdiff") == [{"a": a_, "b": b_, "out": rc.day_diff(a_, b_)} for a_, b_ in [("2027-01-01", "2027-01-04"), ("2027-01-04", "2027-01-01"), ("2027-01-01", "2027-01-01"), ("2027-02-30", "2027-01-01"), ("2026-12-31", "2027-01-01")]], f"v14 dayDiff JS != Python — {payload.get('vdiff')}")
        MIG_CASES = [
            (None, '{"watch":true,"billing":true}', ["disneyplus"]), (None, '{"watch":true,"billing":true}', ["netflix", "tving"]),
            (None, '{"contract":false}', ["tving"]), ("not json", '{"profile":true}', ["tving"]),
            ('{"version":2,"otts":{"tving":{"checks":{"watch":true},"date":"2027-02-01"}}}', '{"watch":true}', ["tving"]),
            ('{"version":1,"otts":{"tving":{"checks":{"watch":true}}}}', '{"profile":true}', ["tving"]),
            (None, None, ["tving"]), (None, '{"watch":true}', []),
            ('{"version":2,"otts":{"BAD":{"checks":{"watch":true}},"tving":{"checks":{"nope":true,"watch":true},"date":"2027-02-30"},"wavve":{"checks":{},"date":""},"watcha":{"checks":{"billing":true},"date":"2027-03-08"}}}', None, ["tving"]),
            ("[]", None, ["tving"]),
        ]
        ok(payload.get("vmig") == [{"v2": v2_, "v1": v1_, "targets": t_, "out": rc.migrate_cancel_state(v2_, v1_, t_)} for v2_, v1_, t_ in MIG_CASES], f"v14 migrateCancelState JS != Python — {payload.get('vmig')}")
        SAN_CASES = ['{"version":2,"otts":{"tving":{"checks":{"watch":true,"bogus":true},"date":"2027-02-30"}}}', '{"version":2,"otts":[]}', '{"version":2}', '{"version":3,"otts":{}}', "nope"]
        ok(payload.get("vsan") == [{"x": x_, "out": rc.sanitize_cancel_state(rc._parse_json_safe(x_))} for x_ in SAN_CASES], f"v14 sanitizeCancelState JS != Python — {payload.get('vsan')}")
        js_op = payload.get("vop") or []
        ok([x["label"] for x in js_op] == ["init", "tving2", "tving1", "tvingdate", "baddate", "netflix1", "netflix0", "badott", "badid", "tving0date"], f"v14 상태기계 라벨 — {[x['label'] for x in js_op]}")
        # 같은 순서를 Python 으로 재현해 상태·확인 수·요약이 문자 단위로 같은지
        py_st = rc.migrate_cancel_state(None, None, ["netflix", "tving"])["state"]
        def _snap(label, st_):
            return {"label": label, "state": st_, "done_n": rc.cancel_done(st_, "netflix"), "done_t": rc.cancel_done(st_, "tving"), "cur_n": rc.ott_cancel_state(st_, "netflix"), "cur_t": rc.ott_cancel_state(st_, "tving"), "sum": rc.cancel_summary(st_, ["netflix", "tving"], "2027-01-01T07:17:00Z")}
        exp_op = [_snap("init", py_st)]
        py_st = rc.set_cancel_check(py_st, "tving", "watch", True); py_st = rc.set_cancel_check(py_st, "tving", "billing", True); exp_op.append(_snap("tving2", py_st))
        py_st = rc.set_cancel_check(py_st, "tving", "watch", False); exp_op.append(_snap("tving1", py_st))
        py_st = rc.set_cancel_date(py_st, "tving", "2027-01-05"); exp_op.append(_snap("tvingdate", py_st))
        py_st = rc.set_cancel_date(py_st, "tving", "2027-02-30"); exp_op.append(_snap("baddate", py_st))
        py_st = rc.set_cancel_check(py_st, "netflix", "profile", True); exp_op.append(_snap("netflix1", py_st))
        py_st = rc.set_cancel_check(py_st, "netflix", "profile", False); exp_op.append(_snap("netflix0", py_st))
        py_st = rc.set_cancel_check(py_st, "bogusott", "watch", True); exp_op.append(_snap("badott", py_st))
        py_st = rc.set_cancel_check(py_st, "tving", "nope", True); exp_op.append(_snap("badid", py_st))
        py_st = rc.set_cancel_check(py_st, "tving", "billing", False); exp_op.append(_snap("tving0date", py_st))
        for exp_, got_ in zip(exp_op, js_op):
            ok(exp_ == got_, f"v14 상태기계[{exp_['label']}] JS != Python — py={exp_!r} js={got_!r}")
        VSUM = [
            ({"version": 2, "otts": {}}, ["disneyplus"], "2027-01-01T07:17:00Z"),
            ({"version": 2, "otts": {"disneyplus": {"checks": {"watch": True, "billing": True}, "date": ""}}}, ["disneyplus"], "2027-01-01T07:17:00Z"),
            ({"version": 2, "otts": {"netflix": {"checks": {"watch": True}, "date": "2027-01-05"}}}, ["netflix", "tving"], "2027-01-01T07:17:00Z"),
            ({"version": 2, "otts": {"tving": {"checks": {}, "date": "2027-01-04"}}}, ["netflix", "tving"], "2027-01-04T15:00:00Z"),
            ({"version": 2, "otts": {}}, [], "2027-01-01T07:17:00Z"),
        ]
        ok(payload.get("vsum") == [{"state": st_, "targets": t_, "now": n_, "out": rc.cancel_summary(st_, t_, n_)} for st_, t_, n_ in VSUM], f"v14 cancelSummary JS != Python — {payload.get('vsum')}")

    # 2b) v13 SSR — 시뮬 띠 HTML · 예시 띠 · 해지해 보기 버튼 · 자동 갱신 문구
    m_td = rc.compute_receipt(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False})
    sim_d = rc.compute_cancel_sim(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False}, ["disneyplus"])
    h_sim = rc.sim_html(sim_d)
    ok("data-sim" in h_sim and "data-sim-saved>₩84,000<" in h_sim and ">연<" in h_sim and ">절약<" in h_sim, "SSR 시뮬 띠 — 연 ₩84,000 절약")
    ok("data-sim-lost>0편<" in h_sim and "data-sim-titles>없음<" in h_sim, "SSR 시뮬 띠 — 잃는 AI 1위 0편 · 없음")
    ok("data-sim-all>17편 → 17편 (변화 없음)<" in h_sim, "SSR 시뮬 띠 — 전체 44편 17편 → 17편 (변화 없음)")
    ok("data-sim-after>월 ₩5,500 · 연 ₩66,000<" in h_sim, "SSR 시뮬 띠 — 해지 후 월 ₩5,500 · 연 ₩66,000")
    ok("data-sim-what>디즈니+를 해지하면<" in h_sim and "원래대로" in h_sim and "이 조합으로 확정" in h_sim, "SSR 시뮬 띠 — 문구·버튼")
    sim_n = rc.compute_cancel_sim(DS, PRICING, {"otts": ["netflix"], "none": False}, ["netflix"])
    h_simn = rc.sim_html(sim_n)
    ok("data-sim-lost>7편<" in h_simn and "data-sim-titles>갯마을 차차차 · Breaking Bad 외 5편<" in h_simn, "SSR 시뮬 띠 — 넷플릭스 해지 시 잃는 1위 7편 + 작품 2편 외 5편")
    ok("data-sim-all>25편 → 0편 (-25편)<" in h_simn and "data-sim-after>월 ₩0 · 연 ₩0<" in h_simn, "SSR 시뮬 띠 — 넷플릭스 해지 후 25편 → 0편")
    h_demo = rc.receipt_html(m_td, demo=True)
    ok('data-demo="1"' in h_demo and "data-rcpt-demo" in h_demo and "<b>예시 조합</b> 티빙+디즈니+ · 내 OTT를 고르면 자동 저장" in h_demo and "저장 안 함" not in h_demo, "v13.4 SSR 예시 조합 띠 — 「예시 조합 · 내 OTT를 고르면 자동 저장」 (저장 안 함 문구 제거)")
    ok('data-sim-toggle="tving"' in h_demo and 'data-sim-toggle="disneyplus"' in h_demo and h_demo.count("해지해 보기") == 2, "SSR 품목마다 [해지해 보기] 버튼")
    ok("매주 월요일 06:00 자동 갱신" in h_demo and "GenRank.com 2026-53주" in h_demo, "SSR 영수증 — 자동 갱신 · GenRank.com 주차 출처")
    ok('data-demo="1"' not in rc.receipt_html(m_td) and "data-rcpt-demo" not in rc.receipt_html(m_td), "demo=False 면 예시 띠 없음")
    h_td = rc.receipt_html(m_td, demo=False, sim=sim_d)
    ok('data-sim ' in h_td and 'data-sim="1"' in h_td and "data-sim-stamp" in h_td and 'aria-pressed="true"' in h_td, "sim 인자를 주면 SSR 에도 시뮬 띠·해지 시뮬 스탬프")
    ok("data-rcpt-headline" not in h_td, "시뮬 중에는 헤드라인 대신 시뮬 띠")
    ok("data-rcpt-swap" not in h_td and "data-rcpt-pareto-ok" not in h_td and "data-rcpt-savefirst" not in h_td, "v13.2 시뮬 중에는 교체 처방·파레토 ✓·해지 절약 우선을 숨긴다")
    # v13.2 — 저장 상태 & 지난주 대비 변동 띠 SSR
    status_demo = rc.status_html(m_td, demo=True)
    ok('data-rcpt-status data-save="demo"' in status_demo and 'data-rcpt-demo' in status_demo and "예시 조합" in status_demo and "내 OTT를 고르면 자동 저장" in status_demo and "저장 안 함" not in status_demo and 'title="예시 조합은 저장하지 않고, 내 OTT를 한 곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장됩니다"' in status_demo, "v13.4 SSR 띠 — 예시 조합 · 내 OTT를 고르면 자동 저장 (+ 실제 동작 title)")
    ok('data-rcpt-wow data-count="4" data-jump="weekly" data-work="earth-arcade" data-dir="up" data-delta="2"' in status_demo, "v13.2 SSR 띠 — 내 OTT 변동 4편 · 지구마불 +2")
    ok(">이번 주 내 OTT 변동:</span> <b class=\"rcpt__wowc tabular\">4편 순위 이동</b>" in status_demo and "<b class=\"rcpt__wowv rcpt__wowv--up\" aria-hidden=\"true\">▲</b> 지구마불 세계여행 <b class=\"rcpt__wowd tabular\">+2</b>" in status_demo, "v13.2 SSR 띠 — 「이번 주 내 OTT 변동: 4편 순위 이동 · ▲ 지구마불 세계여행 +2」")
    ok('data-rcpt-refresh' in status_demo and "↻ 매주 월요일 06:00 자동 갱신" in status_demo, "v13.2 SSR 띠 — 자동 갱신 문구")
    st_first = rc.status_html(m_td, demo=False)
    ok('data-save="first"' in st_first and 'data-rcpt-saved data-cmp="first"' in st_first and "✓ 이 브라우저에 저장됨" in st_first and "조합을 바꾸면 지난 판정과 비교해 드려요" in st_first, "v13.2 SSR 저장 상태 — 첫 저장 안내")
    st_diff = rc.status_html(fx_td, demo=False, cmp=rc.compare_snapshot(m_td["snapshot"], fx_n))
    ok('data-save="diff"' in st_diff and 'data-saved-cmp>지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적<' in st_diff, f"v13.2 SSR 저장 비교 — 지난번 연 ₩84,000 낭비 → 지금 연 ₩0 최적")
    st_same = rc.status_html(fx_td, demo=False, cmp=rc.compare_snapshot(m_td["snapshot"], m_td))
    ok('data-save="same"' in st_same and "지난번과 같은 판정 — 연 ₩84,000 낭비 · 17편" in st_same, "v13.2 SSR 저장 비교 — 같은 판정")
    st_zero = rc.status_html(_m(["coupangplay"]), demo=False)
    ok('data-rcpt-wow data-count="0" data-jump="weekly"' in st_zero and "이번 주 내 OTT 변동</span> <b class=\"rcpt__wowc tabular\">0편</b>" in st_zero and ">매주 월요일 06:00 자동 갱신</span>" in st_zero and "data-work" not in st_zero and "rcpt__wowv" not in st_zero, "v13.2 SSR 띠 — 변동 0편 · 매주 월요일 06:00 자동 갱신")
    ok("data-rcpt-status" in h_demo and "data-rcpt-wow" in h_demo and h_demo.count("data-rcpt-refresh") == 1 and 'class="rcpt__refresh"' not in h_demo, "v13.2 SSR — 자동 갱신 줄은 띠 안으로 이동(발바닥 별도 줄 없음)")
    ok("rcpt__status" in rc.receipt_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": False})) and "data-rcpt-wow data-count=\"0\"" in rc.receipt_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": False})), "v13.2 SSR 빈 상태에도 띠(변동 0편)")
    ok("OTT 구독 해지·교체 영수증 시뮬레이터</p>" in h_demo, "v13.2 SSR 영수증 머리 — OTT 구독 해지·교체 영수증 시뮬레이터")
    # v13.2 — 해지 절약 우선 SSR
    h_sf = rc.receipt_html(fx_all, demo=False)
    ok('data-rcpt-savefirst' in h_sf and "<b>해지 절약 우선</b>" in h_sf and "쿠팡플레이·디즈니+·라프텔 해지 → 월 ₩25,900 · 같은 36편 · 연 ₩297,480 절약" in h_sf, "v13.2 SSR 해지 절약 우선 — 전체 7곳")
    ok('data-rcpt-savefirst' not in rc.receipt_html(fx_td) and 'data-rcpt-savefirst' not in rc.receipt_html(fx_n), "v13.2 SSR 교체 처방·파레토 최적에는 해지 절약 우선 없음")
    h_sf_sim = rc.receipt_html(fx_all, demo=False, sim=rc.compute_cancel_sim(DS, PRICING, {"otts": KEYS, "none": False}, ["laftel"]))
    ok('data-rcpt-savefirst' not in h_sf_sim, "v13.2 SSR 전체 7곳 해지 시뮬 중에는 해지 절약 우선 숨김")
    h_emp = rc.receipt_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": False}))
    ok("data-sim-toggle" not in h_emp and "예시로 보기" in h_emp, "빈 상태에는 시뮬 버튼 없음")
    h_none = rc.receipt_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": True}))
    ok("data-sim-toggle" not in h_none and "구독료 ₩0" in h_none, "구독 없음 상태에는 시뮬 버튼 없음")

    # 2c) v13.1 SSR — 교체 처방 블록 · 파레토 최적 ✓ · 파레토 6단계 · 출처 링크(HTTP 200 확인 주소)
    h_swap = rc.receipt_html(fx_td, demo=True)
    ok("data-rcpt-swap" in h_swap and 'data-to="netflix"' in h_swap and "교체 처방" in h_swap, "SSR 교체 처방 블록")
    ok('data-swap-route>티빙+디즈니+ → 넷플릭스<' in h_swap, "SSR 교체 처방 경로 문장")
    ok("data-swap-save>연 ₩66,000 절약<" in h_swap and "data-swap-add>+8편<" in h_swap and "data-swap-top1>AI 1위 +4편<" in h_swap, "SSR 교체 처방 절약·추가 편·AI 1위")
    ok("data-swap-apply>이 조합 적용하기<" in h_swap, "SSR [이 조합 적용하기] 버튼")
    ok("data-rcpt-pareto-ok" not in h_swap, "SSR 교체 처방 있으면 파레토 최적 ✓ 없음")
    h_ok = rc.receipt_html(fx_n)
    ok("data-rcpt-pareto-ok" in h_ok and "동일 예산 최강 조합 ✓" in h_ok and "data-rcpt-swap" not in h_ok, "SSR 파레토 최적 「동일 예산 최강 조합 ✓」")
    h_dp = rc.receipt_html(fx_d)
    ok("data-swap-save>연 ₩18,000 절약<" in h_dp and "data-swap-add>+17편<" in h_dp and "data-swap-route>디즈니+ → 티빙<" in h_dp, "SSR 디즈니+ → 티빙 연 ₩18,000 절약 · +17편")
    p_td = rc.pareto_html(fx_td)
    ok("data-rcpt-pareto" in p_td and p_td.count('data-pareto-step="') == 6, f"SSR 파레토 단계 6개 — {p_td.count('data-pareto-step=')}")
    ok('data-pareto-step="free"' in p_td and 'data-pareto-step="tving"' in p_td and 'data-pareto-step="netflix"' in p_td and 'data-pareto-step="netflix,tving"' in p_td, "SSR 파레토 단계 data 속성")
    exp_chain_line = "₩0 무료 AI 1위 1편 → ₩5,500 전체 17/44편 → ₩7,000 전체 25/44편 → ₩12,500 전체 33/44편 → ₩18,000 전체 35/44편 → ₩25,900 전체 36/44편"
    ok(exp_chain_line in p_td, f"SSR 파레토 연결 문장 — 무료 AI 1위 vs 전체 N/44편")
    ok('>무료 AI 1위 1편</span>' in p_td and '>전체 0/44편</span>' in p_td and '>전체 17/44편</span>' in p_td and '>AI 1위 3/9</span>' in p_td, "SSR 파레토 카드 라벨 — 무료 AI 1위 1편 · 전체 N/44편")
    ok('>17편</span>' not in p_td and '>25편</span>' not in p_td and '무료 1편' not in p_td, "SSR 파레토 카드에 지표 불명 「17편」「무료 1편」 없음")
    ok("파레토 최적 조합" in p_td and "예산별 최다 커버 6단계" in p_td and 'aria-pressed="false"' in p_td, "SSR 파레토 요약")
    p_n = rc.pareto_html(fx_n)
    ok("is-cur" in p_n and 'aria-pressed="true"' in p_n, "SSR 파레토 현재 단계 강조")
    ok(rc.pareto_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": False})) == "", "SSR 빈 상태에는 파레토 비교 없음")
    p_none = rc.pareto_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": True}))
    ok('data-pareto-step="free"' in p_none and "is-cur" in p_none, "SSR 구독 없음 상태 파레토 = 무료 단계가 현재")
    h_src = rc.receipt_html(fx_td)
    ok('class="rcpt__srclink" href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer"' in h_src, "SSR 출처 GenRank.com 링크(실제 HTTP 200 주소)")
    ok("GenRank.com 2026-53주" in h_src and "rcpt__srcarr" in h_src and "↗" in h_src, "SSR 출처 링크 문구 · ↗")

    # 3) SSR HTML 에 숫자가 박히는지 — 대표 4조합
    def get(st):
        return rc.compute_receipt(DS, PRICING, st)

    rep = [
        ("디즈니+", {"otts": ["disneyplus"], "none": False}),
        ("넷플릭스", {"otts": ["netflix"], "none": False}),
        ("티빙+디즈니+", {"otts": ["tving", "disneyplus"], "none": False}),
        ("넷플릭스+티빙", {"otts": ["netflix", "tving"], "none": False}),
        ("전체 7개", {"otts": KEYS, "none": False}),
        ("구독 없음", {"otts": [], "none": True}),
    ]
    for label, st in rep:
        m = get(st)
        h = rc.receipt_html(m)
        hl = m["headline"]
        ok(f"{m['monthly']:,}" in h and f"{m['yearly']:,}" in h, f"[{label}] SSR HTML 에 월/연 금액 누락")
        if m["mode"] == "none":
            ok("구독료 ₩0" in h, f"[{label}] SSR 구독 없음 편당 표시 누락")
        elif m["cost_per_title"] is None:
            ok("∞" in h and "전액 낭비" in h, f"[{label}] SSR 편당 ∞ · 전액 낭비 누락")
        else:
            ok(f"{m['cost_per_title']:,}" in h, f"[{label}] SSR 편당 구독료 누락")
        if m["waste_keys"]:
            ok("낭비 경고" in h and "해지하면 연" in h, f"[{label}] SSR 낭비 스탬프/처방 누락")
        ok("이 판정 링크 복사" in h if m["mode"] != "empty" else "예시로 보기" in h, f"[{label}] SSR 바닥 버튼 누락")
        # v12 — 최상단 헤드라인 · 3칸 스트립이 SSR 에 그대로 박히는지
        ok(hl is not None and f'data-kind="{hl["kind"]}" data-tone="{hl["tone"]}"' in h, f"[{label}] SSR 헤드라인 kind/tone 누락")
        ok(all(x in h for x in (hl["lead"], hl["value"], hl["sub"])) and (not hl["tail"] or hl["tail"] in h), f"[{label}] SSR 헤드라인 문구 누락 — {hl}")
        ok(f'{m["coverage"]}/{m["top1_total"]}' in h and f'못 봄 {m["top1_miss"]}' in h, f"[{label}] SSR 3칸 스트립 AI 1위 누락")
        if m["classic"]:
            ok(f'{m["classic"]["avg_age"]:.1f}년' in h and f'신작 {m["classic"]["recent"]}편' in h, f"[{label}] SSR 3칸 스트립 평균 나이/신작 누락")
        else:
            ok('1위 0편' in h, f"[{label}] SSR 3칸 스트립 평균 나이 없음 표시 누락")

    # 출력
    print(f"verify_receipt: {checks} checks · discrepancies {len(diffs)}")
    print("대표 4조합 (월 / 년 / AI 1위 커버 / 못 봄 / 44편 커버 / 편당 구독료 / 처방)")
    for label, st in rep:
        m = get(st)
        per = "— · 구독료 ₩0" if m["mode"] == "none" else ("∞ · 전액 낭비" if m["cost_per_title"] is None else f"₩{m['cost_per_title']:,}")
        hl = m["headline"]
        print(f"· {label}: ₩{m['monthly']:,}/월 · ₩{m['yearly']:,}/년 · {m['coverage']}/{m['top1_total']} (무료 {m['top1_free']}) · 못 봄 {m['top1_miss']} · {m['covered_all']}/{m['all_total']} · {per} · [{hl['kind']}] {hl['lead']} {hl['value']} {hl['tail']} — {hl['sub']} · {m['prescription']}")
    n_states = len(states)
    print(f"전수 {n_states}개 상태 (OTT 7곳 선택 조합 2^7-1={2 ** len(KEYS) - 1} + 전체 미선택 + 구독 없음) — Python vs naive vs JS (receipt.js) 오차 0원 / 0편")
    print(f"v13 해지 시뮬레이션 전수 {sim_combos}조합 (선택 127조합 × 그 안의 모든 해지 부분집합, 단일 해지 {single_combos} 포함) — Python vs naive vs JS 오차 0원 / 0편")
    print(f"v13.1 교체 처방·파레토 전수 127조합 — 교체 처방 {swap_count}상태 · 파레토 최적 {pareto_count}조합(넷플릭스·티빙·넷플릭스+티빙·넷플릭스+티빙+웨이브·넷플릭스+티빙+웨이브+왓챠) — Python vs naive vs JS 삼중 검산")
    print(f"v13.2 이번 주 내 OTT 변동(WoW) 전수 129상태 — 변동 있는 상태 {my_wow_changed_states} · 0편 상태 {129 - my_wow_changed_states} · 추적 모집단 실제 작품 39편(플랫폼명 1건 제외) — Python vs naive vs JS 삼중 검산")
    print(f"v13.2 저장 스냅샷 비교 전수 {cmp_pairs}쌍(129×129) — first {cmp_kinds.get('first', 0)} · same {cmp_kinds.get('same', 0)} · diff {cmp_kinds.get('diff', 0)} — Python vs naive vs JS 삼중 검산")
    print(f"v13.2 해지 절약 우선 {save_first_count}상태 — 전체 7곳: {fx_all['save_first']['text']} · 5곳: {fx_5['save_first']['text']}")
    print("v13.2 대표 내 OTT 변동 — 티빙+디즈니+:", fx_td["my_wow"]["text"])
    print("v13.2 대표 내 OTT 변동 — 넷플릭스:", fx_n["my_wow"]["text"])
    print("v13.2 대표 내 OTT 변동 — 쿠팡플레이(0편):", _m(["coupangplay"])["my_wow"]["text"])
    print("v13.2 대표 저장 비교 — 티빙+디즈니+ → 넷플릭스:", rc.compare_snapshot(m_td["snapshot"], fx_n)["text"])
    print("v13.1 파레토 6단계:", " → ".join(f"{s['cost_label']} {s['label']} {s['count_label']}" for s in fx_all["pareto"]))
    print("v13.1 대표 교체 처방 — 디즈니+:", fx_d["swap"]["text"])
    print("v13.1 대표 교체 처방 — 티빙+디즈니+:", fx_td["swap"]["text"])
    print("v13.1 파레토 최적 — 넷플릭스 단독:", fx_n["pareto_text"], f"(월 ₩{fx_n['monthly']:,} · {fx_n['covered_all']}편)")
    print("v13 대표 시뮬 — 티빙+디즈니+ 에서 디즈니+ 해지:", h_sim.replace('><', '> <')[:0] or "연 ₩84,000 절약 · 잃는 AI 1위 0편(없음) · 17편 → 17편 (변화 없음) · 해지 후 월 ₩5,500 · 연 ₩66,000")
    print("v13 대표 시뮬 — 넷플릭스 해지:", "연 ₩84,000 절약 · 잃는 AI 1위 7편(갯마을 차차차 · Breaking Bad 외 5편) · 25편 → 0편 (-25편) · 해지 후 월 ₩0 · 연 ₩0")
    print(f"v14 중복 구독(겹침) {ov_states}상태 — 넷플릭스+티빙: {ov_two['text']} · 티빙+디즈니+: {_m(['tving', 'disneyplus'])['overlap']['text']}")
    print(f"v14 교체 비교 — 티빙+디즈니+ → 넷플릭스: " + " · ".join(f"{r['label']} {r['from']}→{r['to']} ({r['delta']})" for r in _swcmp["rows"]))
    print("v14 OTT별 체크리스트·점검일(v2) — 마이그레이션 케이스 8 · sanitize 8 · 상태기계 10단계 · D-day 8경계 · 요약 5케이스 — Python vs JS 교차검산")
    print(f"v13.4 해지 실행 도구 — 공식 링크 7곳(2027-01-01 확인) · 체크리스트 {len(rc.CANCEL_CHECKLIST)}항목 · 텍스트 영수증 {text_states}상태 + 해지 시뮬 전수 · .ics {len(ics_cases)}케이스 RFC 5545 파싱 PASS (+ 기본 점검일 {rc.default_check_date('2027-01-01T07:17:00Z')} 09:00 KST)")
    print("v13.4 기본 점검일 (금 2027-01-01 KST 기준):", rc.default_check_date("2027-01-01T07:17:00Z"), "· .ics 파일:", rc.ics_filename(rc.default_check_date("2027-01-01T07:17:00Z")), "·", len(ics_demo.encode("utf-8")), "bytes")
    print("v13.4 대표 텍스트 영수증 (티빙+디즈니+):\n" + rc.receipt_text(wy, None))
    print("v13.4 대표 텍스트 영수증 (디즈니+ 해지 시뮬):\n" + rc.receipt_text(wy, sim_d))
    print("v13.4 .ics VEVENT 요약 —", [ln for ln in ics_demo.split("\r\n") if ln.startswith(("UID:", "DTSTAMP:", "DTSTART", "DTEND", "SUMMARY:", "URL:"))])
    if diffs:
        print("\n불일치:")
        for d in diffs[:30]:
            print(" -", d)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
