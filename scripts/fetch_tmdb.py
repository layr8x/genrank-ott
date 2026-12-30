#!/usr/bin/env python3
"""Fetch KR watch-provider data from TMDB (JustWatch) for every work in data/match.json.

- Reads TMDB_API_KEY from the environment (v3 key, or a v4 read-access token starting with "eyJ").
- Resolves the 7 OTTs (+ YouTube) by provider NAME from /watch/providers, so no hard-coded ids.
- Fills tmdb_id in data/match.json when a search hit matches the title and year (strong match only).
- Writes data/availability.json in the same shape scripts/build_dataset.py expects:
    {region, verified_at, source: "tmdb", works: {slug: {year, note, offers:[{ott, kind, note}]}}}
  kinds kept: flatrate (구독 포함) · free · ads. rent/buy are intentionally left out (the app is
  about "내 구독 OTT에서 지금 볼 수 있나").

Usage:
  TMDB_API_KEY=... python3 scripts/fetch_tmdb.py
  TMDB_API_KEY=... python3 scripts/fetch_tmdb.py --limit 5 --dry-run
  python3 scripts/fetch_tmdb.py --selftest
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
KST = ZoneInfo("Asia/Seoul")
DEFAULT_BASE = "https://api.themoviedb.org/3"
MATCH = ROOT / "data/match.json"
OUT = ROOT / "data/availability.json"

PROVIDER_PATTERNS = [
    ("netflix", ("netflix", "넷플릭스")),
    ("tving", ("tving", "티빙")),
    ("coupangplay", ("coupang play", "coupangplay", "쿠팡플레이")),
    ("wavve", ("wavve", "웨이브")),
    ("disneyplus", ("disney plus", "disneyplus", "disney+", "디즈니")),
    ("watcha", ("watcha", "왓챠")),
    ("laftel", ("laftel", "라프텔")),
    ("youtube", ("youtube", "유튜브")),
]
KIND_KEEP = ("flatrate", "free", "ads")
KIND_LABEL = {"flatrate": "구독 포함", "free": "무료", "ads": "광고 포함 무료"}
KIND_RANK = {"flatrate": 0, "free": 1, "ads": 2}
OTT_ORDER = ["netflix", "tving", "coupangplay", "wavve", "disneyplus", "watcha", "laftel", "youtube"]
IMG_BASE = "https://image.tmdb.org/t/p"
# TMDB 미매칭 작품을 다시 찾을 때 쓰는 별칭(검색어). normalize 후 제목이 정확히 같은 것만 채택한다.
EXTRA_QUERIES = {
    "spy-x-family": ["SPY×FAMILY", "SPY x FAMILY", "SPY FAMILY", "스파이 패밀리"],
    "apothecary-diaries-3": ["약사의 혼잣말", "The Apothecary Diaries", "薬屋のひとりごと"],
    "you-quiz": ["유 퀴즈 온 더 블록", "You Quiz on the Block"],
    "planet-earth-2": ["Planet Earth II", "플래닛 어스 2", "Planet Earth 2"],
    "planet-earth": ["Planet Earth", "플래닛 어스"],
    "love-will-continue-anyway": ["사랑은 계속될 거야 어디까지나", "Love Will Continue Anyway"],
    "jjanhanhyung": ["짠한형", "짠한형 신동엽", "Jjanhanhyung"],
    "chama-godo": ["차마고도", "Chama Godo", "Insight Asia"],
    "pinggyego": ["핑계고", "Pinggyego"],
    "salon-drip": ["살롱드립", "Salon Drip"],
}
SKIP_SEARCH = {"넷플릭스"}   # 동명의 다른 작품이 걸리기 쉬워 검색하지 않는다


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", str(s or "")).casefold()
    s = re.sub(r"[\s·・\-_:：,.'\"()\[\]〈〉<>!?×x]", "", s)
    return s


def head_status(url: str, timeout: int = 20) -> int:
    """이미지 CDN 에 실제로 있는지 HTTP 상태 코드를 돌려준다."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "genrank-ott/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return 0


def exact_search(tmdb: "Tmdb", slug: str, title: str) -> dict | None:
    """제목이 정확히 같은 TV 작품만 찾는다(별칭 포함). 못 찾으면 None."""
    if slug in SKIP_SEARCH:
        return None
    queries: list[str] = []
    for q in EXTRA_QUERIES.get(slug, []) + query_variants(title):
        if q not in queries:
            queries.append(q)
    for q in queries:
        try:
            resp = tmdb.get("/search/tv", {"query": q, "language": "ko-KR", "include_adult": "false"})
        except RuntimeError:
            continue
        nq = norm(q)
        cands = [r for r in (resp.get("results") or [])
                 if any(norm(n) == nq for n in (r.get("name"), r.get("original_name")) if n)]
        if cands:
            cands.sort(key=lambda r: -(r.get("popularity") or 0))
            r = cands[0]
            y = None
            if r.get("first_air_date") and str(r["first_air_date"])[:4].isdigit():
                y = int(str(r["first_air_date"])[:4])
            return {"id": r.get("id"), "name": r.get("name"), "year": y, "score": 4}
    return None


def match_provider(name: str) -> str | None:
    n = norm(name)
    for key, pats in PROVIDER_PATTERNS:
        for p in pats:
            if norm(p) in n:
                return key
    return None


class Tmdb:
    def __init__(self, base: str, key: str, timeout: int = 30, pause: float = 0.08):
        self.base = base.rstrip("/")
        self.key = key
        self.timeout = timeout
        self.pause = pause
        self.calls = 0
        self._last = 0.0

    def get(self, path: str, params: dict | None = None):
        params = dict(params or {})
        headers = {"Accept": "application/json", "User-Agent": "genrank-ott/1.0"}
        if self.key.startswith("eyJ"):
            headers["Authorization"] = f"Bearer {self.key}"
        else:
            params["api_key"] = self.key
        url = f"{self.base}{path}" + ("?" + urllib.parse.urlencode(sorted(params.items())) if params else "")
        for attempt in range(3):
            wait = self.pause - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            req = urllib.request.Request(url, headers=headers)
            self._last = time.monotonic()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    self.calls += 1
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                detail = ""
                try:
                    detail = e.read().decode("utf-8")[:200]
                except Exception:
                    pass
                raise RuntimeError(f"TMDB {e.code} {path}: {detail}") from e
            except urllib.error.URLError as e:
                if attempt < 2:
                    time.sleep(2 * (attempt + 1))
                    continue
                raise RuntimeError(f"TMDB network {path}: {e}") from e
        raise RuntimeError(f"TMDB gave up {path}")


def provider_ids(tmdb: Tmdb, region: str) -> dict[str, str]:
    """provider_id(str) → 우리 ott key. tv·movie 목록을 합친다."""
    mapping: dict[str, str] = {}
    for kind in ("tv", "movie"):
        try:
            resp = tmdb.get(f"/watch/providers/{kind}", {"watch_region": region, "language": "ko-KR"})
        except RuntimeError as e:
            print("watch/providers 실패:", e, file=sys.stderr)
            continue
        for p in resp.get("results", []):
            k = match_provider(p.get("provider_name", ""))
            if k:
                mapping[str(p.get("provider_id"))] = k
    return mapping


def query_variants(title: str) -> list[str]:
    """검색어 후보 — 제목에 붙은 괄호 설명·방송사 접두어·〈〉를 떼고도 찾아본다.
    (예: '심야식당 (드라마)' → '심야식당', 'KBS 〈인사이트 아시아 - 차마고도〉' → '차마고도')"""
    out: list[str] = []

    def add(t: str):
        t = re.sub(r"\s+", " ", str(t or "")).strip(" -_")
        if t and t not in out:
            out.append(t)

    add(title)
    noparen = re.sub(r"\s*\([^()]*\)\s*", " ", title).strip(" -_")
    add(noparen)
    nobc = re.sub(r"^(KBS|MBC|SBS|EBS|JTBC|tvN)\s+", "", noparen)
    nobc = re.sub(r"[〈〉<>]", "", nobc).strip(" -_")
    add(nobc)
    if "-" in nobc:
        add(nobc.split("-")[-1])
    add(noparen.replace("×", "x"))
    add(noparen.replace("×", "X"))
    return out


def pick_search_hit(results: list[dict], title: str, year: int | None, media_type: str) -> dict | None:
    nt = norm(title)
    date_key = "first_air_date" if media_type == "tv" else "release_date"
    best = None
    for r in results:
        names = [r.get("name") or r.get("title") or "", r.get("original_name") or r.get("original_title") or ""]
        nn = [norm(x) for x in names if x]
        score = 0
        if nt in nn:
            score = 3
        elif any(nt and (nt in x or x in nt) for x in nn if x):
            score = 2
        if not score:
            continue
        y = None
        if r.get(date_key):
            try:
                y = int(str(r[date_key])[:4])
            except ValueError:
                y = None
        if year and y:
            dy = abs(y - int(year))
            if dy == 0:
                score += 2
            elif dy <= 1:
                score += 1
            else:
                score -= 1
        if best is None or score > best[0]:
            best = (score, r, y)
    if best and best[0] >= 2:
        return {"id": best[1].get("id"), "name": best[1].get("name") or best[1].get("title"), "year": best[2], "score": best[0]}
    return None


def providers_to_offers(kr: dict, pid_map: dict[str, str]) -> tuple[list[dict], str]:
    """TMDB watch/providers 의 KR 블록 → offers(중복 제거)."""
    offers: dict[str, dict] = {}
    for kind in KIND_KEEP:
        for p in kr.get(kind, []) or []:
            ott = pid_map.get(str(p.get("provider_id")))
            if not ott:
                continue
            prev = offers.get(ott)
            if prev is None or KIND_RANK[kind] < KIND_RANK.get(prev["kind"], 9):
                offers[ott] = {"ott": ott, "kind": kind, "note": ""}
    ordered = sorted(offers.values(), key=lambda o: (KIND_RANK.get(o["kind"], 9),
                                                       OTT_ORDER.index(o["ott"]) if o["ott"] in OTT_ORDER else 99))
    return ordered, kr.get("link") or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        sys.exit(selftest())

    key = os.environ.get("TMDB_API_KEY", "").strip()
    if not key:
        print("TMDB_API_KEY 환경변수가 없습니다. https://www.themoviedb.org/settings/api 에서 무료 키를 받아 넣으세요.", file=sys.stderr)
        sys.exit(2)

    base = args.base_url or os.environ.get("TMDB_BASE_URL", DEFAULT_BASE)
    tmdb = Tmdb(base, key)
    match = json.loads(MATCH.read_text(encoding="utf-8"))
    region = match.get("region", "KR")
    pid_map = provider_ids(tmdb, region)
    print(f"KR provider id → ott: {sorted(set(pid_map.values()))}")
    if not pid_map:
        print("KR 제공자 목록을 비어 있습니다 — /watch/providers 응답을 확인하세요.", file=sys.stderr)

    works_out = {}
    posters = {}
    unmatched = []
    items = list(match["works"].items())
    if args.limit:
        items = items[: args.limit]
    for slug, m in items:
        title, year, media_type = m.get("title") or "", m.get("year"), m.get("media_type") or "tv"
        tmdb_id = m.get("tmdb_id")
        if not tmdb_id:
            hit = None
            for qv in query_variants(title):
                resp = tmdb.get(f"/search/{media_type}", {"query": qv, "language": "ko-KR", **({"year": year} if year else {})})
                hit = pick_search_hit(resp.get("results", []), qv, year, media_type)
                if hit:
                    break
            if not hit:
                hit = exact_search(tmdb, slug, title)
            if not hit:
                unmatched.append({"slug": slug, "title": title, "year": year, "why": "search no strong match"})
                continue
            tmdb_id = hit["id"]
            m["tmdb_id"] = tmdb_id
            m["tmdb_name"] = hit["name"]
            m["tmdb_year"] = hit["year"]
            print(f"  matched {title} → TMDB #{tmdb_id} {hit['name']} ({hit['year']}) score={hit['score']}")
        try:
            detail = tmdb.get(f"/{media_type}/{tmdb_id}", {"language": "ko-KR", "append_to_response": "watch/providers"})
        except RuntimeError as e:
            unmatched.append({"slug": slug, "title": title, "why": str(e)[:120]})
            continue
        kr = (((detail.get("watch/providers") or {}).get("results") or {}).get(region)) or {}
        offers, link = providers_to_offers(kr, pid_map)
        y = year
        date = detail.get("first_air_date") or detail.get("release_date")
        if date and date[:4].isdigit():
            y = int(date[:4])
        works_out[slug] = {"year": y, "note": "", "offers": offers}
        if link:
            works_out[slug]["justwatch_url"] = link
        # 포스터(w500)·백드롭(w1280)·vote_average — 같은 detail 응답에 들어 있다(추가 호출 없음)
        pp, bp = detail.get("poster_path"), detail.get("backdrop_path")
        poster_url = f"{IMG_BASE}/w500{pp}" if pp else None
        backdrop_url = f"{IMG_BASE}/w1280{bp}" if bp else None
        ver = {}
        if poster_url:
            ver["poster"] = head_status(poster_url)
        if backdrop_url:
            ver["backdrop"] = head_status(backdrop_url)
        ok_p = bool(poster_url) and ver.get("poster") == 200
        ok_b = bool(backdrop_url) and ver.get("backdrop") == 200
        posters[slug] = {
            "tmdb_id": tmdb_id,
            "matched": True,
            "title": title,
            "name": detail.get("name") or detail.get("title") or m.get("tmdb_name"),
            "original_name": detail.get("original_name") or detail.get("original_title"),
            "year": y,
            "vote_average": round(float(detail.get("vote_average") or 0), 1) or None,
            "poster_path": pp if ok_p else None,
            "backdrop_path": bp if ok_b else None,
            "poster_url": poster_url if ok_p else None,
            "backdrop_url": backdrop_url if ok_b else None,
            "verified": ver,
        }
        print(f"  {slug:26s} {len(offers)} offer(s): " + ", ".join(f"{o['ott']}({o['kind']})" for o in offers) + (f" · poster {ver.get('poster')} backdrop {ver.get('backdrop')}"))

    if args.dry_run:
        print(json.dumps({"works": works_out, "unmatched": unmatched}, ensure_ascii=False)[:2000])
        print("--dry-run: 파일을 쓰지 않았습니다.")
        return 0

    # 작품 정보를 찾지 못한 기존 작품도 posters 에 unmatched 로 남긴다
    for slug, m in items:
        if slug not in posters:
            posters[slug] = {"matched": False, "title": m.get("title"), "poster_url": None, "backdrop_url": None}

    OUT.write_text(json.dumps({
        "region": region,
        "verified_at": datetime.now(KST).date().isoformat(),
        "source": "tmdb",
        "attribution": "This product uses the TMDB API but is not endorsed or certified by TMDB. Watch provider data provided by JustWatch.",
        "poster_meta": {
            "source": "TMDB API v3 · /tv/{id} poster_path(w500) · backdrop_path(w1280)",
            "attribution": "This product uses the TMDB API but is not endorsed or certified by TMDB.",
            "fetched_at": datetime.now(KST).isoformat(timespec="seconds"),
            "image_base": IMG_BASE,
        },
        "works": works_out,
        "posters": posters,
    }, ensure_ascii=False, indent=1), encoding="utf-8")
    MATCH.write_text(json.dumps(match, ensure_ascii=False, indent=1), encoding="utf-8")
    (ROOT / "data/unmatched.json").write_text(json.dumps(unmatched, ensure_ascii=False, indent=1), encoding="utf-8")
    n_none = sum(1 for w in works_out.values() if not w["offers"])
    n_poster = sum(1 for p in posters.values() if p.get("poster_url"))
    n_back = sum(1 for p in posters.values() if p.get("backdrop_url"))
    print(f"availability.json 저장: {len(works_out)} works · no-offer {n_none} · unmatched {len(unmatched)} · poster {n_poster} · backdrop {n_back} · TMDB 호출 {tmdb.calls}회")
    return 0


def selftest():
    assert match_provider("Netflix") == "netflix"
    assert match_provider("TVING") == "tving"
    assert match_provider("Disney Plus") == "disneyplus"
    assert match_provider("Coupang Play") == "coupangplay"
    assert match_provider("Watcha") == "watcha"
    assert match_provider("WATCHA") == "watcha"
    assert match_provider("Wavve") == "wavve"
    assert match_provider("Laftel") == "laftel"
    assert match_provider("Amazon Prime Video") is None
    hit = pick_search_hit([{"id": 1, "name": "갯마을 차차차", "first_air_date": "2021-08-28"},
                           {"id": 2, "name": "갯마을 차차차 2", "first_air_date": "2030-01-01"}], "갯마을 차차차", 2021, "tv")
    assert hit["id"] == 1, hit
    assert pick_search_hit([{"id": 9, "name": "전혀 다른 것", "first_air_date": "2020-01-01"}], "갯마을 차차차", 2021, "tv") is None
    assert norm("SPY×FAMILY") == norm("SPY x FAMILY") == norm("spyxfamily")
    offers, link = providers_to_offers({"flatrate": [{"provider_id": 8, "provider_name": "Netflix"}],
                                        "free": [{"provider_id": 8, "provider_name": "Netflix"}],
                                        "rent": [{"provider_id": 2, "provider_name": "Apple TV"}],
                                        "link": "https://www.themoviedb.org/tv/1/watch?locale=KR"}, {"8": "netflix"})
    assert offers == [{"ott": "netflix", "kind": "flatrate", "note": ""}] and link.endswith("locale=KR"), offers
    print("fetch_tmdb selftest ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
