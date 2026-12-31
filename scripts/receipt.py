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
        return {"kind": "first", "detail": detail, "text": f"✓ 이 브라우저에 저장됨 · {detail}"}
    same = (
        int(prev["monthly"]) == cur["monthly"] and int(prev["waste_yearly"]) == cur["waste_yearly"]
        and int(prev["covered"]) == cur["covered"] and str(prev["core"]) == cur["core"]
    )
    if same:
        extra = f" · {cur['covered']}편" if m["mode"] == "selected" else ""
        detail = f"지난번과 같은 판정 — {cur['core']}{extra}"
        return {"kind": "same", "detail": detail, "text": f"✓ 이 브라우저에 저장됨 · {detail}"}
    if str(prev["core"]) == cur["core"]:
        detail = f"지난번 {prev['core']} (커버 {int(prev['covered'])}편) → 지금 {cur['covered']}편"
    else:
        detail = f"지난번 {prev['core']} → 지금 {cur['core']}"
    return {"kind": "diff", "detail": detail, "text": f"✓ 이 브라우저에 저장됨 · {detail}"}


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
    result["pareto_text"] = "동일 예산 최강 조합 ✓" if pareto_optimal else ""
    result["pareto"] = pareto
    result["swap_apply_label"] = SWAP_APPLY_LABEL
    result["save_first"] = save_first
    # v13.2 — 이번 주 내 OTT 변동(WoW 실측) · 저장 스냅샷
    result["my_wow"] = compute_my_wow(dataset, st)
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


def status_html(m: dict, demo: bool = False, cmp: dict | None = None) -> str:
    """v13.2 — 영수증 맨 위 「저장 상태 & 지난주 대비 변동」 띠 (web/src/HeroApp.jsx StatusBand 와 같은 DOM·문장).
    · 예시 미리보기(demo)면 「예시 미리보기 — 저장 안 함」 (localStorage 에 쓰지 않는다)
    · 실제 선택이면 「✓ 이 브라우저에 저장됨 · 지난번 … → 지금 …」 (gr-ott:last_receipt 비교)
    · 두 번째 줄 = 이번 주 내 OTT 변동(WoW) — 누르면 부록 주간 탭 #wow 로 이동"""
    if demo:
        saved = (
            '<p class="rcpt__saved rcpt__saved--demo" data-rcpt-demo>'
            '<b>예시 미리보기</b> 티빙+디즈니+ 구독 중 가정 — 저장 안 함</p>'
        )
        kind = "demo"
    else:
        c = cmp if cmp is not None else compare_snapshot(None, m)
        saved = (
            f'<p class="rcpt__saved" data-rcpt-saved data-cmp="{_e(c["kind"])}">'
            '<b class="rcpt__savedk">✓ 이 브라우저에 저장됨</b> '
            f'<span data-saved-cmp>{_e(c["detail"])}</span></p>'
        )
        kind = c["kind"]
    w = m.get("my_wow") or compute_my_wow_none()
    return (
        f'<div class="rcpt__status" data-rcpt-status data-save="{_e(kind)}">'
        + saved + wow_html(w) + '</div>'
    )


def compute_my_wow_none() -> dict:
    return {
        "count": 0, "tracked": 0, "lead": None, "dir": None, "move": "", "label": "0편",
        "text": f"이번 주 내 OTT 변동 0편 · {REFRESH_LABEL}", "refresh": REFRESH_LABEL, "empty": True,
    }


def wow_html(w: dict) -> str:
    """v13.2 — 「이번 주 내 OTT 변동」 줄. 변동 있으면 「N편 순위 이동 · ▲ 제목 +K」, 없으면 「0편 · 매주 월요일 06:00 자동 갱신」."""
    n = int(w.get("count") or 0)
    lead = w.get("lead")
    if n > 0 and lead:
        up = w.get("dir") == "up"
        arrow = "▲" if up else "▼"
        signed = f"+{lead['delta']}" if lead["delta"] > 0 else str(lead["delta"])
        inner = (
            '<span class="rcpt__wowk">이번 주 내 OTT 변동:</span> '
            f'<b class="rcpt__wowc tabular">{n}편 순위 이동</b> '
            '<span class="rcpt__sep" aria-hidden="true">·</span> '
            f'<span class="rcpt__wowm"><b class="rcpt__wowv rcpt__wowv--{"up" if up else "down"}" aria-hidden="true">{arrow}</b> {_e(lead["title"])} <b class="rcpt__wowd tabular">{_e(signed)}</b></span>'
            f' <span class="rcpt__wowref" data-rcpt-refresh>↻ {REFRESH_LABEL}</span>'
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
            f'<span class="rcpt__wowref" data-rcpt-refresh>{REFRESH_LABEL}</span>'
        )
        attrs = 'data-rcpt-wow data-count="0" data-jump="weekly"'
    return (
        f'<button type="button" class="rcpt__wow" {attrs}>{inner}'
        '<span class="rcpt__wowgo" aria-hidden="true">›</span></button>'
    )


def receipt_html(m: dict, pricing: dict | None = None, demo: bool = False, sim: dict | None = None, cmp: dict | None = None) -> str:
    """v13 — 영수증 카드 SSR. demo=True 면 「예시 미리보기」 띠가 붙고, sim 이 있으면 상단이 해지 시뮬 결과 띠로 바뀐다.
    v13.2 — 헤더 아래 「저장 상태 & 지난주 대비 변동」 띠(status_html) · sim 중에는 교체 처방·파레토 ✓ 를 숨긴다."""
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
    foot = (
        '<footer class="rcpt__foot">'
        + bars
        + f'<p class="rcpt__src">출처: <a class="rcpt__srclink" href="{GENRANK_SOURCE_URL}" target="_blank" rel="noopener noreferrer" data-genrank-link="rankings">GenRank.com {_e(m["week_label"])} <span class="rcpt__srcarr" aria-hidden="true">↗</span></a> · 요금 확인 <span class="nw">{_e(checked)}</span> · {_e(basis)}</p>'
        + copy_btn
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
        f'<ul class="rcpt__items" data-rcpt-items>{items_block}</ul>{totals}{rx}{swap_block}'
        '<div class="rcpt__rule rcpt__rule--dash" aria-hidden="true"></div>'
        f'{foot}</div></aside>'
    )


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
            f'<b class="rcpt__pcname">{_e(s["label"])}</b>'
            f'<span class="rcpt__pccount tabular">{_e(s["count_label"])}</span>'
            f'<span class="rcpt__pcmeta">{_e(s["meta"])}</span>'
            '</button>'
        )
    chain = " → ".join(f'{s["cost_label"]} {s["count_label"]}' for s in steps)
    return (
        '<details class="rcpt__pareto" data-rcpt-pareto>'
        '<summary class="rcpt__pareto-sum"><span class="rcpt__pareto-k">파레토 최적 조합</span>'
        f'<span class="rcpt__pareto-v">예산별 최다 커버 {len(steps)}단계</span>'
        '<svg class="rcpt__pareto-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg></summary>'
        f'<p class="rcpt__pareto-chain">{_e(chain)}</p>'
        f'<div class="rcpt__pareto-list" role="group" aria-label="예산별 파레토 최적 조합 — 누르면 영수증에 적용">{"".join(btns)}</div>'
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
