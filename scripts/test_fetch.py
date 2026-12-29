#!/usr/bin/env python3
"""End-to-end tests for the live-fetch scripts, against local mock GenRank/TMDB servers.

  python3 scripts/test_fetch.py

- Copies the scripts into a temp directory so the repo's data/snapshots & data/availability stay untouched.
- Drives scripts/fetch_genrank.py and scripts/fetch_tmdb.py through real HTTP (urllib) against
  mock APIs shaped like the GenRank v2 and TMDB v3 responses, then runs build_dataset.py on the result.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = json.loads((ROOT / "data/source/genrank_2026-53.json").read_text(encoding="utf-8"))
CFG = json.loads((ROOT / "data/categories.config.json").read_text(encoding="utf-8"))
SAMPLE_AVAIL = json.loads((ROOT / "data/source/availability.sample.json").read_text(encoding="utf-8"))

LOG: list[tuple[str, int, str]] = []

# /categories/{key}/matrix 의 surfaces 순서 — panel key 순서(chatgpt, naver_briefing, claude, gemini, google_aio, naver_tab)와 같게
MOCK_MODELS = [
    ("gpt-6-luna", "GPT-6 Luna", 25),
    ("naver-ai-briefing", "Naver AI Briefing", 23),
    ("claude-haiku-5.5", "Claude Haiku 5.5", 19),
    ("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite", 16),
    ("google-aio", "Google AI Overviews", 9),
    ("naver-ai-tab", "Naver AI Tab", 8),
]


def make_genrank_handler():
    cats = {c["key"]: c for c in SRC["categories"]}
    kd_qs = cats["content-tv-kdramas"]["questions"]

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, code: int, obj, etag: str | None = None):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8") if obj is not None else b""
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            if etag:
                self.send_header("ETag", etag)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if body:
                self.wfile.write(body)

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query)
            auth = self.headers.get("Authorization", "")
            if auth != "Bearer testkey":
                LOG.append((u.path, 401, ""))
                return self._send(401, {"error": "unauthorized", "code": "UNAUTHORIZED"})
            etag = '"' + hashlib.sha1((u.path + u.query).encode()).hexdigest()[:16] + '"'
            if self.headers.get("If-None-Match") == etag:
                LOG.append((u.path, 304, u.query))
                self.send_response(304)
                self.send_header("ETag", etag)
                self.end_headers()
                return
            p = u.path.replace("/api/v2", "")
            obj = None
            if p == "/runs":
                obj = {"runs": [{"week_start": "2026-12-27", "status": "completed", "methodology_version": "v7.3", "week": "2026-53"},
                                {"week_start": "2026-12-20", "status": "completed", "methodology_version": "v7.2"}]}
            elif p == "/models":
                obj = {"models": [
                    {"model_id": "gpt-6-luna", "name": "GPT-6 Luna", "provider": "OpenAI", "weight": 25},
                    {"model_id": "naver-ai-briefing", "name": "Naver AI Briefing", "provider": "Naver", "weight": 23},
                    {"model_id": "claude-haiku-5.5", "name": "Claude Haiku 5.5", "provider": "Anthropic", "weight": 19},
                    {"model_id": "gemini-3.5-flash-lite", "name": "Gemini 3.5 Flash-Lite", "provider": "Google", "weight": 16},
                    {"model_id": "google-aio", "name": "Google AI Overviews", "provider": "Google", "weight": 9},
                    {"model_id": "naver-ai-tab", "name": "Naver AI Tab", "provider": "Naver", "weight": 8},
                ]}
            elif p == "/categories":
                obj = {"total": 1, "categories": [{"key": "content-tv-kdramas", "name_ko": "K-드라마", "questions": 8,
                                                  "leaders": [{"id": "1", "slug": "갯마을-차차차", "name": "갯마을 차차차", "score": 112.3}]}]}
            elif p.endswith("/rankings"):
                key = p.split("/")[2]
                c = cats[key]
                obj = {"total": c.get("brand_count"), "week_start": "2026-12-27", "methodology_version": "v7.3",
                       "rankings": [{"id": f"{key}-{r['rank']}", "slug": r["genrank_slug"], "name": r["name"], "rank": r["rank"],
                                     "score": r["score"], "previous_rank": r.get("previous_rank")} for r in c["rankings"]]}
            elif p.endswith("/questions"):
                key = p.split("/")[2]
                if key == "content-tv-kdramas":
                    obj = {"total": len(kd_qs), "questions": [
                        {"slug": f"kd-q{i+1}", "text": q["text"], "intent": "best", "status": "active",
                         "rank": {"score": q["rank_score"]}, "gate": {"published": True, "entities": q["brands"]}, "brands": q["brands"]}
                        for i, q in enumerate(kd_qs)]}
                else:
                    obj = {"total": 3, "questions": [
                        {"slug": f"{key}-q{i+1}", "text": f"질문 {i+1}", "status": "active", "rank": {"score": 50 - i * 10}, "gate": {"published": True}} for i in range(3)]}
            elif p.endswith("/results") and p.startswith("/questions/"):
                slug = p.split("/")[2]
                i = int(slug.replace("kd-q", "")) - 1
                top3 = kd_qs[i]["top3"]
                models = [{"model_id": mid, "name": nm, "provider": "P", "weight": w} for mid, nm, w in MOCK_MODELS]
                responses = []
                for m in range(6):
                    ents = [{"slug": top3[(j + (0 if m < 4 else 1)) % 3][1], "name": top3[(j + (0 if m < 4 else 1)) % 3][0], "rank": j + 1} for j in range(3)]
                    responses.append({"model_id": models[m]["model_id"], "measured_at": "2026-12-27T00:10:00Z", "entities": ents, "citations": [], "status": "ok"})
                # 4주 cells — top3[j] 가중 합산 점수가 j 순서대로 나오게 mentions 를 준다
                cells = []
                for j, (name, eslug) in enumerate(top3):
                    for mid, _nm, _w in MOCK_MODELS:
                        cells.append({"model_id": mid, "trials": 4, "mentions": 3 - j, "mean_rank": j + 1, "entity_id": eslug})
                obj = {"question": {"slug": slug}, "models": models, "responses": responses,
                       "cells_4w": {"from_week": "2026-11-29", "to_week": "2026-12-27",
                                    "entities": [{"id": eslug, "slug": eslug, "name": name} for name, eslug in top3],
                                    "cells": cells}}
            elif p.endswith("/matrix"):
                mm = cats["content-tv-kdramas"]["model_mentions"]
                surfaces = [{"model_id": f"s{i}", "name": nm, "role": "scored", "weight": w / 100.0} for i, (_mid, nm, w) in enumerate(MOCK_MODELS[:len(mm["order"])])]
                rows = []
                for r in mm["rows"]:
                    rows.append({"name": r["name"], "cells": [{"model_id": surfaces[i]["model_id"], "trials": 32, "mentions": c} for i, c in enumerate(r["counts"])]})
                obj = {"surfaces": surfaces, "rows": rows, "window": {"from_week": "2026-11-29", "to_week": "2026-12-27"}}
            if obj is None:
                LOG.append((u.path, 404, u.query))
                return self._send(404, {"error": "not found", "code": "NOT_FOUND"})
            LOG.append((u.path, 200, u.query))
            self._send(200, obj, etag)

    return H


TMDB_PIDS = {"netflix": 8, "wavve": 356, "tving": 1883, "disneyplus": 337, "watcha": 300, "coupangplay": 1956, "laftel": 999, "youtube": 192}
TMDB_NAMES = {"netflix": "Netflix", "wavve": "Wavve", "tving": "TVING", "disneyplus": "Disney Plus", "watcha": "Watcha",
              "coupangplay": "Coupang Play", "laftel": "Laftel", "youtube": "YouTube"}
TMDB_LOG: list[tuple[str, int]] = []


def make_tmdb_handler(match_works: dict):
    order = list(match_works.keys())
    by_id = {1000 + i: slug for i, slug in enumerate(order)}

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, obj, code=200):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            TMDB_LOG.append((self.path, code))

        def do_GET(self):
            u = urllib.parse.urlparse(self.path)
            q = urllib.parse.parse_qs(u.query)
            if q.get("api_key", [""])[0] != "tmdbkey":
                return self._send({"status_message": "invalid api key"}, 401)
            p = u.path.replace("/3", "")
            if p.startswith("/watch/providers/"):
                return self._send({"results": [{"provider_id": TMDB_PIDS[k], "provider_name": TMDB_NAMES[k], "display_priority": i}
                                               for i, k in enumerate(TMDB_PIDS)]})
            if p.startswith("/search/"):
                query = q.get("query", [""])[0]
                year = q.get("year", [None])[0]
                res = []
                for i, slug in enumerate(order):
                    w = match_works[slug]
                    if w["title"] == query:
                        res.append({"id": 1000 + i, "name": w["title"], "first_air_date": f"{w.get('year') or year or 2020}-01-01"})
                return self._send({"results": res})
            if p.startswith("/tv/"):
                tid = int(p.split("/")[2])
                slug = by_id.get(tid)
                if not slug:
                    return self._send({"status_message": "not found"}, 404)
                w = match_works[slug]
                offers = SAMPLE_AVAIL["works"].get(slug, {}).get("offers", [])
                kr = {"link": f"https://www.themoviedb.org/tv/{tid}/watch?locale=KR"}
                for o in offers:
                    bucket = "flatrate" if o["kind"] == "flatrate" else "free"
                    kr.setdefault(bucket, []).append({"provider_id": TMDB_PIDS[o["ott"]], "provider_name": TMDB_NAMES[o["ott"]]})
                kr.setdefault("rent", []).append({"provider_id": 2, "provider_name": "Apple TV"})
                return self._send({"id": tid, "name": w["title"], "first_air_date": f"{w.get('year') or 2020}-01-01",
                                   "watch/providers": {"results": {"KR": kr}}})
            return self._send({"status_message": "not found"}, 404)

    return H


def serve(handler):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def main():
    fails = []

    def check(cond, msg):
        print(("  ok   " if cond else "  FAIL ") + msg)
        if not cond:
            fails.append(msg)

    tmp = Path(tempfile.mkdtemp(prefix="genrank-ott-test-"))
    (tmp / "scripts").mkdir()
    (tmp / "data/source").mkdir(parents=True)
    for f in ("build_dataset.py", "fetch_genrank.py", "fetch_tmdb.py"):
        shutil.copy(ROOT / "scripts" / f, tmp / "scripts" / f)
    shutil.copy(ROOT / "data/categories.config.json", tmp / "data/categories.config.json")
    shutil.copy(ROOT / "data/source/genrank_2026-53.json", tmp / "data/source/genrank_2026-53.json")
    shutil.copy(ROOT / "data/source/availability.sample.json", tmp / "data/source/availability.sample.json")
    match = json.loads((ROOT / "data/match.json").read_text(encoding="utf-8"))
    # 테스트 속도를 위해 12편만 남긴다 (K-드라마 5 + 애니 3 + 토크쇼 4)
    keep = ["hometown-cha-cha-cha", "squid-game", "my-mister", "the-glory", "stranger", "fma-brotherhood",
            "attack-on-titan", "spy-x-family", "pinggyego", "salon-drip", "jjanhanhyung", "unnatural"]
    match["works"] = {k: match["works"][k] for k in keep}
    for k in keep:  # 실제 런에서 기록된 tmdb_id 를 지워 mock 검색을 타게 한다
        for f in ("tmdb_id", "tmdb_name", "tmdb_year"):
            match["works"][k].pop(f, None)
    (tmp / "data/match.json").write_text(json.dumps(match, ensure_ascii=False, indent=1), encoding="utf-8")

    srv1, port1 = serve(make_genrank_handler())
    srv2, port2 = serve(make_tmdb_handler(match["works"]))
    env = dict(os.environ)
    env.update({"GENRANK_API_KEY": "testkey", "GENRANK_BASE_URL": f"http://127.0.0.1:{port1}/api/v2",
                "TMDB_API_KEY": "tmdbkey", "TMDB_BASE_URL": f"http://127.0.0.1:{port2}/3"})

    print("1) fetch_genrank.py — 첫 실행 (200)")
    r = subprocess.run([sys.executable, str(tmp / "scripts/fetch_genrank.py"), "--interval", "0"], env=env, capture_output=True, text=True, cwd=tmp)
    check(r.returncode == 0, f"exit 0 (got {r.returncode}) {r.stderr[-200:] if r.returncode else ''}")
    snap_p = tmp / "data/snapshots/latest.json"
    check(snap_p.exists(), "data/snapshots/latest.json 생성")
    snap = json.loads(snap_p.read_text(encoding="utf-8")) if snap_p.exists() else {}
    check(snap.get("meta", {}).get("week_label") == "2026-53", f"week_label 2026-53 (got {snap.get('meta', {}).get('week_label')})")
    check(snap.get("meta", {}).get("methodology_version") == "v7.3", "methodology v7.3")
    check(len(snap.get("meta", {}).get("panel", [])) == 6 and snap["meta"]["panel"][0]["key"] == "chatgpt", "panel 6곳 매핑")
    check(len(snap.get("categories", [])) == 9, "9 categories")
    kd = next((c for c in snap.get("categories", []) if c["key"] == "content-tv-kdramas"), {})
    check(len(kd.get("rankings", [])) == 5 and kd["rankings"][0]["genrank_slug"] == "갯마을-차차차", "K-드라마 5위·slug 보존")
    check(len(kd.get("questions", [])) == 8 and kd["questions"][0]["top3"][0][0] == "기프트", f"질문 8개 + top3 집계 (got {kd.get('questions', [{}])[0].get('top3')})")
    mm = kd.get("model_mentions", {})
    check(mm.get("rows") and mm["rows"][0]["counts"] == [8, 9, 4, 5, 7, 0], f"matrix(cells 모양) → model_mentions counts ({mm.get('rows', [{}])[0].get('counts') if mm.get('rows') else None})")
    check(mm.get("unit") == "답변 32개 중 언급한 답변 수" and mm.get("window") == "2026-11-29 ~ 2026-12-27", f"matrix unit/window ({mm.get('unit')} · {mm.get('window')})")
    src_kd_qs = next(c for c in SRC["categories"] if c["key"] == "content-tv-kdramas")["questions"]
    check(kd["questions"][0].get("brands") == src_kd_qs[0]["brands"], f"질문 브랜드 수 = gate.entities ({kd['questions'][0].get('brands')})")
    check((snap_p.parent / "2026-12-27.json").exists(), "주별 파일 2026-12-27.json 생성")
    first_200 = sum(1 for _, c, _ in LOG if c == 200)

    print("2) fetch_genrank.py — 두 번째 실행 (ETag → 304)")
    LOG.clear()
    r = subprocess.run([sys.executable, str(tmp / "scripts/fetch_genrank.py"), "--interval", "0"], env=env, capture_output=True, text=True, cwd=tmp)
    check(r.returncode == 0, "exit 0")
    n304 = sum(1 for _, c, _ in LOG if c == 304)
    n200 = sum(1 for _, c, _ in LOG if c == 200)
    check(n304 >= 20 and n200 == 0, f"모든 응답 304 재사용 (304={n304}, 200={n200})")
    snap2 = json.loads(snap_p.read_text(encoding="utf-8"))
    check(len(snap2["categories"]) == 9, "304 캐시로도 스냅샷 동일")

    print("3) fetch_genrank.py --discover")
    r = subprocess.run([sys.executable, str(tmp / "scripts/fetch_genrank.py"), "--discover", "드라마", "--interval", "0"], env=env, capture_output=True, text=True, cwd=tmp)
    check(r.returncode == 0 and "content-tv-kdramas" in r.stdout, "discover 출력에 key 노출")

    print("4) fetch_genrank.py — 키 없음 → nonzero")
    env_nokey = dict(env); env_nokey.pop("GENRANK_API_KEY", None)
    r = subprocess.run([sys.executable, str(tmp / "scripts/fetch_genrank.py")], env=env_nokey, capture_output=True, text=True, cwd=tmp)
    check(r.returncode != 0, "키 없이 실행하면 실패 코드")

    print("5) fetch_tmdb.py")
    r = subprocess.run([sys.executable, str(tmp / "scripts/fetch_tmdb.py")], env=env, capture_output=True, text=True, cwd=tmp)
    check(r.returncode == 0, f"exit 0 {r.stderr[-300:] if r.returncode else ''}")
    av_p = tmp / "data/availability.json"
    check(av_p.exists(), "data/availability.json 생성")
    av = json.loads(av_p.read_text(encoding="utf-8")) if av_p.exists() else {}
    check(av.get("source") == "tmdb" and av.get("region") == "KR", "source=tmdb region=KR")
    w = av.get("works", {})
    check(len(w) == len(keep), f"{len(keep)} works (got {len(w)})")
    check([o["ott"] for o in w.get("hometown-cha-cha-cha", {}).get("offers", [])] == ["netflix"], "갯마을 차차차 → netflix")
    check(w.get("unnatural", {}).get("offers") == [], "언내추럴 → offers 없음")
    check([o["ott"] for o in w.get("fma-brotherhood", {}).get("offers", [])] == ["netflix", "laftel"], f"FMA:B → netflix+laftel ({w.get('fma-brotherhood', {}).get('offers')})")
    check(any(o["kind"] == "free" for o in w.get("pinggyego", {}).get("offers", [])), "핑계고 → free(youtube)")
    match_written = json.loads((tmp / "data/match.json").read_text(encoding="utf-8"))
    check(match_written["works"]["hometown-cha-cha-cha"].get("tmdb_id") == 1000, "match.json 에 tmdb_id 기록")
    check(not any(o["kind"] in ("rent", "buy") for ww in w.values() for o in ww["offers"]), "rent/buy 제외")

    print("6) build_dataset.py — API 스냅샷 + TMDB 실측으로 전환")
    r = subprocess.run([sys.executable, str(tmp / "scripts/build_dataset.py")], env=env, capture_output=True, text=True, cwd=tmp)
    check(r.returncode == 0, f"exit 0 {r.stderr[-200:] if r.returncode else ''}")
    ds = json.loads((tmp / "data/dataset.json").read_text(encoding="utf-8")) if (tmp / "data/dataset.json").exists() else {}
    check(ds.get("meta", {}).get("genrank_source") == "api-snapshot", "genrank_source=api-snapshot")
    check(ds.get("meta", {}).get("availability_source") == "tmdb", "availability_source=tmdb")
    check(ds.get("meta", {}).get("week_label") == "2026-53주", f"week_label 2026-53주 (got {ds.get('meta', {}).get('week_label')})")
    check(ds.get("meta", {}).get("methodology_version") == "v7.3", f"methodology v7.3 (got {ds.get('meta', {}).get('methodology_version')})")
    check(len(ds.get("works", [])) >= 40, f"works {len(ds.get('works', []))}편")
    netflix_top1 = [x for x in ds.get("top1_ids", []) if "netflix" in next(ww for ww in ds["works"] if ww["id"] == x)["ott_keys"]]
    check("hometown-cha-cha-cha" in netflix_top1, "빌드된 dataset 에 넷플릭스 1위 반영")

    srv1.shutdown(); srv2.shutdown()
    shutil.rmtree(tmp, ignore_errors=True)
    print()
    if fails:
        print(f"FAILED {len(fails)}: {fails}")
        sys.exit(1)
    print("ALL TESTS PASSED (genrank fetcher, tmdb fetcher, dataset build)")


if __name__ == "__main__":
    main()
