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


def _free(w: dict) -> bool:
    if w.get("yt_free"):
        return True
    return any(o.get("kind") in ("free", "ads") for o in (w.get("offers") or []))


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

    best_value_key = None
    prescription = ""
    if mode == "empty":
        prescription = ""
    elif mode == "none":
        cnt = {k: sum(1 for w in top1 if k in (w.get("ott_keys") or [])) for k in keys}
        best_k = sorted(keys, key=lambda k: (-cnt[k], keys.index(k)))[0]
        prescription = (
            f"구독 없음 — 유튜브 무료 {top1_free}편 · 못 봄 {top1_miss}편, "
            f"{names.get(best_k, best_k)} 하나면 {cnt[best_k]}편이 열려요"
        )
    elif waste_items:
        last_name = waste_items[-1]["name"]
        joined = "·".join(it["name"] for it in waste_items)
        prescription = f"{joined}{topic(last_name)} AI 추천 0편 — 해지하면 연 {won(waste_yearly)} 절약"
    else:
        best = sorted(items, key=lambda it: (it["fee"] / it["all"], -it["top1"], it["fee"], keys.index(it["key"])))[0]
        best_value_key = best["key"]
        prescription = (
            f"{best['name']} 하나만으로 전체 {len(works)}편 중 {best['all']}편"
            f"({fmt_pct(best['all_pct'])}%) 커버 · 가장 가성비 좋음"
        )

    return {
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
        "best_value_key": best_value_key,
        "prescription": prescription,
        "checked_at": pricing.get("checked_at", ""),
        "basis": pricing.get("basis", ""),
        "footnote": pricing.get("footnote", ""),
    }


# ─────────────────────────────────────────────────────────────
# SSR — web/src/HomeApp.jsx 의 Receipt 컴포넌트와 같은 DOM·클래스
# ─────────────────────────────────────────────────────────────
def _e(s) -> str:
    return html.escape(str(s), quote=True)


def _metric_rows(m: dict) -> str:
    if m["mode"] == "none":
        cov = f'<b>{m["top1_on"]}</b> / {m["top1_total"]} · 못 봄 <b>{m["top1_miss"]}</b>'
        cov_sub = f'유튜브 무료 {m["top1_free"]}편'
        per = "— <small>구독료 ₩0</small>"
        cls = "—"
    else:
        cov = f'<b>{m["coverage"]}</b> / {m["top1_total"]} · 못 봄 <b>{m["top1_miss"]}</b>'
        cov_sub = f'유튜브 무료 {m["top1_free"]}편'
        if m["cost_per_title"] is None:
            per = '<b class="rcpt__inf">∞</b> <small>· 전액 낭비</small>'
        else:
            per = f'<b>{won(m["cost_per_title"])}</b> <small>/ 편</small>'
        if m["classic"]:
            c = m["classic"]
            cls = f'평균 <b>{c["avg_age"]:.1f}년</b> · 2020년 이후 <b>{c["recent"]}편</b>'
        else:
            cls = "— <small>볼 수 있는 1위 0편</small>"
    return (
        f'<div class="rcpt__vrow" data-rcpt-metric="coverage"><dt>AI 1위 {m["top1_total"]}편 커버</dt>'
        f'<dd>{cov}<small class="rcpt__vsub">{cov_sub}</small></dd></div>'
        f'<div class="rcpt__vrow" data-rcpt-metric="per-title"><dt>편당 구독료 <small>볼 수 있는 전체 {m["all_total"]}편 기준</small></dt>'
        f'<dd>{per}</dd></div>'
        f'<div class="rcpt__vrow" data-rcpt-metric="classic"><dt>고전 착시 진단 <small>볼 수 있는 1위작</small></dt>'
        f'<dd>{cls}</dd></div>'
    )


def receipt_html(m: dict, pricing: dict | None = None) -> str:
    """영수증 카드 SSR. 기본 상태(mode='empty')에서도 같은 카드가 보인다."""
    pricing = pricing or PRICING
    checked = pricing.get("checked_at", m.get("checked_at", ""))
    basis = pricing.get("basis", m.get("basis", ""))
    footnote = pricing.get("footnote", m.get("footnote", ""))
    head = (
        '<header class="rcpt__head">'
        '<p class="rcpt__kicker"><svg class="rcpt__ico" viewBox="0 0 16 16" width="14" height="14" aria-hidden="true" focusable="false">'
        '<path d="M3 1.5h10v13l-1.6-1.1-1.7 1.1-1.7-1.1L6.3 14.5 4.6 13.4 3 14.5z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/>'
        '<path d="M5.5 5h5M5.5 7.5h5M5.5 10h3" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/></svg>'
        f'이달의 OTT 판정 영수증</p>'
        f'<p class="rcpt__meta">GenRank.com {_e(m["week_label"])} · AI 6곳 1위 {m["top1_total"]}편 기준 · {_e(checked)} 요금</p>'
        '</header>'
    )
    bars = '<div class="rcpt__bars" aria-hidden="true"></div>'
    copy_btn = (
        '<button type="button" class="rcpt__copy" id="copyOttLink" data-receipt-copy>이 판정 링크 복사</button>'
        if m["mode"] != "empty" else ""
    )
    foot = (
        '<footer class="rcpt__foot">'
        + bars
        + f'<p class="rcpt__src">출처: GenRank.com · 요금 확인 {_e(checked)} · {_e(basis)}</p>'
        + copy_btn
        + '<p class="rcpt__fine">' + _e(footnote) + '</p>'
        + '</footer>'
    )
    if m["mode"] == "empty":
        body = (
            '<div class="rcpt__empty" data-rcpt-empty>'
            '<p class="rcpt__empty-t">아직 고른 OTT가 없어요</p>'
            '<p class="rcpt__empty-d">위 OTT 칩을 누르면 월 요금·AI 1위 커버율·편당 구독료·손해가 이 영수증에 바로 찍혀요.</p>'
            '<button type="button" class="rcpt__example" data-rcpt-example>예시로 보기 — 티빙 + 디즈니+</button>'
            '</div>'
        )
        return (
            f'<aside class="rcpt" id="receipt" data-receipt data-mode="empty" aria-label="이달의 OTT 판정 영수증">'
            f'<div class="rcpt__paper">{head}<div class="rcpt__rule" aria-hidden="true"></div>{body}'
            f'<div class="rcpt__rule" aria-hidden="true"></div>{foot}</div></aside>'
        )

    item_html = []
    for it in m["items"]:
        stamp = '<span class="rcpt__stamp" data-rcpt-stamp aria-label="낭비 경고 — AI 추천 0편">낭비 경고</span>' if it["waste"] else ""
        item_html.append(
            f'<li class="rcpt__item{" rcpt__item--waste" if it["waste"] else ""}" data-rcpt-item="{_e(it["key"])}" data-waste="{1 if it["waste"] else 0}">'
            f'<div class="rcpt__itxt">'
            f'<div class="rcpt__r rcpt__r--top"><b class="rcpt__nm"><i class="chip__dot chip__dot--{_e(it["key"])}" aria-hidden="true"></i>{_e(it["name"])}</b>'
            f'<span class="rcpt__plan">{_e(it["plan"])}</span></div>'
            f'<div class="rcpt__r rcpt__r--sub"><span class="rcpt__fee tabular">{won(it["fee"])}<small>/월</small></span>'
            f'<span class="rcpt__cnt tabular">AI 1위 <b>{it["top1"]}</b>/{m["top1_total"]} · 전체 <b>{it["all"]}</b>/{m["all_total"]}</span></div>'
            f'</div>{stamp}</li>'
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
        f'<div class="rcpt__total"><span>합계</span><b class="tabular" data-rcpt-monthly>{won(m["monthly"])} <small>/ 월</small></b></div>'
        f'<div class="rcpt__total rcpt__total--year"><span>1년이면</span><b class="tabular" data-rcpt-yearly>{won(m["yearly"])} <small>/ 년</small></b></div>'
        '</div>'
    )
    verdict = '<dl class="rcpt__verdict">' + _metric_rows(m) + '</dl>'
    rx = (
        '<p class="rcpt__rx" data-rcpt-rx><span class="rcpt__rxk">처방</span>'
        f'<b>{_e(m["prescription"])}</b></p>'
    )
    return (
        f'<aside class="rcpt" id="receipt" data-receipt data-mode="{_e(m["mode"])}" aria-label="이달의 OTT 판정 영수증">'
        f'<div class="rcpt__paper">{head}'
        '<div class="rcpt__rule" aria-hidden="true"></div>'
        f'<ul class="rcpt__items" data-rcpt-items>{items_block}</ul>{totals}{verdict}{rx}'
        '<div class="rcpt__rule rcpt__rule--dash" aria-hidden="true"></div>'
        f'{foot}</div></aside>'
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
