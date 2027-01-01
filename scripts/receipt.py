#!/usr/bin/env python3
"""v11 — 「이달의 OTT 판정 영수증 · 손해 계산기」 순수 계산 + SSR 렌더.

web/src/receipt.js 와 같은 규칙·같은 반올림을 쓰고, scripts/verify_receipt.py 가
독립 재계산과 JS(receipt.js) 교차 검산으로 둘이 같은지 확인한다.

입력은 data/dataset.json(변경 0) + web/src/ott_pricing.json(요금·출처·확인일).
"""
from __future__ import annotations

import html
import json
import math
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRICING_PATH = ROOT / "web/src/ott_pricing.json"
PRICING = json.loads(PRICING_PATH.read_text(encoding="utf-8"))


def pct1(n: int, d: int) -> float:
    """logic.js pct1 과 같은 반올림: 소수 첫째 자리, floor(x+0.5)."""
    if not d:
        return 0.0
    return math.floor((n * 1000) / d + 0.5) / 10


def r1(x: float) -> float:
    return math.floor(x * 10 + 0.5) / 10


def fmt_pct(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else f"{float(v):.1f}"


def won(n: int) -> str:
    return f"₩{int(n):,}"


def topic(name: str) -> str:
    """받침에 맞춘 주제 조사(은/는). '+'로 끝나면 '는'."""
    s = str(name or "")
    if not s:
        return "는"
    c = ord(s[-1])
    if 0xAC00 <= c <= 0xD7A3:
        return "은" if (c - 0xAC00) % 28 else "는"
    return "는"


def eul(name: str) -> str:
    """목적격 조사 을/를 — 받침 있으면 을, 없거나 '+' 등이면 를."""
    s = str(name or "")
    if not s:
        return "를"
    c = ord(s[-1])
    if 0xAC00 <= c <= 0xD7A3:
        return "을" if (c - 0xAC00) % 28 else "를"
    return "를"


def _free(w: dict) -> bool:
    if w.get("yt_free"):
        return True
    return any(o.get("kind") in ("free", "ads") for o in (w.get("offers") or []))


SWAP_APPLY_LABEL = "이 조합 적용하기"
GENRANK_SOURCE_URL = "https://www.genrank.com/ko-kr"  # 2027-01-01 브라우저 확인 HTTP 200 (GenRank.com 한국어 지수 홈)
SAVE_FIRST_LABEL = "해지 절약 우선"
REFRESH_LABEL = "매주 월요일 06:00 자동 갱신"
# v17.1 R4 — 다음 자동 갱신(weekly_refresh.yml cron "0 21 * * 0" UTC = 월요일 06:00 KST) 라벨 · 워크플로 링크
REFRESH_WORKFLOW_URL = "https://github.com/layr8x/genrank-ott/blob/main/.github/workflows/weekly_refresh.yml"


def next_refresh_label(now=None) -> str:
    """v17.1 R4 — 다음 자동 갱신 라벨. web/src/receipt.js nextRefreshLabel 과 같은 규칙. 예: 「1월 4일(월) 06:00 KST」"""
    u = _as_utc(now)
    add = (6 - u.weekday()) % 7  # 다음 일요일(UTC)
    target = (u + timedelta(days=add)).replace(hour=21, minute=0, second=0, microsecond=0)
    if target <= u:
        target += timedelta(days=7)
    kst = target + timedelta(hours=9)  # KST = UTC+9 → 월요일 06:00
    wd = _WEEK_KO[kst.weekday()]
    return f"{kst.month}월 {kst.day}일({wd}) {kst.hour:02d}:00 KST"


def next_refresh_html(now=None) -> str:
    return (
        f'<p class="rcpt__next" data-next-refresh>다음 자동 갱신: <b>{_e(next_refresh_label(now))}</b> · '
        f'<a class="rcpt__nextlink" href="{REFRESH_WORKFLOW_URL}" target="_blank" rel="noopener noreferrer">weekly_refresh.yml</a></p>'
    )

# v13.2 — viral.PLATFORM_TITLES 와 같은 집합. GenRank 원본이 OTT 서비스 이름을 작품 엔티티로 잡은 경우를 WoW 에서 제외한다.
PLATFORM_TITLES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")
_WOW_CACHE: dict = {}


def wow_items(dataset: dict) -> list[dict]:
    """v13.2 — viral.py 의 WoW 모집단과 같은 규칙: previous_rank 가 있는 분야 1~5위 가운데 실제 작품만(플랫폼명 제외).
    data/dataset.json 은 읽기만 한다."""
    key = id(dataset)
    cached = _WOW_CACHE.get(key)
    if cached is not None:
        return cached
    by_id = {w["id"]: w for w in dataset["works"]}
    items = []
    for ci, c in enumerate(dataset["categories"]):
        for ti, t in enumerate(c["top"]):
            prev = t.get("previous_rank")
            if prev is None:
                continue
            w = by_id.get(t["work"])
            if not w:
                continue
            if str(w.get("title") or "").strip() in PLATFORM_TITLES:
                continue
            items.append({
                "id": w["id"], "title": w["title"], "cat": c["label"],
                "prev": int(prev), "rank": int(t["rank"]), "delta": int(prev) - int(t["rank"]),
                "url": w.get("genrank_url") or c["genrank_url"], "caturl": c["genrank_url"],
                "ci": ci, "ti": ti, "otts": list(w.get("ott_keys") or []),
            })
    _WOW_CACHE[key] = items
    return items


def compute_my_wow(dataset: dict, st: dict) -> dict:
    """v13.2 — 「이번 주 내 OTT 변동」: 현재 선택한 OTT 에서 볼 수 있는 작품 중 지난주 대비 순위가 바뀐 것만 센다.
    모든 값은 data/dataset.json 실측(categories[].top[].previous_rank)에서만 나온다. web/src/receipt.js computeMyWow 와 같은 규칙·문장."""
    none = bool(st.get("none"))
    keys = [o["key"] for o in dataset["otts"]]
    raw = list(st.get("otts") or [])
    sel = [] if none else [k for k in keys if k in raw]
    selset = set(sel)
    mine = [x for x in wow_items(dataset) if selset and (set(x["otts"]) & selset)]
    changed = [x for x in mine if x["delta"] != 0]
    ups = sorted([x for x in changed if x["delta"] > 0], key=lambda x: (-x["delta"], x["rank"], x["ci"], x["ti"]))
    downs = sorted([x for x in changed if x["delta"] < 0], key=lambda x: (x["delta"], x["rank"], x["ci"], x["ti"]))
    lead = None
    direction = None
    if ups or downs:
        cands = []
        if ups:
            cands.append((0, ups[0]))
        if downs:
            cands.append((1, downs[0]))
        cands.sort(key=lambda p: (-abs(p[1]["delta"]), p[0], p[1]["rank"], p[1]["ci"], p[1]["ti"]))
        direction = "up" if cands[0][0] == 0 else "down"
        d = cands[0][1]
        lead = {k: d[k] for k in ("id", "title", "cat", "prev", "rank", "delta", "url")}
    count = len(changed)
    if lead:
        arrow = "▲" if direction == "up" else "▼"
        signed = f"+{lead['delta']}" if lead["delta"] > 0 else str(lead["delta"])
        move = f"{arrow} {lead['title']} {signed}"
        label = f"{count}편 순위 이동"
        text = f"이번 주 내 OTT 변동: {label} · {move}"
    else:
        move = ""
        label = "0편"
        text = f"이번 주 내 OTT 변동 0편 · {REFRESH_LABEL}"
    return {
        "count": count, "tracked": len(mine), "lead": lead, "dir": direction,
        "move": move, "label": label, "text": text, "refresh": REFRESH_LABEL, "empty": count == 0,
    }


def verdict_core(m: dict) -> str:
    """v13.2 — 영수증 판정 한 줄 요약(저장 스냅샷 비교용). 실측 값에서만 만든다."""
    if m["mode"] == "empty":
        return "아직 선택 없음"
    if m["mode"] == "none":
        return f"연 {won(0)} · 무료 {m['top1_free']}편"
    if m["waste_yearly"] > 0:
        return f"연 {won(m['waste_yearly'])} 낭비"
    return f"연 {won(0)} 최적"


def snapshot_of(m: dict) -> dict:
    """v13.2 — localStorage gr-ott:last_receipt 에 남기는 직전 판정 스냅샷(월 요금·연 낭비액·커버 수·요약)."""
    return {
        "otts": list(m["otts"]), "none": bool(m["none"]),
        "monthly": m["monthly"], "waste_yearly": m["waste_yearly"], "covered": m["covered_all"],
        "core": verdict_core(m),
    }


def compare_snapshot(prev, m: dict) -> dict:
    """v13.2 — 직전 저장 스냅샷(prev)과 지금 영수증(m)을 1줄로 비교. prev 가 없거나 깨졌으면 첫 저장 안내."""
    cur = snapshot_of(m)
    ok_prev = isinstance(prev, dict) and all(k in prev for k in ("monthly", "waste_yearly", "covered", "core"))
    if not ok_prev:
        detail = "조합을 바꾸면 지난 판정과 비교해 드려요"
        return {"kind": "first", "detail": detail, "text": f"이 브라우저에 저장됨 · {detail}"}
    same = (
        int(prev["monthly"]) == cur["monthly"] and int(prev["waste_yearly"]) == cur["waste_yearly"]
        and int(prev["covered"]) == cur["covered"] and str(prev["core"]) == cur["core"]
    )
    if same:
        extra = f" · {cur['covered']}편" if m["mode"] == "selected" else ""
        detail = f"지난번과 같은 판정 — {cur['core']}{extra}"
        return {"kind": "same", "detail": detail, "text": f"이 브라우저에 저장됨 · {detail}"}
    if str(prev["core"]) == cur["core"]:
        detail = f"지난번 {prev['core']} (커버 {int(prev['covered'])}편) → 지금 {cur['covered']}편"
    else:
        detail = f"지난번 {prev['core']} → 지금 {cur['core']}"
    return {"kind": "diff", "detail": detail, "text": f"이 브라우저에 저장됨 · {detail}"}


# v13.1 — 127조합(2^7-1) 실측 표. dataset·pricing 은 읽기만 하며, 같은 객체면 한 번만 계산한다.
_COMBO_CACHE: dict = {}


def combo_table(dataset: dict, pricing: dict) -> list[dict]:
    key = (id(dataset), id(pricing))
    cached = _COMBO_CACHE.get(key)
    if cached is not None:
        return cached
    works = dataset["works"]
    by_id = {w["id"]: w for w in works}
    top1 = [by_id[i] for i in dataset["top1_ids"] if i in by_id]
    keys = [o["key"] for o in dataset["otts"]]
    p_otts = pricing["otts"]
    w_sets = [set(w.get("ott_keys") or []) for w in works]
    t_sets = [set(w.get("ott_keys") or []) for w in top1]
    rows = []
    for mask in range(1, 1 << len(keys)):
        sel = [keys[i] for i in range(len(keys)) if mask & (1 << i)]
        s = set(sel)
        rows.append({
            "keys": sel,
            "mask": mask,
            "cost": sum(int(p_otts[k]["price"]) for k in sel),
            "covered": sum(1 for ws in w_sets if ws & s),
            "top1": sum(1 for ts in t_sets if ts & s),
        })
    _COMBO_CACHE[key] = rows
    return rows


def _free_step(top1_free_all: int, all_total: int, current: bool) -> dict:
    """v13.2 — 파레토 첫 단계(₩0). 지표 혼동 방지: 이 칸의 편수는 「무료 AI 1위 N편」이고 전체 커버는 0/44편이다."""
    return {
        "keys": [], "free": True, "label": "무료", "cost": 0, "cost_label": won(0),
        "covered_all": 0, "top1": top1_free_all, "count_label": f"무료 AI 1위 {top1_free_all}편",
        "meta": f"전체 0/{all_total}편", "current": current,
    }


def compute_swap(model: dict, rows: list[dict], names: dict, keys: list[str], top1_free_all: int, top1_total: int, all_total: int) -> tuple[dict | None, bool, list[dict], dict | None]:
    """v13.1 — 127조합 안에서 「더 싸거나 같은 비용으로 더 많이(> N)」 또는 「같은 이상 커버(>= N)하면서 더 싼(< C)」
    대체 조합을 찾아 최고 효율 1개(연 절약액 → 추가 커버 → 1위 커버 → 적은 OTT 수 → 낮은 요금 → 키 순서)를 고른다.
    후보가 없으면 파레토 최적(pareto_optimal=True). 파레토 대표 단계(무료 + 예산별 최다 커버)도 함께 만든다.
    v13.2 — 교체 후보 없이 단순 해지만이 답인 상태(예: 전체 7곳)에는 「해지 절약 우선」 요약(save_first)을 만든다."""
    mode = model["mode"]
    swap = None
    pareto_optimal = False
    save_first = None
    pareto: list[dict] = []
    if mode != "selected":
        if mode == "none":
            pareto = [_free_step(top1_free_all, all_total, True)]
            for st in _pareto_frontier(rows, names, keys, top1_total, all_total):
                st["current"] = False
                pareto.append(st)
        return swap, pareto_optimal, pareto, save_first

    C = model["monthly"]
    N = model["covered_all"]
    cur = set(model["otts"])
    dominated = False
    all_cands = []
    for r in rows:
        ks = set(r["keys"])
        if ks == cur:
            continue
        if not ((r["cost"] <= C and r["covered"] > N) or (r["covered"] >= N and r["cost"] < C)):
            continue
        dominated = True
        # 교체 처방 = 현재 조합의 부분집합(단순 해지)을 뺀 「바꿀 OTT」 후보만
        if ks <= cur:
            continue
        add = r["covered"] - N
        add_top1 = r["top1"] - model["top1_on"]
        save = (C - r["cost"]) * 12
        idx = tuple(keys.index(k) for k in r["keys"])
        score = (-save, -add, -r["top1"], len(r["keys"]), r["cost"], idx)
        all_cands.append((score, r, add_top1))
    pareto_optimal = not dominated
    safe = [c for c in all_cands if c[2] >= 0]
    cands = safe if safe else all_cands
    if cands:
        cands.sort(key=lambda x: x[0])
        r = cands[0][1]
        from_names = [names.get(k, k) for k in model["otts"]]
        to_names = [names.get(k, k) for k in r["keys"]]
        from_joined = "+".join(from_names)
        to_joined = "+".join(to_names)
        save_monthly = C - r["cost"]
        save_yearly = save_monthly * 12
        add_covered = r["covered"] - N
        add_top1 = r["top1"] - model["top1_on"]
        save_text = f"연 {won(save_yearly)} 절약" if save_yearly > 0 else "요금 그대로"
        add_text = f"+{add_covered}편" if add_covered > 0 else f"같은 {N}편"
        if add_top1 > 0:
            top1_text = f"AI 1위 +{add_top1}편"
        elif add_top1 < 0:
            top1_text = f"AI 1위 {add_top1}편"
        else:
            top1_text = ""
        route = f"{from_joined} → {to_joined}"
        text = " · ".join([p for p in (route, save_text, add_text, top1_text) if p])
        swap = {
            "from_keys": list(model["otts"]), "from_names": from_names, "from_joined": from_joined,
            "to_keys": list(r["keys"]), "to_names": to_names, "to_joined": to_joined,
            "to_cost": r["cost"], "to_yearly": r["cost"] * 12,
            "to_covered_all": r["covered"], "to_top1": r["top1"],
            "save_monthly": save_monthly, "save_yearly": save_yearly,
            "add_covered": add_covered, "add_top1": add_top1,
            "route": route, "save_text": save_text, "add_text": add_text, "top1_text": top1_text, "text": text,
            "compare": swap_compare(model, r, save_yearly, add_covered, add_top1),
        }

    # v13.2 — 교체 처방도 파레토 최적도 아닌 상태 = 단순 해지(부분집합)만이 절약책. 가장 많이 아끼는 부분집합 1개를 요약한다.
    if swap is None and not pareto_optimal:
        sub_cands = []
        for r in rows:
            ks = set(r["keys"])
            if not (ks < cur):
                continue
            if not ((r["cost"] <= C and r["covered"] > N) or (r["covered"] >= N and r["cost"] < C)):
                continue
            add = r["covered"] - N
            add_top1 = r["top1"] - model["top1_on"]
            save = (C - r["cost"]) * 12
            idx = tuple(keys.index(k) for k in r["keys"])
            score = (-save, -add, -r["top1"], len(r["keys"]), r["cost"], idx)
            sub_cands.append((score, r, add_top1))
        safe_sub = [c for c in sub_cands if c[2] >= 0]
        pool = safe_sub if safe_sub else sub_cands
        if pool:
            pool.sort(key=lambda x: x[0])
            r, add_top1 = pool[0][1], pool[0][2]
            keep = set(r["keys"])
            drop_keys = [k for k in model["otts"] if k not in keep]
            drop_names = [names.get(k, k) for k in drop_keys]
            save_monthly = C - r["cost"]
            save_yearly = save_monthly * 12
            add_covered = r["covered"] - N
            save_text = f"연 {won(save_yearly)} 절약" if save_yearly > 0 else "요금 그대로"
            add_text = f"+{add_covered}편" if add_covered > 0 else f"같은 {N}편"
            if add_top1 > 0:
                top1_text = f" · AI 1위 +{add_top1}편"
            elif add_top1 < 0:
                top1_text = f" · AI 1위 {add_top1}편"
            else:
                top1_text = ""
            text = f"{'·'.join(drop_names)} 해지 → 월 {won(r['cost'])} · {add_text} · {save_text}{top1_text}"
            save_first = {
                "drop_keys": drop_keys, "drop_names": drop_names, "keep_keys": list(r["keys"]),
                "after_cost": r["cost"], "after_yearly": r["cost"] * 12,
                "covered_before": N, "covered_after": r["covered"], "add_covered": add_covered,
                "save_monthly": save_monthly, "save_yearly": save_yearly, "add_top1": add_top1,
                "text": text, "label": SAVE_FIRST_LABEL,
            }

    pareto = [_free_step(top1_free_all, all_total, False)]
    for st in _pareto_frontier(rows, names, keys, top1_total, all_total):
        st["current"] = set(st["keys"]) == cur
        pareto.append(st)
    return swap, pareto_optimal, pareto, save_first


def _pareto_frontier(rows: list[dict], names: dict, keys: list[str], top1_total: int, all_total: int) -> list[dict]:
    """예산(월 요금)별 최다 커버 대표 단계 — 요금 오름차순에서 커버 편수가 처음 늘어나는 조합만 남긴다.
    v13.2 — 편수 라벨은 「전체 N/44편」으로 명시(무료 단계의 「무료 AI 1위 N편」과 섞이지 않게)."""
    best_at: dict[int, dict] = {}
    for r in rows:
        c = r["cost"]
        idx = tuple(keys.index(k) for k in r["keys"])
        cand = (r["covered"], r["top1"], -len(r["keys"]), idx)
        cur = best_at.get(c)
        if cur is None or cand > cur[0]:
            best_at[c] = (cand, r)
    out = []
    best = -1
    for c in sorted(best_at):
        r = best_at[c][1]
        if r["covered"] > best:
            best = r["covered"]
            out.append({
                "keys": list(r["keys"]), "free": False, "label": "+".join(names.get(k, k) for k in r["keys"]),
                "cost": c, "cost_label": won(c), "covered_all": r["covered"], "top1": r["top1"],
                "count_label": f"전체 {r['covered']}/{all_total}편", "meta": f"AI 1위 {r['top1']}/{top1_total}",
                "current": False,
            })
    return out


def swap_compare(model: dict, r: dict, save_yearly: int, add_covered: int, add_top1: int) -> dict:
    """v14 — 「교체 비교」: 현재 조합 vs 교체 조합 4지표 (연 비용 · 편당 가격 · AI 1위 · 전체 편수).
    web/src/receipt.js swapCompare 와 같은 문장·같은 부호."""
    from_per = int(model["monthly"] / model["covered_all"] + 0.5) if model["covered_all"] > 0 else None
    to_per = int(r["cost"] / r["covered"] + 0.5) if r["covered"] > 0 else None

    def signed_won(d: int) -> str:
        if d > 0:
            return f"−{won(d)}"
        if d < 0:
            return f"+{won(-d)}"
        return "변화 없음"

    if from_per is None or to_per is None:
        per_delta, per_dir = "—", "same"
    elif to_per < from_per:
        per_delta, per_dir = f"−{won(from_per - to_per)}", "good"
    elif to_per > from_per:
        per_delta, per_dir = f"+{won(to_per - from_per)}", "bad"
    else:
        per_delta, per_dir = "변화 없음", "same"

    def cnt(d: int) -> str:
        if d > 0:
            return f"+{d}편"
        if d < 0:
            return f"{d}편"
        return "변화 없음"

    rows = [
        {"key": "yearly", "label": "연 비용", "from": won(model["yearly"]), "to": won(r["cost"] * 12), "delta": signed_won(save_yearly), "dir": "good" if save_yearly > 0 else ("bad" if save_yearly < 0 else "same")},
        {"key": "per", "label": "편당 가격", "from": "—" if from_per is None else won(from_per), "to": "—" if to_per is None else won(to_per), "delta": per_delta, "dir": per_dir},
        {"key": "top1", "label": "AI 1위", "from": f'{model["top1_on"]}/{model["top1_total"]}', "to": f'{r["top1"]}/{model["top1_total"]}', "delta": cnt(add_top1), "dir": "good" if add_top1 > 0 else ("bad" if add_top1 < 0 else "same")},
        {"key": "all", "label": "전체 편수", "from": f'{model["covered_all"]}/{model["all_total"]}', "to": f'{r["covered"]}/{model["all_total"]}', "delta": cnt(add_covered), "dir": "good" if add_covered > 0 else ("bad" if add_covered < 0 else "same")},
    ]
    return {"rows": rows, "from_per": from_per, "to_per": to_per, "from_monthly": model["monthly"], "to_monthly": r["cost"]}


def compute_overlap(dataset: dict, sel: list[str], items: list[dict], covered_all: int, top1_on: int) -> dict | None:
    """v14 — 중복 구독(겹침) 계산. web/src/receipt.js computeOverlap 과 같은 규칙·같은 문장.
    dup = 고른 OTT 중 2곳 이상에서 볼 수 있는 작품 수(distinct) · net = 합집합 − 가장 넓은 단일 OTT."""
    if not sel or len(sel) < 2:
        return None
    selset = set(sel)
    by_id = {w["id"]: w for w in dataset["works"]}
    top1 = [by_id[i] for i in dataset["top1_ids"] if i in by_id]

    def on_n(w: dict) -> int:
        return sum(1 for k in (w.get("ott_keys") or []) if k in selset)

    dup = sum(1 for w in dataset["works"] if on_n(w) >= 2)
    top1_dup = sum(1 for w in top1 if on_n(w) >= 2)
    slots = sum(it["all"] for it in items)
    top1_slots = sum(it["top1"] for it in items)
    single_max = max(it["all"] for it in items)
    top1_single_max = max(it["top1"] for it in items)
    net = covered_all - single_max
    top1_net = top1_on - top1_single_max
    joined = "+".join(it["name"] for it in items)
    text = f"겹침 {dup}편(AI 1위 {top1_dup}편) — 실질 순증 {net}편" if dup > 0 else f"겹침 0편 — 실질 순증 {net}편"
    title = f"{joined} 합집합 {covered_all}편 = 개별 {slots}편 − 중복 슬롯 {slots - covered_all}편 · 가장 넓은 단일 OTT {single_max}편보다 새로 보는 {net}편"
    return {
        "n": len(sel), "joined": joined, "slots": slots, "union": covered_all, "dup": dup, "extra": slots - covered_all,
        "top1_slots": top1_slots, "top1_union": top1_on, "top1_dup": top1_dup, "single_max": single_max, "top1_single_max": top1_single_max,
        "net": net, "top1_net": top1_net, "warn": dup > 0, "text": text, "title": title,
    }


def compute_receipt(dataset: dict, pricing: dict, st: dict) -> dict:
    """st = {'otts': [...], 'none': bool}. dataset·pricing 은 읽기만 한다."""
    works = dataset["works"]
    by_id = {w["id"]: w for w in works}
    top1 = [by_id[i] for i in dataset["top1_ids"] if i in by_id]
    keys = [o["key"] for o in dataset["otts"]]
    names = {p["key"]: p["name"] for p in dataset["providers"]}
    meta = dataset["meta"]
    ref_year = int(str(meta.get("week_start") or meta.get("edition_date") or "2026")[:4])
    none = bool(st.get("none"))
    raw = list(st.get("otts") or [])
    sel = [] if none else [k for k in keys if k in raw]
    mode = "none" if none else ("selected" if sel else "empty")
    p_otts = pricing["otts"]

    items = []
    for k in sel:
        info = p_otts[k]
        t = sum(1 for w in top1 if k in (w.get("ott_keys") or []))
        a = sum(1 for w in works if k in (w.get("ott_keys") or []))
        items.append({
            "key": k,
            "name": names.get(k, k),
            "plan": info["plan"],
            "fee": int(info["price"]),
            "yearly": int(info["price"]) * 12,
            "top1": t,
            "all": a,
            "all_pct": pct1(a, len(works)),
            "waste": t == 0,
        })

    monthly = sum(it["fee"] for it in items)
    yearly = monthly * 12

    on_ids = {w["id"] for w in top1 if any(k in (w.get("ott_keys") or []) for k in sel)}
    on_works = [w for w in top1 if w["id"] in on_ids]
    top1_on = len(on_works)
    top1_free = sum(1 for w in top1 if w["id"] not in on_ids and _free(w))
    top1_miss = len(top1) - top1_on - top1_free

    covered_all = sum(1 for w in works if any(k in (w.get("ott_keys") or []) for k in sel))
    covered_all_pct = pct1(covered_all, len(works))
    cost_per_title = int(monthly / covered_all + 0.5) if (mode == "selected" and covered_all > 0) else None

    classic = None
    if mode == "selected" and on_works:
        years = [w["year"] for w in on_works if isinstance(w.get("year"), int)]
        if years:
            avg_year = sum(years) / len(years)
            classic = {
                "n": len(on_works),
                "avg_year": r1(avg_year),
                "avg_age": r1(ref_year - avg_year),
                "recent": sum(1 for y in years if y >= 2020),
            }

    waste_items = [it for it in items if it["waste"]]
    waste_keys = [it["key"] for it in waste_items]
    waste_yearly = sum(it["yearly"] for it in waste_items)

    # v12 — 영수증 최상단 압도적 헤드라인(위계 역전). 모든 값은 위 실측 계산에서만 나온다.
    headline = None
    if mode == "none":
        headline = {
            "kind": "none", "tone": "ink",
            "lead": "월", "value": won(0), "tail": f"· 무료 {top1_free}편",
            "sub": "구독 없이 유튜브 무료작만 시청",
        }
    elif mode == "selected" and waste_items:
        if covered_all == 0:
            headline = {
                "kind": "full_waste", "tone": "danger",
                "lead": "연", "value": won(waste_yearly), "tail": "전액 낭비",
                "sub": f"볼 수 있는 {len(works)}편 = 0편 · AI 추천 0편 OTT {len(waste_items)}곳",
            }
        else:
            headline = {
                "kind": "partial_waste", "tone": "danger",
                "lead": "연", "value": won(waste_yearly), "tail": "낭비",
                "sub": f"AI 추천 0편 OTT {len(waste_items)}곳 해지 가능",
            }
    elif mode == "selected":
        headline = {
            "kind": "value", "tone": "ink",
            "lead": "편당", "value": won(cost_per_title), "tail": "",
            "sub": f"월 {won(monthly)}으로 전체 {len(works)}편 중 {covered_all}편({fmt_pct(covered_all_pct)}%) 커버",
        }

    best_value_key = None
    prescription = ""
    if mode == "empty":
        prescription = ""
    elif mode == "none":
        cnt = {k: sum(1 for w in top1 if k in (w.get("ott_keys") or [])) for k in keys}
        best_k = sorted(keys, key=lambda k: (-cnt[k], keys.index(k)))[0]
        prescription = (
            f"구독 없음\u00A0— 유튜브 무료 {top1_free}편 · 못 봄 {top1_miss}편, "
            f"{names.get(best_k, best_k)} 하나면 {cnt[best_k]}편이 열려요"
        )
    elif waste_items:
        last_name = waste_items[-1]["name"]
        joined = "·".join(it["name"] for it in waste_items)
        prescription = f"{joined}{topic(last_name)} AI\u00A0추천\u00A00편\u00A0— 해지하면 연 {won(waste_yearly)} 절약"
    else:
        best = sorted(items, key=lambda it: (it["fee"] / it["all"], -it["top1"], it["fee"], keys.index(it["key"])))[0]
        best_value_key = best["key"]
        prescription = (
            f"{best['name']} 하나만으로 전체 {len(works)}편 중 {best['all']}편"
            f"({fmt_pct(best['all_pct'])}%) 커버 · 가장 가성비 좋음"
        )

    result = {
        "mode": mode,
        "none": none,
        "otts": sel,
        "week_label": meta.get("week_label") or "",
        "ref_year": ref_year,
        "top1_total": len(top1),
        "all_total": len(works),
        "items": items,
        "monthly": monthly,
        "yearly": yearly,
        "top1_on": top1_on,
        "top1_free": top1_free,
        "top1_miss": top1_miss,
        "coverage": top1_on,
        "covered_all": covered_all,
        "covered_all_pct": covered_all_pct,
        "cost_per_title": cost_per_title,
        "classic": classic,
        "waste_keys": waste_keys,
        "waste_yearly": waste_yearly,
        "headline": headline,
        "best_value_key": best_value_key,
        "prescription": prescription,
        "checked_at": pricing.get("checked_at", ""),
        "basis": pricing.get("basis", ""),
        "footnote": pricing.get("footnote", ""),
    }
    # v13.1 — 127조합 교체 처방 · 파레토 최적 조합
    top1_free_all = sum(1 for w in top1 if _free(w))
    swap, pareto_optimal, pareto, save_first = compute_swap(result, combo_table(dataset, pricing), names, keys, top1_free_all, len(top1), len(works))
    result["swap"] = swap
    result["pareto_optimal"] = pareto_optimal
    result["pareto_text"] = "동일 예산 최강 조합" if pareto_optimal else ""
    result["pareto"] = pareto
    result["swap_apply_label"] = SWAP_APPLY_LABEL
    result["save_first"] = save_first
    # v13.2 — 이번 주 내 OTT 변동(WoW 실측) · 저장 스냅샷
    result["my_wow"] = compute_my_wow(dataset, st)
    # v14 — 중복 구독(겹침) 경고: 2곳 이상 고른 상태에서만
    result["overlap"] = compute_overlap(dataset, sel, items, covered_all, top1_on)
    result["snapshot"] = snapshot_of(result)
    return result


def compute_cancel_sim(dataset: dict, pricing: dict, st: dict, cancel_keys) -> dict | None:
    """v13 — 원클릭 해지 시뮬레이션(실제 선택 st 는 그대로). web/src/receipt.js computeCancelSim 과 같은 규칙·문장."""
    base = compute_receipt(dataset, pricing, st)
    if base["mode"] != "selected":
        return None
    keys = [o["key"] for o in dataset["otts"]]
    raw = list(cancel_keys or [])
    cancel = [k for k in keys if k in base["otts"] and k in raw]
    if not cancel:
        return None
    kept = [k for k in base["otts"] if k not in cancel]
    works = dataset["works"]
    by_id = {w["id"]: w for w in works}
    top1 = [by_id[i] for i in dataset["top1_ids"] if i in by_id]
    names = {p["key"]: p["name"] for p in dataset["providers"]}
    fee = {it["key"]: it["fee"] for it in base["items"]}

    def on(sel):
        return {w["id"] for w in top1 if any(k in (w.get("ott_keys") or []) for k in sel)}

    before_ids, after_ids = on(base["otts"]), on(kept)
    lost = [w for w in top1 if w["id"] in before_ids and w["id"] not in after_ids]
    covered_after = sum(1 for w in works if any(k in (w.get("ott_keys") or []) for k in kept))
    saved_monthly = sum(fee[k] for k in cancel)
    saved_yearly = saved_monthly * 12
    after_monthly = base["monthly"] - saved_monthly
    after_yearly = after_monthly * 12
    cancel_names = [names.get(k, k) for k in cancel]
    joined = "·".join(cancel_names)
    if lost:
        lost_line = " · ".join(w["title"] for w in lost[:2]) + (f" 외 {len(lost) - 2}편" if len(lost) > 2 else "")
    else:
        lost_line = "없음"
    if covered_after == base["covered_all"]:
        all_line = f'{base["covered_all"]}편 → {covered_after}편 (변화 없음)'
    else:
        all_line = f'{base["covered_all"]}편 → {covered_after}편 (-{base["covered_all"] - covered_after}편)'
    return {
        "cancel": cancel,
        "cancel_names": cancel_names,
        "cancel_joined": joined,
        "what": f"{joined}{eul(cancel_names[-1])} 해지하면",
        "kept": kept,
        "saved_monthly": saved_monthly,
        "saved_yearly": saved_yearly,
        "lost_top1": len(lost),
        "lost_titles": [w["title"] for w in lost],
        "lost_line": lost_line,
        "covered_before": base["covered_all"],
        "covered_after": covered_after,
        "all_total": base["all_total"],
        "all_line": all_line,
        "after_monthly": after_monthly,
        "after_yearly": after_yearly,
        "after_line": f"월 {won(after_monthly)} · 연 {won(after_yearly)}",
        "top1_on_before": base["top1_on"],
        "top1_on_after": len(after_ids),
        "after_mode": "selected" if kept else "empty",
        "headline": {"lead": "연", "value": won(saved_yearly), "tail": "절약"},
    }


# ─────────────────────────────────────────────────────────────
# SSR — web/src/HomeApp.jsx 의 Receipt 컴포넌트와 같은 DOM·클래스
# ─────────────────────────────────────────────────────────────
def _e(s) -> str:
    return html.escape(str(s), quote=True)


def _hero_html(m: dict) -> str:
    """v12 — 최상단 압도적 헤드라인. 낭비면 빨간 잉크, 가성비면 짙은 잉크."""
    h = m.get("headline")
    if not h:
        return ""
    tail = f'<span class="rcpt__htail">{_e(h["tail"])}</span>' if h.get("tail") else ""
    return (
        f'<div class="rcpt__hero" data-rcpt-headline data-kind="{_e(h["kind"])}" data-tone="{_e(h["tone"])}">'
        f'<p class="rcpt__hl"><span class="rcpt__hlead">{_e(h["lead"])}</span>'
        f'<b class="rcpt__hval tabular">{_e(h["value"])}</b>{tail}</p>'
        f'<p class="rcpt__hsub">{_e(h["sub"])}</p>'
        '</div>'
    )


def _strip_html(m: dict) -> str:
    """v12 — 영수증 안쪽 가로 3칸 충격 요약: AI 1위 · 편당 가격 · 1위 평균 나이."""
    cov = f'{m["coverage"]}/{m["top1_total"]}'
    cov_sub = f'못 봄 {m["top1_miss"]}'
    if m["mode"] == "none":
        per = "—"
        per_sub = "구독료 ₩0"
        per_cls = ""
    elif m["cost_per_title"] is None:
        per = "∞"
        per_sub = "전액 낭비"
        per_cls = " rcpt__cv--inf"
    else:
        per = won(m["cost_per_title"])
        per_sub = "/편"
        per_cls = ""
    if m["classic"]:
        c = m["classic"]
        age = f'{c["avg_age"]:.1f}년'
        age_sub = f'신작 {c["recent"]}편'
    else:
        age = "—"
        age_sub = "1위 0편"
    return (
        '<div class="rcpt__strip">'
        f'<div class="rcpt__cell" data-rcpt-metric="coverage"><span class="rcpt__cl">AI 1위</span>'
        f'<b class="rcpt__cv tabular">{cov}</b><small class="rcpt__cs">{cov_sub}</small></div>'
        f'<div class="rcpt__cell" data-rcpt-metric="per-title"><span class="rcpt__cl">편당 가격</span>'
        f'<b class="rcpt__cv{per_cls} tabular">{per}</b><small class="rcpt__cs">{per_sub}</small></div>'
        f'<div class="rcpt__cell" data-rcpt-metric="classic"><span class="rcpt__cl">1위 평균 나이</span>'
        f'<b class="rcpt__cv tabular">{age}</b><small class="rcpt__cs">{age_sub}</small></div>'
        '</div>'
    )


SIM_RESET_LABEL = "원래대로"
SIM_APPLY_LABEL = "이 조합으로 확정"
SIM_TOGGLE_LABEL = "해지해 보기"


def sim_html(sim: dict) -> str:
    """v13 — 해지 시뮬레이션 결과 강조 띠 SSR. web/src/HomeApp.jsx 의 SimBand 와 같은 DOM·문장."""
    h = sim["headline"]
    cancels = set(sim["cancel"])
    return (
        f'<div class="rcpt__sim" data-sim data-saved="{sim["saved_yearly"]}" data-lost="{sim["lost_top1"]}" role="status" aria-live="polite">'
        '<p class="rcpt__simk"><span class="rcpt__simtag">해지 시뮬</span>'
        f'<span data-sim-what>{_e(sim["what"])}</span></p>'
        '<p class="rcpt__hl rcpt__simhl"><span class="rcpt__hlead">' + _e(h["lead"]) + '</span>'
        f'<b class="rcpt__hval tabular" data-sim-saved>{_e(h["value"])}</b>'
        f'<span class="rcpt__htail">{_e(h["tail"])}</span></p>'
        '<dl class="rcpt__simdl">'
        '<div class="rcpt__simrow"><dt>잃는 AI 1위</dt>'
        f'<dd><b data-sim-lost>{sim["lost_top1"]}편</b> <span data-sim-titles>{_e(sim["lost_line"])}</span></dd></div>'
        f'<div class="rcpt__simrow"><dt>전체 {sim["all_total"]}편</dt><dd data-sim-all>{_e(sim["all_line"])}</dd></div>'
        f'<div class="rcpt__simrow"><dt>해지 후 요금</dt><dd data-sim-after>{_e(sim["after_line"])}</dd></div>'
        '</dl>'
        '<div class="rcpt__simbtns">'
        f'<button type="button" class="rcpt__sbtn" data-sim-reset>{SIM_RESET_LABEL}</button>'
        f'<button type="button" class="rcpt__sbtn rcpt__sbtn--go" data-sim-apply>{SIM_APPLY_LABEL}</button>'
        '</div></div>'
    )


RECEIPT_KICKER = "OTT 구독 해지·교체 영수증 시뮬레이터"

# v16 — 이모지 0: 저장 표시 체크는 단색 라인 SVG (web/src/icons.jsx IconCheck 와 같은 path)
SAVED_CHECK_ICO = (
    '<svg class="ico" viewBox="0 0 16 16" width="13" height="13" fill="none" stroke="currentColor" stroke-width="1.5" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M2.9 8.4l3.4 3.3L13.1 4.4"/></svg>'
)

# v16 — 영수증 근거 GenRank.com 원문 딥링크 3종 (작품 · 분야 · 질문). web/src/receipt.js deepLinks 와 같은 규칙.
ALLTIME_QUESTION = {
    "slug": "korean-dramas-all-time-ko",
    "text": "역대 최고의 한국 드라마는?",
    "url": "https://www.genrank.com/ko-kr/q/korean-dramas-all-time-ko",
}


def deep_links(ds: dict, m: dict) -> dict | None:
    """v16 — 첫 화면 영수증 옆 실제 GenRank.com 딥링크.
    내 OTT로 볼 수 있는 AI 1위가 있으면 그 대표작(첫 번째)의 작품·분야 페이지, 없으면 종합 1위.
    K-드라마면 실제 질문 페이지(«역대 최고의 한국 드라마는?»)까지 잇는다. 모든 URL 은 verify_genrank_links 로 HTTP 200 확인."""
    by_id = {w["id"]: w for w in ds.get("works") or []}
    top1 = [by_id[i] for i in (ds.get("top1_ids") or []) if i in by_id]
    if not top1:
        return None
    sel = list((m or {}).get("otts") or [])
    covered = [w for w in top1 if any(k in (w.get("ott_keys") or []) for k in sel)] if (m or {}).get("mode") == "selected" else []
    w = covered[0] if covered else top1[0]
    p = w.get("primary") or (w.get("appearances") or [{}])[0]
    cat = {"key": p.get("category", ""), "label": p.get("category_label", ""), "url": p.get("genrank_url", "")}
    q = ALLTIME_QUESTION if cat["key"] == "content-tv-kdramas" else None
    return {
        "work": {"id": w["id"], "title": w["title"], "url": w.get("genrank_url") or p.get("genrank_url", "")},
        "category": cat,
        "question": q,
        "on_selection": len(covered) > 0,
    }


_DEEP_DS = None


def _deep_for(m: dict) -> dict | None:
    global _DEEP_DS
    if _DEEP_DS is None:
        _DEEP_DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
    return deep_links(_DEEP_DS, m)


def deeplinks_html(deep: dict | None) -> str:
    """v16 — 영수증 출처 줄에 붙는 원문 딥링크 (작품 · 분야 · 질문)."""
    if not deep:
        return ""

    def a(kind: str, url: str, label: str) -> str:
        return (f'<a class="rcpt__deep" href="{_e(url)}" target="_blank" rel="noopener noreferrer" data-genrank-link="{kind}">'
                f'{_e(label)} <span aria-hidden="true">↗</span></a>')

    sep = '<span class="rcpt__sep" aria-hidden="true"> · </span>'
    item = lambda inner: f'<span class="rcpt__srci">{inner}</span>'
    parts = [
        item('<span class="rcpt__srck">원문 </span>' + a("work", deep["work"]["url"], f'「{deep["work"]["title"]}」')),
        item(a("category", deep["category"]["url"], f'{deep["category"]["label"]} 분야')),
    ]
    if deep.get("question"):
        parts.append(item(a("question", deep["question"]["url"], f'질문 «{deep["question"]["text"]}»')))
    return sep + sep.join(parts)


def status_html(m: dict, demo: bool = False, cmp: dict | None = None, dday: dict | None = None, dday_saved: bool = False) -> str:
    """v13.2 — 영수증 맨 위 「저장 상태 & 지난주 대비 변동」 띠 (web/src/HeroApp.jsx StatusBand 와 같은 DOM·문장).
    · 예시 미리보기(demo)면 「예시 미리보기 — 저장 안 함」 (localStorage 에 쓰지 않는다)
    · 실제 선택이면 「이 브라우저에 저장됨 · 지난번 … → 지금 …」 (gr-ott:last_receipt 비교)
    · 두 번째 줄 = 이번 주 내 OTT 변동(WoW) — 누르면 부록 주간 탭 #wow 로 이동 + v14 점검 D-day 배지"""
    if demo:
        # v13.4 — 「저장 안 함」 대신 실제 동작을 긍정적으로: 예시 조합은 저장하지 않고, 내 OTT를 고르면 이 브라우저에 자동 저장.
        saved = (
            '<p class="rcpt__saved rcpt__saved--demo" data-rcpt-demo '
            'title="예시 조합은 저장하지 않고, 내 OTT를 한 곳이라도 고르거나 바꾸면 이 브라우저에 자동 저장됩니다">'
            '<b>예시 조합</b> 티빙+디즈니+ · 내 OTT를 고르면 자동 저장</p>'
        )
        kind = "demo"
    else:
        c = cmp if cmp is not None else compare_snapshot(None, m)
        saved = (
            f'<p class="rcpt__saved" data-rcpt-saved data-cmp="{_e(c["kind"])}">'
            '<b class="rcpt__savedk">' + SAVED_CHECK_ICO + '이 브라우저에 저장됨</b> '
            f'<span data-saved-cmp>{_e(c["detail"])}</span></p>'
        )
        kind = c["kind"]
    w = m.get("my_wow") or compute_my_wow_none()
    if dday is None:
        dday = dday_info(default_check_date())
    return (
        f'<div class="rcpt__status" data-rcpt-status data-save="{_e(kind)}">'
        + saved + wow_html(w, dday, dday_saved) + next_refresh_html() + '</div>'
    )


def compute_my_wow_none() -> dict:
    return {
        "count": 0, "tracked": 0, "lead": None, "dir": None, "move": "", "label": "0편",
        "text": f"이번 주 내 OTT 변동 0편 · {REFRESH_LABEL}", "refresh": REFRESH_LABEL, "empty": True,
    }


def dday_badge_html(dday: dict | None, saved: bool = False) -> str:
    """v14 — 「점검 D-3」 배지(WoW 줄 끝). saved=1 이면 내가 저장한 점검일, 0 이면 다음 월요일 기본 점검일."""
    if not dday:
        return ""
    tip = (
        f"내 점검일 {dday['long']}" if saved
        else f"다음 점검일 {dday['long']} — 해지 실행 도구에서 점검일을 정하면 그 날짜로 바뀝니다"
    )
    return (
        '<span class="rcpt__ddw"><span class="rcpt__ddsep" aria-hidden="true"> ·</span> '
        f'<b class="rcpt__dday tabular" data-rcpt-dday data-days="{dday["days"]}" data-saved="{1 if saved else 0}" '
        f'title="{_e(tip)}" aria-label="점검 {_e(dday["label"])} · {_e(dday["long"])}">점검 {_e(dday["label"])}</b></span>'
    )


def wow_html(w: dict, dday: dict | None = None, dday_saved: bool = False) -> str:
    """v13.2 — 「이번 주 내 OTT 변동」 줄. 변동 있으면 「N편 순위 이동 · ▲ 제목 +K」, 없으면 「0편 · 매주 월요일 06:00 자동 갱신」.
    v14 — 자동 갱신 옆에 점검 D-day 배지(기본 = 다음 월요일)."""
    n = int(w.get("count") or 0)
    lead = w.get("lead")
    dd = dday_badge_html(dday, dday_saved)
    if n > 0 and lead:
        up = w.get("dir") == "up"
        arrow = "▲" if up else "▼"
        signed = f"+{lead['delta']}" if lead["delta"] > 0 else str(lead["delta"])
        inner = (
            '<span class="rcpt__wowk">이번 주 내 OTT 변동:</span> '
            f'<b class="rcpt__wowc tabular">{n}편 순위 이동</b> '
            '<span class="rcpt__sep" aria-hidden="true">·</span> '
            f'<span class="rcpt__wowm"><b class="rcpt__wowv rcpt__wowv--{"up" if up else "down"}" aria-hidden="true">{arrow}</b> {_e(lead["title"])} <b class="rcpt__wowd tabular">{_e(signed)}</b></span>'
            f'<span class="rcpt__wowmeta"><span class="rcpt__wowref" data-rcpt-refresh>↻ {REFRESH_LABEL}</span>{dd}</span>'
        )
        attrs = (
            f'data-rcpt-wow data-count="{n}" data-jump="weekly" data-work="{_e(lead["id"])}" '
            f'data-dir="{_e(w.get("dir") or "")}" data-delta="{lead["delta"]}"'
        )
    else:
        inner = (
            '<span class="rcpt__wowk">이번 주 내 OTT 변동</span> '
            '<b class="rcpt__wowc tabular">0편</b> '
            '<span class="rcpt__sep" aria-hidden="true">·</span> '
            f'<span class="rcpt__wowmeta"><span class="rcpt__wowref" data-rcpt-refresh>{REFRESH_LABEL}</span>{dd}</span>'
        )
        attrs = 'data-rcpt-wow data-count="0" data-jump="weekly"'
    return (
        f'<button type="button" class="rcpt__wow" {attrs}>{inner}'
        '<span class="rcpt__wowgo" aria-hidden="true">›</span></button>'
    )


def overlap_html(m: dict) -> str:
    """v14 — 2곳 이상 구독 시 중복(겹침) 경고 1줄. web/src/HeroApp.jsx OverlapLine 과 같은 DOM·문장."""
    ov = m.get("overlap")
    if not ov:
        return ""
    if ov["dup"] > 0:
        tag = '<span class="rcpt__ovtag" data-rcpt-overlap-tag>중복 구독</span>'
        body = f'겹침 {ov["dup"]}편(AI 1위 {ov["top1_dup"]}편) — 실질 순증 {ov["net"]}편'
    else:
        tag = '<span class="rcpt__ovtag rcpt__ovtag--ok">2곳 합계</span>'
        body = f'겹침 0편 — 실질 순증 {ov["net"]}편'
    return (
        f'<p class="rcpt__overlap" data-rcpt-overlap data-dup="{ov["dup"]}" data-net="{ov["net"]}" data-top1dup="{ov["top1_dup"]}" title="{_e(ov["title"])}">'
        f'{tag} <span class="rcpt__ovtxt">{_e(body)}</span></p>'
    )


def receipt_html(m: dict, pricing: dict | None = None, demo: bool = False, sim: dict | None = None, cmp: dict | None = None, deep: dict | None = None) -> str:
    """v13 — 영수증 카드 SSR. demo=True 면 「예시 미리보기」 띠가 붙고, sim 이 있으면 상단이 해지 시뮬 결과 띠로 바뀐다.
    v13.2 — 헤더 아래 「저장 상태 & 지난주 대비 변동」 띠(status_html) · sim 중에는 교체 처방·파레토 최적을 숨긴다."""
    pricing = pricing or PRICING
    checked = pricing.get("checked_at", m.get("checked_at", ""))
    basis = pricing.get("basis", m.get("basis", ""))
    footnote = pricing.get("footnote", m.get("footnote", ""))
    cancels = set((sim or {}).get("cancel") or [])
    head = (
        '<header class="rcpt__head">'
        '<p class="rcpt__kicker"><svg class="rcpt__ico" viewBox="0 0 16 16" width="15" height="15" aria-hidden="true" focusable="false">'
        '<path d="M3 1.5h10v13l-1.6-1.1-1.7 1.1-1.7-1.1L6.3 14.5 4.6 13.4 3 14.5z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>'
        '<path d="M5.5 5h5M5.5 7.5h5M5.5 10h3" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>'
        f'{RECEIPT_KICKER}</p>'
        f'<p class="rcpt__meta">GenRank.com {_e(m["week_label"])} · AI 6곳 1위 {m["top1_total"]}편 기준 · {_e(checked)} 요금</p>'
        '</header>'
    )
    status = status_html(m, demo=demo, cmp=cmp)
    bars = '<div class="rcpt__bars" aria-hidden="true"></div>'
    copy_btn = (
        '<button type="button" class="rcpt__copy" id="copyOttLink" data-receipt-copy>이 판정 링크 복사</button>'
        if m["mode"] != "empty" else ""
    )
    # v13.4 — 바닥 액션 줄: [이 판정 링크 복사] + [해지 실행 도구 ▾ details] 를 한 줄(36px)에 나란히.
    #   접힌 summary 가 복사 버튼과 같은 높이를 나눠 쓰므로 첫 화면 높이는 그대로다.
    tools = tools_html(m, sim)
    acts_block = ""
    if copy_btn or tools:
        acts_block = '<div class="rcpt__acts' + (" rcpt__acts--pair" if tools else "") + '">' + copy_btn + tools + '</div>'
    foot = (
        '<footer class="rcpt__foot">'
        + bars
        + f'<p class="rcpt__src"><span class="rcpt__srci"><span class="rcpt__srck">출처: </span><a class="rcpt__srclink" href="{GENRANK_SOURCE_URL}" target="_blank" rel="noopener noreferrer" data-genrank-link="rankings">GenRank.com {_e(m["week_label"])} <span class="rcpt__srcarr" aria-hidden="true">↗</span></a></span>{deeplinks_html(deep if deep is not None else _deep_for(m))}<span class="rcpt__sep" aria-hidden="true"> · </span><span class="rcpt__srci"><span class="rcpt__srck">요금 확인 </span><span class="nw">{_e(checked)}</span></span></p>'
        + acts_block
        + '<p class="rcpt__fine">' + _e(footnote) + '</p>'
        + '</footer>'
    )
    demo_attr = ' data-demo="1"' if demo else ' data-demo="0"'
    if m["mode"] == "empty":
        body = (
            '<div class="rcpt__empty" data-rcpt-empty>'
            '<p class="rcpt__empty-t">아직 고른 OTT가 없어요</p>'
            '<p class="rcpt__empty-d">위 OTT 칩을 누르면 월 요금·AI 1위 커버율·편당 구독료·손해가 이 영수증에 바로 찍혀요.</p>'
            '<button type="button" class="rcpt__example" data-rcpt-example>예시로 보기 — 티빙 + 디즈니+</button>'
            '</div>'
        )
        return (
            f'<aside class="rcpt" id="receipt" data-receipt data-mode="empty"{demo_attr} aria-label="내 OTT 해지 영수증">'
            f'<div class="rcpt__paper">{head}{status}<div class="rcpt__rule" aria-hidden="true"></div>{body}'
            f'<div class="rcpt__rule" aria-hidden="true"></div>{foot}</div></aside>'
        )

    item_html = []
    for it in m["items"]:
        is_sim = it["key"] in cancels
        if is_sim:
            stamp = '<span class="rcpt__stamp rcpt__stamp--sim" data-sim-stamp aria-label="해지 시뮬레이션 중">해지 시뮬</span>'
        elif it["waste"]:
            stamp = '<span class="rcpt__stamp" data-rcpt-stamp aria-label="낭비 경고 — AI 추천 0편">낭비 경고</span>'
        else:
            stamp = ""
        btn_label = "해지 해제" if is_sim else SIM_TOGGLE_LABEL
        cls = "rcpt__item" + (" rcpt__item--waste" if it["waste"] else "") + (" rcpt__item--sim" if is_sim else "")
        item_html.append(
            f'<li class="{cls}" data-rcpt-item="{_e(it["key"])}" data-waste="{1 if it["waste"] else 0}" data-sim="{1 if is_sim else 0}">'
            f'<div class="rcpt__itxt">'
            f'<div class="rcpt__r rcpt__r--top"><b class="rcpt__nm"><i class="chip__dot chip__dot--{_e(it["key"])}" aria-hidden="true"></i>{_e(it["name"])}</b>'
            f'<span class="rcpt__plan">{_e(it["plan"])}</span></div>'
            f'<div class="rcpt__r rcpt__r--sub"><span class="rcpt__fee tabular">{won(it["fee"])}<small>/월</small></span>'
            f'<span class="rcpt__cnt tabular">AI 1위 <b>{it["top1"]}</b>/{m["top1_total"]} · 전체 <b>{it["all"]}</b>/{m["all_total"]}</span></div>'
            f'</div>'
            f'<div class="rcpt__act">{stamp}'
            f'<button type="button" class="rcpt__simbtn{" is-on" if is_sim else ""}" data-sim-toggle="{_e(it["key"])}" aria-pressed="{"true" if is_sim else "false"}">{btn_label}</button></div>'
            f'</li>'
        )
    none_note = (
        '<li class="rcpt__item rcpt__item--none" data-rcpt-item="none"><div class="rcpt__itxt"><div class="rcpt__r rcpt__r--top">'
        '<b class="rcpt__nm">구독 없음</b><span class="rcpt__plan">OTT 구독 0곳</span></div>'
        f'<div class="rcpt__r rcpt__r--sub"><span class="rcpt__fee tabular">₩0<small>/월</small></span>'
        f'<span class="rcpt__cnt tabular">AI 1위 <b>0</b>/{m["top1_total"]} · 유튜브 무료 <b>{m["top1_free"]}</b></span></div></div></li>'
    )
    items_block = (none_note if m["mode"] == "none" else "") + "".join(item_html)
    totals = (
        '<div class="rcpt__totals">'
        '<span class="rcpt__totk">합계</span>'
        f'<b class="rcpt__totm tabular" data-rcpt-monthly>{won(m["monthly"])}<small>/월</small></b>'
        '<span class="rcpt__totsep" aria-hidden="true">·</span>'
        '<span class="rcpt__toty">1년</span>'
        f'<b class="rcpt__totm rcpt__totm--year tabular" data-rcpt-yearly>{won(m["yearly"])}<small>/년</small></b>'
        '</div>'
    )
    rx = (
        '<p class="rcpt__rx" data-rcpt-rx aria-live="polite"><span class="rcpt__rxk">처방</span>'
        f'<b>{_e(m["prescription"])}</b></p>'
    )
    overlap = "" if sim else overlap_html(m)
    top_block = sim_html(sim) if sim else (_hero_html(m) + _strip_html(m))
    swap = m.get("swap")
    save_first = m.get("save_first")
    swap_block = ""
    if not sim and m["mode"] == "selected" and swap:
        top1_part = f' · <span data-swap-top1>{_e(swap["top1_text"])}</span>' if swap.get("top1_text") else ""
        swap_block = (
            f'<div class="rcpt__swap" data-rcpt-swap data-to="{_e(",".join(swap["to_keys"]))}">'
            '<div class="rcpt__swaptxt"><span class="rcpt__swaptag">교체 처방</span>'
            f'<b class="rcpt__swaproute" data-swap-route>{_e(swap["route"])}</b>'
            f'<span class="rcpt__swapgain"><b data-swap-save>{_e(swap["save_text"])}</b> · <b data-swap-add>{_e(swap["add_text"])}</b>{top1_part}</span>'
            '</div>'
            f'<button type="button" class="rcpt__swapbtn" data-swap-apply>{_e(SWAP_APPLY_LABEL)}</button>'
            '</div>'
        )
    elif not sim and m["mode"] == "selected" and m.get("pareto_optimal"):
        swap_block = (
            f'<p class="rcpt__pareto-ok" data-rcpt-pareto-ok><b>{_e(m["pareto_text"])}</b> '
            f'<span>월 {won(m["monthly"])} 이하에서 {m["covered_all"]}편보다 많이 보는 조합이 없어요</span></p>'
        )
    elif not sim and m["mode"] == "selected" and save_first:
        swap_block = (
            f'<p class="rcpt__savefirst" data-rcpt-savefirst><b>{_e(save_first["label"])}</b> '
            f'<span>{_e(save_first["text"])}</span></p>'
        )
    return (
        f'<aside class="rcpt" id="receipt" data-receipt data-mode="{_e(m["mode"])}"{demo_attr} aria-label="내 OTT 해지 영수증">'
        f'<div class="rcpt__paper">{head}{status}'
        '<div class="rcpt__rule" aria-hidden="true"></div>'
        f'{top_block}'
        '<div class="rcpt__rule" aria-hidden="true"></div>'
        f'<ul class="rcpt__items" data-rcpt-items>{items_block}</ul>{totals}{overlap}{rx}{swap_block}'
        '<div class="rcpt__rule rcpt__rule--dash" aria-hidden="true"></div>'
        f'{foot}</div></aside>'
    )


# v18.0 G4 — 390px 파레토 카드 이름 4줄 → 2줄 이내: 좁은 화면에서는 OTT 약칭(넷플·티빙·웨이브·왓챠)으로.
OTT_SHORT = {"netflix": "넷플", "tving": "티빙", "coupangplay": "쿠팡", "wavve": "웨이브", "disneyplus": "디즈니+", "watcha": "왓챠", "laftel": "라프텔"}


def pareto_short(s: dict) -> str:
    if s.get("free"):
        return s["label"]
    return "·".join(OTT_SHORT.get(k, k) for k in s["keys"])


def pareto_html(m: dict) -> str:
    """v13.1 — 영수증 바로 아래 「파레토 최적 조합 · 예산별 최다 커버」 접이식 미니 비교(기본 닫힘).
    단계를 누르면 그 조합이 영수증에 그대로 적용된다(React 가 처리, SSR 은 같은 DOM)."""
    steps = m.get("pareto") or []
    if m["mode"] == "empty" or not steps:
        return ""
    btns = []
    for s in steps:
        step = "free" if s["free"] else ",".join(s["keys"])
        cur = " is-cur" if s.get("current") else ""
        btns.append(
            f'<button type="button" class="rcpt__pc{cur}" data-pareto-step="{_e(step)}" aria-pressed="{"true" if s.get("current") else "false"}">'
            f'<span class="rcpt__pccost tabular">{_e(s["cost_label"])}</span>'
            f'<b class="rcpt__pcname rcpt__pcname--full">{_e(s["label"])}</b>'
            f'<b class="rcpt__pcname rcpt__pcname--short">{_e(pareto_short(s))}</b>'
            f'<span class="rcpt__pccount tabular">{_e(s["count_label"])}</span>'
            f'<span class="rcpt__pcmeta">{_e(s["meta"])}</span>'
            '</button>'
        )
    chain = " → ".join(f'{s["cost_label"]} {s["count_label"]}' for s in steps)
    return (
        '<details class="rcpt__pareto" data-rcpt-pareto>'
        '<summary class="rcpt__pareto-sum"><span class="rcpt__pareto-k">파레토 최적 조합</span>'
        f'<span class="rcpt__pareto-v"><span class="rcpt__pv-full">예산별 최다 커버 {len(steps)}단계</span><span class="rcpt__pv-short">{len(steps)}단계</span></span>'
        '<svg class="rcpt__pareto-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>'
        f'<p class="rcpt__pareto-chain">{_e(chain)}</p>'
        f'<div class="rcpt__pareto-list" role="group" aria-label="예산별 파레토 최적 조합 — 누르면 영수증에 적용">{"".join(btns)}</div>'
        '</details>'
    )


def compare_html(m: dict) -> str:
    """v14 — 「교체 비교」 접이식 1탭 비교(현재 vs 최적 교체). 파레토 알약 옆 같은 줄에 서서 첫 화면 높이 변화 0.
    펼치면 연 비용 · 편당 가격 · AI 1위 · 전체 편수 4지표를 현재 → 교체 나란히 보여 준다. web/src/HeroApp.jsx CompareStrip 과 같은 DOM."""
    swap = m.get("swap")
    if m.get("mode") != "selected" or not swap or not swap.get("compare"):
        return ""
    rows = []
    for r in swap["compare"]["rows"]:
        rows.append(
            f'<div class="rcpt__cmprow" data-cmp-row="{_e(r["key"])}" data-dir="{_e(r["dir"])}">'
            f'<span class="rcpt__cmpl">{_e(r["label"])}</span>'
            f'<b class="rcpt__cmpv rcpt__cmpv--from tabular">{_e(r["from"])}</b>'
            '<span class="rcpt__cmparr" aria-hidden="true">→</span>'
            f'<b class="rcpt__cmpv rcpt__cmpv--to tabular">{_e(r["to"])}</b>'
            f'<em class="rcpt__cmpd rcpt__cmpd--{_e(r["dir"])}">{_e(r["delta"])}</em>'
            '</div>'
        )
    return (
        f'<details class="rcpt__pareto rcpt__pareto--cmp" data-rcpt-cmp data-to="{_e(",".join(swap["to_keys"]))}">'
        '<summary class="rcpt__pareto-sum"><span class="rcpt__pareto-k">교체 비교</span>'
        f'<span class="rcpt__pareto-v"><span class="rcpt__pv-full">현재 vs {_e(swap["to_joined"])}</span><span class="rcpt__pv-short">vs {_e(swap["to_joined"])}</span></span>'
        '<svg class="rcpt__pareto-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>'
        '<div class="rcpt__cmp" data-cmp-table>'
        f'<p class="rcpt__cmphead"><span class="rcpt__cmpcol rcpt__cmpcol--from">현재 <b>{_e(swap["from_joined"])}</b></span>'
        f'<span class="rcpt__cmpcol rcpt__cmpcol--to">교체 <b>{_e(swap["to_joined"])}</b></span></p>'
        f'{"".join(rows)}'
        '</div>'
        '</details>'
    )


def more_html(m: dict) -> str:
    """v14 — 영수증 바로 아래 접이식 알약 줄: [파레토 최적 조합] + (교체 처방이 있으면) [교체 비교]. 빈 상태·구독 없음엔 없다."""
    a = pareto_html(m)
    b = compare_html(m)
    if not a and not b:
        return ""
    return f'<div class="hx__more">{a}{b}</div>'


# ══════════════════════════════════════════════════════════════════════════
# v13.4 — 해지 실행 도구: 체크리스트 · 공식 해지 안내 링크 · 텍스트 영수증 · .ics 점검 알림
# web/src/receipt.js 의 같은 이름 함수와 규칙·문장이 같다 (verify_receipt.py 가 교차 검산).
# ══════════════════════════════════════════════════════════════════════════

# 공식 해지 안내·멤버십 페이지 — 2027-01-01 직접 열어 확인한 URL 만 싣는다 (추정 URL 금지).
CANCEL_LINKS = {
    "netflix": {"name": "넷플릭스", "label": "넷플릭스 고객센터 — 해지 방법", "url": "https://help.netflix.com/ko/node/407"},
    "tving": {"name": "티빙", "label": "티빙 고객센터 — 이용권 해지·철회 방법 안내", "url": "https://www.tving.com/help/notice/137039"},
    "coupangplay": {"name": "쿠팡플레이", "label": "쿠팡 뉴스룸 — 와우 멤버십 해지 안내", "url": "https://news.coupang.com/archives/64216/"},
    "wavve": {"name": "웨이브", "label": "웨이브 고객센터 — 자동결제 해지 방법", "url": "https://www.wavve.com/customer/faq?faqId=3872"},
    "disneyplus": {"name": "디즈니+", "label": "디즈니+ 고객센터 — 멤버십 취소 안내", "url": "https://help.disneyplus.com/ko/article/disneyplus-cancel"},
    "watcha": {"name": "왓챠", "label": "왓챠 고객센터 — 구독 해지 방법", "url": "https://help.watcha.com/hc/ko/articles/31326576396825"},
    "laftel": {"name": "라프텔", "label": "라프텔 고객센터 — 멤버십 해지", "url": "https://help.laftel.net/hc/ko/articles/6011133529231"},
}

# 해지 전 확인 체크리스트 — localStorage(gr-ott:cancel_check) 에 유지
CANCEL_CHECKLIST = [
    {"id": "watch", "text": "시청 중인 작품·남은 회차 마무리", "sub": "다운로드해 둔 콘텐츠 포함"},
    {"id": "billing", "text": "다음 결제일 확인", "sub": "결제일 전에 해지하면 다음 달 청구가 없어요"},
    {"id": "profile", "text": "프로필·시청 기록·찜 목록 백업", "sub": "재가입하면 초기화될 수 있어요"},
    {"id": "contract", "text": "연간 약정·할인 위약금 확인", "sub": "해지 전에 약정·할인 조건부터 보기"},
]

PUBLIC_SITE_URL = "https://layr8x.github.io/genrank-ott/"
CHECK_KEY_STORE = "gr-ott:cancel_check"  # v13.4 레거시(전역 체크리스트) — v14 에서 v2 로 마이그레이션
CANCEL_STATE_KEY = "gr-ott:cancel_check_v2"  # v14 — OTT별 체크리스트 + OTT별 점검일
CANCEL_STATE_VERSION = 2
ICS_HOUR = "0900"
ICS_END_HOUR = "0930"


# ══════════════════════════════════════════════════════════════════════════
# v14 — OTT별 해지 체크리스트 + OTT별 점검일(gr-ott:cancel_check_v2) + D-day
# web/src/receipt.js 의 같은 이름 함수와 규칙·문장이 같다 (verify_receipt.py 가 교차 검산).
# ══════════════════════════════════════════════════════════════════════════
def _parse_json_safe(raw):
    if raw is None:
        return None
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(raw)
    except Exception:  # noqa: BLE001 - 깨진 저장값은 없는 것으로 본다
        return None


def _fresh_cancel_state() -> dict:
    return {"version": CANCEL_STATE_VERSION, "otts": {}}


def sanitize_cancel_state(obj) -> dict | None:
    """v2 상태 검증·정규화. 형식이 v2 가 아니면 None."""
    if not isinstance(obj, dict) or isinstance(obj, list):
        return None
    try:
        ver = int(obj.get("version"))
    except Exception:  # noqa: BLE001
        return None
    if ver != CANCEL_STATE_VERSION:
        return None
    src = obj.get("otts")
    if not isinstance(src, dict):
        return None
    out = {}
    for k, v in src.items():
        if not isinstance(k, str) or not re.fullmatch(r"[a-z][a-z0-9]*", k):
            continue
        if not isinstance(v, dict):
            continue
        checks = {}
        vc = v.get("checks")
        if isinstance(vc, dict):
            for c in CANCEL_CHECKLIST:
                if vc.get(c["id"]) is True:
                    checks[c["id"]] = True
        date = normalize_check_date(v.get("date"))
        if checks or date:
            out[k] = {"checks": checks, "date": date}
    return {"version": CANCEL_STATE_VERSION, "otts": out}


def legacy_cancel_checks(v1) -> dict | None:
    """v13.4 전역 체크리스트({watch:true,…}) → 체크된 항목만. 비었으면 None."""
    if not isinstance(v1, dict):
        return None
    checks = {c["id"]: True for c in CANCEL_CHECKLIST if v1.get(c["id"]) is True}
    return checks or None


def migrate_cancel_state(v2raw, v1raw, targets) -> dict:
    """v2 가 있으면 그대로, 없으면 v1 전역 체크를 첫 대상 OTT(targets[0])로 옮긴다(마이그레이션 1회)."""
    v2 = sanitize_cancel_state(_parse_json_safe(v2raw))
    if v2 is not None:
        return {"state": v2, "migrated": False}
    st = _fresh_cancel_state()
    legacy = legacy_cancel_checks(_parse_json_safe(v1raw))
    lst = [k for k in (targets or []) if isinstance(k, str) and k]
    if legacy and lst:
        st["otts"][lst[0]] = {"checks": legacy, "date": ""}
        return {"state": st, "migrated": True}
    return {"state": st, "migrated": False}


def ott_cancel_state(state, key) -> dict:
    v = (state or {}).get("otts", {}).get(key) if key else None
    if not isinstance(v, dict):
        return {"checks": {}, "date": ""}
    return {"checks": dict(v.get("checks") or {}), "date": v.get("date") or ""}


def cancel_done(state, key) -> int:
    cur = ott_cancel_state(state, key)
    return sum(1 for c in CANCEL_CHECKLIST if cur["checks"].get(c["id"]) is True)


def set_cancel_check(state, key, cid: str, on: bool) -> dict:
    """체크 1개 토글 → 새 v2 상태(입력은 건드리지 않는다)."""
    base = sanitize_cancel_state(state) or _fresh_cancel_state()
    if not key or not any(c["id"] == cid for c in CANCEL_CHECKLIST):
        return base
    cur = ott_cancel_state(base, key)
    checks = dict(cur["checks"])
    if on:
        checks[cid] = True
    else:
        checks.pop(cid, None)
    otts = dict(base["otts"])
    if checks or cur["date"]:
        otts[key] = {"checks": checks, "date": cur["date"]}
    else:
        otts.pop(key, None)
    return {"version": CANCEL_STATE_VERSION, "otts": otts}


def set_cancel_date(state, key, date) -> dict:
    """점검일 저장(정규화). 잘못된 날짜면 상태를 바꾸지 않는다."""
    base = sanitize_cancel_state(state) or _fresh_cancel_state()
    d = normalize_check_date(date)
    if not key or not d:
        return base
    cur = ott_cancel_state(base, key)
    otts = dict(base["otts"])
    otts[key] = {"checks": cur["checks"], "date": d}
    return {"version": CANCEL_STATE_VERSION, "otts": otts}


def kst_today(now=None) -> str:
    """오늘(KST) YYYY-MM-DD"""
    return (_as_utc(now) + timedelta(hours=9)).date().isoformat()


def day_diff(from_date: str, to_date: str):
    """날짜 두 개(YYYY-MM-DD)의 일 차이 to − from. 잘못된 날짜면 None."""
    a = normalize_check_date(from_date)
    b = normalize_check_date(to_date)
    if not a or not b:
        return None
    return (datetime(int(b[0:4]), int(b[5:7]), int(b[8:10])) - datetime(int(a[0:4]), int(a[5:7]), int(a[8:10]))).days


_WEEK_KO = ["월", "화", "수", "목", "금", "토", "일"]


def dday_info(date_str, now=None) -> dict | None:
    """D-day — 점검일까지 남은 날(오늘 KST 기준). label 「D-3」/「D-DAY」/「D+2」, text 「D-3 · 1월 4일 점검 예정」"""
    d = normalize_check_date(date_str)
    if not d:
        return None
    today = kst_today(now)
    days = day_diff(today, d)
    y, mo, da = int(d[0:4]), int(d[5:7]), int(d[8:10])
    wd = _WEEK_KO[datetime(y, mo, da).weekday()]
    md = f"{mo}월 {da}일"
    long = f"{md} ({wd}) 09:00 KST"
    if days > 0:
        label, text = f"D-{days}", f"D-{days} · {md} 점검 예정"
    elif days == 0:
        label, text = "D-DAY", f"D-DAY · 오늘 {md} 점검"
    else:
        label, text = f"D+{-days}", f"{md} 점검일 지남"
    return {"date": d, "today": today, "days": days, "label": label, "text": text, "long": long, "md": md, "weekday": wd, "overdue": days < 0, "is_today": days == 0}


def cancel_summary(state, targets, now=None, default_date: str | None = None) -> dict:
    """「해지 실행 도구」 요약줄·D-day 배지용 — 대상 중 저장된 상태가 있는 첫 OTT, 없으면 targets[0]."""
    lst = list(targets or [])
    def_ = normalize_check_date(default_date) or default_check_date(now)
    key = None
    any_saved = False
    for k in lst:
        cur = ott_cancel_state(state, k)
        if cur["checks"] or cur["date"]:
            key, any_saved = k, True
            break
    if key is None:
        key = lst[0] if lst else None
    cur = ott_cancel_state(state, key) if key else {"checks": {}, "date": ""}
    done = cancel_done(state, key) if key else 0
    saved_date = bool(cur["date"])
    dd = dday_info(cur["date"] if saved_date else def_, now)
    text = f"확인 {done}/4 · {dd['label']}" if any_saved else "체크리스트 · 텍스트 · .ics"
    return {"key": key, "done": done, "saved_date": saved_date, "date": cur["date"] if saved_date else "", "default_date": def_, "dday": dd, "any_saved": any_saved, "text": text}


def cancel_targets(m: dict, sim: dict | None = None) -> list[str]:
    """해지 실행 대상 — 시뮬 중이면 그 해지 대상, 아니면 AI 추천 0편(낭비) OTT, 둘 다 없으면 현재 조합 전체."""
    if not m or m.get("mode") != "selected":
        return []
    if sim and sim.get("cancel"):
        return [k for k in m["otts"] if k in set(sim["cancel"])]
    if m.get("waste_keys"):
        return list(m["waste_keys"])
    return list(m["otts"])


def _plain_spaces(s) -> str:
    return str(s if s is not None else "").replace("\u00a0", " ")


def receipt_text(m: dict, sim: dict | None = None, origin: str = PUBLIC_SITE_URL) -> str:
    """v13.4 — 「이 판정 텍스트로 복사」에 담기는 깔끔한 요약 영수증 (단톡방·메모 붙여넣기용)."""
    if not m or m.get("mode") == "empty":
        return ""
    week = m.get("week_label") or ""
    lines = [f"내 OTT 해지 영수증 · GenRank.com {week}"]
    if m["mode"] == "none":
        lines.append("현재 조합: 구독 없음 (월 ₩0)")
    else:
        names = " + ".join(it["name"] for it in m["items"])
        lines.append(f"현재 조합: {names} (월 {won(m['monthly'])} · 연 {won(m['yearly'])})")
    if sim and sim.get("cancel"):
        sh = sim["headline"]
        lines.append(_plain_spaces(
            f"해지 시뮬: {sim['what']} {sh['lead']} {sh['value']} {sh['tail']} · 잃는 AI 1위 {sim['lost_top1']}편({sim['lost_line']}) · 전체 {sim['all_line']} · 해지 후 {sim['after_line']}"
        ))
    h = m.get("headline")
    if h:
        tail = f" {h['tail']}" if h.get("tail") else ""
        lines.append(_plain_spaces(f"판정: {h['lead']} {h['value']}{tail}"))
    if m.get("prescription"):
        lines.append(_plain_spaces(f"처방: {m['prescription']}"))
    if not (sim and sim.get("cancel")):
        if m["mode"] == "selected" and m.get("swap"):
            lines.append(_plain_spaces(f"교체 처방: {m['swap']['text']}"))
        elif m["mode"] == "selected" and m.get("pareto_optimal"):
            lines.append(_plain_spaces(f"파레토 최적: {m['pareto_text']}"))
        elif m["mode"] == "selected" and m.get("save_first"):
            sf = m["save_first"]
            lines.append(_plain_spaces(f"{sf['label']}: {sf['text']}"))
    lines.append(f"출처: GenRank.com {week} · {GENRANK_SOURCE_URL}")
    q = "none" if m["mode"] == "none" else ",".join(m["otts"])
    if q:
        lines.append(f"내 영수증: {origin}?ott={q}")
    return "\n".join(lines)


def _as_utc(now) -> datetime:
    if now is None:
        return datetime.now(timezone.utc)
    if isinstance(now, datetime):
        return now.astimezone(timezone.utc) if now.tzinfo else now.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(now).replace("Z", "+00:00")).astimezone(timezone.utc)


def default_check_date(now=None) -> str:
    """v13.4 — 해지 점검일 기본값: 오늘(KST) 기준 다음 월요일 YYYY-MM-DD (월요일이면 7일 뒤)."""
    kst = _as_utc(now) + timedelta(hours=9)
    wd = kst.weekday()  # 0=월 … 6=일
    add = (7 - wd) % 7
    if add == 0:
        add = 7
    return (kst + timedelta(days=add)).date().isoformat()


def normalize_check_date(s) -> str:
    t = str(s if s is not None else "").strip()
    if len(t) != 10 or t[4] != "-" or t[7] != "-":
        return ""
    y, mo, da = t[0:4], t[5:7], t[8:10]
    if not (y.isdigit() and mo.isdigit() and da.isdigit()):
        return ""
    try:
        d = datetime(int(y), int(mo), int(da))  # noqa: DTZ - 날짜만 검증
    except ValueError:
        return ""
    return f"{d.year:04d}-{d.month:02d}-{d.day:02d}"


def ics_escape(s) -> str:
    t = str(s if s is not None else "")
    t = t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    return t.replace("\r\n", "\\n").replace("\n", "\\n")


def ics_fold(line: str) -> str:
    """RFC 5545 §3.1 — 한 줄은 75옥텟 이하, 넘치면 CRLF + 공백 1개로 이어 쓴다."""
    out: list[str] = []
    cur = ""
    cur_bytes = 0
    for ch in line:
        b = len(ch.encode("utf-8"))
        limit = 75 if not out else 74
        if cur_bytes + b > limit:
            out.append(cur)
            cur = ch
            cur_bytes = b
        else:
            cur += ch
            cur_bytes += b
    out.append(cur)
    return "\r\n ".join(out)


def ics_filename(date: str) -> str:
    return f"genrank-ott-cancel-check-{date}.ics"


def ics_content(m: dict, sim: dict | None = None, date: str | None = None, now=None) -> str:
    """v13.4 — RFC 5545 .ics (VTIMEZONE Asia/Seoul + VEVENT + VALARM). 09:00–09:30 KST."""
    date = normalize_check_date(date) or default_check_date(now)
    stamp = _as_utc(now).strftime("%Y%m%dT%H%M%SZ")
    targets = cancel_targets(m, sim)
    names = [CANCEL_LINKS[k]["name"] if k in CANCEL_LINKS else k for k in targets]
    title = f"OTT 해지 점검 — {'·'.join(names)}" if targets else "OTT 구독 점검"
    d = date.replace("-", "")
    desc_lines = [receipt_text(m, sim, PUBLIC_SITE_URL)]
    for k in targets:
        l = CANCEL_LINKS.get(k)
        if l:
            desc_lines.append(f"공식 안내: {l['label']} {l['url']}")
    desc_lines.append(f"점검일 {date} 09:00 KST — 해지는 각 OTT 공식 앱·웹에서 직접 진행해요.")
    desc = "\n".join(desc_lines)
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//GenRank OTT//Cancel Check//KO",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "BEGIN:VTIMEZONE",
        "TZID:Asia/Seoul",
        "BEGIN:STANDARD",
        "DTSTART:19700101T000000",
        "TZOFFSETFROM:+0900",
        "TZOFFSETTO:+0900",
        "TZNAME:KST",
        "END:STANDARD",
        "END:VTIMEZONE",
        "BEGIN:VEVENT",
        f"UID:genrank-ott-cancel-{d}-{'-'.join(targets) or 'all'}@layr8x.github.io",
        f"DTSTAMP:{stamp}",
        f"DTSTART;TZID=Asia/Seoul:{d}T{ICS_HOUR}00",
        f"DTEND;TZID=Asia/Seoul:{d}T{ICS_END_HOUR}00",
        f"SUMMARY:{ics_escape(title)}",
        f"DESCRIPTION:{ics_escape(desc)}",
        f"URL:{GENRANK_SOURCE_URL}",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{ics_escape(title)}",
        "TRIGGER:PT0S",
        "END:VALARM",
        "END:VEVENT",
        "END:VCALENDAR",
    ]
    return "\r\n".join(ics_fold(x) for x in lines) + "\r\n"


def tools_html(m: dict, sim: dict | None = None, default_date: str | None = None, dday_now=None) -> str:
    """v13.4 — 영수증 바닥 [이 판정 링크 복사] 옆 「해지 실행 도구」 접이식 details (기본 닫힘).
    v14 — OTT별 체크리스트·점검일(gr-ott:cancel_check_v2) · 대상이 2곳 이상이면 OTT별 고르기 알약 · 점검 D-day 배지.
    web/src/HeroApp.jsx ActionTools 와 같은 DOM·문장. selected 상태가 아니면(빈 상태·구독 없음) 아예 없다."""
    targets = cancel_targets(m, sim)
    if m.get("mode") != "selected" or not targets:
        return ""
    date = normalize_check_date(default_date) or default_check_date(dday_now)
    dd = dday_info(date, dday_now)
    names = [CANCEL_LINKS[k]["name"] if k in CANCEL_LINKS else k for k in targets]
    tgt = "·".join(names)
    items = []
    for i, c in enumerate(CANCEL_CHECKLIST):
        items.append(
            f'<li class="rctool__item"><label class="rctool__lab">'
            f'<input type="checkbox" class="rctool__cb" data-rctool-check="{c["id"]}">'
            f'<span class="rctool__tx"><b class="rctool__tt">{_e(c["text"])}</b><small class="rctool__ts">{_e(c["sub"])}</small></span>'
            f'</label></li>'
        )
    links = []
    for k in targets:
        l = CANCEL_LINKS.get(k)
        if l:
            links.append(
                f'<a class="rctool__a" href="{_e(l["url"])}" target="_blank" rel="noopener noreferrer" data-rctool-link="{_e(k)}">{_e(l["label"])} <span aria-hidden="true">↗</span></a>'
            )
    link_html = '<span class="rctool__linksp" aria-hidden="true"> · </span>'.join(links)
    pills = ""
    if len(targets) > 1:
        pills = (
            '<div class="rctool__otts" role="group" aria-label="OTT별 체크리스트 고르기 — OTT마다 체크와 점검일을 따로 저장해요">'
            + "".join(
                f'<button type="button" class="rctool__ott{" is-on" if i == 0 else ""}" data-rctool-ott="{_e(k)}" aria-pressed="{"true" if i == 0 else "false"}">{_e(CANCEL_LINKS[k]["name"] if k in CANCEL_LINKS else k)}</button>'
                for i, k in enumerate(targets)
            )
            + '</div>'
        )
    dd_html = (
        '<p class="rctool__ddline" data-rctool-ddline>'
        '<span class="rctool__ddk" data-rctool-ddk>다음 점검일</span> '
        f'<b class="rctool__dd tabular" data-rctool-dday data-days="{dd["days"]}" data-saved="0">{_e(dd["text"])}</b> '
        f'<span class="rctool__ddlong" data-rctool-ddaylong>· ({_e(dd["weekday"])}) 09:00 KST</span></p>'
    ) if dd else ""
    return (
        '<details class="rcpt__tools" data-rcpt-tools>'
        '<summary class="rcpt__toolbtn" data-rctool-toggle aria-controls="rcptTools">'
        '<span class="rcpt__toolk">해지 실행 도구</span>'
        '<span class="rcpt__toolv" data-rctool-summary>체크리스트 · 텍스트 · .ics</span>'
        '<svg class="rcpt__toolchev" width="14" height="14" viewBox="0 0 16 16" fill="none" aria-hidden="true" focusable="false">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '</summary>'
        f'<div class="rctool" id="rcptTools" data-rctool data-rctool-targets="{_e(",".join(targets))}" role="group" aria-label="해지 실행 도구">'
        '<div class="rctool__head">'
        '<p class="rctool__k">해지 전 확인<span class="rctool__prog" data-rctool-prog aria-live="polite">확인 0/4</span></p>'
        f'<p class="rctool__t">대상 <b data-rctool-target>{_e(tgt)}</b></p>'
        '</div>'
        f'{pills}{dd_html}'
        f'<ol class="rctool__list" aria-label="해지 전 확인 체크리스트">{"".join(items)}</ol>'
        f'<p class="rctool__link"><span class="rctool__linkk">공식 안내</span>{link_html}</p>'
        '<div class="rctool__acts">'
        '<button type="button" class="rctool__btn rctool__btn--ink" data-rctool-copytext>이 판정 텍스트로 복사</button>'
        '<div class="rctool__ics">'
        '<label class="rctool__dl" for="rctoolDate">점검일</label>'
        f'<input type="date" class="rctool__date" id="rctoolDate" data-rctool-date value="{_e(date)}" aria-label="해지 점검일">'
        '<button type="button" class="rctool__btn" data-rctool-ics>캘린더 알림 .ics</button>'
        '</div>'
        '</div>'
        '<p class="rctool__msg" data-rctool-msg role="status" aria-live="polite"></p>'
        '<p class="rctool__note">해지는 각 OTT 공식 앱·웹에서 직접 진행해요. 내려받은 .ics 파일을 캘린더 앱에서 열어 추가하면 점검일 09:00(KST) 알림이 등록돼요.</p>'
        '</div>'
        '</details>'
    )


if __name__ == "__main__":
    ds = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
    combos = [
        ("empty", {"otts": [], "none": False}),
        ("disney+", {"otts": ["disneyplus"], "none": False}),
        ("netflix", {"otts": ["netflix"], "none": False}),
        ("netflix+tving", {"otts": ["netflix", "tving"], "none": False}),
        ("all7", {"otts": [o["key"] for o in ds["otts"]], "none": False}),
        ("none", {"otts": [], "none": True}),
    ]
    for label, st in combos:
        m = compute_receipt(ds, PRICING, st)
        print(f"[{label}] monthly={m['monthly']} yearly={m['yearly']} top1={m['top1_on']}/{m['top1_total']} free={m['top1_free']} miss={m['top1_miss']} all={m['covered_all']}/{m['all_total']}({fmt_pct(m['covered_all_pct'])}%) per-title={m['cost_per_title']} classic={m['classic']}")
        print("   rx:", m["prescription"])
