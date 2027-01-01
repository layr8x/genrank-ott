#!/usr/bin/env python3
"""v12 — AI 반전 퀴즈 3문항 + 이번 주 순위 급변(WoW) 미니 보드.

모든 문장·숫자는 data/dataset.json 실측값에서만 계산한다.
web/src/viral.js 의 computeViral(ds) 와 같은 규칙·같은 반올림(half-up)을 쓴다.
data/*.json 은 읽기만 한다.
"""
from __future__ import annotations

# v12.1 — 04 데이터 출처 Q4 와 같은 플랫폼명(작품이 아니라 OTT 서비스 이름) 목록.
# GenRank 원본이 '넷플릭스'(다큐멘터리 시리즈 4위)처럼 플랫폼명을 작품 엔티티로 잡은 경우를
# data/ 는 건드리지 않고 WoW 순위 변동에서 제외한다. build_site.PLATFORM_TITLES 와 같은 집합.
PLATFORM_TITLES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")


def is_platform_title(title: str) -> bool:
    """작품이 아니라 OTT 플랫폼 이름인 항목인지."""
    return str(title or "").strip() in PLATFORM_TITLES


def pct1(n: int, d: int) -> float:
    """소수 1자리 백분율 — half-up (insights.py · JS 와 같다)."""
    if not d:
        return 0.0
    return ((2000 * n + d) // (2 * d)) / 10.0


def r1(x: float) -> float:
    """소수 1자리 half-up 반올림 (양수)."""
    return int(x * 10 + 0.5) / 10.0


def fmt_num(v: float) -> str:
    """75.0 → '75', 56.4 → '56.4'."""
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


def compute_viral(ds: dict) -> dict:
    works = ds["works"]
    cats = ds["categories"]
    meta = ds["meta"]
    panel = {p["key"]: p for p in meta["panel"]}
    by_id = {w["id"]: w for w in works}
    by_title = {w["title"]: w for w in works}
    ref_year = int(str(meta.get("week_start") or meta.get("edition_date") or "2026")[:4])
    week = meta.get("week_label") or ""

    # ── 1. 시간 왜곡 — 분야별 1~5위 평균 방영 연도/나이 ──
    cat_ages = []
    for ci, c in enumerate(cats):
        ys = [by_id[t["work"]]["year"] for t in c["top"] if isinstance(by_id[t["work"]].get("year"), int)]
        if not ys:
            continue
        avg = sum(ys) / len(ys)
        cat_ages.append({
            "key": c["key"], "label": c["label"], "url": c["genrank_url"],
            "avg_year": r1(avg), "avg_age": r1(ref_year - avg), "ci": ci,
        })
    oldest = max(cat_ages, key=lambda x: (x["avg_age"], x["avg_year"], -x["ci"]))
    newest = min(cat_ages, key=lambda x: (x["avg_age"], x["avg_year"], x["ci"]))

    # ── 2. AI 편향 — K-드라마 상위 10편 × 6곳 언급에서 '티빙' 비중 ──
    kd = next(c for c in cats if c.get("model_mentions"))
    mm = kd["model_mentions"]
    order = mm["order"]
    rows = mm["rows"]
    mapped = [r for r in rows if r["name"] in by_title and (by_title[r["name"]].get("ott_keys") or [])]
    bias_rows = []
    for i, k in enumerate(order):
        den = sum(r["counts"][i] for r in mapped)
        n = sum(r["counts"][i] for r in mapped if "tving" in (by_title[r["name"]].get("ott_keys") or []))
        bias_rows.append({
            "key": k, "service": panel[k]["service"], "model": panel[k].get("model", ""),
            "n": n, "den": den, "pct": pct1(n, den), "idx": i,
        })
    hi = max(bias_rows, key=lambda x: (x["pct"], -x["idx"]))
    lo = min(bias_rows, key=lambda x: (x["pct"], x["idx"]))
    ratio = r1(hi["pct"] / lo["pct"]) if lo["pct"] > 0 else 0.0

    # ── 3. 이번 주 급변(WoW) — previous_rank 가 있는 분야 1~5위 가운데 실제 작품만 ──
    tracked = 0
    changed = 0
    tracked_cats: list[str] = []
    excluded: list[str] = []
    ups: list[dict] = []
    downs: list[dict] = []
    seq = 0
    for ci, c in enumerate(cats):
        cat_has_prev = False
        for ti, t in enumerate(c["top"]):
            prev = t.get("previous_rank")
            if prev is None:
                continue
            cat_has_prev = True
            w = by_id[t["work"]]
            # v12.1 — 플랫폼명(예: 「넷플릭스」)은 작품이 아니므로 WoW 모집단에서 뺀다.
            if is_platform_title(w["title"]):
                if w["title"] not in excluded:
                    excluded.append(w["title"])
                continue
            tracked += 1
            item = {
                "id": w["id"], "title": w["title"], "cat": c["label"],
                "prev": int(prev), "rank": int(t["rank"]), "delta": int(prev) - int(t["rank"]),
                "url": w.get("genrank_url") or c["genrank_url"], "caturl": c["genrank_url"],
                "seq": seq, "ci": ci, "ti": ti,
            }
            seq += 1
            if item["delta"] > 0:
                changed += 1
                ups.append(item)
            elif item["delta"] < 0:
                changed += 1
                downs.append(item)
        if cat_has_prev:
            tracked_cats.append(c["label"])

    ups.sort(key=lambda x: (-x["delta"], x["rank"], x["ci"], x["ti"]))
    downs.sort(key=lambda x: (x["delta"], x["rank"], x["ci"], x["ti"]))
    top_ups = ups[:3]
    top_downs = downs[:3]
    surge = ups[0] if ups else None

    def _public(x: dict) -> dict:
        return {k: x[k] for k in ("id", "title", "cat", "prev", "rank", "delta", "url", "caturl")}

    quiz = []
    quiz.append({
        "key": "time",
        "tab": "시간 왜곡",
        "kicker": "시간 왜곡 반전",
        "question": f"AI 6곳이 {oldest['label']} 1~5위로 꼽은 작품, 평균 몇 년 전 작품일까요?",
        "answer": f"{oldest['avg_age']:.1f}년 전",
        "answer_sub": f"{oldest['avg_year']:.1f}년작",
        "detail": (
            f"가장 오래된 분야 {oldest['label']} 1~5위 평균 {oldest['avg_year']:.1f}년작. "
            f"가장 최근 {newest['label']}는 {newest['avg_age']:.1f}년 전({newest['avg_year']:.1f}년작)이에요."
        ),
        "url": oldest["url"],
        "src_label": f"GenRank {oldest['label']} 원문 ↗",
    })
    quiz.append({
        "key": "bias",
        "tab": "AI 편향",
        "kicker": "AI 편향 반전",
        "question": "같은 K-드라마를 물어도 AI에 따라 '티빙' 언급 비중이 몇 배나 다를까요?",
        "answer": f"{hi['service']} {fmt_num(hi['pct'])}% vs {lo['service']} {fmt_num(lo['pct'])}%",
        "answer_sub": f"{fmt_num(ratio)}배 차이",
        "detail": (
            f"K-드라마 상위 10편 중 국내 OTT 확인 {len(mapped)}편 기준 — "
            f"{hi['service']} 티빙 언급 {hi['n']}/{hi['den']} vs {lo['service']} {lo['n']}/{lo['den']}. "
            "같은 작품을 물어도 AI마다 보는 OTT가 달라요."
        ),
        "url": kd["genrank_url"],
        "src_label": f"GenRank {kd['label']} 원문 ↗",
    })
    if surge:
        quiz.append({
            "key": "wow",
            "tab": "이번 주 급변",
            "kicker": "이번 주 급변 반전",
            "question": f"지난주 {surge['prev']}위였다가 이번 주({week}) {surge['rank']}위로 뛴 작품은?",
            "answer": f"「{surge['title']}」",
            "answer_sub": f"+{surge['delta']}계단",
            "detail": f"{surge['cat']} · 지난주 {surge['prev']}위 → 이번 주 {surge['rank']}위 · GenRank.com {week}",
            "url": surge["url"],
            "src_label": f"GenRank 「{surge['title']}」 원문 ↗",
        })

    no_prev_cats = [c["label"] for c in cats if c["label"] not in tracked_cats]
    # v12.1 — 히어로 왼쪽 「이번 주 한눈에」 요약 — 1위 평균 나이 · 지난주 대비 변동 편수.
    top1_years = [by_id[i]["year"] for i in ds["top1_ids"] if i in by_id and isinstance(by_id[i].get("year"), int)]
    top1_avg_year = sum(top1_years) / len(top1_years) if top1_years else 0.0
    week_summary = {
        "week": week,
        "top1_n": len(top1_years),
        "avg_year": r1(top1_avg_year),
        "avg_age": r1(ref_year - top1_avg_year),
        "changed": changed,
        "tracked": tracked,
    }
    wow = {
        "week": week,
        "tracked": tracked,
        "changed": changed,
        "cats": len(tracked_cats),
        "excluded": excluded,
        "no_prev_cats": no_prev_cats,
        "ups": [_public(x) for x in top_ups],
        "downs": [_public(x) for x in top_downs],
        # v13.3 — WoW 보드 「전체 변동 목록」: TOP3 밖 변동작(예: 지구마불 세계여행 +2)까지 전부.
        # 영수증 「이번 주 내 OTT 변동」이 가리키는 대표 이동 작품은 언제나 이 전체 목록 안에 있다.
        "all_ups": [_public(x) for x in ups],
        "all_downs": [_public(x) for x in downs],
        "surge": _public(surge) if surge else None,
        "refresh": "매주 월요일 06:00 자동 갱신 — 다음 주 순위 변동도 확인하세요",
    }
    return {"quiz": quiz, "wow": wow, "week_summary": week_summary}


if __name__ == "__main__":
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    ds = json.loads((root / "data/dataset.json").read_text(encoding="utf-8"))
    out = compute_viral(ds)
    print(json.dumps(out, ensure_ascii=False, indent=1))
