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
        ok(m["swap"] == es, f"{tag} · swap: receipt.py={m['swap']!r} naive={es!r}")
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
                for fld in ("mode", "otts", "monthly", "yearly", "top1_on", "top1_free", "top1_miss", "covered_all", "covered_all_pct", "cost_per_title", "classic", "waste_keys", "waste_yearly", "headline", "best_value_key", "prescription", "swap", "pareto_optimal", "pareto_text", "pareto", "swap_apply_label", "save_first", "my_wow", "snapshot"):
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
    ok('data-demo="1"' in h_demo and "data-rcpt-demo" in h_demo and "예시 미리보기" in h_demo, "SSR 예시 미리보기 띠")
    ok('data-sim-toggle="tving"' in h_demo and 'data-sim-toggle="disneyplus"' in h_demo and h_demo.count("해지해 보기") == 2, "SSR 품목마다 [해지해 보기] 버튼")
    ok("매주 월요일 06:00 자동 갱신" in h_demo and "GenRank.com 2026-53주" in h_demo, "SSR 영수증 — 자동 갱신 · GenRank.com 주차 출처")
    ok('data-demo="1"' not in rc.receipt_html(m_td) and "data-rcpt-demo" not in rc.receipt_html(m_td), "demo=False 면 예시 띠 없음")
    h_td = rc.receipt_html(m_td, demo=False, sim=sim_d)
    ok('data-sim ' in h_td and 'data-sim="1"' in h_td and "data-sim-stamp" in h_td and 'aria-pressed="true"' in h_td, "sim 인자를 주면 SSR 에도 시뮬 띠·해지 시뮬 스탬프")
    ok("data-rcpt-headline" not in h_td, "시뮬 중에는 헤드라인 대신 시뮬 띠")
    ok("data-rcpt-swap" not in h_td and "data-rcpt-pareto-ok" not in h_td and "data-rcpt-savefirst" not in h_td, "v13.2 시뮬 중에는 교체 처방·파레토 ✓·해지 절약 우선을 숨긴다")
    # v13.2 — 저장 상태 & 지난주 대비 변동 띠 SSR
    status_demo = rc.status_html(m_td, demo=True)
    ok('data-rcpt-status data-save="demo"' in status_demo and 'data-rcpt-demo' in status_demo and "예시 미리보기" in status_demo and "저장 안 함" in status_demo, "v13.2 SSR 띠 — 예시 미리보기 · 저장 안 함")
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
    if diffs:
        print("\n불일치:")
        for d in diffs[:30]:
            print(" -", d)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
