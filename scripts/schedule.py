#!/usr/bin/env python3
"""v17 — 제3막 「내 OTT 7일 TV 편성표」 (web/src/schedule.js 와 같은 규칙·같은 문장·같은 숫자).

data/dataset.json 의 AI 1위 9편(top1_ids = 9개 분야 1위 순서)을 월~일 저녁 편성으로 옮긴다.
  · 9편 = 월 21:00 · 화 21:00 · 수 21:00 · 목 21:00 · 금 21:00 · 토 21:00 · 토 22:30(2부) · 일 21:00 · 일 22:30(2부)
  · 내가 고른 OTT 중 한 곳에 있으면 「방송」(그 OTT가 채널) · 없으면 「결방」 + 어느 OTT에 있는지 표기
  · 유튜브 무료 작품은 OTT 편성이 아니라 「결방 · 유튜브 무료」로 정직하게 표기(방송으로 세지 않는다)

scripts/verify_court.py 가 7개 OTT 2^7 = 128 조합 + 구독 없음 = 129 상태를
Python(schedule.py) ↔ JS(web/src/schedule.js) ↔ naive(독립 재구현) 로 교차 검산한다.
"""
from __future__ import annotations

SCHEDULE_SLOTS = [
    {"day": "월", "part": "본방송", "time": "21:00"},
    {"day": "화", "part": "본방송", "time": "21:00"},
    {"day": "수", "part": "본방송", "time": "21:00"},
    {"day": "목", "part": "본방송", "time": "21:00"},
    {"day": "금", "part": "본방송", "time": "21:00"},
    {"day": "토", "part": "본방송", "time": "21:00"},
    {"day": "토", "part": "2부", "time": "22:30"},
    {"day": "일", "part": "본방송", "time": "21:00"},
    {"day": "일", "part": "2부", "time": "22:30"},
]
DAYS = ["월", "화", "수", "목", "금", "토", "일"]


def _ott_names(ds: dict) -> dict:
    return {o["key"]: o["name"] for o in ds.get("otts") or []}


def _top1(ds: dict) -> list:
    by_id = {w["id"]: w for w in ds.get("works") or []}
    return [by_id[i] for i in (ds.get("top1_ids") or []) if i in by_id]


def join_names(names: list) -> str:
    """「티빙+디즈니+」 처럼 '+' 로 잇되, 앞 이름이 '+' 로 끝나면 「 · 」로 잇는다 — 「디즈니++넷플릭스」 방지."""
    out = ""
    for i, n in enumerate(names):
        if i == 0:
            out = n
        else:
            out += (" · " if str(names[i - 1]).endswith("+") else "+") + n
    return out


def build_schedule(ds: dict, sel: list | None, none: bool = False) -> dict:
    keys = [o["key"] for o in ds.get("otts") or []]
    names = _ott_names(ds)
    picked = []
    if not none:
        for k in sel or []:
            if k in keys and k not in picked:
                picked.append(k)
    top1 = _top1(ds)

    items = []
    for i, w in enumerate(top1):
        slot = SCHEDULE_SLOTS[i] if i < len(SCHEDULE_SLOTS) else {"day": DAYS[i % 7], "part": "본방송", "time": "21:00"}
        has_keys = [k for k in (w.get("ott_keys") or []) if k in keys]
        channel_key = next((k for k in has_keys if k in picked), None)
        primary = (w.get("appearances") or [None])[0] or w.get("primary") or {}
        items.append({
            "index": i,
            "day": slot["day"],
            "part": slot["part"],
            "time": slot["time"],
            "workId": w["id"],
            "title": w["title"],
            "year": w["year"] if isinstance(w.get("year"), int) else None,
            "category": primary.get("category_label", ""),
            "poster": w.get("poster") or "",
            "genrankUrl": w.get("genrank_url") or "",
            "on": bool(channel_key),
            "channelKey": channel_key,
            "channel": names.get(channel_key) if channel_key else None,
            "has": [names.get(k, k) for k in has_keys],
            "hasKeys": has_keys,
            "ytFree": bool(w.get("yt_free")),
        })

    total = len(items)
    airing = sum(1 for x in items if x["on"])
    off = total - airing
    n = len(picked)
    combo_label = "구독 없음" if none else (join_names([names[k] for k in picked]) if n else "고른 OTT 없음")

    fill = None
    for k in keys:
        if k in picked:
            continue
        after = sum(1 for x in items if x["on"] or k in x["hasKeys"])
        gain = after - airing
        if gain <= 0:
            continue
        if fill is None or gain > fill["gain"]:
            fill = {
                "key": k,
                "name": names[k],
                "before": airing,
                "after": after,
                "gain": gain,
                "offBefore": off,
                "offAfter": total - after,
            }

    summary = f"현재 조합({combo_label})으로 이번 주 {total}편 중 {airing}편 방송 · {off}편 결방!"
    days = [{"day": d, "items": [x for x in items if x["day"] == d]} for d in DAYS]

    return {
        "otts": picked,
        "none": bool(none),
        "comboLabel": combo_label,
        "slots": SCHEDULE_SLOTS[: min(len(SCHEDULE_SLOTS), total)],
        "items": items,
        "days": days,
        "total": total,
        "airing": airing,
        "off": off,
        "summary": summary,
        "fill": fill,
        "fillLabel": (f"{fill['name']} 추가해 결방 채우기" if fill else ""),
        "fillNote": (f"결방 {fill['offBefore']}편 → {fill['offAfter']}편" if fill else ""),
    }


def channel_rule(ds: dict, m: dict) -> str:
    """v18.0 G1 — 중복 보유 시 채널이 바뀌는 규칙을 실제 코드 규칙 그대로 1줄 안내.
    채널 = 작품의 ott_keys(OTT 기본 순서) 가운데 내가 고른 OTT 중 가장 앞선 곳(schedule.js channelKey 와 같은 규칙)."""
    names = _ott_names(ds)
    order = " → ".join(names[k] for k in (o["key"] for o in ds.get("otts") or []) if k in names)
    rule = f"중복 보유 시 채널은 OTT 기본 순서({order})에서 앞선 곳으로 표시돼요."
    ex = next((it for it in m["items"] if len(it["hasKeys"]) >= 2), None)
    if ex:
        first, second = ex["hasKeys"][0], ex["hasKeys"][1]
        rule += f" 예: 「{ex['title']}」는 {names[second]}만 고르면 {names[second]}, {names[first]}를 더하면 {names[first]}."
    return rule


def combo_text(ds: dict, sel: list | None, none: bool = False) -> str:
    keys = [o["key"] for o in ds.get("otts") or []]
    names = _ott_names(ds)
    if none:
        return "구독 없음"
    picked = [k for k in (sel or []) if k in keys]
    return join_names([names[k] for k in picked]).replace("+", " + ") if picked else "고른 OTT 없음"


if __name__ == "__main__":
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    ds = json.loads((root / "data/dataset.json").read_text(encoding="utf-8"))
    m = build_schedule(ds, ["tving", "disneyplus"], False)
    print(m["summary"])
    print("fill:", m["fill"])
    for x in m["items"]:
        print(x["day"], x["part"], x["time"], x["title"], "ON" if x["on"] else "결방", x["channel"] or x["has"], x["ytFree"])
