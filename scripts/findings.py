#!/usr/bin/env python3
"""v16 — 「AI 추천 감사」 데이터 발견 4가지 (요금÷편수를 넘는 실측).

data/dataset.json · web/src/ott_pricing.json 만 읽어서 세기만 한다(원본 data/*.json 무수정).
web/src/findings.js 와 같은 규칙·같은 반올림·같은 문장. scripts/verify_findings.py 가
① data/snapshots/2026-12-27.json + data/availability.json + data/match.json 원문에서
   독립(naive) 재계산한 값과 ② 이 모듈 ③ Node(findings.js) ④ 빌드된 index.html SSR
네 갈래를 서로 대조한다(불일치 0).

발견 4가지:
  01 시간 왜곡 — AI 1위 9편 평균 12.4년 전 작품, 2023년 이후 0편
  02 표심 격차 — K-드라마 1위 「갯마을 차차차」를 네이버 AI탭은 답변 32개에서 0회 언급
  03 접근성 격차 — AI 1~5위 44편 중 디즈니+ 0편 · 라프텔 0편, 넷플릭스 25편(1위 7/9)
  04 순위 고착 — 지난주에도 1위였던 8곳 중 7곳이 이번 주 그대로
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECENT_YEAR = 2020
NEW_YEAR = 2023
PLATFORM_TITLES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")
ALLTIME_QUESTION = {
    "slug": "korean-dramas-all-time-ko",
    "text": "역대 최고의 한국 드라마는?",
    "url": "https://www.genrank.com/ko-kr/q/korean-dramas-all-time-ko",
}


def _r1(x: float) -> float:
    return int(x * 10 + 0.5) / 10.0


def _pct1(n: int, d: int) -> float:
    if not d:
        return 0.0
    return int(n * 1000 / d + 0.5) / 10.0


def _f1(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


def _won(n: int) -> str:
    return f"₩{int(n):,}"


def _pct(p: float) -> str:
    return _f1(p)


def compute_findings(ds: dict, pricing: dict) -> dict:
    works = ds["works"]
    by_id = {w["id"]: w for w in works}
    top1 = [by_id[i] for i in ds["top1_ids"] if i in by_id]
    cats = ds["categories"]
    meta = ds["meta"]
    names = {p["key"]: p["name"] for p in ds["providers"]}
    panel = {p["key"]: p for p in meta["panel"]}
    ref_year = int(str(meta.get("week_start") or meta.get("edition_date") or "2026")[:4])
    week = meta.get("week_label", "")
    verified = meta.get("availability_verified_at", "")
    top1_n = len(top1)
    w_all = len(works)

    def link(kind: str, label: str, url: str) -> dict:
        return {"kind": kind, "label": label, "url": url}

    # ── 01 시간 왜곡 ────────────────────────────────────────────────────────
    y1 = [(w["year"], w) for w in top1 if isinstance(w.get("year"), int)]
    ys1 = [y for y, _ in y1]
    avg_year = _r1(sum(ys1) / len(ys1))
    avg_age = _r1(ref_year - sum(ys1) / len(ys1))
    newest_year, newest_w = max(y1, key=lambda t: (t[0], -top1.index(t[1])))
    oldest_year, oldest_w = min(y1, key=lambda t: (t[0], top1.index(t[1])))
    wy = [w["year"] for w in works if isinstance(w.get("year"), int)]
    recent_all = sum(1 for y in wy if y >= RECENT_YEAR)
    recent_all_pct = _pct1(recent_all, len(wy))
    recent_top1_new = sum(1 for y in ys1 if y >= NEW_YEAR)
    kd = next(c for c in cats if c["key"] == "content-tv-kdramas")
    kd_url = kd["genrank_url"]
    # v16.1 — 카드 본문을 0.5초에 스캔되는 짧은 핵심 줄 3개(points)로 나눈다. detail 은 그 줄들을 "\n" 으로 이은 값.
    t_points = [
        f"1위 {top1_n}편 평균 {_f1(avg_year)}년작 → {ref_year}년 기준 {_f1(avg_age)}년 전",
        f"최신 {newest_year}년 「{newest_w['title']}」 · 최고령 {oldest_year}년 「{oldest_w['title']}」({ref_year - oldest_year}년 전)",
        f"연도 확인 {len(wy)}편 중 {recent_all}편({_pct(recent_all_pct)}%)이 {RECENT_YEAR}년 이후 · 1위 {top1_n}편 중 {NEW_YEAR}년 이후 {recent_top1_new}편",
    ]
    f_time = {
        "key": "time",
        "no": "01",
        "kicker": "시간 왜곡",
        "big": f"{_f1(avg_age)}년",
        "bigk": f"AI 1위 {top1_n}편 평균 나이",
        "title": f"AI가 1위로 뽑은 {top1_n}편, 평균 {_f1(avg_year)}년작 — {NEW_YEAR}년 이후 {recent_top1_new}편",
        "points": t_points,
        "detail": "\n".join(t_points),
        "facts": [
            {"v": f"{_f1(avg_year)}년", "k": f"9개 분야 1위 {top1_n}편(제작연도 확인 {len(ys1)}/{top1_n}) 평균 제작연도"},
            {"v": f"{recent_top1_new}편", "k": f"{NEW_YEAR}년 이후 1위"},
            {"v": f"{ref_year - oldest_year}년 전", "k": f"최고령 1위 「{oldest_w['title']}」({oldest_year})"},
        ],
        "links": [
            link("work", f"「{newest_w['title']}」", newest_w["genrank_url"]),
            link("work", f"「{oldest_w['title']}」", oldest_w["genrank_url"]),
            link("category", f"{kd['label']} 분야", kd_url),
        ],
    }

    # ── 02 표심 격차 (K-드라마 6곳 언급 매트릭스) ─────────────────────────────
    mm = kd["model_mentions"]
    order = mm["order"]
    rows = mm["rows"]
    m = re.search(r"답변\s*(\d+)개", str(mm.get("unit") or ""))
    answers = int(m.group(1)) if m else 0
    kd_top1 = by_id[kd["top"][0]["work"]]
    row1 = next(r for r in rows if r["name"] == kd_top1["title"])
    c = {k: row1["counts"][i] for i, k in enumerate(order)}
    spread_row, spread_hi_i, spread_lo_i = None, 0, 0
    for r in rows:
        hi_i = max(range(len(r["counts"])), key=lambda i: (r["counts"][i], -i))
        lo_i = min(range(len(r["counts"])), key=lambda i: (r["counts"][i], i))
        sp = r["counts"][hi_i] - r["counts"][lo_i]
        if spread_row is None or sp > spread_row[0]:
            spread_row = (sp, r, hi_i, lo_i)
    sp, srow, s_hi_i, s_lo_i = spread_row
    totals = [sum(r["counts"][i] for r in rows) for i in range(len(order))]
    tot = {k: totals[i] for i, k in enumerate(order)}
    cells = len(rows) * len(order)
    s_points = [
        f"표본 {mm.get('window', '')} · ChatGPT {c['chatgpt']}회 · 구글 AI 개요 {c['google_aio']}회 · Gemini {c['gemini']}회 · Claude {c['claude']}회",
        f"격차 최대 「{srow['name']}」 — {panel[order[s_hi_i]]['service']} {srow['counts'][s_hi_i]}회 vs {panel[order[s_lo_i]]['service']} {srow['counts'][s_lo_i]}회",
        f"6곳 중 Gemini {tot['gemini']}회(최다) · ChatGPT {tot['chatgpt']}회 · … · {panel['naver_tab']['service']} {tot['naver_tab']}회(최소) — 곳별 합산 ({len(rows)}편×{len(order)}곳={cells}칸)",
    ]
    f_split = {
        "key": "split",
        "no": "02",
        "kicker": "표심 격차",
        "big": f"{c['naver_tab']}회",
        "bigk": f"「{kd_top1['title']}」 × {panel['naver_tab']['service']} (답변 {answers}개)",
        "title": f"K-드라마 1위 「{kd_top1['title']}」 — {panel['naver_tab']['service']}은 답변 {answers}개에서 {c['naver_tab']}회 언급",
        "points": s_points,
        "detail": "\n".join(s_points),
        "facts": [
            {"v": f"{c['naver_tab']}회", "k": f"{panel['naver_tab']['service']} × 「{kd_top1['title']}」"},
            {"v": f"{c['naver_briefing']}회", "k": f"{panel['naver_briefing']['service']} × 「{kd_top1['title']}」"},
            {"v": f"{srow['counts'][s_hi_i]} vs {srow['counts'][s_lo_i]}", "k": f"「{srow['name']}」 {panel[order[s_hi_i]]['service']} vs {panel[order[s_lo_i]]['service']}"},
        ],
        "links": [
            link("category", f"{kd['label']} 분야", kd_url),
            link("work", f"「{kd_top1['title']}」", kd_top1["genrank_url"]),
            link("question", f"질문 «{ALLTIME_QUESTION['text']}»", ALLTIME_QUESTION["url"]),
        ],
    }

    # ── 03 접근성 격차 (44편 OTT 대조) ───────────────────────────────────────
    per = {o: sum(1 for w in works if o in (w.get("ott_keys") or [])) for o in names}
    per_pct = {o: _pct1(per[o], w_all) for o in names}
    nf_top1 = sum(1 for w in top1 if "netflix" in (w.get("ott_keys") or []))
    without_nf = [w for w in top1 if "netflix" not in (w.get("ott_keys") or [])]
    without_txt = " · ".join((f"유튜브 무료 「{w['title']}」" if (w.get("yt_free") and not w.get("ott_keys")) else f"「{w['title']}」") for w in without_nf)
    # v16.2 R2 — 「어디에도 없음」은 확인된 작품만 센다. availability_checked 가 False 인 작품은 「확인 중」으로 따로 적는다.
    # (data/availability.json · dataset.availability_checked: 확인된 미제공 3편 = The Wire · 플래닛 어스 2 · 차마고도, 확인 중 1편 = 유 퀴즈 온 더 블록)
    _unavail = [w for w in works if not w.get("ott_keys") and not w.get("yt_free") and w["title"] not in PLATFORM_TITLES]
    no_any = [w for w in _unavail if w.get("availability_checked") is not False]
    pending = [w for w in _unavail if w.get("availability_checked") is False]
    no_any_pct = _pct1(len(no_any), w_all)
    pending_txt = " · ".join(f"「{w['title']}」" for w in pending)
    pd = int(pricing["otts"]["disneyplus"]["price"])
    pl = int(pricing["otts"]["laftel"]["price"])
    a_points = [
        f"TMDB {verified} 확인 {w_all}편 — 넷플릭스 {per['netflix']}편({_pct(per_pct['netflix'])}%) · 티빙 {per['tving']}편({_pct(per_pct['tving'])}%) · 왓챠 {per['watcha']}편({_pct(per_pct['watcha'])}%) · 웨이브 {per['wavve']}편({_pct(per_pct['wavve'])}%) · 쿠팡플레이 {per['coupangplay']}편({_pct(per_pct['coupangplay'])}%) · 디즈니+ {per['disneyplus']}편 · 라프텔 {per['laftel']}편".replace("편(", "편(").replace(") · ", ")·").replace("편 · ", "편·"),
        f"넷플릭스 없이 볼 수 있는 1위는 {top1_n}편 중 {len(without_nf)}편({without_txt})뿐이에요",
        f"확인된 국내 OTT·유튜브 미제공 {len(no_any)}편({_pct(no_any_pct)}%) · 확인 중 {len(pending)}편({pending_txt})",
    ]
    f_access = {
        "key": "access",
        "no": "03",
        "kicker": "접근성 격차",
        "big": f"{per['disneyplus']}편",
        "bigk": f"디즈니+(월 {_won(pd)}) · 라프텔(월 {_won(pl)})에서 볼 수 있는 AI 1~5위 {w_all}편",
        "title": f"AI 1~5위 {w_all}편 중 디즈니+ {per['disneyplus']}편\u00a0· 라프텔 {per['laftel']}편 — 넷플릭스는 {per['netflix']}편",
        "points": a_points,
        "detail": "\n".join(a_points),
        "facts": [
            {"v": f"{per['disneyplus']}편", "k": f"디즈니+ (월 {_won(pd)})"},
            {"v": f"{per['laftel']}편", "k": f"라프텔 (월 {_won(pl)})"},
            {"v": f"{nf_top1}/{top1_n}", "k": "넷플릭스가 커버하는 1위"},
        ],
        "links": [
            link("work", f"「{by_id['breaking-bad']['title']}」", by_id["breaking-bad"]["genrank_url"]),
            link("work", f"「{by_id['fma-brotherhood']['title']}」", by_id["fma-brotherhood"]["genrank_url"]),
            link("work", f"「{by_id['pinggyego']['title']}」", by_id["pinggyego"]["genrank_url"]),
        ],
    }

    # ── 04 순위 고착 (지난주 대비) ───────────────────────────────────────────
    top1_comparable = []
    top1_kept = 0
    changed_cats = []
    fresh_cats = []
    for cat in cats:
        tops = cat["top"]
        prev0 = tops[0].get("previous_rank")
        if prev0 is not None:
            top1_comparable.append(cat)
            if prev0 == 1:
                top1_kept += 1
            else:
                changed_cats.append(cat)
        if all(t.get("previous_rank") is None for t in tops):
            fresh_cats.append(cat)
    # 44편(작품) 기준 — 한 작품이 두 분야에 오른 경우(유 퀴즈)도 한 편으로 센다.
    comparable_works = 0
    all_changed = 0
    pm1 = 0
    for w in works:
        apps = [a for a in (w.get("appearances") or []) if a.get("previous_rank") is not None]
        if not apps:
            continue
        comparable_works += 1
        if any(a["previous_rank"] != a["rank"] for a in apps):
            all_changed += 1
            if all(abs(a["previous_rank"] - a["rank"]) == 1 for a in apps if a["previous_rank"] != a["rank"]):
                pm1 += 1
    unchanged = comparable_works - all_changed
    cc = changed_cats[0] if changed_cats else cats[0]
    cc_new = by_id[cc["top"][0]["work"]]
    cc_old = by_id[cc["top"][1]["work"]]
    fresh_txt = (" " + "·".join(c["label"] for c in fresh_cats) + "는 이번 주 첫 측정이에요.") if fresh_cats else ""
    fo_points = [
        f"비교되는 {len(top1_comparable)}개 분야 중 {top1_kept}개 분야({_pct(_pct1(top1_kept, len(top1_comparable)))}%) 1위 유지 — 자리가 바뀐 곳은 {cc['label']} 한 개 분야뿐이에요(「{cc_new['title']}」 ▲1 ↔ 「{cc_old['title']}」 ▼1)",
        f"{fresh_txt.strip() or '첫 측정 분야 없음'}",
        f"비교 가능한 {comparable_works}편 중 {unchanged}편({_pct(_pct1(unchanged, comparable_works))}%) 순위 그대로 · 바뀐 {all_changed}편 중 {pm1}편({_pct(_pct1(pm1, all_changed))}%)은 위아래 1칸 맞바꾸기",
    ]
    f_fossil = {
        "key": "fossil",
        "no": "04",
        "kicker": "순위 고착",
        "big": f"{top1_kept}/{len(top1_comparable)}",
        "bigk": "지난주에도 1위였던 분야 중 이번 주에도 1위",
        "title": f"지난주에도 1위였던 {len(top1_comparable)}개 분야 중 {top1_kept}개 분야가 이번 주 그대로 1위",
        "points": fo_points,
        "detail": "\n".join(fo_points),
        "facts": [
            {"v": f"{top1_kept}/{len(top1_comparable)}", "k": "지난주 1위 유지"},
            {"v": f"{unchanged}/{comparable_works}편", "k": "순위 그대로"},
            {"v": f"{pm1}/{all_changed}편", "k": "±1칸 맞바꾸기"},
        ],
        "links": [
            link("category", f"{cc['label']} 분야", cc["genrank_url"]),
            link("work", f"「{cc_new['title']}」", cc_new["genrank_url"]),
            link("work", f"「{cc_old['title']}」", cc_old["genrank_url"]),
        ],
    }

    # ── 05 전원 합의 vs 외톨이 (K-드라마 6곳 언급 매트릭스 — 플랫폼명 오인 1건 제외) ──
    kd_rows = [r for r in rows if r["name"] not in PLATFORM_TITLES]
    panel_n = len(order)
    unanimous = [r for r in kd_rows if all(x > 0 for x in r["counts"])]
    five_only = [r for r in kd_rows if sum(1 for x in r["counts"] if x > 0) == panel_n - 1]
    lone = [r for r in kd_rows if sum(1 for x in r["counts"] if x > 0) == 1]
    kd_works_n = len(kd_rows)
    unan_pct = _pct1(len(unanimous), kd_works_n)
    five_pct = _pct1(len(five_only), kd_works_n)
    zero_panels = []
    for i, k in enumerate(order):
        zeros = [r["name"] for r in kd_rows if r["counts"][i] == 0]
        if zeros:
            zero_panels.append((k, zeros))
    zero_k, zero_names = zero_panels[0] if zero_panels else (order[0], [])
    zero_total = sum(1 for r in kd_rows if r["counts"][order.index(zero_k)] == 0)
    top_mentions = max(kd_rows, key=lambda r: (sum(r["counts"]), -kd_rows.index(r)))
    top_mentions_sum = sum(top_mentions["counts"])
    kd_top_row = next(r for r in kd_rows if r["name"] == kd_top1["title"])
    kd_top_sum = sum(kd_top_row["counts"])
    five_txt = " · ".join(f"「{r['name']}」 {sum(r['counts'])}회" for r in five_only)
    c_points = [
        f"K-드라마 상위 10편 중 플랫폼명 오인 1건(「넷플릭스」) 제외 {kd_works_n}편 — AI {panel_n}곳 전원 언급 {len(unanimous)}편({_pct(unan_pct)}%) · {panel_n - 1}곳 언급 {len(five_only)}편({_pct(five_pct)}%) · 1곳만 언급 {len(lone)}편",
        f"{panel_n - 1}곳만 언급한 {len(five_only)}편({five_txt}) — 빠진 한 곳은 셋 다 {panel[zero_k]['service']}(답변 {answers}개에서 0회)",
        f"전원 합의작 중 언급 최다 「{top_mentions['name']}」 {top_mentions_sum}회 — K-드라마 1위 「{kd_top1['title']}」 {kd_top_sum}회보다 많아요",
    ]
    f_consensus = {
        "key": "consensus",
        "no": "05",
        "kicker": "합의 vs 외톨이",
        "big": f"{len(unanimous)}/{kd_works_n}편",
        "bigk": f"K-드라마 상위 {kd_works_n}편 중 AI {panel_n}곳 전원 언급 (답변 {answers}개)",
        "title": f"AI {panel_n}곳 전원이 입을 모은 작품 {len(unanimous)}편 — 1곳만 언급한 외톨이 추천 {len(lone)}편",
        "points": c_points,
        "detail": "\n".join(c_points),
        "facts": [
            {"v": f"{len(unanimous)}/{kd_works_n}편", "k": f"AI {panel_n}곳 전원 언급"},
            {"v": f"{len(five_only)}편", "k": f"{panel_n - 1}곳만 언급 (전부 {panel[zero_k]['service']} 0회)"},
            {"v": f"{len(lone)}편", "k": "1곳만 언급한 외톨이 추천"},
        ],
        "links": [
            link("category", f"{kd['label']} 분야", kd_url),
            link("work", f"「{kd_top1['title']}」", kd_top1["genrank_url"]),
            link("work", f"「{by_id['squid-game']['title']}」", by_id["squid-game"]["genrank_url"]),
        ],
    }

    # ── 06 2020년 이후 신작 1편당 실질 구독료 (OTT별 월 최저요금 ÷ 2020+ AI 추천 편수) ──
    recent_works = [w for w in works if isinstance(w.get("year"), int) and w["year"] >= RECENT_YEAR]
    yt_free_recent = [w for w in recent_works if w.get("yt_free") and not (w.get("ott_keys") or [])]
    oc_rows = []
    for o in ds["otts"]:
        ok_ = o["key"]
        cnt = sum(1 for w in recent_works if ok_ in (w.get("ott_keys") or []))
        price = int(pricing["otts"][ok_]["price"])
        unit = int(price / cnt + 0.5) if cnt else None
        oc_rows.append({"key": ok_, "name": o["name"], "price": price, "count": cnt, "unit": unit})
    oc_ok = sorted([r for r in oc_rows if r["count"] > 0], key=lambda r: (r["unit"], [x["key"] for x in oc_rows].index(r["key"])))
    oc_inf = [r for r in oc_rows if r["count"] == 0]
    cheapest = oc_ok[0]
    priciest = oc_ok[-1]
    oc_units_txt = " · ".join(f"{r['name']} {_won(r['unit'])}({_won(r['price'])}÷{r['count']}편)" for r in oc_ok)
    oc_inf_txt = " · ".join(f"{r['name']}({_won(r['price'])})" for r in oc_inf)
    oc_points = [
        f"월 최저요금 ÷ 내 OTT에 있는 2020년 이후 AI 1~5위 편수 — {oc_units_txt}",
        f"2020년 이후 작품이 0편인 {oc_inf_txt}은 1편당 요금을 낼 수 없어요(∞) — 쿠팡플레이는 와우 멤버십 기준",
        f"분모: AI 1~5위 {w_all}편 중 제작연도 확인 {len(wy)}편 · 2020년 이후 {len(recent_works)}편(OTT 제공 {len(recent_works) - len(yt_free_recent)}편 + 유튜브 무료 {len(yt_free_recent)}편) · 요금은 {pricing.get('checked_at', '')} 확인 최저 유료 요금제",
    ]
    f_newcost = {
        "key": "newcost",
        "no": "06",
        "kicker": "신작 단가",
        "big": _won(cheapest["unit"]),
        "bigk": f"{cheapest['name']} — 2020년 이후 AI 추천 1편당 월 요금 ({_won(cheapest['price'])} ÷ {cheapest['count']}편)",
        "title": f"2020년 이후 AI 추천 1편당 월 요금 — {cheapest['name']} {_won(cheapest['unit'])}부터 {priciest['name']} {_won(priciest['unit'])}, {len(oc_inf)}곳은 ∞",
        "points": oc_points,
        "detail": "\n".join(oc_points),
        "facts": [
            {"v": _won(cheapest["unit"]), "k": f"{cheapest['name']} 2020+ 1편당 월 ({cheapest['count']}편)"},
            {"v": f"{len(oc_inf)}곳", "k": f"2020+ 0편 → ∞ ({'·'.join(r['name'] for r in oc_inf)})"},
            {"v": _won(priciest["unit"]), "k": f"{priciest['name']} 2020+ 1편당 월 ({priciest['count']}편)"},
        ],
        "links": [
            link("work", f"「{by_id['miu404']['title']}」", by_id["miu404"]["genrank_url"]),
            link("work", f"「{by_id['earth-arcade']['title']}」", by_id["earth-arcade"]["genrank_url"]),
            link("category", f"{next(c for c in cats if c['key'] == 'content-tv-variety')['label']} 분야", next(c for c in cats if c['key'] == 'content-tv-variety')["genrank_url"]),
        ],
    }

    return {
        "week": week,
        "refYear": ref_year,
        "verified": verified,
        "top1N": top1_n,
        "allN": w_all,
        "list": [f_time, f_split, f_access, f_fossil, f_consensus, f_newcost],
        "method": (
            f"모든 수치는 data/snapshots/2026-12-27.json · data/availability.json · data/dataset.json 원문에서 "
            f"scripts/verify_findings.py 로 독립 재계산해 검증해요(불일치 0). 기준 주 GenRank.com {week} · AI 6곳 · OTT 정보 {verified} 확인."
        ),
    }


def _e(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


_NUM_RE = None


def emph(s) -> str:
    """v16.1 — 카드 핵심 줄의 숫자 토큰을 <b class="acard__num"> 으로 감싼 HTML. web/src/AuditApp.jsx 와 같은 정규식."""
    global _NUM_RE
    if _NUM_RE is None:
        _NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?%?")
    out, pos = [], 0
    for m in _NUM_RE.finditer(str(s)):
        out.append(_e(str(s)[pos:m.start()]))
        out.append(f'<b class="acard__num">{_e(m.group(0))}</b>')
        pos = m.end()
    out.append(_e(str(s)[pos:]))
    return "".join(out)


# v17 — 제1막 「AI 추천 청문회」의 기소 증거 번호: 제1호는 타임머신, 이 4장은 제2~5호 증거.
EVIDENCE_NO = {"time": "증거 2호", "split": "증거 3호", "access": "증거 4호", "fossil": "증거 5호", "consensus": "증거 6호", "newcost": "증거 7호"}


def findings_html(fd: dict) -> str:
    """v16 — 첫 화면 영수증 바로 아래 「AI 추천 감사」 4장. web/src/AuditApp.jsx 와 같은 DOM·문장. (v17: 제2~5호 증거로 호명)"""
    cards = []
    for f in fd["list"]:
        facts = "".join(f'<li><b>{_e(x["v"])}</b><span>{_e(x["k"])}</span></li>' for x in f["facts"])
        sep = '<span class="acard__sep" aria-hidden="true"> · </span>'
        links = sep.join(
            f'<span class="acard__srci"><a class="acard__link" href="{_e(l["url"])}" target="_blank" rel="noopener noreferrer" data-genrank-link="{_e(l["kind"])}">{_e(l["label"])} <span aria-hidden="true">↗</span></a></span>'
            for l in f["links"]
        )
        points = "".join(f'<span class="acard__pt">{emph(pt)}</span>' for pt in f["points"])
        cards.append(
            f'<article class="acard" data-finding="{_e(f["key"])}">'
            f'<p class="acard__top"><span class="acard__no">{_e(EVIDENCE_NO.get(f["key"], f["no"]))}</span><span class="acard__k">{_e(f["kicker"])}</span></p>'
            f'<p class="acard__big"><b>{_e(f["big"])}</b><span>{_e(f["bigk"])}</span></p>'
            f'<h3 class="acard__t">{_e(f["title"])}</h3>'
            f'<p class="acard__d">{points}</p>'
            f'<ul class="acard__facts">{facts}</ul>'
            f'<p class="acard__src"><span class="acard__srck">근거 원문</span>{links}</p>'
            f'</article>'
        )
    return (
        '<section class="audit" id="audit" aria-labelledby="auditTitle" data-audit>'
        '<div class="wrap audit__in">'
        '<div class="audit__head">'
        '<p class="audit__eyebrow"><span class="audit__no">제2~7호 증거</span>AI 추천 감사 · 데이터가 드러낸 6가지 · <span class="nw">요금 계산 너머</span></p>'
        '<h2 class="audit__title" id="auditTitle">AI가 “1위”라고 추천한 ' + str(fd["top1N"]) + '편 — 몇\u00a0년\u00a0전 작품이고, AI끼리 얼마나 갈리나</h2>'
        '<p class="audit__lede">내 OTT 7곳 · 제작연도 · 모델별 언급 수를 GenRank.com 원문(' + _e(fd["week"]) + ' · AI 6곳)과 대조해 감사했어요. '
        '영수증의 모든 숫자 옆에 원문 딥링크(작품·분야·질문)를 붙였어요.</p>'
        '</div>'
        f'<div class="audit__grid" data-audit-grid>{"".join(cards)}</div>'
        f'<p class="audit__method">{_e(fd["method"])}</p>'
        '</div></section>\n'
    )


if __name__ == "__main__":
    ds = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
    pr = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
    print(json.dumps(compute_findings(ds, pr), ensure_ascii=False, indent=1))
