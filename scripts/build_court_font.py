#!/usr/bin/env python3
"""v17 — 「AI 추천 청문회」 호외(號外) 서체 Hahmlet 서브셋 (assets/fonts/hahmlet-var.woff2).

  · 원본: data/font-cache/Hahmlet.ttf (Hahmlet — © 2020 The Hahmlet Project Authors, SIL OFL 1.1)
    (리포에는 서브셋 결과만 커밋. data/ 는 읽기만 한다.)
  · 사이트에 실제로 쓰인 글자만 골라 가변(wght 100~900) woff2 로 잘라 낸다.
  · 실행: python3 scripts/build_court_font.py   (build_site.py 뒤에)
산출물
  assets/fonts/hahmlet-var.woff2
  assets/fonts/LICENSES.md 에 Hahmlet 라이선스 절 추가
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "data/font-cache"
OUT = ROOT / "assets/fonts"

EXTRA = (
    " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`"
    "abcdefghijklmnopqrstuvwxyz{|}~"
    "·—–…↗↘→←▲▼●○■□▪◆◇「」『』《》〈〉()[]{}×÷±"
    "가나다라마바사아자차카타파하고노도로모보소오조초코토포호"
    "년월일시분초"
)


def collect_chars() -> str:
    chars: set[str] = set(EXTRA)
    paths = [ROOT / "index.html", ROOT / "404.html", ROOT / "assets/bundle/genrank.js",
             ROOT / "scripts/court.py", ROOT / "scripts/schedule.py", ROOT / "scripts/build_site.py"]
    paths += sorted((ROOT / "c").glob("*/index.html")) + sorted((ROOT / "w").glob("*/index.html"))
    for p in paths:
        try:
            chars |= set(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    for ch in "\n\r\t":
        chars.discard(ch)
    return "".join(sorted(chars))


def main() -> int:
    src = CACHE / "Hahmlet.ttf"
    if not src.exists():
        print("missing", src)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    tf = OUT / ".hahmlet-chars.txt"
    tf.write_text(collect_chars(), encoding="utf-8")
    dst = OUT / "hahmlet-var.woff2"
    cmd = [
        sys.executable, "-m", "fontTools.subset", str(src),
        f"--text-file={tf}", f"--output-file={dst}",
        "--flavor=woff2",
        "--layout-features=kern,liga,calt,tnum,lnum,ccmp,locl,mark,mkmk",
        "--no-hinting", "--desubroutinize",
        "--name-IDs=1,2,3,4,6",
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    tf.unlink(missing_ok=True)
    if r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        return 1
    lic_path = OUT / "LICENSES.md"
    lic = lic_path.read_text(encoding="utf-8") if lic_path.exists() else "# 글꼴 라이선스\n"
    head = "## Hahmlet — © 2020 The Hahmlet Project Authors (SIL OFL 1.1) · v17 호외 제목 서체"
    if head not in lic:
        body = (CACHE / "OFL-Hahmlet.txt").read_text(encoding="utf-8", errors="ignore").strip()[:12000]
        lic = lic.rstrip() + "\n\n" + head + "\n\n```\n" + body + "\n```\n"
        lic_path.write_text(lic, encoding="utf-8")
    print(f"hahmlet-var.woff2 {dst.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
