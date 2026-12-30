#!/usr/bin/env python3
"""Build data/dataset.json for 《1위인데, 못 봅니다》.

Merges:
  - data/source/genrank_2026-53.json   (GenRank.com 2026-53주 공개 페이지에서 확인한 순위·질문·모델 언급)
  - data/source/availability.sample.json (샘플 OTT 제공 정보)  — or data/availability.json (TMDB 실측) if present
  - data/snapshots/latest.json           (API 키로 받은 GenRank 스냅샷) — if present, takes priority

Run:  python3 scripts/build_dataset.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
KST = ZoneInfo("Asia/Seoul")

SITE = {
    "name": "1위인데, 못 봅니다",
    "tagline": "AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?",
    "domain": "https://www.genrank.com",
    "repo": "https://github.com/layr8x/genrank-ott",  # 만들면 실제 주소로 바꾼다
    "base_path": "/genrank-ott",  # GitHub Pages 프로젝트 페이지일 때. 커스텀 도메인/Vercel이면 "" 로
}

# 내가 가진 OTT로 고를 수 있는 7곳 (순서 = 칩 순서)
OTTS = [
    {"key": "netflix", "name": "넷플릭스", "search": "https://www.netflix.com/search?q={q}", "home": "https://www.netflix.com/kr/"},
    {"key": "tving", "name": "티빙", "search": "https://www.tving.com/search?keyword={q}", "home": "https://www.tving.com/"},
    {"key": "coupangplay", "name": "쿠팡플레이", "search": "https://www.coupangplay.com/search?keyword={q}", "home": "https://www.coupangplay.com/"},
    {"key": "wavve", "name": "웨이브", "search": "https://www.wavve.com/search?searchWord={q}", "home": "https://www.wavve.com/"},
    {"key": "disneyplus", "name": "디즈니+", "search": "https://www.disneyplus.com/ko-kr/search?q={q}", "home": "https://www.disneyplus.com/ko-kr"},
    {"key": "watcha", "name": "왓챠", "search": "https://watcha.com/search?query={q}", "home": "https://watcha.com/"},
    {"key": "laftel", "name": "라프텔", "search": "https://laftel.net/search/{q}", "home": "https://laftel.net/"},
]
# OTT 칩에는 없지만 '무료 공개'로 보여 줄 곳
EXTRA_PROVIDERS = [
    {"key": "youtube", "name": "유튜브", "search": "https://www.youtube.com/results?search_query={q}", "home": "https://www.youtube.com/"},
]
KIND_LABEL = {"flatrate": "구독 포함", "free": "무료", "ads": "광고 포함 무료", "rent": "대여", "buy": "구매"}

# TMDB 국내 제공처(JustWatch)에는 잡히지 않지만 공식 YouTube 채널에서 전편 무료 공개 중인 웹예능.
# "국내 OTT 어디에도 없음"이라고 적지 않고 "YouTube 무료 공개"로 정확히 표시한다.
YOUTUBE_FREE = {
    "pinggyego": "YouTube 무료 공개",   # 핑계고 (뜬뜬)
    "salon-drip": "YouTube 무료 공개",   # 살롱드립 (TEO)
    "jjanhanhyung": "YouTube 무료 공개",  # 짠한형 신동엽
}

# GenRank 엔티티 slug → 이 사이트의 짧은 주소 slug
GENRANK_TO_LOCAL = {
    "갯마을-차차차": "hometown-cha-cha-cha",
    "오징어-게임": "squid-game",
    "나의-아저씨": "my-mister",
    "더-글로리": "the-glory",
    "비밀의-숲": "stranger",
    "breaking-bad-2": "breaking-bad",
    "슈츠": "suits",
    "the-wire-2": "the-wire",
    "mindhunter-2": "mindhunter",
    "better-call-saul-2": "better-call-saul",
    "프렌즈": "friends",
    "seinfeld-2": "seinfeld",
    "거침없이-하이킥": "high-kick",
    "순풍산부인과": "soonpoong-clinic",
    "the-office-2": "the-office",
    "언내추럴": "unnatural",
    "사랑은-계속될-거야-어디까지나": "love-will-continue-anyway",
    "midnight-diner-japanese-tv-series": "midnight-diner",
    "고독한-미식가-tv-series": "kodoku-no-gurume",
    "miu404": "miu404",
    "강철의-연금술사-brotherhood": "fma-brotherhood",
    "attack-on-titan-anime-series": "attack-on-titan",
    "스파이-가족": "spy-x-family",
    "장송의-프리렌": "frieren",
    "the-apothecary-diaries-season-3-anime": "apothecary-diaries-3",
    "나는-solo": "i-am-solo",
    "흑백요리사-요리-계급-전쟁": "black-white-chef",
    "환승연애": "transit-love",
    "나-혼자-산다": "i-live-alone",
    "지구마불-세계여행": "earth-arcade",
    "핑계고": "pinggyego",
    "살롱드립": "salon-drip",
    "짠한형-신동엽": "jjanhanhyung",
    "유-퀴즈-온-더-블록": "you-quiz",
    "무릎팍도사": "knee-park-doctor",
    "our-planet-2": "our-planet",
    "플래닛-어스-2": "planet-earth-2",
    "플래닛-어스": "planet-earth",
    "kbs-인사이트-아시아-차마고도": "chama-godo",
    "런닝맨": "running-man",
    "무한도전": "infinite-challenge",
    "신서유기": "new-journey-to-the-west",
    "뿅뿅-지구오락실": "earth-arcade-room",
}


def load(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def genrank_entity_url(genrank_slug: str) -> str:
    return f"{SITE['domain']}/ko-kr/e/{genrank_slug}"


def genrank_category_url(key: str) -> str:
    return f"{SITE['domain']}/ko-kr/c/{key}"


def build() -> dict:
    src = load(ROOT / "data/source/genrank_2026-53.json")
    snap_path = ROOT / "data/snapshots/latest.json"
    api_snapshot = load(snap_path) if snap_path.exists() else None

    avail_path = ROOT / "data/availability.json"
    if avail_path.exists():
        avail = load(avail_path)
        avail_source = "tmdb"
    else:
        avail = load(ROOT / "data/source/availability.sample.json")
        avail_source = "sample"

    genrank_source = "api-snapshot" if api_snapshot else "public-pages"
    if api_snapshot:
        src = api_snapshot  # 같은 모양(snake_case)으로 fetch_genrank.py 가 만든다
    unmatched_path = ROOT / "data/unmatched.json"
    unmatched_ids = set()
    if avail_source == "tmdb" and unmatched_path.exists():
        try:
            unmatched_ids = {x.get("slug") for x in load(unmatched_path) if isinstance(x, dict)}
        except Exception:
            unmatched_ids = set()

    provider_by_key = {p["key"]: p for p in OTTS + EXTRA_PROVIDERS}
    ott_keys = [o["key"] for o in OTTS]

    works: dict[str, dict] = {}
    categories = []

    for cat in src["categories"]:
        cat_out = {
            "key": cat["key"],
            "group": cat["group"],
            "label": cat["label"],
            "brand_count": cat.get("brand_count"),
            "question_count": cat.get("question_count"),
            "genrank_url": genrank_category_url(cat["key"]),
            "top": [],
        }
        for r in cat["rankings"]:
            gslug = r.get("genrank_slug") or r.get("slug") or r["name"]
            wid = GENRANK_TO_LOCAL.get(gslug) or (r.get("slug") or gslug)
            if wid not in works:
                a = avail["works"].get(wid, {})
                offers = []
                for o in a.get("offers", []):
                    p = provider_by_key.get(o["ott"])
                    if not p:
                        continue
                    offers.append({
                        "ott": o["ott"],
                        "kind": o.get("kind", "flatrate"),
                        "kind_label": KIND_LABEL.get(o.get("kind", "flatrate"), "구독 포함"),
                        "note": o.get("note", ""),
                        "url": p["search"].replace("{q}", __import__("urllib.parse").parse.quote(r["name"])),
                    })
                works[wid] = {
                    "id": wid,
                    "slug": wid,
                    "title": r["name"],
                    "genrank_slug": gslug,
                    "genrank_url": genrank_entity_url(gslug),
                    "year": a.get("year"),
                    "note": a.get("note", ""),
                    "availability_verified_at": avail.get("verified_at"),
                    "availability_source": avail_source,
                    # proved: TMDB 에서 이 작품을 찾아 제공 정보를 받음. False 면 "없다"가 아니라 "확인 못 함"
                    # (미매칭이거나 match.json 에 아직 없는 새 작품)
                    "availability_checked": (wid in avail["works"]) if avail_source == "tmdb" else True,
                    "offers": offers,
                    "appearances": [],
                }
            works[wid]["appearances"].append({
                "category": cat["key"],
                "category_label": cat["label"],
                "group": cat["group"],
                "rank": r["rank"],
                "score": r["score"],
                "previous_rank": r.get("previous_rank"),
                "genrank_url": cat_out["genrank_url"],
            })
            cat_out["top"].append({
                "work": wid,
                "rank": r["rank"],
                "score": r["score"],
                "previous_rank": r.get("previous_rank"),
            })
        if cat.get("questions"):
            cat_out["questions"] = cat["questions"]
        if cat.get("model_mentions"):
            cat_out["model_mentions"] = cat["model_mentions"]
        categories.append(cat_out)

    # TMDB 포스터·백드롭 — availability.json 안의 posters 블록(fetch_tmdb.py 가 같은 detail 응답에서 받음).
    # data/posters.json 이 별도로 있으면 그쪽을 우선한다.
    posters_path = ROOT / "data/posters.json"
    if posters_path.exists():
        posters = load(posters_path)
        pw = posters.get("works", {})
    else:
        posters = {}
        pw = {}
        if avail_source == "tmdb" and isinstance(avail.get("posters"), dict):
            pw = avail["posters"]
            posters = dict(avail.get("poster_meta") or {})
            posters["works"] = pw

    work_list = list(works.values())
    for w in work_list:
        w["appearances"].sort(key=lambda a: (a["rank"], -a["score"]))
        w["best_rank"] = w["appearances"][0]["rank"]
        w["top1"] = w["best_rank"] == 1
        w["ott_keys"] = [o["ott"] for o in w["offers"] if o["ott"] in ott_keys]
        w["yt_free"] = w["id"] in YOUTUBE_FREE
        w["yt_label"] = YOUTUBE_FREE.get(w["id"])
        w["free"] = any(o["kind"] in ("free", "ads") for o in w["offers"]) or w["yt_free"]
        w["has_any_ott"] = len(w["ott_keys"]) > 0
        w["primary"] = w["appearances"][0]
        p = pw.get(w["id"])
        if p and p.get("matched"):
            w["tmdb_id"] = p.get("tmdb_id")
            w["tmdb_name"] = p.get("name")
            w["poster"] = p.get("poster_url")
            w["backdrop"] = p.get("backdrop_url")
            w["tmdb_vote"] = p.get("vote_average")
            if p.get("year") and not w.get("year"):
                w["year"] = p.get("year")
            w["poster_state"] = "tmdb" if p.get("poster_url") else "tmdb-no-poster"
        else:
            w["poster"] = None
            w["backdrop"] = None
            w["poster_state"] = "none"
            if w["yt_free"]:
                w["poster_state"] = "youtube"

    top1 = [w for w in work_list if w["top1"]]
    top1_no_ott = [w["id"] for w in top1 if not w["has_any_ott"] and not w["yt_free"]]
    top1_free = [w["id"] for w in top1 if w["free"]]
    top1_yt_free = [w["id"] for w in top1 if w["yt_free"]]
    top1_by_ott = {k: sum(1 for w in top1 if k in w["ott_keys"]) for k in ott_keys}
    top1_single_ott = [w["id"] for w in top1 if len(w["ott_keys"]) == 1]
    changed = []
    for c in categories:
        r1 = next((t for t in c["top"] if t["rank"] == 1), None)
        if not r1:
            continue
        prev = r1.get("previous_rank")
        if prev and prev != 1:
            old = next((t for t in c["top"] if t.get("previous_rank") == 1), None)
            changed.append({
                "category": c["key"],
                "category_label": c["label"],
                "new_work": r1["work"],
                "new_title": works[r1["work"]]["title"],
                "old_title": works[old["work"]]["title"] if old else None,
                "new_rank_prev": prev,
            })
    all_no_ott = [w["id"] for w in work_list if not w["has_any_ott"] and not w["yt_free"]]

    meta = dict(src["meta"])
    wl = str(meta.get("week_label") or "")
    if wl and not wl.endswith("주"):
        meta["week_label"] = wl + "주"
    mv = str(meta.get("methodology_version") or "")
    if mv and not mv.startswith("v"):
        meta["methodology_version"] = "v" + mv
    meta.update({
        "genrank_source": genrank_source,
        "availability_source": avail_source,
        "availability_verified_at": avail.get("verified_at"),
        "poster_source": (posters or {}).get("source") if posters else None,
        "poster_fetched_at": (posters or {}).get("fetched_at") if posters else None,
        "poster_attribution": (posters or {}).get("attribution") if posters else None,
        "built_at": datetime.now(KST).isoformat(timespec="seconds"),
    })

    dataset = {
        "site": SITE,
        "meta": meta,
        "otts": OTTS,
        "providers": OTTS + EXTRA_PROVIDERS,
        "groups": src["groups"],
        "categories": categories,
        "works": work_list,
        "top1_ids": [w["id"] for w in top1],
        "stats": {
            "top1_count": len(top1),
            "work_count": len(work_list),
            "top1_no_ott": top1_no_ott,
            "top1_free": top1_free,
            "top1_yt_free": top1_yt_free,
            "with_poster": [w["id"] for w in work_list if w.get("poster")],
            "with_backdrop": [w["id"] for w in work_list if w.get("backdrop")],
            "top1_by_ott": top1_by_ott,
            "top1_single_ott": top1_single_ott,
            "changed_top1": changed,
            "all_no_ott": all_no_ott,
        },
    }
    return dataset


def main():
    ds = build()
    out = ROOT / "data/dataset.json"
    out.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")
    s = ds["stats"]
    print(f"dataset.json: {s['work_count']} works, {len(ds['categories'])} categories, top1={s['top1_count']}")
    print("  genrank_source:", ds["meta"]["genrank_source"], "| availability_source:", ds["meta"]["availability_source"])
    print("  top1 no OTT:", s["top1_no_ott"])
    print("  top1 by ott:", s["top1_by_ott"])
    print("  changed:", [(c["category_label"], c["old_title"], "->", c["new_title"]) for c in s["changed_top1"]])


if __name__ == "__main__":
    main()
