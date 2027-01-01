#!/usr/bin/env python3
"""v9 「AI 사각지대 진단」 — data/dataset.json 만으로 계산하는 새 사실들.

원본 data/*.json 은 손대지 않는다. 여기서는 읽어서 세기만 한다.
web/src/logic.js 의 computeInsights(ds) 와 같은 규칙·같은 반올림(pct1 = half-up, 소수 1자리)을 쓴다.
"""
from __future__ import annotations

import re


def pct1(n: int, d: int) -> float:
    """소수 1자리 백분율 — half-up (JS Math.floor(n*1000/d + 0.5)/10 과 같다)."""
    if not d:
        return 0.0
    return ((2000 * n + d) // (2 * d)) / 10.0


def _r1(x: float) -> float:
    """소수 1자리 half-up 반올림 (양수)."""
    return int(x * 10 + 0.5) / 10.0


def fmt_pct(v: float) -> str:
    """75.0 → '75', 56.4 → '56.4'."""
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


def q_url(slug: str) -> str:
    return f"https://www.genrank.com/ko-kr/q/{slug}"


def compute_insights(ds: dict) -> dict:
    works = ds["works"]
    cats = ds["categories"]
    meta = ds["meta"]
    otts = [o["key"] for o in ds["otts"]]
    ott_name = {p["key"]: p["name"] for p in ds["providers"]}
    panel = {p["key"]: p for p in meta["panel"]}
    ref_year = int(str(meta.get("week_start") or meta.get("edition_date") or "")[:4])
    by_id = {w["id"]: w for w in works}
    by_title = {w["title"]: w for w in works}
    top1 = [by_id[i] for i in ds["top1_ids"] if i in by_id]

    # ── 1. AI 6곳 × OTT 편향 (K-드라마 model_mentions × 국내 OTT 확인 작품) ──
    kd = next(c for c in cats if c.get("model_mentions"))
    mm = kd["model_mentions"]
    order = mm["order"]
    rows = mm["rows"]
    mapped_rows = [r for r in rows if r["name"] in by_title and by_title[r["name"]].get("ott_keys")]
    unmapped_n = len(rows) - len(mapped_rows)
    ans_m = re.search(r"답변\s*(\d+)개", str(mm.get("unit") or ""))
    answers = int(ans_m.group(1)) if ans_m else 0
    bias_cols = ["netflix", "tving", "wavve", "watcha"]
    bias_rows = []
    for i, k in enumerate(order):
        den = sum(r["counts"][i] for r in mapped_rows)
        cells = []
        for o in bias_cols:
            n = sum(r["counts"][i] for r in mapped_rows if o in (by_title[r["name"]].get("ott_keys") or []))
            cells.append({"key": o, "n": n, "pct": pct1(n, den)})
        bias_rows.append({
            "key": k,
            "service": panel[k]["service"],
            "model": panel[k].get("model", ""),
            "weight": panel[k].get("weight"),
            "den": den,
            "cells": cells,
        })
    zeros_note = [ott_name[o] for o in otts if o not in bias_cols and all(
        sum(r["counts"][i] for r in mapped_rows if o in (by_title[r["name"]].get("ott_keys") or [])) == 0
        for i in range(len(order))
    )]

    def _hi_lo(col_idx):
        hi = max(bias_rows, key=lambda r: (r["cells"][col_idx]["pct"], -order.index(r["key"])))
        lo = min(bias_rows, key=lambda r: (r["cells"][col_idx]["pct"], order.index(r["key"])))
        return hi, lo

    t_hi, t_lo = _hi_lo(1)  # tving
    w_hi, w_lo = _hi_lo(2)  # wavve
    nf_all = all(r["cells"][0]["n"] == r["den"] for r in bias_rows)
    bias = {
        "catLabel": kd["label"],
        "catUrl": kd["genrank_url"],
        "window": mm.get("window", ""),
        "answers": answers,
        "mappedCount": len(mapped_rows),
        "unmappedCount": unmapped_n,
        "mappedTitles": [r["name"] for r in mapped_rows],
        "cols": [{"key": o, "name": ott_name[o]} for o in bias_cols],
        "zeroNote": " · ".join(zeros_note),
        "rows": bias_rows,
        "netflixAll": nf_all,
        "netflixPct": bias_rows[0]["cells"][0]["pct"] if bias_rows else 0.0,
        "tvingHi": {"service": t_hi["service"], "pct": t_hi["cells"][1]["pct"]},
        "tvingLo": {"service": t_lo["service"], "pct": t_lo["cells"][1]["pct"]},
        "wavveHi": {"service": w_hi["service"], "pct": w_hi["cells"][2]["pct"]},
        "wavveLo": {"service": w_lo["service"], "pct": w_lo["cells"][2]["pct"]},
    }

    # ── 2. 44편 공급 편중 (TMDB OTT 정보) ──
    per_ott = []
    for o in otts:
        n = sum(1 for w in works if o in (w.get("ott_keys") or []))
        per_ott.append({"key": o, "name": ott_name[o], "n": n, "pct": pct1(n, len(works)),
                        "top1": sum(1 for w in top1 if o in (w.get("ott_keys") or []))})
    with_ott = [w for w in works if w.get("ott_keys")]
    exclusive = [w for w in with_ott if len(w["ott_keys"]) == 1]
    ex_nf = [w for w in exclusive if w["ott_keys"][0] == "netflix"]
    platform_titles = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")  # v12.1 — viral.PLATFORM_TITLES 와 같은 집합
    no_ott_no_yt = [w for w in works if not w.get("ott_keys") and not w.get("yt_free")
                    and w.get("availability_checked") is not False and w["title"] not in platform_titles]
    supply = {
        "total": len(works),
        "withOtt": len(with_ott),
        "noOtt": len(works) - len(with_ott),
        "ytFree": sum(1 for w in works if w.get("yt_free")),
        "noOttNoYt": len(no_ott_no_yt),
        "noOttNoYtNames": [w["title"] for w in no_ott_no_yt],
        "exclusive": len(exclusive),
        "exclusivePct": pct1(len(exclusive), len(with_ott)),
        "exclusiveNetflix": len(ex_nf),
        "exclusiveNetflixPct": pct1(len(ex_nf), len(exclusive)),
        "perOtt": per_ott,
    }

    # ── 3. 시간 왜곡 (방영 연도) ──
    def _bucket_key(y):
        if y < 2000:
            return "~1999"
        if y <= 2009:
            return "2000~2009"
        if y <= 2019:
            return "2010~2019"
        return "2020~2026"

    bdefs = [("~1999", "1999년 이전"), ("2000~2009", "2000~2009"), ("2010~2019", "2010~2019"), ("2020~2026", "2020년 이후")]
    yworks = [w for w in works if isinstance(w.get("year"), int)]
    ytop1 = [w for w in top1 if isinstance(w.get("year"), int)]
    all_buckets = []
    top1_buckets = []
    for key, label in bdefs:
        n = sum(1 for w in yworks if _bucket_key(w["year"]) == key)
        all_buckets.append({"key": key, "label": label, "n": n, "pct": pct1(n, len(yworks))})
        n1 = sum(1 for w in ytop1 if _bucket_key(w["year"]) == key)
        top1_buckets.append({"key": key, "label": label, "n": n1, "pct": pct1(n1, len(ytop1))})
    avg_year_all = sum(w["year"] for w in yworks) / len(yworks)
    avg_year_top1 = sum(w["year"] for w in ytop1) / len(ytop1)
    cat_ages = []
    for c in cats:
        ys = [by_id[t["work"]]["year"] for t in c["top"] if isinstance(by_id[t["work"]].get("year"), int)]
        if not ys:
            continue
        av = sum(ys) / len(ys)
        cat_ages.append({"key": c["key"], "label": c["label"], "avgYear": _r1(av), "avgAge": _r1(ref_year - av),
                         "url": c["genrank_url"]})
    oldest = max(cat_ages, key=lambda x: (x["avgAge"], x["avgYear"]))
    newest = min(cat_ages, key=lambda x: (x["avgAge"], x["avgYear"]))
    recent = all_buckets[-1]
    time_ = {
        "allN": len(works),
        "yearKnown": len(yworks),
        "missingYear": len(works) - len(yworks),
        "missingYearNames": [w["title"] for w in works if not isinstance(w.get("year"), int)],
        "buckets": all_buckets,
        "top1Buckets": top1_buckets,
        "top1N": len(ytop1),
        "avgAgeAll": _r1(ref_year - avg_year_all),
        "avgAgeTop1": _r1(ref_year - avg_year_top1),
        "oldest": oldest,
        "newest": newest,
        "recentN": recent["n"],
        "recentPct": recent["pct"],
    }

    # ── 4. 표심 격차 (K-드라마 6곳 언급 매트릭스) ──
    unanimous = [r for r in rows if all(c > 0 for c in r["counts"])]
    split_rows = []
    for r in rows:
        hi = max(range(len(r["counts"])), key=lambda i: (r["counts"][i], -i))
        lo = min(range(len(r["counts"])), key=lambda i: (r["counts"][i], i))
        split_rows.append({"work": r["name"], "hiKey": order[hi], "hiService": panel[order[hi]]["service"],
                           "hi": r["counts"][hi], "loKey": order[lo], "loService": panel[order[lo]]["service"],
                           "lo": r["counts"][lo], "spread": r["counts"][hi] - r["counts"][lo]})
    most_split = max(split_rows, key=lambda x: (x["spread"], -rows.index(next(r for r in rows if r["name"] == x["work"]))))
    # 최다 단일 언급
    best = None
    for r in rows:
        for i, c in enumerate(r["counts"]):
            if best is None or c > best[0]:
                best = (c, r["name"], i)
    max_cnt, max_work, max_i = best
    service_totals = [sum(r["counts"][i] for r in rows) for i in range(len(order))]
    grand_total = sum(service_totals)
    zero_by_model = []
    for i, k in enumerate(order):
        zs = [r["name"] for r in rows if r["counts"][i] == 0]
        zero_by_model.append({"key": k, "service": panel[k]["service"], "zeros": len(zs), "names": zs})
    zero_model = max(zero_by_model, key=lambda x: (x["zeros"], -order.index(x["key"])))
    over = None
    for i, k in enumerate(order):
        for r in rows:
            if r["counts"][i] <= 0:
                continue
            share = r["counts"][i] / service_totals[i]
            overall = sum(r["counts"]) / grand_total
            idx = share / overall
            if over is None or idx > over[0]:
                over = (idx, k, i, r, share, overall)
    o_idx, o_key, o_i, o_row, o_share, o_overall = over
    # 이번 주 최대 급상승 (previous_rank → rank)
    surges = []
    for c in cats:
        for t in c["top"]:
            prev = t.get("previous_rank")
            if prev and prev != t["rank"]:
                surges.append({"id": t["work"], "title": by_id[t["work"]]["title"], "catLabel": c["label"],
                               "catUrl": c["genrank_url"], "url": by_id[t["work"]]["genrank_url"],
                               "prev": prev, "rank": t["rank"], "gain": prev - t["rank"]})
    surge = max(surges, key=lambda x: x["gain"])
    gap = {
        "catLabel": kd["label"],
        "catUrl": kd["genrank_url"],
        "answers": answers,
        "worksN": len(rows),
        "unanimous": len(unanimous),
        "mostSplit": most_split,
        "maxSingle": {"work": max_work, "service": panel[order[max_i]]["service"], "count": max_cnt,
                      "serviceTotal": service_totals[max_i], "pctOfService": pct1(max_cnt, service_totals[max_i]),
                      "answers": answers, "pctOfAnswers": pct1(max_cnt, answers)},
        "zeroModel": zero_model,
        "overindex": {"service": panel[o_key]["service"], "work": o_row["name"], "index": _r1(o_idx),
                      "count": o_row["counts"][o_i], "modelTotal": service_totals[o_i],
                      "sharePct": pct1(o_row["counts"][o_i], service_totals[o_i]),
                      "overallPct": pct1(sum(o_row["counts"]), grand_total)},
        "surge": surge,
    }
    # ── 5. 분야별 GenRank 원문 ──
    categories = [{"key": c["key"], "label": c["label"], "url": c["genrank_url"]} for c in cats]

    return {
        "week": meta.get("week_label", ""),
        "verified": meta.get("availability_verified_at", ""),
        "refYear": ref_year,
        "bias": bias,
        "supply": supply,
        "time": time_,
        "gap": gap,
        "categories": categories,
    }


def discover_cards(ins: dict) -> list[dict]:
    """홈 「AI 사각지대 발견」 스트립 3장 — 숫자는 모두 ins 에서 나온다."""
    t = ins["time"]
    b = ins["bias"]
    g = ins["gap"]
    s = g["surge"]
    return [
        {
            "key": "time",
            "kicker": "AI 시간 왜곡",
            "big": f"{t['oldest']['label']}는 평균 {t['oldest']['avgAge']:.1f}년 전 작품",
            "desc": f"{t['oldest']['label']} 1~5위 평균 {t['oldest']['avgYear']:.1f}년작 · {t['newest']['label']}는 {t['newest']['avgAge']:.1f}년({t['newest']['avgYear']:.1f}년작)",
            "srcLabel": f"근거 원문 · GenRank {t['oldest']['label']} ↗",
            "url": t["oldest"]["url"],
        },
        {
            "key": "bias",
            "kicker": "AI 6곳 편향",
            "big": f"티빙 언급 비중 {fmt_pct(b['tvingHi']['pct'])}% vs {fmt_pct(b['tvingLo']['pct'])}%",
            "desc": f"{b['tvingHi']['service']} {fmt_pct(b['tvingHi']['pct'])}% · {b['tvingLo']['service']} {fmt_pct(b['tvingLo']['pct'])}% — K-드라마 상위 10편 중 OTT 확인 {b['mappedCount']}편 기준",
            "srcLabel": f"근거 원문 · GenRank {b['catLabel']} ↗",
            "url": b["catUrl"],
        },
        {
            "key": "surge",
            "kicker": "이번 주 급상승",
            "big": f"지난주 {s['prev']}위 → 이번 주 {s['rank']}위",
            "desc": f"「{s['title']}」 · {s['catLabel']} · +{s['gain']}계단",
            "srcLabel": f"근거 원문 · GenRank 「{s['title']}」 ↗",
            "url": s["url"],
        },
    ]
