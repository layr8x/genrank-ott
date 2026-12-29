#!/usr/bin/env python3
"""Fetch a weekly GenRank.com API v2 snapshot for 《1위인데, 못 봅니다》.

- Reads GENRANK_API_KEY from the environment (never from a file in the repo).
- ETag cache (If-None-Match → 304 reuses the stored body).
- Refuses to run on Sunday KST (the weekly measurement day drops the key to 10/min · 100/day)
  unless --force is given; the GitHub Action runs Monday 06:00 KST instead.
- Writes data/snapshots/{week_start}.json and data/snapshots/latest.json in the same
  shape as data/source/genrank_2026-53.json so scripts/build_dataset.py can swap it in.

Usage:
  GENRANK_API_KEY=grk_... python3 scripts/fetch_genrank.py
  GENRANK_API_KEY=grk_... python3 scripts/fetch_genrank.py --discover "드라마"
  python3 scripts/fetch_genrank.py --selftest        # 정규식·파서 자체 점검 (네트워크 없음)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
KST = ZoneInfo("Asia/Seoul")
DEFAULT_BASE = "https://www.genrank.com/api/v2"
CACHE = ROOT / "data/cache"
SNAPSHOTS = ROOT / "data/snapshots"
CONFIG = ROOT / "data/categories.config.json"
GROUP_LABELS = {"kdrama": "한국드라마", "global": "해외시리즈", "anime": "애니", "show": "예능·다큐"}
PANEL_MATCH = [
    ("chatgpt", ("chatgpt", "gpt")),
    ("naver_briefing", ("briefing", "브리핑")),
    ("claude", ("claude", "클로드")),
    ("gemini", ("gemini", "제미나이")),
    ("google_aio", ("overview", "개요", "aio")),
    ("naver_tab", ("ai tab", "ai탭", "aitab", "tab")),
]
DEFAULT_PANEL = [
    {"key": "chatgpt", "service": "ChatGPT", "model": "", "weight": 25},
    {"key": "naver_briefing", "service": "네이버 AI 브리핑", "model": "", "weight": 23},
    {"key": "claude", "service": "Claude", "model": "", "weight": 19},
    {"key": "gemini", "service": "Gemini", "model": "", "weight": 16},
    {"key": "google_aio", "service": "구글 AI 개요", "model": "", "weight": 9},
    {"key": "naver_tab", "service": "네이버 AI탭", "model": "", "weight": 8},
]


class ApiError(RuntimeError):
    pass


class Client:
    def __init__(self, base: str, key: str, min_interval: float = 2.2, timeout: int = 30):
        self.base = base.rstrip("/")
        self.key = key
        self.min_interval = min_interval
        self.timeout = timeout
        self._last = 0.0
        self.calls = []          # 기록용: [경로, 상태]
        self.cache_file = CACHE / "etag.json"
        self.resp_dir = CACHE / "responses"
        self.cache = {}
        if self.cache_file.exists():
            try:
                self.cache = json.loads(self.cache_file.read_text(encoding="utf-8"))
            except Exception:
                self.cache = {}

    def _save_cache(self):
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        self.cache_file.write_text(json.dumps(self.cache, ensure_ascii=False, indent=1), encoding="utf-8")

    def get(self, path: str, params: dict | None = None, use_etag: bool = True, retries: int = 3):
        params = dict(params or {})
        qs = urllib.parse.urlencode(sorted(params.items()))
        url = f"{self.base}{path}" + (f"?{qs}" if qs else "")
        ckey = hashlib.sha1((path + "?" + qs).encode()).hexdigest()
        entry = self.cache.get(ckey)
        headers = {"Accept": "application/json", "Authorization": f"Bearer {self.key}", "User-Agent": "genrank-ott/1.0 (+weekly snapshot)"}
        if use_etag and entry and entry.get("etag") and (self.resp_dir / entry["file"]).exists():
            headers["If-None-Match"] = entry["etag"]
        for attempt in range(retries + 1):
            wait = self.min_interval - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            req = urllib.request.Request(url, headers=headers, method="GET")
            self._last = time.monotonic()
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    body = r.read().decode("utf-8")
                    etag = r.headers.get("ETag")
                    self.calls.append([path, r.status])
                    if etag:
                        self.resp_dir.mkdir(parents=True, exist_ok=True)
                        fn = f"{ckey}.json"
                        (self.resp_dir / fn).write_text(body, encoding="utf-8")
                        self.cache[ckey] = {"etag": etag, "file": fn, "url": url}
                        self._save_cache()
                    return json.loads(body), dict(r.headers)
            except urllib.error.HTTPError as e:
                if e.code == 304 and entry:
                    self.calls.append([path, 304])
                    return json.loads((self.resp_dir / entry["file"]).read_text(encoding="utf-8")), {"X-GenRank-Stale": "304-cache"}
                if e.code in (429, 503) and attempt < retries:
                    ra = e.headers.get("Retry-After")
                    try:
                        delay = float(ra) if ra else 5.0
                    except ValueError:
                        delay = 5.0
                    time.sleep(min(max(delay, 1.0), 65.0))
                    continue
                detail = ""
                try:
                    detail = e.read().decode("utf-8")[:300]
                except Exception:
                    pass
                raise ApiError(f"{e.code} {path}: {detail}") from e
            except urllib.error.URLError as e:
                if attempt < retries:
                    time.sleep(3 * (attempt + 1))
                    continue
                raise ApiError(f"network error {path}: {e}") from e
        raise ApiError(f"gave up {path}")


# ── 응답 파싱 (필드 이름이 조금 달라도 견디게) ──────────────────

def _list_from(resp, *keys):
    if isinstance(resp, list):
        return resp
    if isinstance(resp, dict):
        for k in keys:
            if isinstance(resp.get(k), list):
                return resp[k]
    return []


def parse_rankings(resp) -> tuple[list[dict], dict]:
    rows = _list_from(resp, "rankings", "items", "data")
    out = []
    for r in rows:
        if not isinstance(r, dict):
            continue
        name = r.get("name") or r.get("entity_name") or ""
        out.append({
            "rank": int(r.get("rank") or r.get("position") or len(out) + 1),
            "name": name,
            "score": float(r.get("score") or 0),
            "previous_rank": r.get("previous_rank"),
            "genrank_slug": r.get("slug") or r.get("entity_slug") or name,
            "id": r.get("id") or r.get("entity_id"),
        })
    out.sort(key=lambda x: x["rank"])
    meta = {}
    if isinstance(resp, dict):
        for k in ("week_start", "week", "previous_week", "methodology_version"):
            if resp.get(k) is not None:
                meta[k] = resp.get(k)
        if isinstance(resp.get("meta"), dict):
            for k in ("week_start", "week", "methodology_version"):
                if resp["meta"].get(k) is not None and k not in meta:
                    meta[k] = resp["meta"][k]
    return out, meta


def parse_questions(resp) -> list[dict]:
    rows = _list_from(resp, "questions", "items", "data")
    out = []
    for q in rows:
        if not isinstance(q, dict):
            continue
        slug = q.get("slug") or q.get("question_slug") or q.get("id")
        text = q.get("text") or q.get("question") or q.get("text_ko") or ""
        if not slug or not text:
            continue
        rank = q.get("rank")
        score = None
        if isinstance(rank, dict):
            score = rank.get("score")
        elif isinstance(rank, (int, float)):
            score = rank
        status = q.get("status") or q.get("state") or "active"
        gate = q.get("gate") if isinstance(q.get("gate"), dict) else {}
        published = gate.get("published", True)
        if status and str(status).lower() not in ("active", "published", "live"):
            continue
        if published is False:
            continue
        # 답변에 나온 브랜드 수 — API 는 gate.entities 에 담는다 (공개 페이지의 "브랜드 57")
        brands = gate.get("entities")
        if brands is None:
            brands = q.get("brands") if q.get("brands") is not None else q.get("entities")
        out.append({"slug": slug, "text": text, "rank_score": int(round(score or 0)),
                    "brands": int(brands or 0),
                    "models_agreeing": gate.get("models_agreeing"),
                    "intent": q.get("intent")})
    out.sort(key=lambda x: -x["rank_score"])
    return out


def _panel_key_of(name_text: str) -> str | None:
    nm = str(name_text or "").lower()
    for pk, tokens in PANEL_MATCH:
        if any(t in nm for t in tokens):
            return pk
    return None


def aggregate_top3(results_resp, k: int = 3) -> list[list[str]]:
    """질문 상위 3개 — 4주 window 의 cells_4w 를 패널 가중치로 합산한다.
    (공개 페이지 질문 순위는 최신 1주 답변이 아니라 4주 언급·순서 가중 합산이라
     responses 한 주만 세면 공개 순위와 달라진다. cells_4w 가 없을 때만 responses 로 계산.)"""
    c4 = results_resp.get("cells_4w") if isinstance(results_resp, dict) else None
    # 실 응답: cells_4w = {from_week, to_week, cells[]} 이고 엔티티 목록은 최상위 `entities` 에 있다.
    ent_list = None
    if isinstance(c4, dict):
        ent_list = c4.get("entities") if isinstance(c4.get("entities"), list) else None
    if ent_list is None and isinstance(results_resp, dict) and isinstance(results_resp.get("entities"), list):
        ent_list = results_resp["entities"]
    if isinstance(c4, dict) and isinstance(c4.get("cells"), list) and ent_list:
        weights: dict[str, float] = {}
        for m in (results_resp.get("models") or []):
            if not isinstance(m, dict):
                continue
            mid = str(m.get("model_id") or m.get("id") or "")
            w = m.get("weight")
            if mid:
                weights[mid] = float(w) if w is not None else 1.0
        names: dict[str, str] = {}
        slugs: dict[str, str] = {}
        for e in ent_list:
            if not isinstance(e, dict):
                continue
            eid = str(e.get("id") or e.get("slug") or e.get("name") or "")
            if not eid:
                continue
            names[eid] = str(e.get("name") or eid)
            slugs[eid] = str(e.get("slug") or eid)
        score: dict[str, float] = {}
        total_mentions: dict[str, int] = {}
        weighted_rank: dict[str, float] = {}
        for c in c4["cells"]:
            if not isinstance(c, dict):
                continue
            eid = str(c.get("entity_id") or c.get("entity_slug") or "")
            if not eid:
                continue
            mentions = int(c.get("mentions") or 0)
            if mentions <= 0:
                continue
            trials = int(c.get("trials") or 0)
            share = (mentions / trials) if trials else float(mentions)
            w = weights.get(str(c.get("model_id") or ""), 1.0)
            score[eid] = score.get(eid, 0.0) + w * share
            total_mentions[eid] = total_mentions.get(eid, 0) + mentions
            mr = c.get("mean_rank")
            if isinstance(mr, (int, float)) and mr > 0:
                weighted_rank.setdefault(eid, 0.0)
                weighted_rank[eid] += w * mentions * float(mr)
        # 공개 질문 순위는 4주 언급 수가 먼저다 — 그 다음 패널 가중 합산, 마지막으로 평균 순위.
        ranked = sorted(score.items(), key=lambda kv: (-total_mentions.get(kv[0], 0), -kv[1], weighted_rank.get(kv[0], 99.0)))[:k]
        if ranked:
            filled = [[names.get(eid, eid), slugs.get(eid, eid)] for eid, _ in ranked]
            while len(filled) < k:
                filled.append(["", ""])
            return filled
    responses = _list_from(results_resp, "responses", "results", "items")
    score: dict[str, float] = {}
    names: dict[str, str] = {}
    for resp in responses:
        if not isinstance(resp, dict):
            continue
        ents = resp.get("entities") or []
        for idx, e in enumerate(ents):
            if isinstance(e, str):
                slug, name = e, e
            else:
                slug = e.get("slug") or e.get("id") or e.get("name") or ""
                name = e.get("name") or slug
            if not slug:
                continue
            score[slug] = score.get(slug, 0.0) + 1.0 / (idx + 1)
            names[slug] = name
    ranked = sorted(score.items(), key=lambda kv: -kv[1])[:k]
    filled = [[names[s], s] for s, _ in ranked]
    while len(filled) < k:
        filled.append(["", ""])
    return filled


def row_count_for(resp) -> int:
    n = 0
    for resp in _list_from(resp, "responses", "results", "items"):
        if isinstance(resp, dict) and resp.get("entities"):
            n += 1
    return n


def parse_matrix(resp, panel_order: list[str]) -> dict | None:
    """표면별 언급 수 매트릭스 → model_mentions.
    API v2 `CategoryMatrixResponse`: surfaces[{model_id,name,role,weight}] · rows[{name, cells[{model_id,trials,mentions}]}].
    cells 는 surfaces 와 같은 순서. 모양이 다르면 None."""
    rows = None
    surfaces_list = None
    if isinstance(resp, dict):
        if isinstance(resp.get("rows"), list):
            rows = resp["rows"]
            surfaces_list = resp.get("surfaces") if isinstance(resp.get("surfaces"), list) else None
        else:
            for k in ("entities", "matrix", "items", "data"):
                if isinstance(resp.get(k), list):
                    rows = resp[k]
                    break
    elif isinstance(resp, list):
        rows = resp
    if not rows:
        return None
    out = []
    trials_seen: list[int] = []
    # surfaces 순서 → 우리 패널 키
    surf_keys: list[str | None] = []
    if surfaces_list:
        for s in surfaces_list:
            if not isinstance(s, dict):
                surf_keys.append(None)
                continue
            nm = " ".join(str(s.get(k) or "") for k in ("name", "provider", "model_id"))
            surf_keys.append(_panel_key_of(nm))
    for r in rows:
        if not isinstance(r, dict):
            continue
        name = r.get("name") or r.get("entity_name") or r.get("entity") or ""
        if isinstance(name, dict):
            name = name.get("name") or ""
        counts = None
        cells = r.get("cells")
        if isinstance(cells, list) and cells and isinstance(cells[0], dict):
            by_key: dict[str, int] = {}
            for i, c in enumerate(cells):
                pk = surf_keys[i] if i < len(surf_keys) else None
                if pk is None:
                    mk = _panel_key_of(str(c.get("model_id") or "") + " " + str(c.get("name") or ""))
                    pk = mk
                if pk is None:
                    continue
                by_key[pk] = int(c.get("mentions") or 0)
                tr = int(c.get("trials") or 0)
                if tr:
                    trials_seen.append(tr)
            if by_key:
                counts = [by_key.get(pk, 0) for pk in panel_order]
        if counts is None:
            surfaces = r.get("surfaces") or r.get("mentions") or r.get("by_surface") or r.get("columns")
            if isinstance(surfaces, dict):
                counts = []
                for pk in panel_order:
                    v = surfaces.get(pk)
                    if v is None:
                        v = next((vv for kk, vv in surfaces.items() if str(kk).lower().startswith(pk[:6])), 0)
                    counts.append(int(v.get("mentions", 0) if isinstance(v, dict) else (v or 0)))
            elif isinstance(surfaces, list) and surfaces and isinstance(surfaces[0], dict):
                by_key2 = {}
                for s in surfaces:
                    sk = str(s.get("key") or s.get("model_id") or s.get("surface") or s.get("name") or "").lower()
                    by_key2[sk] = int(s.get("mentions", s.get("answers", 0)) or 0)
                counts = []
                for pk in panel_order:
                    hit = 0
                    for sk, v in by_key2.items():
                        if pk.replace("_", "") in sk.replace("_", "").replace("-", "") or pk.split("_")[0] in sk:
                            hit = v
                            break
                    counts.append(hit)
        if name and counts and len(counts) == len(panel_order) and any(counts):
            out.append({"name": name, "counts": counts})
    if not out:
        return None
    trials = max(trials_seen) if trials_seen else 32
    win = ""
    wobj = resp.get("window") if isinstance(resp, dict) else None
    if isinstance(wobj, dict):
        fw, tw = wobj.get("from_week") or "", wobj.get("to_week") or ""
        if fw and tw:
            win = f"{fw} ~ {tw}"
    elif isinstance(wobj, str):
        win = wobj
    return {"unit": f"답변 {trials}개 중 언급한 답변 수", "window": win or "최근 4주",
            "order": panel_order, "rows": out[:10]}


def parse_panel(resp) -> list[dict] | None:
    rows = _list_from(resp, "models", "items", "data")
    if not rows:
        return None
    found = {}
    for m in rows:
        if not isinstance(m, dict):
            continue
        nm = " ".join(str(m.get(k) or "") for k in ("name", "model", "model_id", "display_name", "provider")).lower()
        for pk, tokens in PANEL_MATCH:
            if pk in found:
                continue
            if any(t in nm for t in tokens):
                found[pk] = m
                break
    if len(found) < 6:
        return None
    panel = []
    raw_w = []
    for d in DEFAULT_PANEL:
        m = found[d["key"]]
        w = m.get("weight")
        if w is None:
            w = m.get("share") or m.get("pct") or 0
        raw_w.append(float(w or 0))
        panel.append({"key": d["key"], "service": d["service"], "model": str(m.get("name") or m.get("model") or m.get("model_id") or ""), "weight": 0})
    total = sum(raw_w) or 1.0
    for p, w in zip(panel, raw_w):
        p["weight"] = round(w * 100.0 / total, 1) if total else 0
    return panel


def week_label_from(week_start: str | None, api_week=None) -> str:
    if api_week:
        return str(api_week)
    if not week_start:
        return ""
    d = datetime.strptime(week_start[:10], "%Y-%m-%d").date()
    # GenRank 한국어 지수 주차 번호: 1월 1일이 속한 주(일요일 시작)를 1주로 센다
    # (2026-01-01 목요일 → 1주는 2025-12-28 시작, 2026-12-27 은 2026-53주)
    jan1 = d.replace(month=1, day=1)
    week1 = jan1 - __import__("datetime").timedelta(days=(jan1.weekday() + 1) % 7)
    n = ((d - week1).days // 7) + 1
    return f"{d.year}-{n:02d}"


def edition_date_of(week_start: str) -> str:
    d = datetime.strptime(week_start[:10], "%Y-%m-%d")
    return f"{d.year}년 {d.month}월 {d.day}일"


def run(args):
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    lang = cfg.get("language", "ko")
    key = os.environ.get("GENRANK_API_KEY", "").strip()
    base = args.base_url or os.environ.get("GENRANK_BASE_URL", DEFAULT_BASE)
    if not key:
        print("GENRANK_API_KEY 환경변수가 없습니다. https://www.genrank.com/api-key 에서 발급해 넣으세요.", file=sys.stderr)
        return 2

    now = datetime.now(KST)
    if now.weekday() == 6 and not args.force:
        print("오늘은 일요일(KST)입니다 — 주간 측정일이라 키 한도가 10/분·100/일로 낮고 측정이 진행 중입니다. "
              "월요일 00:10 KST 이후에 돌리거나, 정말 필요하면 --force 를 붙이세요.", file=sys.stderr)
        return 3

    client = Client(base, key, min_interval=args.interval)

    if args.discover:
        resp, _ = client.get("/categories", {"language": lang, "q": args.discover, "limit": 30}, use_etag=False)
        rows = _list_from(resp, "categories", "items", "data")
        print(f"q={args.discover!r}: {resp.get('total', len(rows)) if isinstance(resp, dict) else len(rows)} categories")
        for c in rows[:30]:
            leaders = ", ".join(f"{l.get('rank', i + 1)}.{l.get('name')}" for i, l in enumerate((c.get("leaders") or [])[:3]))
            print(f"  {c.get('key'):38s} {str(c.get('name_ko') or '')[:18]:20s} 질문 {c.get('questions')} · {leaders}")
        return 0

    # 1) 주 상태: 새 주가 completed 인지 확인
    week_start = None
    week_label = None
    methodology = None
    try:
        runs, _ = client.get("/runs", {"language": lang, "weeks": 2})
        rows = _list_from(runs, "runs", "items", "data")
        completed = [r for r in rows if isinstance(r, dict) and str(r.get("status") or r.get("state") or "").lower() in ("completed", "done", "complete")]
        if completed:
            r0 = sorted(completed, key=lambda r: str(r.get("week_start") or r.get("week") or ""), reverse=True)[0]
            week_start = r0.get("week_start") or r0.get("week")
            week_label = r0.get("week_label") or r0.get("week_number") or r0.get("label")
            methodology = r0.get("methodology_version")
        latest = rows[0] if rows else None
        print(f"runs: latest={latest.get('week_start') if isinstance(latest, dict) else latest} status={latest.get('status') if isinstance(latest, dict) else ''}"
              + (f" → completed {week_start}" if week_start else " → completed run 없음(지난 스냅샷 유지)"))
        if latest and not week_start:
            # 완료된 주가 아직 없으면 최신 completed 가 나올 때까지 기다린다 (지금은 쓰지 않음)
            print("새 주 측정이 아직 completed 가 아닙니다. 기존 스냅샷을 유지합니다.", file=sys.stderr)
            if not args.force:
                return 4
    except ApiError as e:
        print("runs 조회 실패(무시하고 rankings meta 로 진행):", e, file=sys.stderr)

    # 2) 패널(모델 가중치)
    panel = None
    try:
        models_resp, _ = client.get("/models", {"language": lang, "scope": "national"})
        panel = parse_panel(models_resp)
    except ApiError as e:
        print("models 조회 실패:", e, file=sys.stderr)
    if panel is None:
        try:
            old = json.loads((SNAPSHOTS / "latest.json").read_text(encoding="utf-8"))
            panel = old["meta"]["panel"]
            print("panel: 이전 스냅샷 값을 유지")
        except Exception:
            panel = DEFAULT_PANEL
            print("panel: 기본값 사용")

    panel_order = [p["key"] for p in panel]
    cats_out = []
    endpoints = []
    quota = {}
    meta_seen = {"week_start": week_start, "methodology_version": methodology}

    for i, c in enumerate(cfg["categories"]):
        if args.dry_run and i >= 1:
            break
        key_c = c["key"]
        cat = {"key": key_c, "group": c["group"], "label": c["label"], "brand_count": None, "question_count": 0, "rankings": []}

        rk, rmeta = client.get(f"/categories/{key_c}/rankings", {"language": lang, "limit": 10})
        endpoints.append(f"GET /categories/{key_c}/rankings?language={lang}&limit=10")
        rankings, rmeta = parse_rankings(rk)
        if isinstance(rk, dict) and rk.get("total") is not None:
            cat["brand_count"] = rk.get("total")
        for k in ("week_start", "week", "methodology_version"):
            if rmeta.get(k) and not meta_seen.get(k):
                meta_seen[k] = rmeta[k]
        if rmeta.get("week_start") and not meta_seen.get("week_start"):
            meta_seen["week_start"] = rmeta["week_start"]
        if rmeta.get("methodology_version"):
            meta_seen["methodology_version"] = rmeta["methodology_version"]
        cat["rankings"] = [{"rank": r["rank"], "name": r["name"], "score": r["score"], "previous_rank": r["previous_rank"], "genrank_slug": r["genrank_slug"]} for r in rankings[:5]]

        # 질문 목록
        try:
            qresp, _ = client.get(f"/categories/{key_c}/questions", {"language": lang, "limit": 30})
            endpoints.append(f"GET /categories/{key_c}/questions?language={lang}&limit=30")
            qs = parse_questions(qresp)
            if i == 0:
                try:
                    q0 = (qresp.get("questions") or [None])[0]
                    print("  DEBUG qresp keys:", list(qresp.keys()) if isinstance(qresp, dict) else type(qresp).__name__)
                    print("  DEBUG q0 keys:", list(q0.keys()) if isinstance(q0, dict) else None)
                    print("  DEBUG q0 gate:", json.dumps(q0.get("gate"), ensure_ascii=False)[:300] if isinstance(q0, dict) else None,
                          "| total:", q0.get("total") if isinstance(q0, dict) else None,
                          "| entities:", q0.get("entities") if isinstance(q0, dict) else None,
                          "| brands:", q0.get("brands") if isinstance(q0, dict) else None)
                except Exception as e:
                    print("  DEBUG q0 err:", e)
            # 공개 페이지의 "질문 N개"는 지금 점수를 합산하는 활성 질문 수다. API total 은 retired 까지 센다.
            cat["question_count"] = len(qs) if qs else (qresp.get("total") if isinstance(qresp, dict) and qresp.get("total") is not None else 0)
            if c.get("question_results"):
                q_out = []
                for q in qs[: int(c["question_results"])]:
                    try:
                        res, _ = client.get(f"/questions/{q['slug']}/results", {"language": lang})
                        endpoints.append(f"GET /questions/{q['slug']}/results?language={lang}")
                        if not q_out:
                            try:
                                c4 = res.get("cells_4w") if isinstance(res, dict) else None
                                print("  DEBUG res keys:", list(res.keys()) if isinstance(res, dict) else type(res).__name__)
                                print("  DEBUG cells_4w type:", type(c4).__name__,
                                      "keys:", list(c4.keys()) if isinstance(c4, dict) else None)
                                print("  DEBUG cells_4w sample:", json.dumps(c4, ensure_ascii=False)[:500] if c4 is not None else None)
                                print("  DEBUG models[0]:", json.dumps((res.get("models") or [None])[0], ensure_ascii=False)[:200] if isinstance(res, dict) else None)
                                print("  DEBUG responses[0]:", json.dumps((res.get("responses") or [None])[0], ensure_ascii=False)[:300] if isinstance(res, dict) else None)
                            except Exception as e:
                                print("  DEBUG res err:", e)
                        top3 = aggregate_top3(res)
                        n_ent = len(res.get("entities") or []) if isinstance(res, dict) and isinstance(res.get("entities"), list) else 0
                        if not q_out:
                            print("  DEBUG question:", q["slug"], "entities:", n_ent, "cells:", len(((res.get("cells_4w") or {}).get("cells")) or []),
                                  "week:", res.get("week_start"), "models:", len(res.get("models") or []), "responses:", len(res.get("responses") or []))
                            print("  DEBUG top3:", top3)
                        q_out.append({"slug": q["slug"], "text": q["text"], "rank_score": q["rank_score"],
                                      "brands": q.get("brands") or n_ent, "top3": top3})
                    except ApiError as e:
                        print("  question results 실패:", q["slug"], e, file=sys.stderr)
                cat["questions"] = q_out
        except ApiError as e:
            print("  questions 실패:", key_c, e, file=sys.stderr)

        # 표면별 언급 매트릭스(설정된 카테고리만)
        if c.get("fetch_matrix"):
            try:
                mresp, _ = client.get(f"/categories/{key_c}/matrix", {"language": lang, "limit": 10})
                endpoints.append(f"GET /categories/{key_c}/matrix?language={lang}&limit=10")
                mm = parse_matrix(mresp, panel_order)
                if mm:
                    cat["model_mentions"] = mm
                    print(f"  matrix {key_c}: {len(mm['rows'])} rows · {mm['window']} · {mm['unit']} · 첫 행 {mm['rows'][0]['name']} {mm['rows'][0]['counts']}")
                else:
                    print(f"  matrix 응답 모양을 해석하지 못했습니다 ({key_c}) — keys={list(mresp.keys()) if isinstance(mresp, dict) else type(mresp).__name__} — 이전 스냅샷 값 유지", file=sys.stderr)
                    try:
                        old = json.loads((SNAPSHOTS / "latest.json").read_text(encoding="utf-8"))
                        for oc in old["categories"]:
                            if oc["key"] == key_c and oc.get("model_mentions"):
                                cat["model_mentions"] = oc["model_mentions"]
                    except Exception:
                        pass
            except ApiError as e:
                print("  matrix 실패:", e, file=sys.stderr)
        if cat.get("questions"):
            print(f"  {key_c}: 질문 {cat['question_count']}개(활성) · 첫 질문 top3 {[t[0] for t in cat['questions'][0]['top3']]} · 브랜드 {cat['questions'][0]['brands']}")
        else:
            print(f"  {key_c}: 질문 {cat['question_count']}개(활성) · 순위 1~{len(cat['rankings'])}")
        cats_out.append(cat)

    wk = meta_seen.get("week_start") or week_start
    if not wk:
        print("week_start 를 알 수 없습니다 — 중단", file=sys.stderr)
        return 5
    wk = str(wk)[:10]
    label = week_label_from(wk, meta_seen.get("week"))

    got_panel = panel if panel and len(panel) == 6 else DEFAULT_PANEL
    snapshot = {
        "meta": {
            "source": "GenRank API v2",
            "week_start": wk,
            "week_label": label,
            "edition_date": edition_date_of(wk),
            "methodology_version": str(meta_seen.get("methodology_version") or ""),
            "language": lang,
            "confirmed_at": now.isoformat(timespec="seconds"),
            "panel": got_panel,
            "api": {"base": base, "endpoints": sorted(set(endpoints))},
        },
        "groups": [{"key": k, "label": v} for k, v in GROUP_LABELS.items()],
        "categories": cats_out,
    }

    if args.dry_run:
        print(json.dumps(snapshot, ensure_ascii=False, indent=1)[:4000])
        print("--dry-run: 파일을 쓰지 않았습니다.")
        return 0

    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    (SNAPSHOTS / f"{wk}.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=1), encoding="utf-8")
    (SNAPSHOTS / "latest.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"snapshot 저장: data/snapshots/{wk}.json · {len(cats_out)} categories · {label} · 방법론 {snapshot['meta']['methodology_version']}")
    print(f"API 호출 {len(client.calls)}회, 엔드포인트 {len(set(endpoints))}개")
    return 0


def selftest():
    assert week_label_from("2026-12-27") == "2026-53", week_label_from("2026-12-27")
    assert week_label_from("2026-01-04") == "2026-02", week_label_from("2026-01-04")
    rankings, meta = parse_rankings({"week_start": "2026-12-27", "methodology_version": "v7.3",
                                     "rankings": [{"id": "a", "slug": "갯마을-차차차", "name": "갯마을 차차차", "rank": 1, "score": 112.3, "previous_rank": 2}]})
    assert rankings[0]["genrank_slug"] == "갯마을-차차차" and rankings[0]["score"] == 112.3 and meta["methodology_version"] == "v7.3"
    qs = parse_questions({"questions": [{"slug": "q1", "text": "질문?", "status": "active", "rank": {"score": 86}, "gate": {"published": True}},
                                         {"slug": "q2", "text": "오래된 질문", "status": "retired", "rank": {"score": 10}}]})
    assert [q["slug"] for q in qs] == ["q1"]
    res = {"responses": [{"entities": [{"slug": "a", "name": "A"}, {"slug": "b", "name": "B"}]},
                         {"entities": [{"slug": "b", "name": "B"}, {"slug": "c", "name": "C"}]},
                         {"entities": [{"slug": "b", "name": "B"}, {"slug": "a", "name": "A"}]}]}
    assert aggregate_top3(res) == [["B", "b"], ["A", "a"], ["C", "c"]], aggregate_top3(res)
    mm = parse_matrix({"rows": [{"name": "X", "surfaces": {"chatgpt": 8, "naver_briefing": 9, "claude": 4, "gemini": 5, "google_aio": 7, "naver_tab": 0}}]},
                      ["chatgpt", "naver_briefing", "claude", "gemini", "google_aio", "naver_tab"])
    assert mm and mm["rows"][0]["counts"] == [8, 9, 4, 5, 7, 0], mm
    panel = parse_panel({"models": [{"name": "GPT-6 Luna", "weight": 25}, {"name": "Naver AI Briefing", "weight": 23}, {"name": "Claude Haiku 5.5", "weight": 19},
                                      {"name": "Gemini 3.5 Flash-Lite", "weight": 16}, {"name": "Google AI Overviews", "weight": 9}, {"name": "Naver AI Tab", "weight": 8}]})
    assert panel and panel[0]["key"] == "chatgpt" and panel[2]["key"] == "claude" and panel[4]["key"] == "google_aio", panel
    print("fetch_genrank selftest ok")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url")
    ap.add_argument("--interval", type=float, default=2.2, help="분당 한도(30)를 지키는 최소 요청 간격(초)")
    ap.add_argument("--discover", help="카테고리 검색: q 로 /categories 를 조회해 key·상위 3개 출력")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--force", action="store_true", help="일요일 KST 에도 실행")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        sys.exit(selftest())
    sys.exit(run(args))


if __name__ == "__main__":
    main()
