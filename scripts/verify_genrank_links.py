#!/usr/bin/env python3
"""v9 전수 검증 ② — 빌드된 모든 HTML 에 들어 있는 GenRank.com 링크를 실제 브라우저(Playwright Chromium)로
하나씩 열어 HTTP 상태를 확인한다 (curl 은 Cloudflare 403 이라 브라우저로 확인).
결과: docs/screenshots/genrank-link-audit.json · broken 0 이면 exit 0.
"""
from __future__ import annotations

import html as _html
import json
import os
import re
import sys
import time
from pathlib import Path

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/work/ct_audit/libs/usr/lib/x86_64-linux-gnu")

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/screenshots/genrank-link-audit.json"


def collect() -> tuple[dict[str, list[str]], dict[str, str]]:
    files = [ROOT / "index.html", ROOT / "404.html"]
    for d in ("c", "w", "ott", "q"):
        files += sorted((ROOT / d).glob("*/index.html"))
    found: dict[str, list[str]] = {}
    kinds: dict[str, str] = {}
    for f in files:
        s = f.read_text(encoding="utf-8")
        rel = f.relative_to(ROOT).as_posix()
        for m in re.finditer(r'href="(https://www\.genrank\.com[^"]*)"', s):
            u = _html.unescape(m.group(1))
            found.setdefault(u, []).append(rel)
        for m in re.finditer(r'data-genrank-link="([a-z]+)"', s):
            kinds.setdefault(rel, m.group(1))
    return found, kinds


def main() -> int:
    from playwright.sync_api import sync_playwright

    links, _ = collect()
    # 정렬: 카테고리 → 질문 → 작품 → 기타
    def key(u: str):
        if "/c/" in u:
            return (0, u)
        if "/q/" in u:
            return (1, u)
        if "/e/" in u:
            return (2, u)
        return (3, u)

    urls = sorted(links, key=key)
    prev = {}
    if "--resume" in sys.argv and OUT.exists():
        try:
            for r in json.loads(OUT.read_text(encoding="utf-8")).get("results", []):
                if r.get("status") == 200:
                    prev[r["url"]] = r
        except Exception:  # noqa: BLE001
            prev = {}
    todo = [u for u in urls if u not in prev]
    print(f"resume: {len(prev)} already HTTP 200 · testing {len(todo)} remaining")
    if prev and todo:
        print("cooling down 25s before retrying the rate-limited links…")
        time.sleep(25)
    results = list(prev.values())
    UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

    def navigate(page, url):
        """Vercel Security Checkpoint(429) 는 JS 로 잠시 뒤 스스로 통과한다 — 예의 있게 간격을 두고 몇 번까지 다시 확인한다."""
        status = None
        for attempt in range(5):
            resp = page.goto(url, wait_until="domcontentloaded", timeout=30000)
            status = resp.status if resp else None
            if status in (200, 404):
                return status
            title = page.title()
            if status in (429, 403) or "Checkpoint" in title:
                # 챌린지가 스스로 통과하길 기다렸다가 다시 요청
                for _ in range(4):
                    page.wait_for_timeout(2000)
                    if "Checkpoint" not in page.title() and page.title().strip():
                        break
                page.wait_for_timeout(1200 * (attempt + 1))
                continue
            break
        return status

    with sync_playwright() as p:
        b = p.chromium.launch(headless=True, args=["--no-sandbox", "--disable-blink-features=AutomationControlled"])
        ctx = b.new_context(user_agent=UA, locale="ko-KR", viewport={"width": 1366, "height": 900})
        page = ctx.new_page()
        # 워밍업: 첫 요청에서 Vercel 챌린지를 통과시켜 쿠키를 받아 둔다
        w_status = navigate(page, "https://www.genrank.com/ko-kr")
        print("warmup /ko-kr:", w_status, page.title()[:40])
        # 대조군: 존재하지 않는 주소는 정말 404 로 판별되는지 먼저 확인
        control = navigate(page, "https://www.genrank.com/ko-kr/q/this-slug-does-not-exist-gr9")
        print("control (invalid slug):", control, page.title()[:40])
        for i, u in enumerate(todo, 1):
            t0 = time.time()
            try:
                status = navigate(page, u)
                final = page.url
            except Exception as e:  # noqa: BLE001
                status, final = f"ERR {type(e).__name__}", u
            results.append({"url": u, "status": status, "final": final, "secs": round(time.time() - t0, 1),
                            "where": links[u][:6], "n_refs": len(links[u])})
            print(f"[{i:02d}/{len(todo)}] {status} {u.split('genrank.com')[-1]} ({len(links[u])} refs)")
            time.sleep(0.8)  # 사이트에 부담을 주지 않는 간격
        ctx.close()
        b.close()
    bad = [r for r in results if r["status"] != 200]
    summary = {"tested": len(results), "http200": sum(1 for r in results if r["status"] == 200), "broken": len(bad),
               "control_invalid_slug_status": control, "warmup_status": w_status, "generated_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"summary": summary, "results": results}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("SUMMARY:", json.dumps(summary, ensure_ascii=False))
    for r in bad:
        print("  BROKEN:", r["status"], r["url"])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
