#!/usr/bin/env python3
"""v17 — 「AI 추천 청문회」 제1막 계산 + 2막 판결문 + SSR (web/src/court.js 와 같은 규칙·같은 문장·같은 숫자).

  ① 타임머신 제1호 증거 — AI 1위 9편의 제작연도·나이(기준 연도 − 제작연도)
  ② 피고석 AI 6곳 — K-드라마 상위 10편 model_mentions 실측 언급 수만(과장·추측 0)
  ③ 제2막 판결문 — 사건번호·공유 URL 파라미터(?v=guilty|innocent&ott=…) 직렬화/복원

scripts/verify_court.py 가 Python(court.py) ↔ JS(web/src/court.js) ↔ naive 재계산 ↔ 빌드 index.html
네 갈래를 서로 대조한다(불일치 0).
"""
from __future__ import annotations

import re

PLATFORM_TITLES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")
TM_MIN = 1990
TM_MAX = 2026
TM_START = 2021
DEFENDANT_ORDER = ["gemini", "chatgpt", "naver_tab", "claude", "google_aio", "naver_briefing"]

# v18.0 — 제1호 증거 타임머신 3라운드 미니게임 + 연도 감각 성적표
TM_ROUNDS = 3
MODE_BADGE = {"guilty": "해지 집행 모드", "innocent": "본전 회수 모드"}

VERDICTS = {
    "guilty": {"key": "guilty", "stamp": "유죄", "btn": "유죄 — 구독료 낭비 인정", "phrase": "구독료 낭비 인정"},
    "innocent": {"key": "innocent", "stamp": "무죄", "btn": "무죄 — 그래도 볼 만함", "phrase": "그래도 볼 만함"},
}


def r1(x: float) -> float:
    return int(x * 10 + 0.5) / 10.0


sum1 = r1


def f1(v) -> str:
    n = float(v)
    return str(int(n)) if n == int(n) else f"{n:.1f}"


def case_no(ds: dict) -> str:
    meta = ds.get("meta") or {}
    ym = re.search(r"(\d{4})", str(meta.get("week_start") or meta.get("edition_date") or "2026-01-01"))
    wm = re.search(r"(\d+)\s*주", str(meta.get("week_label") or ""))
    return f"{ym.group(1) if ym else '2026'}-W{wm.group(1) if wm else '53'}"


def time_machine(ds: dict) -> dict:
    by_id = {w["id"]: w for w in ds.get("works") or []}
    top1 = [by_id[i] for i in (ds.get("top1_ids") or []) if i in by_id]
    meta = ds.get("meta") or {}
    ref_year = int(str(meta.get("week_start") or meta.get("edition_date") or "2026")[:4]) or 2026
    items = []
    for i, w in enumerate(top1):
        p = (w.get("appearances") or [None])[0] or w.get("primary") or {}
        year = w["year"] if isinstance(w.get("year"), int) else None
        items.append({
            "index": i,
            "id": w["id"],
            "title": w["title"],
            "year": year,
            "age": (ref_year - year) if year is not None else None,
            "category": p.get("category_label", ""),
            "poster": w.get("poster") or "",
            "genrankUrl": w.get("genrank_url") or "",
        })
    ys = [x["year"] for x in items if x["year"] is not None]
    n = len(ys)
    avg = (sum(ys) / n) if n else 0.0
    avg_year = sum1(avg)
    avg_age = sum1(ref_year - avg)
    oldest = 0
    newest = 0
    for i, x in enumerate(items):
        if x["year"] is None:
            continue
        if items[oldest]["year"] is None or x["year"] < items[oldest]["year"]:
            oldest = i
        if items[newest]["year"] is None or x["year"] > items[newest]["year"]:
            newest = i
    return {
        "refYear": ref_year,
        "top1N": len(items),
        "yearCount": n,
        "items": items,
        "avgYear": avg_year,
        "avgAge": avg_age,
        "avgYearText": f1(avg_year),
        "avgAgeText": f1(avg_age),
        "oldestIndex": oldest,
        "newestIndex": newest,
        "min": TM_MIN,
        "max": TM_MAX,
        "start": TM_START,
    }


def age_text_of(item: dict) -> str:
    return "" if item.get("age") is None else f"{item['age']}년 전"


def judge_text(item: dict, guess_year) -> str:
    g = int(round(float(guess_year or 0)))
    tail = " — 정확해요!" if g == item["year"] else ""
    return f"당신 예상: {g}년 → 실제: {item['year']}년 ({item['age']}년 전!){tail}"


def avg_line(tm: dict) -> str:
    return f"AI 1위 {tm['top1N']}편 평균 {tm['avgYearText']}년작 — AI 시계는 {tm['avgAgeText']}년 전에 멈춰 있어요."


def _hash_seed(text: str) -> int:
    """FNV-1a 32비트 — web/src/play.js hashSeed · scripts/play.py hash_seed 와 같은 값."""
    h = 2166136261
    for ch in str(text):
        h ^= ord(ch) & 0xFFFF
        h = (h * 16777619) & 0xFFFFFFFF
    return h


def _mulberry32(seed: int):
    a = seed & 0xFFFFFFFF
    while True:
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t1 = ((a ^ (a >> 15)) * (1 | a)) & 0xFFFFFFFF
        t2 = (t1 + ((t1 ^ (t1 >> 7)) * (61 | t1))) & 0xFFFFFFFF
        t = (t2 ^ t1) & 0xFFFFFFFF
        t = (t ^ (t >> 14)) & 0xFFFFFFFF
        yield t / 4294967296.0


def game_seed(ds: dict) -> int:
    """기본 시드 — 측정 주(week_start)로 결정(SSR·첫 화면 같은 3편). ?tmseed=N 으로 바꿀 수 있다."""
    meta = ds.get("meta") or {}
    return _hash_seed("tm|" + str(meta.get("week_start") or meta.get("edition_date") or ""))


def game_plan(tm: dict, seed: int) -> list:
    """시드로 AI 1위 9편을 섞어 앞 3편의 index 를 고른다(Fisher–Yates · mulberry32)."""
    arr = list(range(int(tm["top1N"])))
    rng = _mulberry32(int(seed) & 0xFFFFFFFF)
    for i in range(len(arr) - 1, 0, -1):
        j = int(next(rng) * (i + 1))
        arr[i], arr[j] = arr[j], arr[i]
    return arr[:TM_ROUNDS]


def parse_tm_seed(search: str):
    """?tmseed=12345 — 0~2^32-1 정수만. 없거나 잘못되면 None."""
    raw = str(search or "").lstrip("?")
    for seg in raw.split("&"):
        if not seg:
            continue
        k, _, v = seg.partition("=")
        if k == "tmseed":
            try:
                n = int(v)
            except (TypeError, ValueError):
                return None
            return n if 0 <= n <= 0xFFFFFFFF else None
    return None


def score_card(tm: dict, rounds: list) -> dict:
    """3라운드 성적표 — rounds=[{index, guess}] (index 는 tm.items 순번).
    평균·차이는 0.1 단위 정수(10분의 1)로 계산해 Python↔JS 반올림 차이를 없앤다."""
    n = len(rounds)
    total_t = sum(int(r["guess"]) * 10 for r in rounds)
    user_t = int(total_t / n + 0.5) if n else 0
    ai_t = int(tm["avgYear"] * 10 + 0.5)
    diff_t = user_t - ai_t
    user_y = f1(user_t / 10.0)
    ai_y = tm["avgYearText"]
    if diff_t > 0:
        cmp_text = f"AI는 당신보다 {f1(diff_t / 10.0)}년 과거에 삽니다"
    elif diff_t < 0:
        cmp_text = f"AI는 당신보다 {f1((-diff_t) / 10.0)}년 최신작을 뽑습니다"
    else:
        cmp_text = "AI와 당신의 연도 감각은 같아요"
    rows = []
    exact = 0
    for r in rounds:
        it = tm["items"][r["index"]]
        g = int(r["guess"])
        hit = it.get("year") is not None and g == it["year"]
        exact += 1 if hit else 0
        rows.append({
            "index": r["index"], "title": it["title"], "guess": g, "year": it.get("year"),
            "age": it.get("age"), "diff": (g - it["year"]) if it.get("year") is not None else None, "exact": hit,
        })
    line = f"당신의 평균 연도: {user_y}년 vs AI 6곳 1위 평균: {ai_y}년"
    copy_line = f"나의 연도 감각 평균 {user_y}년 vs AI 6곳 1위 평균 {ai_y}년 — {cmp_text} · {n}편 중 {exact}편 정확!"
    return {
        "n": n, "avgYearTenths": user_t, "aiYearTenths": ai_t, "diffTenths": diff_t,
        "avgYearText": user_y, "aiAvgText": ai_y, "avgAgeText": tm["avgAgeText"],
        "compareText": cmp_text, "exact": exact, "rows": rows, "line": line, "copyLine": copy_line,
    }


def mode_info(verdict: str | None, monthly: int, waste_yearly: int, airing: int, total: int) -> dict | None:
    """v18.0 — 유죄/무죄 판결이 화면·동선을 바꾼다.
    guilty: [해지 집행 모드] — 청구서(낭비액·해지 버튼·해지 실행 도구)로 집행
    innocent: [본전 회수 모드] — 7일 편성표·정주행 체크리스트·본전 타이머로 회수"""
    if verdict not in MODE_BADGE:
        return None
    if verdict == "guilty":
        if waste_yearly > 0:
            line = f"이번 달 ₩{int(monthly):,} · 연 ₩{int(waste_yearly):,} 낭비 — 청구서에서 [해지해 보기]로 줄이고 [해지 실행 도구]로 바로 해지하세요."
        else:
            line = f"이번 달 ₩{int(monthly):,} · 낭비 ₩0 — 지금 조합은 낭비가 없어요. 청구서에서 볼 수 있는 편수를 확인하세요."
        return {
            "key": "guilty", "badge": MODE_BADGE[verdict], "kicker": "사건 선고 · 유죄 확정",
            "title": "구독료 낭비 인정 — 지금 해지 집행하세요",
            "line": line, "cta": "청구서 · 해지 도구 열기",
            "schedKicker": "해지 집행 전 마지막 편성",
            "schedLede": f"유죄 판결 — 해지 집행 전에 이번 주 볼 수 있는 {airing}편을 먼저 챙기세요.",
            "bingeTitle": f"정주행 체크리스트 — 이번 주 바로 볼 {airing}편",
            "bingeNote": "해지 집행 전에 이번 주 방송되는 편만 담았어요. 체크하면 이 브라우저에 저장돼요.",
        }
    return {
        "key": "innocent", "badge": MODE_BADGE[verdict], "kicker": "사건 선고 · 무죄 확정",
        "title": "그래도 볼 만함 — 이번 주 본전부터 회수하세요",
        "line": f"이번 주 내 OTT에서 바로 볼 수 있는 {airing}편(전체 {total}편 중) — 정주행 체크리스트로 하나씩 지우고 본전 타이머로 편당 단가를 낮추세요.",
        "cta": "정주행 체크리스트 · 본전 타이머 열기",
        "schedKicker": "이번 주 바로 볼 편 — 정주행 체크리스트",
        "schedLede": f"무죄 판결 — 이번 주 내 OTT에서 볼 수 있는 {airing}편부터 정주행하세요. 다 보면 본전 타이머의 편당 단가가 내려가요.",
        "bingeTitle": f"정주행 체크리스트 — 이번 주 바로 볼 {airing}편",
        "bingeNote": "이번 주 내 OTT에서 방송되는 편만 담았어요. 체크하면 이 브라우저에 저장돼요.",
    }


def defendants(ds: dict) -> dict:
    cats = ds.get("categories") or []
    kd = next((c for c in cats if c["key"] == "content-tv-kdramas"), cats[0] if cats else {})
    panel = {p["key"]: p for p in ((ds.get("meta") or {}).get("panel") or [])}
    mm = (kd or {}).get("model_mentions") or {"order": [], "rows": [], "unit": "", "window": ""}
    order = mm.get("order") or []
    rows = mm.get("rows") or []
    m = re.search(r"답변\s*(\d+)\s*개", str(mm.get("unit") or ""))
    answers = int(m.group(1)) if m else 0
    by_id = {w["id"]: w for w in ds.get("works") or []}
    kd_top1 = by_id.get((kd.get("top") or [{}])[0].get("work")) if kd.get("top") else None
    top1_title = kd_top1["title"] if kd_top1 else ""
    top1_row = next((r for r in rows if r["name"] == top1_title), {"counts": []})
    totals = [sum(r["counts"][i] for r in rows) for i in range(len(order))]
    out = []
    for k in DEFENDANT_ORDER:
        if k not in order:
            continue
        ci = order.index(k)
        p = panel.get(k, {"service": k, "model": "", "weight": 0})
        works = [r for r in rows if r["name"] not in PLATFORM_TITLES]
        max_row = works[0] if works else {"name": "", "counts": []}
        for r in works:
            if r["counts"][ci] > max_row["counts"][ci]:
                max_row = r
        out.append({
            "key": k,
            "service": p.get("service", k),
            "model": p.get("model", ""),
            "weight": p.get("weight", 0),
            "total": totals[ci],
            "top1Count": top1_row["counts"][ci] if len(top1_row["counts"]) > ci else 0,
            "top1Title": top1_title,
            "maxTitle": max_row["name"],
            "maxCount": max_row["counts"][ci] if max_row["counts"] else 0,
            "answers": answers,
            "window": mm.get("window", ""),
            "rows": len(rows),
            "category": kd.get("label", ""),
            "url": kd.get("genrank_url", ""),
        })
    return {
        "list": out,
        "order": order,
        "answers": answers,
        "window": mm.get("window", ""),
        "rows": len(rows),
        "category": kd.get("label", ""),
        "categoryKey": kd.get("key", ""),
        "url": kd.get("genrank_url", ""),
    }


def defendant_fact(d: dict) -> str:
    head = f"{d['category']} 상위 {d['rows']}편 합산 언급 {d['total']}회 (답변 {d['answers']}개)"
    if d["maxTitle"] == d["top1Title"]:
        return f"{head} — 1위이자 최다 언급 「{d['top1Title']}」 {d['maxCount']}회"
    return f"{head} — 1위 「{d['top1Title']}」 {d['top1Count']}회 · 최다 언급 「{d['maxTitle']}」 {d['maxCount']}회"


def defendant_meta(d: dict) -> str:
    return f"{d['model']} · 가중치 {f1(d['weight'])}%"


def verdict_query(otts, none, verdict) -> str:
    parts = []
    if verdict in ("guilty", "innocent"):
        parts.append(f"v={verdict}")
    valid = [k for k in (otts or []) if k]
    if none:
        parts.append("ott=none")
    elif valid:
        parts.append("ott=" + ",".join(valid))
    return "&".join(parts)


def share_url(origin: str, pathname: str, otts, none, verdict) -> str:
    q = verdict_query(otts, none, verdict)
    return f"{origin}{pathname}{'?' + q if q else ''}"


def parse_share(search: str, ott_keys: list) -> dict:
    raw = str(search or "").lstrip("?")
    pairs = []
    if raw:
        for seg in raw.split("&"):
            if not seg:
                continue
            k, _, v = seg.partition("=")
            pairs.append((k, v))
    d = {}
    for k, v in pairs:
        if k not in d:
            d[k] = v
    v = d.get("v")
    verdict = v if v in ("guilty", "innocent") else None
    otts, none, has_ott = [], False, False
    if "ott" in d:
        parts = [s.strip() for s in d["ott"].split(",") if s.strip()]
        if len(parts) == 1 and parts[0] == "none":
            none, has_ott = True, True
        else:
            seen = []
            for k in parts:
                if k in ott_keys and k not in seen:
                    seen.append(k)
            if seen:
                otts, has_ott = seen, True
    return {"verdict": verdict, "otts": otts, "none": none, "hasOtt": has_ott}


def verdict_line(ds: dict, verdict_key: str, otts, none) -> str:
    v = VERDICTS.get(verdict_key)
    if not v:
        return ""
    names = {o["key"]: o["name"] for o in ds.get("otts") or []}
    picked = [k for k in (otts or []) if k in names]
    combo = "구독 없음" if none else (" + ".join(names[k] for k in picked) if picked else "고른 OTT 없음")
    return f"사건번호 {case_no(ds)} · {v['stamp']} — {v['phrase']} · 내 OTT: {combo}"


if __name__ == "__main__":
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    ds = json.loads((root / "data/dataset.json").read_text(encoding="utf-8"))
    tm = time_machine(ds)
    print(json.dumps({k: tm[k] for k in tm if k != "items"}, ensure_ascii=False))
    print(avg_line(tm))
    for d in defendants(ds)["list"]:
        print(d["service"], "|", defendant_fact(d), "|", defendant_meta(d))


# ═══════════════════════════════════════════════════════════════════════════
# SSR — web/src/CourtApp.jsx · HeroApp.jsx(VerdictBlock) · ScheduleApp.jsx 와 같은 DOM
# ═══════════════════════════════════════════════════════════════════════════
def _e(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


_ICO = ('<svg class="ico" viewBox="0 0 16 16" width="15" height="15" fill="none" stroke="currentColor" '
        'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">')
ICO_SCALE = _ICO + '<path d="M8 2.2v11.4M3.4 13.6h9.2M2.6 4.2h10.8"/><path d="M2.8 4.4L1.4 7.8h2.8L2.8 4.4zM13.2 4.4l-1.4 3.4h2.8l-1.4-3.4z"/></svg>'
ICO_CLOCK = _ICO + '<circle cx="8" cy="8.8" r="5.2"/><path d="M8 5.9v3.1l2 1.3M6.3 1.9h3.4M8 1.9v1.6"/></svg>'
ICO_STAMP = _ICO + '<path d="M4.5 10.5h7v2.4h-7zM6.2 10.5V6.2h3.6v4.3M5.3 6.2h5.4V3.4H5.3z"/></svg>'


def defendants_html(ds: dict) -> str:
    """피고석 — AI 6곳 (기본 선택: 첫 번째 Gemini)."""
    bench = defendants(ds)
    lst = bench["list"]
    first = lst[0]
    btns = "".join(
        f'<button type="button" class="bench__btn{" is-on" if i == 0 else ""}" data-bench-btn="{_e(d["key"])}" '
        f'aria-pressed="{"true" if i == 0 else "false"}">{_e(d["service"])}</button>'
        for i, d in enumerate(lst)
    )
    return (
        '<section class="bench" aria-label="피고석 — AI 추천 6곳" data-bench>'
        '<div class="bench__head">'
        f'<p class="bench__tag">{ICO_SCALE}피고석</p>'
        '<p class="bench__lede">AI 추천 6곳 — 이름을 누르면 기소 사실이 펼쳐져요.</p>'
        '</div>'
        f'<div class="bench__row" role="group" aria-label="피고 AI 6곳 — 누르면 기소 사실">{btns}</div>'
        f'<div class="bench__panel" role="status" aria-live="polite" data-bench-panel="{_e(first["key"])}">'
        f'<p class="bench__fact" data-bench-fact>{_e(defendant_fact(first))}</p>'
        '<p class="bench__meta">'
        f'<span>{_e(defendant_meta(first))}</span>'
        '<span class="bench__sep" aria-hidden="true">·</span>'
        f'<a class="bench__src" href="{_e(first["url"])}" target="_blank" rel="noopener noreferrer" data-bench-link>'
        'GenRank 원문 <span aria-hidden="true">↗</span></a>'
        '</p></div></section>'
    )


def time_machine_html(ds: dict) -> str:
    """v18.0 제1호 증거 타임머신 — 3라운드 미니게임(기본 시드) · 첫 화면 즉시 1탭 조작 · 9편 둘러보기 유지."""
    tm = time_machine(ds)
    seed = game_seed(ds)
    plan = game_plan(tm, seed)
    idx = plan[0]
    item = tm["items"][idx]
    guess = tm["start"]
    poster = (
        f'<img src="{_e(item["poster"])}" alt="「{_e(item["title"])}」 포스터" width="500" height="750" loading="eager" decoding="async">'
        if item["poster"] else ""
    )
    return (
        '<section class="tm" aria-labelledby="tmTitle" data-tm data-tm-state="idle" data-tm-index="' + str(idx) + '" '
        f'data-tm-round="1" data-tm-total="{TM_ROUNDS}" data-tm-seed="{seed}">'
        '<header class="tm__head">'
        f'<p class="tm__tag">{ICO_CLOCK}<span class="tm__no">제1호 증거</span>타임머신 — 이 작품, 몇 년도 작품일까요?</p>'
        f'<p class="tm__count"><span data-tm-roundlabel>라운드 <b>1</b>/{TM_ROUNDS}</span></p>'
        '</header>'
        '<div class="tm__body">'
        f'<figure class="tm__poster">{poster}</figure>'
        '<div class="tm__main">'
        f'<p class="tm__cat">{_e(item["category"])} 1위 · AI 1위 {tm["top1N"]}편 중 {idx + 1}번째</p>'
        f'<h2 class="tm__title" id="tmTitle">{_e(item["title"])}</h2>'
        '<div class="tm__guess">'
        f'<label class="tm__lab" for="tmYear">당신의 예상 연도 <b class="tm__year" data-tm-year>{guess}년</b></label>'
        f'<input class="tm__range" id="tmYear" type="range" min="{tm["min"]}" max="{tm["max"]}" step="1" value="{guess}" '
        f'aria-valuetext="{guess}년" data-tm-range>'
        f'<div class="tm__scale" aria-hidden="true"><span>{tm["min"]}</span><span>2000</span><span>2010</span><span>2020</span><span>{tm["max"]}</span></div>'
        '</div>'
        '<div class="tm__acts">'
        '<button type="button" class="tm__go" data-tm-go>연도 판정 확인</button>'
        '<button type="button" class="tm__next" data-tm-next>다른 증거 작품</button>'
        '</div>'
        '<div class="tm__reveal" data-tm-reveal role="status" aria-live="polite" hidden>'
        f'<p class="tm__verdict" data-tm-verdict>{_e(judge_text(item, guess))}</p>'
        f'<p class="tm__stat" data-tm-stat>{_e(avg_line(tm))}</p>'
        f'<button type="button" class="tm__advance" data-tm-advance>다음 라운드 (2/{TM_ROUNDS})</button>'
        '</div>'
        f'<p class="tm__src"><a href="{_e(item["genrankUrl"])}" target="_blank" rel="noopener noreferrer" data-tm-link>'
        f'「{_e(item["title"])}」 GenRank 원문 <span aria-hidden="true">↗</span></a></p>'
        '</div></div>'
        '<div class="tm__score" data-tm-score hidden>'
        '<p class="tm__scorek">3라운드 성적표 · 연도 감각</p>'
        f'<p class="tm__scoreline" data-tm-score-line>당신의 평균 연도: — vs AI 6곳 1위 평균: {_e(tm["avgYearText"])}년</p>'
        '<p class="tm__scorecmp" data-tm-score-cmp></p>'
        '<p class="tm__scoreexact" data-tm-score-exact></p>'
        '<ol class="tm__scorerows" data-tm-score-rows></ol>'
        '<div class="tm__scoreacts">'
        '<button type="button" class="tm__go" data-tm-score-copy>결과 1줄 복사</button>'
        '<button type="button" class="tm__next" data-tm-reshuffle>3편 다시 뽑기</button>'
        '<button type="button" class="tm__next" data-tm-again>같은 3편 다시 하기</button>'
        '</div></div>'
        '</section>'
    )


def court_html(ds: dict, extra: str = "") -> str:
    """제1막 — 호외 마스트헤드 + 피고석 + 제1호 증거 타임머신. (제2~5호 증거 AuditApp 은 extra 로 뒤에 붙인다)"""
    tm = time_machine(ds)
    return (
        '<section class="court" id="court" aria-labelledby="h1" data-court>'
        '<div class="wrap court__in">'
        '<header class="court__mast">'
        '<div class="court__edition">'
        '<span class="court__hooe">호외</span>'
        f'<span class="court__paperline">GenRank AI 추천 청문회 특별호 · AI 6곳의 1위 {tm["top1N"]}편</span>'
        f'<span class="court__caseno">사건번호 {_e(case_no(ds))}</span>'
        '</div>'
        '<h1 class="court__h1" id="h1">AI 추천 청문회</h1>'
        '<p class="court__sub">AI 6곳은 2013년에 멈춘 채 당신의 OTT 구독료를 낭비하게 했는가?</p>'
        '</header>'
        + defendants_html(ds)
        + time_machine_html(ds)
        + extra
        + '</div></section>\n'
    )


def verdict_ssr(ds: dict) -> str:
    """제2막 머리 + 판결 버튼(기본: 판결 전 — 결과 띠 hidden). web/src/HeroApp.jsx VerdictBlock 과 같은 DOM."""
    g, inn = VERDICTS["guilty"], VERDICTS["innocent"]
    return (
        '<div class="act2" data-verdict-box>'
        '<div class="act2__head">'
        '<p class="act2__kicker"><span class="act2__no">제2막</span>직접 판결</p>'
        '<h2 class="act2__h" id="verdictTitle">유죄인가요, 무죄인가요?</h2>'
        '<p class="act2__sub">증거를 하나만 봐도 좋아요. 지금 마음대로 판결하면 돼요.</p>'
        '</div>'
        '<div class="verdict" data-verdict="none">'
        '<div class="verdict__btns" role="group" aria-label="판결 고르기">'
        f'<button type="button" class="verdict__btn verdict__btn--guilty" data-verdict-btn="guilty" aria-pressed="false">{ICO_STAMP}{_e(g["btn"])}</button>'
        f'<button type="button" class="verdict__btn verdict__btn--innocent" data-verdict-btn="innocent" aria-pressed="false">{ICO_STAMP}{_e(inn["btn"])}</button>'
        '</div>'
        '<div class="verdict__out" data-verdict-out role="status" aria-live="polite" hidden>'
        '<span class="verdict__stamp" data-verdict-stamp></span>'
        '<div class="verdict__txt">'
        '<p class="verdict__line" data-verdict-line></p>'
        '<button type="button" class="verdict__copy" data-verdict-copy>판결문 공유 링크 복사</button>'
        '</div></div></div>'
        '<div class="vmode" data-vmode-box data-vmode-key="none" hidden>'
        '<p class="vmode__top"><span class="vmode__badge" data-vmode-badge></span><span class="vmode__kick" data-vmode-kick></span></p>'
        '<p class="vmode__t" data-vmode-title></p>'
        '<p class="vmode__l" data-vmode-line></p>'
        '<button type="button" class="vmode__cta" data-vmode-cta></button>'
        '</div></div>'
    )


def _sprog_html(it: dict, wide: bool = False) -> str:
    on = it["on"]
    state = "on" if on else "off"
    poster = (
        f'<img src="{_e(it["poster"])}" alt="「{_e(it["title"])}」 포스터" width="500" height="750" loading="lazy" decoding="async">'
        if it["poster"] else ""
    )
    stamp = "" if on else '<span class="sprog__stamp">결방</span>'
    if on:
        where = (f'<p class="sprog__ch sprog__ch--on"><i class="chip__dot chip__dot--{_e(it["channelKey"])}" aria-hidden="true"></i>'
                 f'{_e(it["channel"])}</p>')
    elif it["ytFree"] and not it["has"]:
        where = '<p class="sprog__ch sprog__ch--yt">유튜브에서 무료로 볼 수 있어요</p>'
    elif it["has"]:
        where = f'<p class="sprog__ch sprog__ch--off">{_e(" · ".join(it["has"]))}에 있음</p>'
    elif it["ytFree"]:
        where = '<p class="sprog__ch sprog__ch--yt">유튜브에서 무료로 볼 수 있어요</p>'
    else:
        where = '<p class="sprog__ch sprog__ch--none">국내 OTT에서 볼 수 없어요</p>'
    cls = "sprog sprog--wide" if wide else "sprog"
    return (
        f'<article class="{cls}" data-state="{state}" data-work="{_e(it["workId"])}" data-part="{_e(it["part"])}">'
        f'<figure class="sprog__poster">{poster}{stamp}</figure>'
        '<div class="sprog__body">'
        f'<p class="sprog__meta"><b>{_e(it["time"])}</b> {_e(it["part"])} · {_e(it["category"])}</p>'
        f'<h3 class="sprog__t">{_e(it["title"])}</h3>'
        f'{where}'
        f'<a class="sprog__src" href="{_e(it["genrankUrl"])}" target="_blank" rel="noopener noreferrer">GenRank 원문 <span aria-hidden="true">↗</span></a>'
        '</div></article>'
    )


def schedule_html(ds: dict, sel, none: bool = False) -> str:
    """제3막 내 OTT 7일 TV 편성표 — SSR 기본 상태(예시 조합 티빙+디즈니+). web/src/ScheduleApp.jsx 와 같은 DOM.
    월~일 7칸은 각 날 본방송 1편(21:00), 나머지 주말 2부 2편은 아래 「주말 2부 · 22:30 심야 특선」 띠에."""
    from schedule import build_schedule, channel_rule
    m = build_schedule(ds, sel, none)
    days = []
    for d in m["days"]:
        main = next((it for it in d["items"] if it["part"] == "본방송"), d["items"][0])
        days.append(
            f'<div class="sday" data-day="{_e(d["day"])}">'
            f'<header class="sday__h"><b class="sday__d">{_e(d["day"])}</b><span class="sday__t">{_e(main["time"])}</span></header>'
            f'<div class="sday__slots">{_sprog_html(main)}</div>'
            '</div>'
        )
    extras = [it for it in m["items"] if it["part"] != "본방송"]
    extra_html = ""
    if extras:
        extra_html = (
            '<div class="sched__extra" data-sched-extra>'
            f'<p class="sched__extrak">{ICO_CLOCK_14}주말 2부 · 22:30 심야 특선</p>'
            f'<div class="sched__extrarow">{"".join(_sprog_html(it, True) for it in extras)}</div>'
            '</div>'
        )
    fill = m["fill"]
    fill_html = ""
    if fill:
        fill_html = (
            f'<button type="button" class="sched__fill" data-sched-fill="{_e(fill["key"])}" '
            f'data-sched-after="{fill["after"]}" data-sched-off-after="{fill["offAfter"]}">'
            f'<span class="sched__fillk">{_e(m["fillLabel"])}</span>'
            f'<span class="sched__filln">{_e(m["fillNote"])}</span>'
            '</button>'
        )
    week_label = (ds.get("meta") or {}).get("week_label", "")
    return (
        f'<section class="sched" id="schedule" aria-labelledby="schedTitle" data-sched data-sched-summary="{_e(m["summary"])}">'
        '<div class="wrap sched__in">'
        '<header class="sched__head">'
        '<p class="sched__kicker"><span class="sched__no">제3막</span>선고 이행 — 판결 다음은 이번 주예요</p>'
        '<h2 class="sched__h" id="schedTitle">'
        + ICO_TV +
        '내 OTT 7일 TV 편성표</h2>'
        f'<p class="sched__lede">AI 1위 {m["total"]}편을 월~일 저녁 편성으로 옮겼어요. 내 OTT에 있으면 방송, 없으면 결방이에요.</p>'
        '</header>'
        '<div class="sched__bar">'
        f'<p class="sched__sum" data-sched-sum>현재 조합({_e(m["comboLabel"])})으로 이번 주 {m["total"]}편 중 '
        f'<b>{m["airing"]}편 방송</b> · <b>{m["off"]}편 결방</b>!</p>'
        + fill_html +
        '</div>'
        f'<div class="sched__grid" data-sched-grid>{"".join(days)}</div>'
        + extra_html +
        '<div class="binge" data-sched-binge hidden>'
        '<p class="binge__top"><span class="binge__badge">본전 회수 모드</span><b class="binge__t" data-binge-title></b></p>'
        '<p class="binge__note" data-binge-note></p>'
        '<ul class="binge__list" data-binge-list></ul>'
        '</div>'
        f'<p class="sched__rule" data-sched-rule>{_e(channel_rule(ds, m))}</p>'
        f'<p class="sched__foot" data-sched-foot>편성은 내가 고른 OTT와 GenRank.com {_e(week_label)} AI 6곳 1위 {m["total"]}편만으로 짰어요. 없는 작품은 넣지 않았어요.</p>'
        '</div></section>\n'
    )


ICO_CLOCK_14 = ICO_CLOCK.replace('width="15" height="15"', 'width="14" height="14"')
ICO_TV = _ICO.replace('width="15" height="15"', 'width="26" height="26"') + '<rect x="2" y="4.4" width="12" height="8" rx="1.2"/><path d="M5.8 2.2L8 4.4l2.2-2.2M6.3 14.3h3.4"/></svg>'
