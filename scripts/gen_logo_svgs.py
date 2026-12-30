#!/usr/bin/env python3
"""web/src/logos.json (단일 원본) → assets/logos/{key}.svg (단색 #F5F5F4 · 투명 배경).

인라인 SVG(사이트 UI · currentColor)는 logos.json 의 body 를 그대로 쓰고,
공유 카드 캔버스(new Image → drawImage)는 이 SVG 파일을 쓴다.
Run: python3 scripts/gen_logo_svgs.py
"""
from __future__ import annotations

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "web/src/logos.json"
OUT = ROOT / "assets/logos"


def main():
    j = json.loads(SRC.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for key, m in j["marks"].items():
        vx, vy, vw, vh = m["vb"]
        body = m["body"].replace("currentColor", "#F5F5F4")
        w = round(24 * vw / vh, 1) if vw != vh else 24
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx} {vy} {vw} {vh}" '
            f'width="{w}" height="24" fill="#F5F5F4" role="img" aria-label="{m["label"]}">{body}</svg>\n'
        )
        (OUT / f"{key}.svg").write_text(svg, encoding="utf-8")
        print(f"  {key}.svg  {len(svg)} bytes")


if __name__ == "__main__":
    main()
