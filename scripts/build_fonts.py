#!/usr/bin/env python3
"""《1위인데, 못 봅니다》 — 로컬 서체 서브셋 빌드.

이 사이트에 실제로 쓰인 글자만 골라 woff2(웹)와 TTF(OG 이미지용 Pillow)로 잘라 낸다.
원본 글꼴은 data/font-cache/ 에 없으면 내려받는다(리포에는 서브셋 결과만 커밋).

  python3 scripts/build_fonts.py

산출물 assets/fonts/
  hahmlet-var.woff2        Hahmlet (명조 · 제목) 100~900 가변
  pretendard-var.woff2     Pretendard (고딕 · 본문/UI) 45~930 가변
  plexmono-400/500/600.woff2  IBM Plex Mono (숫자·코드·영수증)
  og-hahmlet-600.ttf       OG 이미지(Pillow)용 정적 인스턴스
  og-pretendard-400/600/700.ttf
  og-plexmono-500/600.ttf
  LICENSES.md              글꼴 라이선스
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "data/font-cache"
OUT = ROOT / "assets/fonts"
SRC = {
    "Hahmlet.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/hahmlet/Hahmlet%5Bwght%5D.ttf",
    "PretendardVariable.ttf": "https://github.com/orioncactus/pretendard/raw/main/packages/pretendard/dist/public/variable/PretendardVariable.ttf",
    "IBMPlexMono-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Regular.ttf",
    "IBMPlexMono-Medium.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Medium.ttf",
    "IBMPlexMono-SemiBold.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-SemiBold.ttf",
    "OFL-Hahmlet.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/hahmlet/OFL.txt",
    "OFL-IBMPlexMono.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/OFL.txt",
    "OFL-Pretendard.txt": "https://raw.githubusercontent.com/orioncactus/pretendard/main/LICENSE",
}

# 사이트가 아니라 JS·OG 생성기가 동적으로 조립하는 글자까지 넉넉히 덮는다.
EXTRA = (
    " !\"#$%&'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`"
    "abcdefghijklmnopqrstuvwxyz{|}~"
    "·—–…↗↘→←▲▼●○■□▪◆◇「」『』《》〈〉()[]{}§¶†‡°′″×÷±"
    "가나다라마바사아자차카타파하고노도로모보소오조초코토포호"
    "，「」いABC 123"
)


def ensure_sources():
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, url in SRC.items():
        p = CACHE / name
        if not p.exists() or p.stat().st_size < 1000:
            print("download", name)
            subprocess.run(["curl", "-sL", "--max-time", "180", "-o", str(p), url], check=True)
    # 라이선스 사본도 리포에 남긴다
    lic = [
        ("OFL-Hahmlet.txt", "Hahmlet — © 2020 The Hahmlet Project Authors (OFL 1.1)"),
        ("OFL-Pretendard.txt", "Pretendard — © 2021 Kil Hyung-jin (OFL 1.1)"),
        ("OFL-IBMPlexMono.txt", "IBM Plex Mono — © 2017 IBM Corp. (OFL 1.1)"),
    ]
    lines = ["# 글꼴 라이선스", ""]
    for fn, head in lic:
        lines += [f"## {head}", "", "```", (CACHE / fn).read_text(encoding="utf-8", errors="ignore").strip()[:12000], "```", ""]
    (OUT / "LICENSES.md").write_text("\n".join(lines), encoding="utf-8")


def collect_chars() -> str:
    chars: set[str] = set(EXTRA)
    # 빌드된 HTML + JS + 생성기(문구를 코드에 들고 있음)
    paths = list(ROOT.glob("**/*.html")) + [ROOT / "assets/app.js", ROOT / "scripts/build_site.py"]
    for p in paths:
        if ".git" in p.parts:
            continue
        try:
            chars |= set(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    chars.discard("\n")
    chars.discard("\r")
    chars.discard("\t")
    return "".join(sorted(chars))


def run(cmd: list[str]):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(f"failed: {' '.join(cmd)}")


def subset_woff2(src: pathlib.Path, dst: pathlib.Path, text_file: pathlib.Path, extra: list[str] | None = None):
    cmd = [
        sys.executable, "-m", "fontTools.subset", str(src),
        f"--text-file={text_file}",
        f"--output-file={dst}",
        "--flavor=woff2",
        "--layout-features=kern,liga,calt,tnum,lnum,ccmp,locl,mark,mkmk",
        "--no-hinting",
        "--desubroutinize",
        "--name-IDs=1,2,3,4,6",
        "--drop-tables+=vhea,vmtx",
    ] + (extra or [])
    run(cmd)


def static_instance(src: pathlib.Path, dst: pathlib.Path, axis: dict | None, text_file: pathlib.Path):
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    tmp = dst.with_suffix(".full.ttf")
    if axis is None:
        # 이미 정적 글꼴(IBM Plex Mono) — 그대로 서브셋만 한다
        tmp = src
    else:
        f = TTFont(str(src))
        inst = instantiateVariableFont(f, axis, inplace=False, updateFontNames=False)
        inst.save(str(tmp))
    cmd = [
        sys.executable, "-m", "fontTools.subset", str(tmp),
        f"--text-file={text_file}",
        f"--output-file={dst}",
        "--layout-features=kern,liga,calt,tnum,lnum,ccmp,locl,mark,mkmk",
        "--no-hinting",
        "--name-IDs=1,2,3,4,6",
        "--drop-tables+=vhea,vmtx",
    ]
    run(cmd)
    if tmp != src:
        tmp.unlink(missing_ok=True)


def main():
    ensure_sources()
    OUT.mkdir(parents=True, exist_ok=True)
    # 예전 글꼴 정리
    for old in ["InstrumentSerif-Italic.ttf", "InstrumentSerif-Regular.ttf", "NanumGothic-Bold.ttf", "NanumMyeongjo-ExtraBold.ttf"]:
        (OUT / old).unlink(missing_ok=True)

    text = collect_chars()
    tf = OUT / ".subset-chars.txt"
    tf.write_text(text, encoding="utf-8")
    print("glyph source chars:", len(text))

    # 웹 woff2 — 가변 글꼴 2종 + 모노 3굵기
    subset_woff2(CACHE / "Hahmlet.ttf", OUT / "hahmlet-var.woff2", tf)
    subset_woff2(CACHE / "PretendardVariable.ttf", OUT / "pretendard-var.woff2", tf)
    subset_woff2(CACHE / "IBMPlexMono-Regular.ttf", OUT / "plexmono-400.woff2", tf)
    subset_woff2(CACHE / "IBMPlexMono-Medium.ttf", OUT / "plexmono-500.woff2", tf)
    subset_woff2(CACHE / "IBMPlexMono-SemiBold.ttf", OUT / "plexmono-600.woff2", tf)

    # OG(Pillow)용 정적 TTF
    static_instance(CACHE / "Hahmlet.ttf", OUT / "og-hahmlet-600.ttf", {"wght": 600}, tf)
    static_instance(CACHE / "Hahmlet.ttf", OUT / "og-hahmlet-500.ttf", {"wght": 500}, tf)
    static_instance(CACHE / "PretendardVariable.ttf", OUT / "og-pretendard-400.ttf", {"wght": 400}, tf)
    static_instance(CACHE / "PretendardVariable.ttf", OUT / "og-pretendard-600.ttf", {"wght": 600}, tf)
    static_instance(CACHE / "PretendardVariable.ttf", OUT / "og-pretendard-700.ttf", {"wght": 700}, tf)
    static_instance(CACHE / "IBMPlexMono-Medium.ttf", OUT / "og-plexmono-500.ttf", None, tf)
    static_instance(CACHE / "IBMPlexMono-SemiBold.ttf", OUT / "og-plexmono-600.ttf", None, tf)

    tf.unlink(missing_ok=True)
    for p in sorted(OUT.iterdir()):
        print(f"  {p.name:28s} {p.stat().st_size/1024:8.1f} KB")


if __name__ == "__main__":
    main()
