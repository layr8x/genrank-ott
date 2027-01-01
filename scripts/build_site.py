#!/usr/bin/env python3
"""Static site generator for 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》 — MUBI · Letterboxd dark cinema.

Reads data/dataset.json (built by scripts/build_dataset.py) and writes:
  index.html, c/{key}/, w/{id}/, ott/{key}/, q/{key}/, q/{key}-{n}/
  og/*.png (1200x630), sitemap.xml, robots.txt, favicon, 404.html

아트 디렉션
  · 딥 시네마 옵시디언(#0D0E10) 위에 실제 TMDB 포스터(2:3)가 주인공. UI 는 무채색(아이보리/화이트)만.
  · 디자인 토큰·컴포넌트 규격은 Astryx(@astryxdesign/core@0.7.36 · @astryxdesign/cli@0.7.36)의
    공식 토큰 이름과 스케일(--color-*, --spacing-0…12, --radius-*, --size-element-*,
    --focus-outline-*, --duration-*, --ease-*, --text-heading-* …)을 그대로 쓰고 값은
    이 사이트의 Astryx 다크 테마 "genrank-cinema" 로 덮어썼다 (assets/style.css 상단 참조).
  · 단일 컨테이너 --wrap: 1180px. 모든 섹션 좌우 0px 정렬.
  · TMDB 미등록 / 유튜브에서 무료 작품은 깨진 이미지 대신 다크 타이포그래피 포스터 프레임.
All content is baked into the first HTML (no client fetch) so search engines read it.
Run:  python3 scripts/build_site.py
"""
from __future__ import annotations

import hashlib
import html
import io
import json
import random
import re
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))

# 배포 뒤 실제 주소 (canonical / og:url / sitemap 에만 쓰이고, 내부 링크는 전부 상대 경로)
PUBLIC_ORIGIN = "https://layr8x.github.io/genrank-ott"
ORIGIN_SHORT = PUBLIC_ORIGIN.replace("https://", "").replace("http://", "").rstrip("/")

# v6.2 — AI 6곳 표기는 데이터(meta.panel.service)를 그대로 쓴다. 범례·열 헤더·드로어가 모두 같은 이름.
PANEL_TINY = {"chatgpt": "챗GPT", "naver_briefing": "네이버", "claude": "클로드", "gemini": "Gemini", "google_aio": "구글", "naver_tab": "AI탭"}
# v6.3 — 히트맵 컬럼 헤더는 한글 1줄 간결명만. 풀네임·영문 모델명은 title/aria-label 에만 둔다.
PANEL_SHORT = {"chatgpt": "ChatGPT", "naver_briefing": "네이버 브리핑", "claude": "Claude", "gemini": "Gemini", "google_aio": "구글 개요", "naver_tab": "네이버 AI탭"}
CAT_TAG = {
    "content-tv-kdramas": "K-드라마", "content-tv-drama": "드라마", "content-tv-comedy": "코미디",
    "content-tv-jdramas": "일드", "content-tv-anime": "애니", "content-tv-reality": "리얼리티",
    "content-tv-talk": "토크쇼", "content-tv-docseries": "다큐", "content-tv-variety": "예능",
}

SITE = DATA["site"]
# v8 — 서비스명 전면 교체 (data/ 는 건드리지 않고 사이트 문구만 새 이름으로)
SITE_NAME = "AI 추천 청문회 — AI 추천 감사 · OTT 해지 청구서"
SITE_SHORT = "AI 추천 청문회"
# v14.1 — 링크 미리보기(OG/Twitter)·검색 제목·설명을 v14.0 감열지 영수증 콘셉트로 통일.
# og:image URL 에 버전 쿼리를 붙여 카카오톡·디스코드·X 의 옛 미리보기 캐시를 무효화한다.
OG_VERSION = "14"
TITLE_HOME_OG = "AI 추천 청문회 — AI 6곳 추천은 2013년에 멈췄다 · OTT 해지 청구서·7일 편성표"
META = DATA["meta"]
OTTS = DATA["otts"]
PROVIDERS = DATA["providers"]
OTT_KEYS = [o["key"] for o in OTTS]
PROVIDER = {p["key"]: p for p in PROVIDERS}
OTT_NAME = {p["key"]: p["name"] for p in PROVIDERS}
CATS = DATA["categories"]
WORKS = DATA["works"]
WORK = {w["id"]: w for w in WORKS}
WORK_BY_TITLE = {w["title"]: w for w in WORKS}
# v7.2 — GenRank 원본이 OTT 플랫폼 이름과 같은 문자열을 작품 엔티티로 잡은 경우(예: '넷플릭스' — 다큐멘터리 시리즈 4위).
# data/ 는 건드리지 않고, Q4 예시·시청 정보 안내에서만 플랫폼명을 작품 예시로 쓰지 않는다.
PLATFORM_TITLES = ("넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔", "유튜브")  # v12.1 — viral.PLATFORM_TITLES 와 같은 집합
PODIUM_BAR = (100, 67, 33)
CAT = {c["key"]: c for c in CATS}
TOP1 = [WORK[i] for i in DATA["top1_ids"]]
GROUPS = DATA["groups"]
GROUP_LABEL = {g["key"]: g["label"] for g in GROUPS}
STATS = DATA["stats"]

WEEK = META["week_label"]
EDITION = META["edition_date"]
METHOD = META["methodology_version"]
AVAIL_SRC = META["availability_source"]
SAMPLE = AVAIL_SRC == "sample"
TMDB_ATTRIBUTION = "This product uses the TMDB API but is not endorsed or certified by TMDB."
POSTERS = sum(1 for w in WORKS if w.get("poster"))
BACKDROPS = sum(1 for w in WORKS if w.get("backdrop"))

# v9 — 「AI 사각지대 진단」: data/dataset.json 만으로 계산 (scripts/insights.py · web/src/logic.js 같은 규칙)
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from insights import compute_insights, discover_cards, fmt_pct as ins_fmt_pct, q_url as genrank_q_url
from receipt import PRICING as OTT_PRICING, compute_receipt, receipt_html as render_receipt_ssr, pareto_html as render_pareto_ssr, more_html as render_more_ssr, won, next_refresh_label, REFRESH_WORKFLOW_URL
from play import play_ssr
from findings import compute_findings, findings_html
from viral import compute_viral
import court as COURT
INSIGHTS = compute_insights(DATA)
VIRAL = compute_viral(DATA)
QUIZ = VIRAL["quiz"]
WOW = VIRAL["wow"]
WSUM = VIRAL["week_summary"]
DISCOVER = discover_cards(INSIGHTS)
# v9 — 구체적인 순간 문구(홈 첫 줄 + 상황 스위치). web/src/logic.js MOMENTS 와 같은 문장.
MOMENTS = [
    {"key": "cancel", "label": "구독 해지 전", "text": "구독 해지 전 — 이 OTT로 AI 6곳 1위 9편, 몇 편 보는지 30초 만에 확인하세요."},
    {"key": "pay", "label": "결제 직전 30초", "text": "OTT 한 곳만 결제하기 직전 30초 — AI 6곳 1위 9편이 그 OTT에 있는지 먼저 확인하세요."},
    {"key": "friday", "label": "금요일 밤", "text": "금요일 밤 9시 — AI 6곳 1위 9편 가운데 내 OTT에서 지금 볼 수 있는 것만 골라 드려요."},
]


def moments_ssr() -> str:
    btns = []
    for i, m in enumerate(MOMENTS):
        on = i == 0
        btns.append(
            f'<button type="button" class="moment{" is-on" if on else ""}" data-moment="{esc(m["key"])}" '
            f'aria-pressed="{"true" if on else "false"}">{esc(m["label"])}</button>'
        )
    return '<span class="moments" role="group" aria-label="상황 골라 보기">' + "".join(btns) + "</span>"

FONT_DIR = ROOT / "assets/fonts"
FONT_400 = FONT_DIR / "og-pretendard-400.ttf"
FONT_500 = FONT_DIR / "og-pretendard-500.ttf"
FONT_600 = FONT_DIR / "og-pretendard-600.ttf"
FONT_700 = FONT_DIR / "og-pretendard-700.ttf"
FONT_800 = FONT_DIR / "og-pretendard-800.ttf"

# OG (Pillow) — style.css 의 Astryx genrank-cinema 토큰과 같은 값
OG = {
    "bg": (8, 9, 11), "surface": (15, 16, 19), "popover": (19, 21, 26),
    "ink": (245, 245, 244), "ink2": (180, 185, 193), "muted": (138, 143, 152),
    "dim": (92, 96, 104), "line": (38, 41, 46), "line2": (60, 64, 71),
    "ok": (74, 222, 128), "onaccent": (11, 12, 14),
}

SVG_PLAY = '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M2 1l9 5-9 5z"/></svg>'

# 브랜드 심볼 — "열린 뷰파인더 + 한 점" (Art Direction v3).
# 둥근 프레임의 오른쪽 위 모서리가 열려 있고(볼 수 없는 1위), 안에는 초점 한 점만 남는다.
# 16px 파비콘부터 512px 앱 아이콘까지 같은 기하로 읽힌다.
BRAND_FRAME_D = "M21.5 5H8.5A3.5 3.5 0 0 0 5 8.5v15A3.5 3.5 0 0 0 8.5 27h15a3.5 3.5 0 0 0 3.5-3.5V13.5"
BRAND_DOT = (16.0, 16.4, 2.5)
SVG_MARK = (
    '<svg class="brand__mark" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
    f'<path class="brand__frame" d="{BRAND_FRAME_D}" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
    f'<circle class="brand__dot" cx="{BRAND_DOT[0]}" cy="{BRAND_DOT[1]}" r="{BRAND_DOT[2]}" fill="currentColor"/>'
    "</svg>"
)
BRAND_WORD = '<b class="brand__strong">AI 추천 청문회</b>'
BRAND_WORD_FULL = f'<b class="brand__strong">{SITE_NAME}</b>'

# OTT 미니 마크 — v4: 배경 없는 단일 컬러 벡터 심볼(인라인 SVG, currentColor).
# 단일 원본은 web/src/logos.json — SSR 인라인 SVG(로고 마크)는 이 파일의 body 를 그대로 쓴다.
OTT_LOGO_KEYS = ["netflix", "tving", "coupangplay", "wavve", "disneyplus", "watcha", "laftel", "youtube"]
MARKS = json.loads((ROOT / "web/src/logos.json").read_text(encoding="utf-8"))["marks"]


def logo_src(key: str, rel: str = "") -> str:
    return f"{rel}assets/logos/{key}.svg"


def logo_svg(key: str, size: int = 14, cls: str = "") -> str:
    """OTT 미니 마크 인라인 SVG (투명 배경 · currentColor · 네모 박스 0건)."""
    m = MARKS.get(key)
    if not m:
        return ""
    vx, vy, vw, vh = m["vb"]
    w = size if vw == vh else round(size * vw / vh, 1)
    classes = "ottmark ottmark--" + key + (" " + cls if cls else "")
    return (
        f'<svg class="{classes}" viewBox="{vx} {vy} {vw} {vh}" width="{w}" height="{size}" '
        f'fill="currentColor" aria-hidden="true" focusable="false">{m["body"]}</svg>'
    )


def logos_row(keys, size: int = 14, cls: str = "") -> str:
    out = []
    for k in keys:
        if k not in out:
            out.append(k)
    return "".join(logo_svg(k, size, cls) for k in out)


OTT_HOME_YOUTUBE = "https://www.youtube.com/results?search_query=%ED%95%91%EA%B3%84%EA%B3%A0"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def qs(s) -> str:
    return urllib.parse.quote(str(s))


def ott_offers(w):
    return [o for o in w["offers"] if o["ott"] in OTT_KEYS]


def free_offers(w):
    return [o for o in w["offers"] if o["kind"] in ("free", "ads")]


def offer_names(offers):
    seen, out = set(), []
    for o in offers:
        n = OTT_NAME.get(o["ott"], o["ott"])
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def yt_free(w) -> bool:
    return bool(w.get("yt_free"))


def alt_kicker(w) -> str:
    """포스터가 없을 때 타이포그래피 프레임에 쓰는 문구."""
    if yt_free(w):
        return "유튜브에서 무료"
    if w.get("availability_checked") is False:
        return "어디서 볼지 확인 중"
    return "포스터 준비 중"


def default_avail(w):
    """OTT 를 아직 고르지 않은 기본 상태(국내 OTT 전체 기준)의 판정.
    on = OTT 에서 볼 수 있음 · free = 구독 없이 무료 공개(YouTube 포함) · off = 볼 수 없음."""
    oo = ott_offers(w)
    fr = free_offers(w)
    if oo:
        return {"cls": "on", "k": "지금 볼 수 있어요", "v": " · ".join(offer_names(oo)), "matched": oo}
    if fr:
        return {"cls": "free", "k": "유튜브에서 무료", "v": " · ".join(offer_names(fr)), "matched": fr}
    if yt_free(w):
        return {"cls": "free", "k": "유튜브에서 무료", "v": "공식 유튜브 채널에서 무료", "matched": []}
    if w.get("availability_checked") is False:
        return {"cls": "off", "k": "어디서 볼지 확인 중", "v": "어디서 볼지 아직 확인 중이에요", "matched": []}
    return {"cls": "off", "k": "볼 수 없어요", "v": "국내 OTT에서는 볼 수 없어요", "matched": []}


def where_text(w, a=None) -> str:
    """카드 캡션 보조 줄 — OTT 이름은 캡션 오른쪽 로고가 말한다. 예외만 글로 적는다."""
    a = a or default_avail(w)
    if a["cls"] != "off":
        return ""
    if ott_offers(w):
        return ""
    return "어디서 볼지 아직 확인 중이에요" if w.get("availability_checked") is False else "국내 OTT엔 없어요"


def veil_text(w, a=None) -> str:
    """포스터 위에 남는 단 하나의 마이크로 필 — 볼 수 없을 때만."""
    a = a or default_avail(w)
    if a["cls"] != "off":
        return ""
    if w.get("availability_checked") is False:
        return "어디서 볼지 확인 중"
    if not ott_offers(w):
        return "국내 OTT엔 없어요"
    return "볼 수 없어요"


def card_marks(w, a=None) -> list[str]:
    """캡션 오른쪽에 작게 놓는 OTT 로고키 — 포스터 아트위에는 아무 것도 얹지 않는다."""
    a = a or default_avail(w)
    out = []
    if a["cls"] == "on":
        src = a.get("matched") or ott_offers(w)
        keys = [o["ott"] for o in src]
    elif a["cls"] == "free":
        src = a.get("matched") or free_offers(w)
        keys = [o["ott"] for o in src]
    else:
        keys = [o["ott"] for o in ott_offers(w)]
    for k in keys:
        if k in OTT_LOGO_KEYS and k != "youtube" and k not in out:
            out.append(k)
    return out


def card_logo_keys(w) -> list[str]:
    """포스터 위에 깔 로고 아이콘 — 이 작품이 있는 OTT(없으면 YouTube 무료)."""
    keys = [k for k in OTT_KEYS if k in (w.get("ott_keys") or [])]
    for o in free_offers(w):
        if o["ott"] in OTT_LOGO_KEYS and o["ott"] not in keys:
            keys.append(o["ott"])
    if w.get("yt_free"):
        keys.append("youtube")
    return keys


def particle_neun(name: str) -> str:
    """받침에 맞춘 주제 조사(은/는). '+'·영문으로 끝나면 '는'."""
    if not name:
        return "는"
    o = ord(name[-1])
    if 0xAC00 <= o <= 0xD7A3:
        return "은" if (o - 0xAC00) % 28 else "는"
    return "는"


def particle_eun(title: str) -> str:
    if not title:
        return "은"
    o = ord(title[-1])
    if 0xAC00 <= o <= 0xD7A3:
        return "은" if (o - 0xAC00) % 28 else "는"
    return "은"


def particle_i_ga(name: str) -> str:
    """v6.4 — 받침에 맞춘 주어 조사(이/가). 영문으로 끝나면 '가'."""
    if not name:
        return "가"
    o = ord(name[-1])
    if 0xAC00 <= o <= 0xD7A3:
        return "이" if (o - 0xAC00) % 28 else "가"
    return "가"


def particle_ieyo(title: str) -> str:
    if not title:
        return "예요"
    o = ord(title[-1])
    if 0xAC00 <= o <= 0xD7A3:
        return "이에요" if (o - 0xAC00) % 28 else "예요"
    return "예요"


def status_short(w):
    oo = ott_offers(w)
    fr = free_offers(w)
    if oo:
        return " · ".join(offer_names(oo)) + "에서 볼 수 있어요"
    if fr:
        return " · ".join(offer_names(fr)) + "에서 무료로 볼 수 있어요"
    if yt_free(w):
        return "유튜브에서 무료로 볼 수 있어요"
    if w.get("availability_checked") is False:
        return "어디서 볼지 아직 확인 중이에요"
    return "국내 OTT에서는 볼 수 없어요"


def default_counts():
    watch = free = miss = 0
    for w in TOP1:
        c = default_avail(w)["cls"]
        if c == "on":
            watch += 1
        elif c == "free":
            free += 1
        else:
            miss += 1
    return watch, free, miss


# ─────────────────────────────────────────────────────────────
# 공통 조각
# ─────────────────────────────────────────────────────────────

def head(page_title: str, desc: str, rel: str, path: str, og: str, jsonld: dict | None = None, extra_head: str = "", og_title: str | None = None, theme_color: str = "#06070A", color_scheme: str = "dark") -> str:
    canonical = f"{PUBLIC_ORIGIN}/{path}"
    og_url = f"{PUBLIC_ORIGIN}/og/{og}.png?v={OG_VERSION}"
    og_t = og_title or page_title
    ld = ""
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + "</script>\n"
    return (
        "<!doctype html>\n"
        '<html lang="ko">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        f"<title>{esc(page_title)}</title>\n"
        f'<meta name="description" content="{esc(desc)}">\n'
        f'<link rel="canonical" href="{esc(canonical)}">\n'
        f'<meta name="theme-color" content="{theme_color}">\n'
        f'<meta name="color-scheme" content="{color_scheme}">\n'
        '<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="{esc(SITE_NAME)}">\n'
        f'<meta property="og:title" content="{esc(og_t)}">\n'
        f'<meta property="og:description" content="{esc(desc)}">\n'
        f'<meta property="og:url" content="{esc(canonical)}">\n'
        f'<meta property="og:image" content="{esc(og_url)}">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:locale" content="ko_KR">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{esc(og_t)}">\n'
        f'<meta name="twitter:description" content="{esc(desc)}">\n'
        f'<meta name="twitter:image" content="{esc(og_url)}">\n'
        f'<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">\n'
        f'<link rel="apple-touch-icon" href="{rel}assets/apple-touch-icon.png" sizes="180x180">\n'
        f'<link rel="preload" href="{rel}assets/fonts/pretendard-var.woff2" as="font" type="font/woff2" crossorigin>\n'
        f'<link rel="stylesheet" href="{rel}assets/style.css">\n'
        + extra_head
        + ld
        + "</head>\n"
    )


def jsonld_site() -> dict:
    return {
        "@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME,
        "url": f"{PUBLIC_ORIGIN}/", "description": SITE["tagline"], "inLanguage": "ko-KR",
    }


def topbar(rel: str) -> str:
    """60px 고정 상단 내비 — 왼쪽 워드마크 · 가운데 섹션 링크 · 오른쪽 GenRank.com ↗."""
    return (
        '<header class="nav"><div class="wrap nav__in">'
        f'<a class="brand" href="{rel}index.html" aria-label="{esc(SITE_NAME)} 홈">'
        f'{SVG_MARK}<span class="brand__word">{BRAND_WORD}</span></a>'
        '<nav class="nav__links" aria-label="주요">'
        f'<a href="{rel}index.html#court">청문회</a>'
        f'<a href="{rel}index.html#audit">증거</a>'
        f'<a href="{rel}index.html#receipt">청구서</a>'
        f'<a href="{rel}index.html#schedule">편성표</a>'
        f'<a href="{rel}index.html#play">놀이</a>'
        f'<a href="{rel}index.html#data">출처</a>'
        "</nav>"
        '<a class="nav__gn" href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer">GenRank.com <span aria-hidden="true">↗</span></a>'
        "</div></header>\n"
    )


def week_human() -> str:
    """'2026-53주' → '2026년 53주차'."""
    m = re.match(r"(\d{4})-(\d+)주", str(WEEK))
    return f"{m.group(1)}년 {m.group(2)}주차" if m else str(WEEK)


def edition_md() -> str:
    """'2026년 12월 27일' → '12월 27일'."""
    mm = re.search(r"(\d+)월\s*(\d+)일", str(EDITION))
    return f"{mm.group(1)}월 {mm.group(2)}일" if mm else str(EDITION)


def week_compact() -> str:
    """v6.3 — 히어로 좌측 라벨: '2026 53주차 · 12.27'."""
    w = re.match(r"(\d{4})-(\d+)주", str(WEEK))
    e = re.search(r"(\d+)월\s*(\d+)일", str(EDITION))
    a = f"{w.group(1)} {w.group(2)}주차" if w else str(WEEK)
    b = f"{e.group(1)}.{e.group(2)}" if e else ""
    return f"{a} · {b} · AI 6곳" if b else f"{a} · AI 6곳"


def footer(rel: str) -> str:
    avail_line = "OTT 정보는 샘플(가상) 값이에요" if SAMPLE else f"OTT 정보는 TMDB 기준, {esc(META.get('availability_verified_at') or '')} 확인"
    poster_line = (
        f"포스터·배경 이미지는 TMDB에서 가져왔어요({POSTERS}/{len(WORKS)}편)"
        if POSTERS else "포스터는 아직 준비 중이에요"
    )
    return (
        '<footer class="foot"><div class="wrap">'
        '<div class="foot__top">'
        f'<a class="brand" href="{rel}index.html">{SVG_MARK}<span class="brand__word">{BRAND_WORD_FULL}</span></a>'
        '<nav class="foot__links" aria-label="안내 링크">'
        '<a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer">출처: GenRank.com</a>'
        '<a href="https://www.genrank.com/ko-kr/data" target="_blank" rel="noopener noreferrer">GenRank.com 데이터 안내</a>'
        f'<a href="{rel}index.html#data">데이터 출처</a>'
        f'<a href="{esc(SITE["repo"])}" target="_blank" rel="noopener noreferrer">GitHub</a>'
        "</nav></div>"
        f'<p class="foot__meta">GenRank.com {esc(week_human())} ({esc(EDITION)} 판) · OTT 정보 {esc(META.get("availability_verified_at") or "")} 확인 · 포스터 {esc((META.get("poster_fetched_at") or "")[:10])} 수집</p>'
        '<p class="foot__tmdb">' + esc(TMDB_ATTRIBUTION) + ' · 포스터·백드롭 TMDB · 출처: GenRank.com</p>'
        f'<p class="foot__fine">{avail_line} · {poster_line}. '
        "이 서비스는 GenRank.com과 제휴하지 않았어요. AI가 추천한 순위는 품질·판매 순위가 아니고, 같은 분야·같은 주 안에서만 비교할 수 있어요. "
        "시청 정보는 바뀔 수 있어요.</p>"
        "</div></footer>\n"
    )


def script_tags(rel: str, dataset: dict | None = None, app: bool = False) -> str:
    out = ""
    if dataset is not None:
        payload = json.dumps(dataset, ensure_ascii=False).replace("</", "<\\/")
        out += f'<script id="dataset" type="application/json">{payload}</script>\n'
    out += f'<script src="{rel}assets/enhance.js" defer></script>\n'
    if app:
        # React 19 + Astryx(@astryxdesign/core 0.7.36 · theme-gothic) 아일랜드 번들
        out += f'<script type="module" src="{rel}assets/bundle/genrank.js"></script>\n'
    return out


def drawer_shell(rel: str) -> str:
    # 드로어·토스트는 React 아일랜드(Astryx Drawer / Toast)가 그린다.
    return "\n"


def crumb(rel: str, items: list[tuple[str, str | None]]) -> str:
    parts = []
    for i, (label, href) in enumerate(items):
        if i:
            parts.append('<span aria-hidden="true">/</span>')
        if href:
            parts.append(f'<a href="{href}">{esc(label)}</a>')
        else:
            parts.append(f"<span>{esc(label)}</span>")
    return f'<nav class="crumb" aria-label="위치">{"".join(parts)}</nav>'


# ─────────────────────────────────────────────────────────────
# v6 컴팩트 행 — 44×64 포스터 썸네일 · 제목 · 상태 점 + OTT 마크 · 1탭 바로보기
# ─────────────────────────────────────────────────────────────

YT_SEARCH = next((p["search"] for p in PROVIDERS if p["key"] == "youtube"), "https://www.youtube.com/results?search_query={q}")


def _watch_default(w):
    """v6 한 줄 행 기본 상태(OTT 미선택)의 시청 판정 — web/src/logic.js watchInfo() 와 같은 규칙."""
    oo = ott_offers(w)
    fr = free_offers(w)
    if oo:
        marks = []
        for o in oo:
            if o["ott"] != "youtube" and o["ott"] not in marks:
                marks.append(o["ott"])
        href0 = oo[0]["url"]
        _sr = bool(re.search(r"/search|[?&](q|query|keyword|searchWord|search_query)=|/results\?", href0 or ""))
        return {"cls": "on", "where": " · ".join(offer_names(oo)), "marks": marks, "href": href0, "act": "검색 열기" if _sr else "바로보기", "kind": "on", "search": _sr}
    if fr:
        marks = []
        for o in fr:
            if o["ott"] not in marks:
                marks.append(o["ott"])
        nm = OTT_NAME.get(fr[0]["ott"], fr[0]["ott"])
        return {"cls": "free", "where": " · ".join(offer_names(fr)) + "에서 무료", "marks": marks, "href": fr[0]["url"], "act": "유튜브" if nm == "유튜브" else nm, "kind": "free"}
    if yt_free(w):
        href = YT_SEARCH.replace("{q}", qs(w["title"]))
        return {"cls": "free", "where": "유튜브 무료", "marks": ["youtube"], "href": href, "act": "유튜브", "kind": "free"}
    where = "어디서 볼지 확인 중" if w.get("availability_checked") is False else "국내 OTT엔 없음"
    return {"cls": "off", "where": where, "marks": [], "href": "", "act": "못 봄", "kind": "off"}


def row_html(w, rel: str = "", rank: int | None = None, show_rank: bool = True, interactive: str = "button", eager: bool = False, show_cat_rank: bool = False, genrank: bool = False) -> str:
    """v6 한 줄 행 (SSR). HomeApp.jsx 의 Row() 와 같은 구조.
    포스터는 44×64 썸네일 하나뿐 — 화면의 주인공은 제목과 1탭 시청 버튼이다.
    v6.1 — show_cat_rank=True 이면 좌측 번호는 목록 순번이고, 분야별 순위는 부제에 적는다."""
    p = w["appearances"][0]
    wi = _watch_default(w)
    cat_label = p["category_label"]
    title = w["title"]
    rnum = rank if rank is not None else p["rank"]
    thumb = w.get("poster")
    loading = "eager" if eager else "lazy"
    fetchprio = ' fetchpriority="high"' if eager else ""
    if thumb:
        inner = (
            f'<img class="row__img" src="{esc(thumb)}" alt="「{esc(title)}」 포스터" width="88" height="128" '
            f'loading="{loading}" decoding="async"{fetchprio}>'
        )
    else:
        inner = f'<span class="row__imgalt" aria-hidden="true">{esc(alt_kicker(w))}</span>'
    aria = f"{title} — {cat_label} {p['rank']}위 · {wi['where']} · 자세히 보기"
    href = f"{rel}w/{esc(w['id'])}/index.html"
    if interactive == "button":
        open_attrs = f'data-open="{esc(w["id"])}" data-href="{href}" aria-haspopup="dialog" aria-controls="drawer"'
        poster = f'<button class="row__poster" type="button" {open_attrs} aria-label="{esc(aria)}">{inner}</button>'
        title_el = f'<button class="row__title" type="button" {open_attrs}>{esc(title)}</button>'
    else:
        poster = f'<a class="row__poster" href="{href}" aria-label="{esc(aria)}">{inner}</a>'
        title_el = f'<a class="row__title" href="{href}">{esc(title)}</a>'
    # v6.3 — 행 우측은 상태 점 + 텍스트 한 가지만(마크·텍스트 이중 나열 제거)
    cat_text = f"{cat_label} {p['rank']}위" if show_cat_rank else cat_label
    meta = f'<a class="row__cat" href="{rel}c/{esc(p["category"])}/index.html">{esc(cat_text)}</a>'
    if w.get("year"):
        meta += f'<i class="row__sep" aria-hidden="true">·</i><span>{esc(w["year"])}</span>'
    if w.get("note"):
        meta += f'<i class="row__sep" aria-hidden="true">·</i><span class="row__note">{esc(w["note"])}</span>'
    if genrank and w.get("genrank_url"):
        meta += (
            f'<i class="row__sep" aria-hidden="true">·</i>'
            f'<a class="row__src" href="{esc(w["genrank_url"])}" target="_blank" rel="noopener noreferrer" '
            f'title="GenRank.com에서 「{esc(title)}」 원문 보기" data-genrank-link="work">GenRank 원문 ↗</a>'
        )
    if wi["kind"] == "off":
        act = f'<span class="watchbtn watchbtn--off" aria-label="{esc(title)} — 지금은 볼 수 없어요">못 봄</span>'
    else:
        cls = "watchbtn watchbtn--free" if wi["kind"] == "free" else "watchbtn"
        is_search_href = bool(re.search(r"/search|[?&](q|query|keyword|searchWord|search_query)=|/results\?", wi["href"] or ""))
        if wi["kind"] == "free":
            al = f"{title} — " + ("유튜브에서 검색 열기" if is_search_href else "유튜브에서 무료로 보기")
        else:
            al = f"{title} — " + wi["where"] + ("에서 검색 열기" if is_search_href else "에서 바로보기")
        ttl = ' title="OTT 검색 결과 페이지로 이동"' if is_search_href else ""
        act = (
            f'<a class="{cls}" href="{esc(wi["href"])}" target="_blank" rel="noopener noreferrer"{ttl} aria-label="{esc(al)}">'
            f'{esc(wi["act"])} <span aria-hidden="true">↗</span></a>'
        )
    rank_html = f'<span class="row__rank tabular" aria-hidden="true">{rnum:02d}</span>' if show_rank else ""
    return (
        f'<li class="row row--{wi["cls"]}" data-work="{esc(w["id"])}" data-rank="{p["rank"]}" data-group="{esc(p["group"])}" data-cat="{esc(p["category"])}">'
        f"{rank_html}{poster}"
        f'<div class="row__main">{title_el}<p class="row__meta">{meta}</p></div>'
        f'<span class="row__avail"><span class="row__dot row__dot--{wi["cls"]}" aria-hidden="true"></span>'
        f'<span class="row__where">{esc(wi["where"])}</span></span>'
        f'<div class="row__act">{act}</div>'
        f"</li>"
    )


# v7 — 포스터(2:3)를 16:10 카드 창에 자를 때 제목·인물이 살아남는 위치 (HomeApp.jsx POSTER_POS 와 같은 값)
PCARD_POS = {
    "hometown-cha-cha-cha": "50% 22%",
    "breaking-bad": "50% 25%",
    "friends": "50% 5%",
    "unnatural": "50% 44%",
    "fma-brotherhood": "50% 22%",
    "i-am-solo": "50% 46%",
    "pinggyego": "50% 54%",
    "our-planet": "50% 3%",
    "running-man": "50% 24%",
}


def pcard_html(w, rel: str = "", rank: int | None = None, eager: bool = False) -> str:
    """v7 포스터 카드 (SSR). HomeApp.jsx 의 PosterCard() 와 같은 구조.
    16:10 크롭 포스터 + 좌상단 순위 01..09 + 상태 배지(무료 / 못 봄) + 하단 제목·장르·연도·OTT 한 줄.
    못 봄이면 포스터가 회색으로 꺼지고(opacity .28) 「못 봄」 배지가 선다."""
    p = w["appearances"][0]
    wi = _watch_default(w)
    cat_label = p["category_label"]
    title = w["title"]
    rnum = rank if rank is not None else p["rank"]
    poster = w.get("poster")
    loading = "eager" if eager else "lazy"
    fetchprio = ' fetchpriority="high"' if eager else ""
    pos = PCARD_POS.get(w["id"], "50% 25%")
    if poster:
        media_img = (
            f'<img class="pcard__img" src="{esc(poster)}" alt="「{esc(title)}」 포스터" width="500" height="750" '
            f'style="object-position:{pos}" loading="{loading}" decoding="async"{fetchprio}>'
        )
    else:
        media_img = f'<span class="pcard__imgalt" aria-hidden="true">{esc(alt_kicker(w))}</span>'
    badge = ""
    if wi["cls"] == "free":
        badge = '<span class="pcard__badge pcard__badge--free">무료</span>'
    elif wi["cls"] == "off":
        badge = '<span class="pcard__badge pcard__badge--off">못 봄</span>'
    aria = f"{title} — {cat_label} {p['rank']}위 · {wi['where']} · 자세히 보기"
    cat_m = re.match(r"^(.*)(\s시리즈)$", cat_label)
    if cat_m:
        cat_inner = f'{esc(cat_m.group(1))}<span class="pcard__catsuf">{esc(cat_m.group(2))}</span>'
    else:
        cat_inner = esc(cat_label)
    meta = f'<a class="pcard__cat" href="{rel}c/{esc(p["category"])}/index.html">{cat_inner}</a>'
    if w.get("year"):
        meta += f'<i class="pcard__sep" aria-hidden="true">·</i><span class="pcard__year">{esc(w["year"])}</span>'
    if w.get("note"):
        meta += f'<i class="pcard__sep" aria-hidden="true">·</i><span class="pcard__note">{esc(w["note"])}</span>'
    go = ""
    if wi["kind"] != "off":
        oo = ott_offers(w)
        fr = free_offers(w)
        if wi["kind"] == "on" and oo:
            go_name = OTT_NAME.get(oo[0]["ott"], oo[0]["ott"])
        elif fr:
            go_name = OTT_NAME.get(fr[0]["ott"], fr[0]["ott"])
        else:
            go_name = "유튜브"
        is_search_href = bool(re.search(r"/search|[?&](q|query|keyword|searchWord|search_query)=|/results\?", wi["href"] or ""))
        go_title = f"{go_name} 검색 결과 페이지로 이동" if is_search_href else f"{go_name}에서 작품 페이지 열기"
        go_aria = f"{go_name}에서 검색 열기" if is_search_href else f"{go_name}에서 바로보기"
        go_cls = "pcard__go pcard__go--free" if wi["kind"] == "free" else "pcard__go"
        go_text = "검색 열기" if is_search_href else "바로보기"
        go = (
            f'<a class="{go_cls}" href="{esc(wi["href"])}" target="_blank" rel="noopener noreferrer" '
            f'title="{esc(go_title)}" aria-label="{esc(title)} — {esc(go_aria)}">'
            f'<span class="pcard__gotext">{go_text}</span> <span aria-hidden="true">↗</span></a>'
        )
    return (
        f'<li class="pcard pcard--{wi["cls"]}" data-work="{esc(w["id"])}" data-rank="{p["rank"]}" data-group="{esc(p["group"])}" data-cat="{esc(p["category"])}">'
        '<div class="pcard__media">'
        + media_img
        + f'<span class="pcard__rank tabular" aria-hidden="true">{rnum:02d}</span>'
        + badge
        + '<span class="pcard__scrim" aria-hidden="true"></span>'
        + f'<button class="pcard__open" type="button" data-open="{esc(w["id"])}" data-href="{rel}w/{esc(w["id"])}/index.html" aria-haspopup="dialog" aria-controls="drawer" aria-label="{esc(aria)}"></button>'
        + '<div class="pcard__info">'
        + f'<p class="pcard__title">{esc(title)}</p>'
        + f'<p class="pcard__meta">{meta}</p>'
        + '<p class="pcard__avail"><span class="pcard__availin">'
        + f'<span class="pcard__dot pcard__dot--{wi["cls"]}" aria-hidden="true"></span>'
        + f'<span class="pcard__where">{esc(wi["where"])}</span></span>{go}</p>'
        + '</div></div></li>'
    )


# ─────────────────────────────────────────────────────────────
# 열지도 (AI 6곳 표심) · 질문 보드 — initHeat / initQBoard 와 같은 DOM
# ─────────────────────────────────────────────────────────────

def matrix_example(mm, short: bool = False) -> str:
    if not mm or not mm.get("rows"):
        return ""
    panel = {p["key"]: p for p in META["panel"]}
    order = mm["order"]
    row = max(mm["rows"], key=lambda r: (sum(r["counts"]), max(r["counts"])))
    counts = row["counts"]
    mentioned = sum(1 for c in counts if c > 0)
    hi = counts.index(max(counts))
    lo = counts.index(min(counts))
    hi_nm = panel.get(order[hi], {}).get("service", order[hi])
    lo_nm = panel.get(order[lo], {}).get("service", order[lo])
    if min(counts) == 0:
        if short:
            return f'예: 「{row["name"]}」{particle_eun(row["name"])} {len(counts)}곳 중 {mentioned}곳이 언급, {lo_nm} {min(counts)}회.'
        return f'예를 들어 「{row["name"]}」{particle_eun(row["name"])} {len(counts)}곳 중 {mentioned}곳이 언급했습니다 — {hi_nm} {max(counts)}회, {lo_nm} {min(counts)}회.'
    if short:
        return f'예: 「{row["name"]}」{particle_eun(row["name"])} {len(counts)}곳 중 {mentioned}곳이 언급, {hi_nm} {max(counts)}회.'
    return f'예를 들어 「{row["name"]}」{particle_eun(row["name"])} {len(counts)}곳 중 {mentioned}곳이 언급했습니다 — {hi_nm} {max(counts)}회가 가장 많았습니다.'


def heat_lead(mm) -> str:
    """v6.4 — 히트맵 표 바로 위 1줄 결론: 로봇 말투("최다 … · 최저 …") 대신 사람이 읽는 문장.
    예) 「Gemini가 가장 많이 꼽고(65회), 네이버 AI탭은 3편을 빼놓았어요」
    web/src/logic.js heatLead() 와 같은 규칙·같은 문장."""
    if not mm or not mm.get("rows"):
        return ""
    panel = {p["key"]: p for p in META["panel"]}
    order = mm["order"]
    rows = mm["rows"]
    totals = [sum(r["counts"][i] for r in rows) for i in range(len(order))]
    zeros = [sum(1 for r in rows if r["counts"][i] == 0) for i in range(len(order))]
    hi, lo = 0, 0
    for i, t in enumerate(totals):
        if t > totals[hi]:
            hi = i
        if t < totals[lo]:
            lo = i
    nm = lambda k: panel.get(k, {}).get("service", k)
    hi_name, lo_name = nm(order[hi]), nm(order[lo])
    if hi == lo:
        if zeros[lo]:
            return f"{lo_name}{particle_neun(lo_name)} {zeros[lo]}편을 빼놓았어요"
        return f"{hi_name}{particle_i_ga(hi_name)} {totals[hi]}회로 가장 많이 언급됐어요"
    tail = f"{lo_name}{particle_neun(lo_name)} {zeros[lo]}편을 빼놓았어요" if zeros[lo] else f"{lo_name}{particle_neun(lo_name)} {totals[lo]}회로 가장 적어요"
    return f"{hi_name}{particle_i_ga(hi_name)} 가장 많이 꼽고({totals[hi]}회), {tail}"


def matrix_html(cat) -> str:
    mm = cat.get("model_mentions")
    if not mm:
        return ""
    panel = {p["key"]: p for p in META["panel"]}
    order = mm["order"]
    maxc = max(max(r["counts"]) for r in mm["rows"])
    b1 = max(1, int(maxc * 0.25))
    b2 = max(b1 + 1, int(maxc * 0.5))
    b3 = max(b2 + 1, int(maxc * 0.75))

    def lvl(c):
        if c == 0:
            return 0
        if c <= b1:
            return 1
        if c <= b2:
            return 2
        if c <= b3:
            return 3
        return 4

    thead = "".join(
        f'<th scope="col"><button class="heat__col" type="button" data-heat-col="{i}" data-name="{esc(panel[k]["service"])}" '
        f'title="{esc(panel[k]["service"])} · {esc(panel[k]["model"])}" aria-label="{esc(panel[k]["service"])} ({esc(panel[k]["model"])})" aria-pressed="false">'
        f'<span class="heat__short">{esc(PANEL_SHORT.get(k, panel[k]["service"]))}</span></button></th>'
        for i, k in enumerate(order)
    )
    rows = []
    for idx, r in enumerate(mm["rows"]):
        counts = r["counts"]
        mentioned = sum(1 for c in counts if c > 0)
        zeros = len(counts) - mentioned
        spread = max(counts) - min(counts)
        tds = []
        for ci, c in enumerate(counts):
            if c == 0:
                tds.append(f'<td class="zero" data-c="{ci}"><span aria-hidden="true">—</span><span class="sr-only">0회</span></td>')
            else:
                tds.append(f'<td class="h{lvl(c)}" data-c="{ci}"><b>{c}</b></td>')
        rows.append(
            f'<tr data-heat-row="{idx}" data-zero="{zeros}" data-spread="{spread}">'
            f'<th scope="row"><button class="heat__row" type="button" data-heat-row="{idx}" aria-pressed="false">{esc(r["name"])}</button></th>'
            + "".join(tds)
            + f'<td class="hagree" title="0회 {zeros}곳"><span class="agree__m"><b>{mentioned}</b>/{len(counts)}</span></td></tr>'
        )
    m_unit = re.search(r"답변\s*(\d+)개", str(mm.get("unit") or ""))
    ans_n = m_unit.group(1) if m_unit else ""
    legend_line = f"답변 {ans_n}개 중 언급 횟수 · 칸을 누르면 자세히" if ans_n else "언급 횟수 · 칸을 누르면 자세히"
    cap_small = f'{cat["label"]} 상위 {len(mm["rows"])}편' + (f" · 답변 {ans_n}개" if ans_n else "")
    legend = (
        '<div class="heat__legend" aria-label="색 범례">'
        '<span class="heat__lg"><i class="h0"></i>0회</span>'
        f'<span class="heat__lg"><i class="h1"></i>1–{b1}</span>'
        f'<span class="heat__lg"><i class="h2"></i>{b1 + 1}–{b2}</span>'
        f'<span class="heat__lg"><i class="h3"></i>{b2 + 1}–{b3}</span>'
        f'<span class="heat__lg"><i class="h4"></i>{b3 + 1}–{maxc}</span>'
        "</div>"
    )
    return (
        '<div class="heat" data-heat>'
        '<div class="heat__bar">'
        + legend
        + '<div class="switch heat__sort" role="group" aria-label="정렬">'
        '<button class="seg seg--sm seg--square" type="button" data-heat-sort="rank" aria-pressed="true">순위대로</button>' 
        '<button class="seg seg--sm seg--square" type="button" data-heat-sort="split" aria-pressed="false">의견이 갈린 순</button>' 
        "</div></div>"
        f'<p class="heat__lead" id="heatLead">{esc(heat_lead(mm))}</p>'
        '<div class="tablewrap heat__table"><table class="matrix matrix--heat">'
        f'<caption class="blocktitle" title="{esc(mm["window"])} 답변 기준">AI 6곳이 이 작품을 이야기한 횟수'
        f'<small>{esc(cap_small)}</small></caption>' 
        f'<thead><tr><th scope="col" class="heat__corner">작품</th>{thead}<th scope="col" class="heat__agreeh">언급</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        f'<p class="heat__detail" id="heatDetail" aria-live="polite"><span class="heat__hint">{esc(legend_line)}</span></p>'
        "</div>"
    )


def questions_block(cat, rel: str) -> str:
    qs_ = cat.get("questions")
    if not qs_:
        return ""
    key = cat["key"]
    overall = WORK[cat["top"][0]["work"]]["title"]
    distinct = len({q["top3"][0][0] for q in qs_})
    t1_count = sum(1 for q in qs_ if q["top3"][0][0] == overall)
    model_name = {"gemini": "Gemini", "claude": "Claude", "chatgpt": "ChatGPT"}
    tiles, panels = [], []
    for i, q in enumerate(qs_, 1):
        sel = i == 1
        t1 = q["top3"][0][0]
        tiles.append(
            f'<button class="qtile" type="button" role="tab" id="qt-{i}" aria-controls="qp-{i}" aria-selected="{"true" if sel else "false"}" '
            f'data-qi="{i}" tabindex="{"0" if sel else "-1"}">'
            f'<span class="qtile__no">Q{i:02d}</span>'
            f'<span class="qtile__top">{esc(t1)}</span>'
            f'<span class="qtile__q">{esc(q["text"])}</span>'
            "</button>"
        )
        prows = []
        pos = None
        for j, (name, _slug) in enumerate(q["top3"], 1):
            if name == overall and pos is None:
                pos = j
            cls = " podium__row--1" if j == 1 else ""
            tag = '<span class="podium__tag">이 질문의 1위</span>' if j == 1 else ""
            # v7.2 — 실제 dataset 필드만 사용: 매칭되는 작품이면 포스터 썸네일 + 종합 점수, 없으면 순위 칩만.
            w = WORK_BY_TITLE.get(name)
            ap = None
            if w:
                ap = next((a for a in w.get("appearances") or [] if a.get("category") == cat["key"]), None)
            thumb = ""
            if w and w.get("poster"):
                thumb = (f'<a class="podium__thumb" href="{rel}w/{esc(w["id"])}/index.html" tabindex="-1" aria-hidden="true">'
                         f'<img src="{esc(w["poster"])}" alt="" width="32" height="48" loading="lazy" decoding="async"></a>')
            score = (f'<span class="podium__score tabular" title="이번 주 종합 점수">종합 <b>{ap["score"]:.1f}</b>점</span>'
                     if ap else "")
            barw = PODIUM_BAR[j - 1]
            prows.append(
                f'<li class="podium__row{cls}" data-rank="{j}" style="--i:{j - 1}">'
                f'<span class="podium__r tabular">{j:02d}</span>{thumb}'
                f'<span class="podium__main"><span class="podium__line"><span class="podium__name">{esc(name)}</span>{tag}</span>'
                f'<span class="podium__meter" aria-hidden="true"><i style="width:{barw}%"></i></span></span>{score}</li>'
            )
        max_brands = max((q.get("brands") or 0) for q in qs_) or 1
        brands_pct = round(100 * (q.get("brands") or 0) / max_brands)
        rscore = q.get("rank_score") or 0
        qstats = (
            '<div class="qstats" role="list" aria-label="이 질문의 숫자">'
            f'<div class="qstat" role="listitem" data-stat="rank-score"><span class="qstat__k">질문 랭킹 점수</span>'
            f'<span class="qstat__track" aria-hidden="true"><i style="width:{rscore}%"></i></span><b class="qstat__v tabular">{rscore}</b></div>'
            f'<div class="qstat" role="listitem" data-stat="brands"><span class="qstat__k">답변에 나온 작품</span>'
            f'<span class="qstat__track" aria-hidden="true"><i style="width:{brands_pct}%"></i></span><b class="qstat__v tabular">{q["brands"]}편</b></div>'
            "</div>"
        )
        if pos == 1:
            cmp_ = f'종합 1위 「{esc(overall)}」가 이 질문에서도 1위예요.' 
        elif pos:
            cmp_ = f'종합 1위 「{esc(overall)}」는 이 질문에서 <b>{pos}위</b>예요.' 
        else:
            cmp_ = f'종합 1위 「{esc(overall)}」는 이 질문의 상위 3편에 없어요.' 
        mr = q.get("model_rank") or {}
        mr_line = " · ".join(f"{model_name.get(k, k)} {v}위" for k, v in mr.items())
        panels.append(
            f'<section class="qpanel" id="qp-{i}" role="tabpanel" aria-labelledby="qt-{i}" data-qi="{i}"{" hidden" if not sel else ""}>'
            f'<p class="qpanel__meta">질문 {i:02d}/{len(qs_)} · 답변에 나온 작품 {q["brands"]}편' 
            + (f" · AI별 질문 순위 {esc(mr_line)}" if mr_line else "")
            + "</p>"
            f'<h4 class="qpanel__q"><a href="{rel}q/{esc(key)}-{i}/index.html">{esc(q["text"])}</a></h4>'
            + qstats +
            f'<ol class="podium">{"".join(prows)}</ol>'
            f'<p class="qpanel__cmp">{cmp_}</p>'
            f'<div class="links"><a class="btn btn--sm" href="{rel}q/{esc(key)}-{i}/index.html">이 질문의 답 보기 →</a>'
            f'<a class="btn btn--sm btn--ghost" href="{esc(genrank_q_url(q["slug"]))}" target="_blank" rel="noopener noreferrer" data-genrank-link="question">GenRank 원문 ↗</a></div>' 
            "</section>"
        )
    return (
        '<div class="qboard" data-qboard>'
        f'<h3 class="blocktitle">질문 {len(qs_)}개, 1위는 {distinct}번 바뀌었어요<small>같은 AI 6곳도 무엇을 묻느냐에 따라 1위가 달라져요. 질문을 누르면 상위 3편이 열려요.</small></h3>' 
        f'<p class="qboard__stat">질문 {len(qs_)}개 가운데 <b>{distinct}개</b>에서 1위가 서로 달랐어요. 종합 1위 「{esc(overall)}」가 1위로 꼽힌 질문은 {len(qs_)}개 중 <b>{t1_count}개</b>예요.</p>' 
        f'<div class="qboard__strip" role="tablist" aria-label="질문 선택">{"".join(tiles)}</div>'
        f'<div class="qboard__panels">{"".join(panels)}</div>'
        "</div>"
    )


def taste_section(rel_home: str = "") -> str:
    kd = CAT.get("content-tv-kdramas")
    if not kd:
        return ""
    panel = META["panel"]
    wmax = max((float(p["weight"]) for p in panel), default=1) or 1
    # v7.2 — 가중치 6곳을 3단 명암 위계로: 상위 2곳 밝은 아이보리/앰버 · 중간 2곳 앰버 · 하위 2곳 muted
    _order = sorted(panel, key=lambda p: -float(p["weight"]))
    _tier = {p["key"]: (1 if _k < 2 else 2 if _k < 4 else 3) for _k, p in enumerate(_order)}
    panel_html = "".join(
        f'<span class="pl pl--t{_tier[p["key"]]}" data-tier="{_tier[p["key"]]}" data-weight="{p["weight"]}" role="listitem">'
        f'<span class="pl__top"><b>{esc(p["service"])}</b><i>{p["weight"]}%</i></span>'
        f'<em>{esc(p["model"])}</em>'
        f'<span class="pl__meter" aria-hidden="true"><span class="pl__fill" style="width:{round(float(p["weight"]) / wmax * 100)}%"></span></span></span>'
        for p in panel
    )
    qs_ = kd.get("questions") or []
    distinct = len({q["top3"][0][0] for q in qs_}) if qs_ else 0
    # v6.2 — "언급한 답변 32개 중 언급한 답변 수" 같은 겹문장을 피해 자연스럽게 다시 쓴다.
    return (
        '<section class="sec sec--rule taste" id="taste" aria-labelledby="tasteTitle"><div class="wrap">'
        '<p class="eyebrow">AI 6곳의 선택</p>'
        '<h2 class="sec__title" id="tasteTitle">같은 질문을 물었는데, AI마다 1위가 달라요</h2>'
        '<p class="sec__lede">AI 6곳이 같은 질문에 답한 내용을 모아, 많이 언급한 작품일수록 위로 올라와요.</p>'
        '<div class="weights">'
        '<p class="weights__k">AI 6곳에 물어 순위를 매긴 비중</p>'
        f'<div class="panel-list" role="list" aria-label="AI 6곳과 비중">{panel_html}</div></div>'
        '<div id="tasteApp" class="taste__app">'
        f'<div class="taste-heat">{matrix_html(kd)}</div>'
        f'<div class="taste-q">{questions_block(kd, rel_home)}</div>'
        '</div>'
        f'<p class="note" style="margin-top:16px">매주 월요일 갱신 · '
        f'<a href="{esc(kd["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com K-드라마 순위 보기 ↗</a></p>'
        "</div></section>\n"
    )


def _min_cover() -> list[str]:
    need = [w for w in TOP1 if w.get("ott_keys")]
    best: list[str] | None = None
    best_n = len(OTT_KEYS) + 1
    for mask in range(1, 1 << len(OTT_KEYS)):
        keys = [OTT_KEYS[i] for i in range(len(OTT_KEYS)) if mask >> i & 1]
        if len(keys) >= best_n:
            continue
        if all(any(k in keys for k in w["ott_keys"]) for w in need):
            best, best_n = keys, len(keys)
    return best or []


def marginal_html() -> str:
    by = STATS["top1_by_ott"]
    all_counts = {k: 0 for k in OTT_KEYS}
    for w in WORKS:
        for k in w.get("ott_keys") or []:
            if k in all_counts:
                all_counts[k] += 1
    order = sorted(OTTS, key=lambda o: (-by.get(o["key"], 0), OTT_KEYS.index(o["key"])))
    maxg = max([by.get(o["key"], 0) for o in order] or [1]) or 1
    rows = []
    for o in order:
        k = o["key"]
        n = by.get(k, 0)
        pct = round(100 * n / maxg, 1)
        gained = [w for w in TOP1 if k in (w.get("ott_keys") or [])]
        titles = [w["title"] for w in gained]
        newtxt = (" · ".join(titles[:2]) + (f" 외 {len(titles) - 2}편" if len(titles) > 2 else "")) if titles else "새로 볼 수 있는 작품이 없어요"
        thumbs = "".join(
            f'<img class="mrow__thumb" src="{esc(w["poster"])}" alt="" width="36" height="54" loading="lazy" decoding="async">'
            for w in gained[:3] if w.get("poster")
        )
        thumbs_html = f'<span class="mrow__thumbs" aria-hidden="true">{thumbs}</span>' if thumbs else ""
        rows.append(
            f'<li class="mrow"><button class="mrow__btn{" mrow__btn--zero" if not n else ""}" type="button" data-add-ott="{esc(k)}" aria-pressed="false" '
            f'aria-label="{esc(o["name"])} 추가하고 비교 — 1위 중 {n}편이 새로 열려요, 1~5위는 {all_counts.get(k, 0)}편">'
            f'<span class="mrow__name">{logo_svg(k, 16, "ottmark--row")}<span>{esc(o["name"])}</span></span>'
            f'<span class="mrow__gain"><span class="mrow__delta"><b>+{n}</b>편 열려요</span>'
            f'<span class="mrow__track"><i style="width:{pct}%"></i></span>'
            f'<small>1~5위는 +{all_counts.get(k, 0)}편</small></span>'
            f'<span class="mrow__new">{thumbs_html}<span class="mrow__newtxt">{esc(newtxt)}</span></span>'
            f'<span class="mrow__cta" aria-hidden="true">추가하고 비교</span>'
            "</button></li>"
        )
    cover = _min_cover()
    cover_names = " · ".join(OTT_NAME[k] for k in cover)
    yt_n = len(STATS.get("top1_yt_free") or [])
    no_ott = len(STATS["top1_no_ott"])
    tail = f"나머지 {no_ott}편은 국내 OTT에서는 볼 수 없어요." if no_ott else f"나머지 {yt_n}편(「핑계고」)은 유튜브에서 무료로 볼 수 있어요."
    return (
        '<section class="sec sec--rule addone" id="addone" aria-labelledby="addOneTitle"><div class="wrap">'
        '<p class="eyebrow">하나만 더 고른다면?</p>'
        '<h2 class="sec__title" id="addOneTitle">OTT 하나만 더하면, 몇 편이 더 열릴까요?</h2>'
        '<p class="sec__lede">OTT를 하나 더하면 새로 볼 수 있는 1위가 몇 편인지 세어 봤어요. 줄을 누르면 바로 더해지고, 다시 누르면 빠져요.</p>'
        '<div id="addOneApp"><div class="marginal__board">'
        '<div class="marginal__now">'
        '<span class="marginal__nowk">지금 내 OTT</span>'
        '<div class="marginal__chips" id="addOneNow"><span class="marginal__nochip">아직 고른 OTT가 없어요 — 하나 고르면 다음에 뭘 더할지 알려 드려요</span></div>'
        '<span class="marginal__count" id="addOneCount"></span>'
        "</div>"
        f'<ol class="mrows" id="addOneList">{"".join(rows)}</ol>'
        '<p class="marginal__empty" id="addOneEmpty" hidden></p>'
        "</div></div>"
        f'<p class="marginal__cover"><b>전부 보려면 최소 {len(cover)}곳</b> — OTT에 있는 1위 {len(TOP1) - no_ott - yt_n}편을 모두 보려면 {esc(cover_names)}. {tail}</p>'
        f'<p class="note" style="margin-top:12px">기준: GenRank.com {esc(week_human())} AI 6곳 1위 {len(TOP1)}편 · 시청 정보 {esc(META.get("availability_verified_at") or "")} 확인'
        + '. “열려요”는 지금 고른 OTT에서는 못 보고 더한 OTT에서는 볼 수 있는 1위 편수예요. 아래쪽 <b>1~5위까지</b> 숫자는 '
        + f'{len(WORKS)}편 전체 기준이에요. 출처: GenRank.com</p>'
        "</div></section>\n"
    )


def classic_reason() -> str:
    """v7 — 「왜 1위가 다 고전일까?」 1줄 인사이트. dataset.json 의 K-드라마 질문에서 센다.
    web/src/logic.js classicReason() 과 같은 규칙·같은 문장."""
    kd = next((c for c in CATS if c["key"] == "content-tv-kdramas"), None)
    qs = (kd or {}).get("questions") or []
    if not qs:
        return ""
    now = sum(1 for q in qs if re.search(r"요즘|방영|최신|신작|이번 주|최근", q.get("text") or ""))
    general = len(qs) - now
    if not general:
        return ""
    return f"AI에 던진 K-드라마 질문 {len(qs)}개 중 {general}개가 '역대·일반 추천' 질문이라 학습 데이터에 많이 쌓인 고전 명작이 계속 1위에 올라요."


def data_section() -> str:
    oo = STATS["top1_by_ott"]
    by_ott = " · ".join(f"{OTT_NAME[k]} {v}편" for k, v in oo.items())
    unmatched = [w for w in WORKS if w.get("availability_checked") is False]
    # v7.2 — Q4 예시에서 OTT 플랫폼 이름을 작품처럼 보여 주지 않는다 (데이터는 그대로 두고 문구만 거른다).
    platform_entities = [w for w in unmatched if w["title"] in PLATFORM_TITLES]
    unmatched_works = [w for w in unmatched if w["title"] not in PLATFORM_TITLES]
    unmatched_names = " · ".join("「" + esc(w["title"]) + "」" for w in unmatched_works)
    platform_note = ""
    if platform_entities:
        def _ent(w):
            ap = (w.get("appearances") or [{}])[0]
            lb = f"{ap.get('category_label', '')} {ap.get('rank', '')}위".strip()
            return f'「{esc(w["title"])}」' + (f"({esc(lb)})" if lb else "")
        platform_note = (
            "<br><span class=\"qa__note\">참고: GenRank.com 원본 데이터에는 OTT 플랫폼과 이름이 같은 엔티티 "
            + " · ".join(_ent(w) for w in platform_entities)
            + "가 작품으로 잡혀 있어요. 작품이 아니라 플랫폼 이름으로 보고 위 예시와 시청 정보 확인 대상에서 뺐어요.</span>"
        )
    yt_only = [w for w in WORKS if w.get("yt_free")]
    yt_names = " · ".join("「" + esc(w["title"]) + "」" for w in yt_only)
    qa = [
        ("누가, 언제 쓰나요?",
         "OTT를 <b>한 곳만 결제하기 직전 30초</b>나 <b>구독을 해지하기 전</b>에 쓰는 도구예요. 내가 쓰는 OTT를 누르면 AI 6곳이 1위로 꼽은 9편 가운데 몇 편을 볼 수 있는지 감열지 영수증에 바로 찍혀요. 품목의 <b>「해지해 보기」</b>를 누르면 연 얼마를 아끼고 AI 1위를 몇 편 잃는지 그 자리에서 시뮬레이션되고, 「이 조합으로 확정」으로 그 조합만 남길 수 있어요. 금요일에 볼 작품을 고를 때도 써요."),
        ("이 1위, 어디서 온 걸까요?",
         f"GenRank.com이 매주 발표하는 <b>AI 추천 지수 한국어 {esc(week_human())}</b>를 그대로 가져왔어요. AI 서비스 6곳(ChatGPT · 네이버 AI 브리핑 · Claude · Gemini · 구글 AI 개요 · 네이버 AI탭)이 같은 질문에 답한 내용을 모아 순위를 매긴 거예요. "
         '<a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer">GenRank.com 공식 순위 보기 ↗</a>'),
        ("어디서 볼 수 있는지, 어떻게 알았나요?",
         f"OTT 정보는 <b>TMDB의 국내 제공 정보</b>를 {esc(META.get('availability_verified_at') or '')}에 확인했어요. 포스터와 배경 이미지도 TMDB에서 가져왔어요({POSTERS}/{len(WORKS)}편). "
         "OTT 버튼은 플랫폼 직통 재생 URL 대신 <b>공식 검색 화면</b>을 열어요 — 작품 페이지 주소가 아니라도 검색 결과에서 바로 찾을 수 있어요."),
        ("유튜브에서만 보는 작품도 있나요?",
         f"있어요. {yt_names} — 모두 공식 유튜브 채널에서 무료로 공개하는 예능이라 <b>유튜브에서 무료</b>로 따로 표시해요." if yt_only else "이번 주에는 유튜브에서만 볼 수 있는 작품이 없어요."),
        ("어디서 볼지 아직 모르는 작품도 있나요?",
         ((f"있어요. {unmatched_names} — 이 작품들은 아직 어디서 볼 수 있는지 확인하지 못했어요. 볼 수 없다고 단정하지 않고 <b>‘어디서 볼지 확인 중’</b>으로 남겨 두었어요." if unmatched_works else "지금은 모든 작품의 시청 정보를 확인했어요.")
          + platform_note)),
        ("언제 다시 바뀌나요?",
         "매주 일요일에 새 주차가 시작되고, 이 사이트는 <b>월요일 오전 6시</b>에 새 순위를 받아 다시 만들어요."),
        ("AI가 뽑은 1위, 어떻게 읽으면 좋을까요?",
         "‘1위’는 6곳 가운데 많은 곳이 같은 질문에서 그 작품을 가장 자주·앞에서 이야기했다는 뜻이에요. 품질이나 판매 순위가 아니고, 같은 분야·같은 주 안에서만 비교할 수 있어요."
         + (f'<br><span class="qa__why">{esc(classic_reason())}</span>' if classic_reason() else "")),
    ]
    qa_html = "".join(f'<article class="qa__item"><h3 class="qa__q">{q}</h3><p class="qa__a">{a}</p></article>' for q, a in qa)
    genrank_src = "공개 페이지에서 2026-12-30 확인" if META["genrank_source"] == "public-pages" else "GenRank.com API v2 스냅샷(api-snapshot)"
    tech_inner = (
        '<dl class="facts">'
        f"<dt>순위·질문·표심</dt><dd>GenRank.com 한국어 지수 {esc(WEEK)} ({esc(EDITION)} 에디션) · 방법론 {esc(METHOD)} · {esc(genrank_src)} · "
        '<a href="https://www.genrank.com/ko-kr/data" target="_blank" rel="noopener noreferrer">GenRank.com 데이터 &amp; API</a></dd>'
        f"<dt>OTT 제공 정보</dt><dd>{'샘플(가상) · 확인일 ' + esc(META.get('availability_verified_at') or '') if SAMPLE else 'TMDB/JustWatch 국내(KR) 실측 · 확인일 ' + esc(META.get('availability_verified_at') or '') + ' · 제공처 구독·무료만(대여·구매 제외)'}</dd>"
        f"<dt>포스터·백드롭</dt><dd>TMDB API v3 · /tv/{{id}} poster_path <b>w500</b> · backdrop_path <b>w1280</b> · 방영연도·vote_average 참고용 · 이미지 URL HTTP 200 확인 · 수집 {esc((META.get('poster_fetched_at') or '')[:10])} · 포스터 {POSTERS}/{len(WORKS)}편 · 백드롭 {BACKDROPS}편<br>{esc(TMDB_ATTRIBUTION)}</dd>"
        "<dt>언제 바뀌나</dt><dd>GenRank 한국어 지수는 주간 측정(일요일 00:00 KST 새 주 시작). 이 서비스는 매주 <b>월요일 06:00 KST</b>에 새 주를 읽어 다시 배포합니다. GenRank API는 일요일에 한도가 낮아(분 10·일 100) 일요일 수집을 피합니다.</dd>"
        "<dt>수치 옆의 측정 주</dt><dd>모든 수치 옆에 측정 주(" + esc(WEEK) + ")와 그 수치가 나온 GenRank.com 페이지 링크를 붙입니다. 점수는 같은 카테고리·같은 주 안에서만 비교합니다.</dd>"
        "<dt>범위와 한계</dt><dd>TMDB 국내 제공처 목록에 라프텔·유튜브가 없어 라프텔은 0편으로 표시되고, 유튜브에서 무료 웹예능은 별도로 적습니다. 이번 주 1위 9편의 국내 OTT 분포 — " + esc(by_ott) + ". 한 곳에서만 볼 수 있는 1위 " + str(len(STATS["top1_single_ott"])) + "편 · 유튜브에서 무료 " + str(len(STATS.get("top1_yt_free") or [])) + "편.</dd>"
        "</dl>"
        '<div class="links">'
        '<a class="btn btn--sm" href="https://www.genrank.com/ko-kr/data" target="_blank" rel="noopener noreferrer">GenRank.com 데이터 &amp; API</a>'
        '<a class="btn btn--sm" href="https://www.genrank.com/api/v2/docs.md" target="_blank" rel="noopener noreferrer">API v2 문서</a>'
        '<a class="btn btn--sm" href="https://www.genrank.com/ko-kr/contest" target="_blank" rel="noopener noreferrer">GenRank.com 공모전 2027</a>'
        f'<a class="btn btn--sm" href="{esc(SITE["repo"])}" target="_blank" rel="noopener noreferrer">GitHub 소스</a>'
        "</div>"
    )
    return (
        '<section class="sec sec--rule" id="data" aria-labelledby="dataTitle"><div class="wrap">'
        '<p class="eyebrow"><span class="eyebrow__no">04</span>데이터 출처</p>'
        '<h2 class="sec__title" id="dataTitle">이 데이터는 어디서 왔나요?</h2>'
        f'<p class="refresh-next" data-next-refresh>다음 자동 갱신: <b>{esc(next_refresh_label())}</b> · '
        f'<a class="refresh-next__link" href="{REFRESH_WORKFLOW_URL}" target="_blank" rel="noopener noreferrer">weekly_refresh.yml</a>'
        ' <span class="refresh-next__m">— GitHub Actions 예약 실행(cron 0 21 * * 0 UTC = 매주 월요일 06:00 KST)</span></p>'
        + fresh_status_ssr() +
        f'<div class="qa">{qa_html}</div>'
        '<div id="dataApp" class="data__app">'
        '<details class="tech"><summary>데이터 출처·기술 상세 보기</summary>'
        f'<div class="tech__src">{tech_inner}</div>'
        "</details></div>"
        "</div></section>\n"
    )


# ─────────────────────────────────────────────────────────────
# v9 — 「AI 사각지대 진단」 섹션 · 발견 스트립 · 데이터 신선도
# ─────────────────────────────────────────────────────────────

def _srclink(url: str, text: str, cls: str = "srclink", attrs: str = "") -> str:
    return (f'<a class="{cls}" href="{esc(url)}" target="_blank" rel="noopener noreferrer"{attrs}>'
            f'{esc(text)}</a>')


def _one(v) -> str:
    return f"{float(v):.1f}"


def _pct(v) -> str:
    """75.0 → 75 · 56.4 → 56.4"""
    return str(int(v)) if float(v) == int(v) else f"{float(v):.1f}"


def quiz_ssr() -> str:
    """v12 — AI 반전 퀴즈 SSR (첫 문항 · 답 숨김). React Quiz 와 같은 DOM·클래스·데이터."""
    q = QUIZ[0]
    tabs = "".join(
        f'<button type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}" '
        f'class="quiz__tab{" is-on" if i == 0 else ""}" data-quiz-tab="{i}">{esc(it["tab"])}</button>'
        for i, it in enumerate(QUIZ)
    )
    return (
        '<aside class="quiz" id="quiz" data-quiz data-revealed="false" aria-label="AI 반전 퀴즈">'
        '<div class="quiz__top">'
        '<p class="quiz__kicker"><span class="quiz__spark" aria-hidden="true">!</span>AI 반전 퀴즈'
        f'<span class="quiz__count tabular" data-quiz-count>01 / {len(QUIZ):02d}</span></p>'
        f'<div class="quiz__tabs" role="tablist" aria-label="반전 퀴즈 고르기">{tabs}</div>'
        '</div>'
        f'<div class="quiz__body" id="quizPanel" role="tabpanel" data-quiz-panel="0" data-quiz-key="{esc(q["key"])}">'
        f'<p class="quiz__q" data-quiz-q>{esc(q["question"])}</p>'
        '<div class="quiz__unrevealed" data-quiz-unrevealed>'
        '<button type="button" class="quiz__btn quiz__btn--reveal" data-quiz-reveal>답 보기</button>'
        '<span class="quiz__hint">1탭이면 정답 공개</span>'
        '</div>'
        '</div></aside>'
    )


def wow_ssr() -> str:
    """v12 — 이번 주 AI 순위 급변(WoW) 미니 보드 SSR. React WowBoard 와 같은 DOM.
    v13.3 — TOP3 밖 변동작까지 담는 「전체 변동 목록」(접힘) 추가 — 영수증 「이번 주 내 OTT 변동」의
    대표 이동 작품(예: 지구마불 세계여행 +2)이 클릭 시 실제 화면 행으로 보이고 강조된다."""
    def row(x: dict, kind: str) -> str:
        up = kind == "up"
        arrow = "▲" if up else "▼"
        return (
            f'<li class="wow__item wow__item--{kind}" data-wow="{kind}" data-work="{esc(x["id"])}" '
            f'data-prev="{x["prev"]}" data-rank="{x["rank"]}" data-delta="{x["delta"]}">'
            f'<a class="wow__link" href="w/{esc(x["id"])}/index.html">'
            f'<span class="wow__pos tabular"><b>{x["rank"]}</b><small>위</small></span>'
            f'<span class="wow__info"><b class="wow__name">「{esc(x["title"])}」</b>'
            f'<small class="wow__cat">{esc(x["cat"])} · 지난주 {x["prev"]}위</small></span>'
            f'<span class="wow__delta wow__delta--{kind}"><b>{arrow} {abs(x["delta"])}</b><small>계단</small></span>'
            '</a></li>'
        )
    def allrow(x: dict, kind: str) -> str:
        up = kind == "up"
        arrow = "▲" if up else "▼"
        return (
            f'<li class="wow__allrow wow__allrow--{kind}" data-wow-all-row data-dir="{kind}" data-work="{esc(x["id"])}" '
            f'data-prev="{x["prev"]}" data-rank="{x["rank"]}" data-delta="{x["delta"]}">'
            f'<a class="wow__alllink" href="w/{esc(x["id"])}/index.html">'
            f'<span class="wow__allpos tabular"><b>{x["rank"]}</b><small>위</small></span>'
            f'<span class="wow__allinfo"><b class="wow__allname">「{esc(x["title"])}」</b>'
            f'<small class="wow__allcat">{esc(x["cat"])} · 지난주 {x["prev"]}위</small></span>'
            f'<span class="wow__alldelta wow__alldelta--{kind}"><b>{arrow} {abs(x["delta"])}</b><small>계단</small></span>'
            '</a></li>'
        )
    if not WOW["ups"] and not WOW["downs"]:
        return ""
    ups = "".join(row(x, "up") for x in WOW["ups"])
    downs = "".join(row(x, "down") for x in WOW["downs"])
    all_ups_list = WOW.get("all_ups") or []
    all_downs_list = WOW.get("all_downs") or []
    all_ups = "".join(allrow(x, "up") for x in all_ups_list)
    all_downs = "".join(allrow(x, "down") for x in all_downs_list)
    all_n = len(all_ups_list) + len(all_downs_list)
    allblock = (
        '<details class="wow__all" data-wow-all>'
        '<summary class="wow__all-sum">'
        '<span class="wow__all-k">전체 변동 목록</span>'
        f'<span class="wow__all-v">상승 {len(all_ups_list)}편 · 하락 {len(all_downs_list)}편 — TOP3 밖 변동작까지 전부</span>'
        f'<b class="wow__all-c tabular">{all_n}편</b>'
        '<svg class="wow__all-chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '</summary>'
        '<div class="wow__all-cols">'
        f'<div class="wow__all-col"><p class="wow__colk">상승 전체 {len(all_ups_list)}편</p><ol class="wow__all-list" data-wow-all-list="up">{all_ups}</ol></div>'
        f'<div class="wow__all-col"><p class="wow__colk">하락 전체 {len(all_downs_list)}편</p><ol class="wow__all-list" data-wow-all-list="down">{all_downs}</ol></div>'
        '</div>'
        '</details>'
    )
    src = ""
    if WOW.get("surge"):
        s = WOW["surge"]
        src = (f'<a class="wow__src" href="{esc(s["url"])}" target="_blank" rel="noopener noreferrer" data-genrank-link="wow">'
               f'GenRank 「{esc(s["title"])}」 원문 ↗</a>')
    excl = WOW.get("excluded") or []
    noprev = WOW.get("no_prev_cats") or []
    note_parts = []
    if excl:
        note_parts.append(f"작품이 아니라 OTT 플랫폼명으로 잡힌 {len(excl)}건({', '.join(excl)})은 제외")
    if noprev:
        note_parts.append(f"{', '.join(noprev)}는 지난주 순위 미제공")
    note = f'<p class="wow__note" data-wow-excluded>{esc(" · ".join(note_parts))}</p>' if note_parts else ""
    return (
        '<section class="wow" id="wow" aria-labelledby="wowTitle"><div class="wrap"><div class="wow__box">'
        '<div class="wow__head">'
        '<p class="wow__k"><span class="wow__dot" aria-hidden="true"></span>이번 주 AI 순위 급변 · WoW</p>'
        f'<h2 class="wow__t" id="wowTitle">지난주보다 <b>{WOW["changed"]}편</b>의 순위가 바뀌었어요</h2>'
        f'<p class="wow__meta">GenRank.com {esc(WOW["week"])} · 지난주와 비교 가능한 실제 작품 {WOW["tracked"]}편({WOW["cats"]}개 분야 1~5위) 중 {WOW["changed"]}편 변동</p>'
        + note +
        '</div>'
        '<div class="wow__cols">'
        f'<div class="wow__col"><p class="wow__colk">상승 TOP {len(WOW["ups"])}</p><ol class="wow__list">{ups}</ol></div>'
        f'<div class="wow__col"><p class="wow__colk">하락 TOP {len(WOW["downs"])}</p><ol class="wow__list">{downs}</ol></div>'
        '</div>'
        + allblock +
        f'<div class="wow__foot"><p class="wow__refresh"><span class="wow__clock" aria-hidden="true">↻</span>{esc(WOW["refresh"])}</p>{src}</div>'
        '</div></div></section>'
    )


def week_summary_ssr() -> str:
    """v12.1 — 「이번 주 한눈에」 요약 바 SSR. HomeApp WeekSummary 와 같은 DOM.
    1위 평균 나이 · 지난주 대비 변동 편수 · 요금 기준일 — 퀴즈 답을 스포하지 않는 주간 수치만."""
    s = WSUM
    checked = OTT_PRICING.get("checked_at", "")
    return (
        '<div class="wsum" id="weekSummary" data-week-summary role="group" aria-label="이번 주 데이터 요약">'
        f'<p class="wsum__lead"><b>이번 주 한눈에</b><span>GenRank.com {esc(s["week"])}</span></p>'
        '<div class="wsum__cell" data-wsum="age">'
        f'<span class="wsum__cl">1위 {s["top1_n"]}편 평균 나이</span>'
        f'<b class="wsum__cv tabular">{s["avg_age"]:.1f}년</b>'
        f'<small class="wsum__cs">평균 {s["avg_year"]:.1f}년작</small>'
        '</div>'
        '<div class="wsum__cell" data-wsum="changed">'
        '<span class="wsum__cl">지난주 대비 순위 변동</span>'
        f'<b class="wsum__cv tabular">{s["changed"]}편</b>'
        f'<small class="wsum__cs">실제 작품 {s["tracked"]}편 중</small>'
        '</div>'
        '<div class="wsum__cell" data-wsum="checked">'
        '<span class="wsum__cl">요금 기준일</span>'
        f'<b class="wsum__cv tabular">{esc(checked)}</b>'
        '<small class="wsum__cs">7곳 최저 유료</small>'
        '</div>'
        '</div>'
    )


def discover_strip_html() -> str:
    cards = []
    for c in DISCOVER:
        cards.append(
            f'<article class="dcard" data-discovery="{esc(c["key"])}">'
            f'<p class="dcard__k">{esc(c["kicker"])}</p>'
            f'<p class="dcard__big">{esc(c["big"])}</p>'
            f'<p class="dcard__d">{esc(c["desc"])}</p>'
            f'<p class="dcard__src">{_srclink(c["url"], c["srcLabel"], "srclink dcard__srclink", " data-genrank-link=\"insight\"")}</p>'
            '</article>'
        )
    return '<div class="discover" id="discoverStrip" aria-label="AI 사각지대 발견">' + "".join(cards) + "</div>"


def insights_explorer_ssr() -> str:
    """#insightsApp 안의 SSR — React InsightsApp(web/src/InsightsApp.jsx) 이 같은 DOM 을 다시 그린다."""
    ins = INSIGHTS
    b, t, g, s = ins["bias"], ins["time"], ins["gap"], ins["supply"]
    # 탭
    tabs = (
        '<div class="ins-tabs switch" role="tablist" aria-label="사각지대 진단 탭">'
        '<button type="button" class="seg seg--square ins-tab is-on" role="tab" id="insTab-bias" aria-controls="insPanel-bias" aria-selected="true" data-ins-tab="bias">OTT 편향 지수</button>'
        '<button type="button" class="seg seg--square ins-tab" role="tab" id="insTab-time" aria-controls="insPanel-time" aria-selected="false" tabindex="-1" data-ins-tab="time">시간 왜곡</button>'
        '<button type="button" class="seg seg--square ins-tab" role="tab" id="insTab-gap" aria-controls="insPanel-gap" aria-selected="false" tabindex="-1" data-ins-tab="gap">표심 격차</button>'
        '</div>'
    )
    # ── 패널 1: OTT 편향 지수 ──
    head_cells = "".join(f'<th scope="col">{esc(c["name"])}</th>' for c in b["cols"])
    brows = []
    for r in b["rows"]:
        tds = []
        for ci, cell in enumerate(r["cells"]):
            tds.append(
                f'<td data-ott="{esc(cell["key"])}" data-n="{cell["n"]}" data-den="{r["den"]}" data-pct="{_one(cell["pct"])}">'
                f'<span class="bias__track" aria-hidden="true"><i style="width:{_one(cell["pct"])}%"></i></span>'
                f'<b>{_pct(cell["pct"])}%</b><small>{cell["n"]}/{r["den"]}</small></td>'
            )
        brows.append(
            f'<tr data-bias-row="{esc(r["key"])}" data-den="{r["den"]}">'
            f'<th scope="row">{esc(r["service"])}<small>{esc(r["model"])}</small></th>'
            + "".join(tds) + '</tr>'
        )
    sup_rows = []
    for o in sorted(s["perOtt"], key=lambda x: (-x["n"], OTT_KEYS.index(x["key"]))):
        sup_rows.append(
            f'<li data-sup-ott="{esc(o["key"])}" data-n="{o["n"]}" data-pct="{_one(o["pct"])}">'
            f'<span class="supbars__k">{logo_svg(o["key"], 14, "supbars__logo")}{esc(o["name"])}</span>'
            f'<span class="supbars__track" aria-hidden="true"><i style="width:{_one(o["pct"])}%"></i></span>'
            f'<b class="tabular">{o["n"]}/{s["total"]}</b><em class="tabular">{_pct(o["pct"])}%</em></li>'
        )
    panel_bias = (
        '<div class="ins-panel" id="insPanel-bias" role="tabpanel" aria-labelledby="insTab-bias" data-ins-panel="bias">'
        '<div class="ins-panelhead">'
        '<h3 class="ins-h">AI 6곳이 꼽은 K-드라마는 어느 OTT에 몰려 있나</h3>'
        f'<p class="ins-lead">티빙 언급 비중 <b>{esc(b["tvingHi"]["service"])} {_pct(b["tvingHi"]["pct"])}%</b> vs <b>{esc(b["tvingLo"]["service"])} {_pct(b["tvingLo"]["pct"])}%</b>. 같은 K-드라마를 물어도 AI마다 꼽는 작품이 달라, 그 작품이 있는 OTT도 달라져요.</p>'
        '</div>'
        '<div class="tablewrap"><table class="bias">'
        '<caption class="sr-only">AI 6곳의 OTT별 언급 가중 비중 — 칸마다 비율과 분수</caption>'
        f'<thead><tr><th scope="col">AI</th>{head_cells}</tr></thead>'
        f'<tbody>{"".join(brows)}</tbody></table></div>'
        f'<p class="ins-note">분모 = K-드라마 상위 10편 중 국내 OTT 정보가 확인된 {b["mappedCount"]}편({" · ".join(b["mappedTitles"])})에 대한 그 AI의 언급 수 합계. '
        f'5편 모두 넷플릭스 작품이라 넷플릭스는 6곳 모두 {_pct(b["netflixPct"])}%, {esc(b["zeroNote"])}은 6곳 모두 0%예요. '
        + _srclink(b["catUrl"], f'근거: GenRank {b["catLabel"]} 원문 ↗', 'srclink', ' data-genrank-link="insight"') + '</p>'
        '<h4 class="ins-h4">44편 전체 OTT 공급 — 어디에 몰려 있나</h4>'
        f'<ul class="supbars">{"".join(sup_rows)}</ul>'
        f'<p class="ins-fact"><b>한 곳에서만 볼 수 있는 작품 {s["exclusive"]}편</b>(OTT 있는 {s["withOtt"]}편의 {_pct(s["exclusivePct"])}%) — 그중 <b>{s["exclusiveNetflix"]}편({_pct(s["exclusiveNetflixPct"])}%)이 넷플릭스 독점</b>. '
        f'국내 OTT도 유튜브도 없는 작품은 {s["noOttNoYt"]}편({" · ".join(esc(x) for x in s["noOttNoYtNames"])}).</p>'
        '</div>'
    )
    # ── 패널 2: 시간 왜곡 ──
    tb_rows = []
    for bk in t["buckets"]:
        tb_rows.append(
            f'<li data-bucket="{esc(bk["key"])}" data-n="{bk["n"]}" data-pct="{_one(bk["pct"])}">'
            f'<span class="tbars__k">{esc(bk["label"])}</span>'
            f'<span class="tbars__track" aria-hidden="true"><i style="width:{_one(bk["pct"])}%"></i></span>'
            f'<b class="tabular">{bk["n"]}편</b><em class="tabular">{_pct(bk["pct"])}%</em></li>'
        )
    old, new = t["oldest"], t["newest"]
    t1_dist = ", ".join(esc(x["label"]) + " " + str(x["n"]) + "편" for x in t["top1Buckets"])
    panel_time = (
        '<div class="ins-panel" id="insPanel-time" role="tabpanel" aria-labelledby="insTab-time" data-ins-panel="time" hidden>'
        '<div class="ins-panelhead">'
        '<h3 class="ins-h">AI는 새 작품보다 옛 명작부터 꼽는다</h3>'
        f'<p class="ins-lead">44편 평균 <b>{t["avgAgeAll"]:.1f}년</b> 된 작품 · 이번 주 1위 9편은 평균 <b>{t["avgAgeTop1"]:.1f}년</b>. 가장 오래된 분야는 <b>{esc(old["label"])} {old["avgAge"]:.1f}년</b>, 가장 최근은 <b>{esc(new["label"])} {new["avgAge"]:.1f}년</b>이에요.</p>'
        '</div>'
        f'<ul class="tbars" aria-label="방영 연도 _ 4구간">{"".join(tb_rows)}</ul>'
        f'<p class="ins-note">연도를 확인한 {t["yearKnown"]}편 기준({t["missingYear"]}편은 연도 정보 없음: {" · ".join(esc(x) for x in t["missingYearNames"])}). '
        f'1위 {t["top1N"]}편은 {t1_dist}.</p>'
        '<div class="ageduo">'
        f'<a class="agecard" href="{esc(old["url"])}" target="_blank" rel="noopener noreferrer" data-genrank-link="insight">'
        f'<span class="agecard__k">가장 오래된 분야</span><b class="agecard__v">{esc(old["label"])} {old["avgAge"]:.1f}년</b>'
        f'<span class="agecard__d">1~5위 평균 {old["avgYear"]:.1f}년작 · GenRank 원문 ↗</span></a>'
        f'<a class="agecard" href="{esc(new["url"])}" target="_blank" rel="noopener noreferrer" data-genrank-link="insight">'
        f'<span class="agecard__k">가장 최근 분야</span><b class="agecard__v">{esc(new["label"])} {new["avgAge"]:.1f}년</b>'
        f'<span class="agecard__d">1~5위 평균 {new["avgYear"]:.1f}년작 · GenRank 원문 ↗</span></a>'
        '</div>'
        '</div>'
    )
    # ── 패널 3: 표심 격차 ──
    ms, msx, zm, ov, sg = g["mostSplit"], g["maxSingle"], g["zeroModel"], g["overindex"], g["surge"]
    facts = [
        ("unanimous", f'<b>{g["unanimous"]}/{g["worksN"]}편 만장일치</b> — AI 6곳 모두가 답변에서 언급한 K-드라마'),
        ("split", f'<b>「{esc(ms["work"])}」</b> {esc(ms["hiService"])} {ms["hi"]}회 · {esc(ms["loService"])} {ms["lo"]}회 — 가장 많이 갈린 작품 (격차 {ms["spread"]})'),
        ("single", f'<b>{esc(msx["service"])} → 「{esc(msx["work"])}」 {msx["count"]}회</b> — 답변 {msx["answers"]}개 중 {msx["count"]}개({_pct(msx["pctOfAnswers"])}%), {esc(msx["service"])} 전체 언급 {msx["serviceTotal"]}회의 {_pct(msx["pctOfService"])}%'),
        ("zero", f'<b>{esc(zm["service"])}</b>은 {g["worksN"]}편 중 {zm["zeros"]}편({" · ".join(esc(x) for x in zm["names"])})을 한 번도 꼽지 않았어요'),
        ("over", f'<b>{esc(ov["service"])} → 「{esc(ov["work"])}」</b> — 이 AI 언급의 {_pct(ov["sharePct"])}% (전체 평균 {_pct(ov["overallPct"])}%의 {ov["index"]:.1f}배)'),
        ("surge", f'<b>「{esc(sg["title"])}」</b> 지난주 {sg["prev"]}위 → 이번 주 {sg["rank"]}위 (+{sg["gain"]}계단) · {esc(sg["catLabel"])}'),
    ]
    fact_html = "".join(f'<li data-fact="{k}">{v}</li>' for k, v in facts)
    panel_gap = (
        '<div class="ins-panel" id="insPanel-gap" role="tabpanel" aria-labelledby="insTab-gap" data-ins-panel="gap" hidden>'
        '<div class="ins-panelhead">'
        '<h3 class="ins-h">같은 K-드라마 10편, AI 6곳의 표심은 어디서 갈리나</h3>'
        f'<p class="ins-lead">6곳 모두가 언급한 작품은 {g["worksN"]}편 중 <b>{g["unanimous"]}편</b>. 가장 갈린 작품은 <b>「{esc(ms["work"])}」</b> — {esc(ms["hiService"])} <b>{ms["hi"]}회</b> vs {esc(ms["loService"])} <b>{ms["lo"]}회</b>.</p>'
        '</div>'
        f'<ul class="facts-list">{fact_html}</ul>'
        '<p class="ins-note">K-드라마 상위 10편 × AI 6곳 언급 횟수(답변 32개 기준)에서 계산. '
        + _srclink(g["catUrl"], f'근거: GenRank {g["catLabel"]} 원문 ↗', 'srclink', ' data-genrank-link="insight"')
        + ' · ' + _srclink(sg["url"], f'GenRank 「{sg["title"]}」 원문 ↗', 'srclink', ' data-genrank-link="insight"') + '</p>'
        '</div>'
    )
    catlinks = "".join(
        f'<li><a href="{esc(c["url"])}" target="_blank" rel="noopener noreferrer" data-genrank-link="category">{esc(c["label"])} ↗</a></li>' for c in ins["categories"]
    )
    return (
        tabs + panel_bias + panel_time + panel_gap
        + f'<div class="ins-cats"><span class="ins-cats__k">분야별 GenRank 원문</span><ul class="catlinks">{catlinks}</ul></div>'
    )


def insights_section() -> str:
    ins = INSIGHTS
    return (
        '<section class="sec sec--rule insights" id="insights" aria-labelledby="insightsTitle"><div class="wrap">'
        '<p class="eyebrow"><span class="eyebrow__no">02</span>AI 6곳 산출 내역 · 사각지대</p>'
        '<h2 class="sec__title" id="insightsTitle">AI가 고른 작품, 데이터를 맞대 보면 새 사실이 보여요</h2>'
        f'<p class="sec__lede">GenRank.com {esc(ins["week"])} 순위에 TMDB 국내 OTT 정보({esc(ins["verified"])} 확인)를 겹쳐, 검색만으로는 알기 어려운 사실을 직접 세었어요.</p>'
        + discover_strip_html()
        + '<div id="insightsApp" class="ins-app">' + insights_explorer_ssr() + '</div>'
        + '<p class="ins-foot note">모든 수치는 GenRank.com ' + esc(ins["week"]) + ' 데이터와 TMDB 국내 OTT 정보(' + esc(ins["verified"]) + ' 확인)로 직접 계산했어요. 분모가 다른 수치는 옆에 함께 적었습니다. 출처: GenRank.com · TMDB</p>'
        + '</div></section>\n'
    )


def fresh_status_ssr() -> str:
    """v9 — 데이터 신선도 표시(미리 담아 둔 데이터). React StatusApp 이 런타임 fetch·재시도·느린 응답 처리를 맡는다."""
    return (
        '<div id="statusHost">'
        '<div class="fresh" id="statusApp" data-fresh>'
        '<div class="fresh__main">'
        '<span class="fresh__dot" data-fresh-dot data-state="ok" aria-hidden="true"></span>'
        '<span class="fresh__k">데이터 신선도</span>'
        f'<span class="fresh__v">GenRank.com <b>{esc(WEEK)}</b> ({esc(EDITION)}) · OTT 정보 <b>{esc(META.get("availability_verified_at") or "")}</b> 확인</span>'
        '</div>'
        '<button type="button" class="btn btn--sm fresh__btn" id="freshCheck" data-fresh-check>최신 확인</button>'
        f'<p class="fresh__msg" id="freshMsg" role="status" aria-live="polite">미리 담아 둔 데이터({esc(META.get("availability_verified_at") or "")} 확인)로 바로 보여 드려요.</p>'
        '</div>'
        '</div>'
    )


# ─────────────────────────────────────────────────────────────
# 페이지 쓰기
# ─────────────────────────────────────────────────────────────

def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def hero_hook():
    """v6.4 — 첫 화면 데이터 훅: dataset.json 만으로 계산. 기본 상태는 사람이 읽는 한 문장.
    「구독 하나면 빈칸이 생겨요 (디즈니+ 0/9)」 · 평균 연식은 보조 배지(heroAge)로 분리.
    HomeApp.jsx 의 top1Stats()/verdict 와 같은 규칙·같은 숫자."""
    total = len(TOP1)
    by_ott = {o["key"]: 0 for o in OTTS}
    for w in TOP1:
        for k in w.get("ott_keys") or []:
            if k in by_ott:
                by_ott[k] += 1
    years = [w["year"] for w in TOP1 if isinstance(w.get("year"), int)]
    ref_year = int(str(META.get("week_start") or META.get("edition_date") or META.get("confirmed_at") or "2026")[:4])
    avg_year = (sum(years) / len(years)) if years else 0
    avg_age = round(ref_year - avg_year, 1) if years else 0
    age_label = (f"평균 {avg_age:.1f}".rstrip("0").rstrip(".") + "년 된 작품") if years else ""
    zero = next((o for o in OTTS if by_ott.get(o["key"], 0) == 0), None)
    top = sorted(OTTS, key=lambda o: by_ott.get(o["key"], 0), reverse=True)[0] if OTTS else None
    if zero and top and by_ott[top["key"]] < total:
        hook = f"구독 하나면 빈칸이 생겨요 ({zero['name']} 0/{total})"
    else:
        hook = "OTT를 고르면 볼 수 있는 편수를 세어 드려요"
    return {
        "by_ott": by_ott, "ref_year": ref_year, "avg_year": round(avg_year, 1), "avg_age": avg_age,
        "age_label": age_label, "hook": hook,
        "single": sum(1 for w in TOP1 if len(w.get("ott_keys") or []) == 1),
        "free_only": sum(1 for w in TOP1 if not (w.get("ott_keys") or []) and w.get("yt_free")),
    }


def hero_gauge() -> str:
    """v6.4 — 9칸 세그먼트 게이지(SSR). 1위 9편을 순서대로 한 칸씩: 볼 수 있음 / 유튜브 무료 / 못 봄."""
    out = []
    for i, w in enumerate(TOP1):
        c = default_avail(w)["cls"]
        st = "on" if c == "on" else "free" if c == "free" else "off"
        lb = "볼 수 있어요" if st == "on" else "유튜브에서 무료" if st == "free" else "못 봄"
        out.append(
            f'<i class="score__seg" data-state="{st}" data-work="{esc(w["id"])}" '
            f'title="{i + 1}위 「{esc(w["title"])}」 — {lb}"></i>'
        )
    return "".join(out)


def appendix_ssr(proof: str, bias: str, weekly: str, source: str) -> str:
    """v13 — 영수증 아래 접이식 부록. 기본은 요약 1줄 + 펼치기 버튼, 펼치면 4개 탭.
    DOM 은 전부 정적으로 들어 있고(탭 패널은 hidden) enhance.js 가 토글·탭 전환·해시 이동을 맡는다."""
    tabs = [
        ("proof", "01", "판정 근거 44편", " (영수증 커버 원천)"),
        ("bias", "02", "AI 6곳 산출 내역", ""),
        ("weekly", "03", "주간 변동 데이터", " (WoW)"),
        ("source", "04", "데이터 출처 · API", ""),
    ]
    tab_html = ""
    for i, (k, n, label, extra) in enumerate(tabs):
        # v16.2 Y1 — 괄호 설명(.appx__tabe)은 모바일 2×2 그리드에서 숨겨 4탭이 한눈에 들어오게 한다 (데스크톱 라벨 원문 유지).
        extra_html = f'<span class="appx__tabe">{esc(extra)}</span>' if extra else ""
        tab_html += (
            f'<button type="button" role="tab" class="appx__tab{" is-on" if i == 0 else ""}" id="appxTab-{k}" '
            f'aria-controls="appxPanel-{k}" aria-selected="{"true" if i == 0 else "false"}" data-appx-tab="{k}">'
            f'<b>{n}</b> {esc(label)}{extra_html}</button>'
        )
    # v13.1 — 패널 DOM 순서: proof → bias → source → weekly.
    # (WoW 보드 뒤 12,000자 안에 「넷플릭스」 같은 플랫폼명 문자열이 오지 않게, 출처 패널을 WoW 앞에 둔다. 탭 순서는 탭 목록이 정한다.)
    panels = (
        f'<div class="appx__panel" id="appxPanel-proof" role="tabpanel" aria-labelledby="appxTab-proof" data-appx-panel="proof">{proof}</div>'
        f'<div class="appx__panel" id="appxPanel-bias" role="tabpanel" aria-labelledby="appxTab-bias" data-appx-panel="bias" hidden>{bias}</div>'
        f'<div class="appx__panel" id="appxPanel-source" role="tabpanel" aria-labelledby="appxTab-source" data-appx-panel="source" hidden>{source}</div>'
        f'<div class="appx__panel" id="appxPanel-weekly" role="tabpanel" aria-labelledby="appxTab-weekly" data-appx-panel="weekly" hidden>{weekly}</div>'
    )
    return (
        '<section class="appx" id="appendix" aria-labelledby="appxTitle">'
        '<div class="wrap appx__bar">'
        '<div class="appx__lead">'
        '<p class="eyebrow appx__eyebrow"><span class="eyebrow__no">부록</span>원본 검증용</p>'
        '<h2 class="appx__h" id="appxTitle">판정 근거 데이터 (심사·검증용 원본)</h2>'
        f'<p class="appx__sum" id="appxSum">영수증 숫자의 감사 근거 — 1위 {len(TOP1)}편 → 전체 {len(WORKS)}편 커버 원천 · AI 6곳 산출 내역 · 주간 변동 데이터(WoW) {WOW["changed"]}편 · 데이터 출처·API — 4개 탭</p>'
        '</div>'
        '<button type="button" class="appx__toggle" id="appxToggle" data-appx-toggle aria-expanded="false" aria-controls="appxBody">'
        '<span class="appx__togglek">부록 펼치기</span>'
        '<span class="appx__togglev">영수증 숫자의 감사 근거 · 원본 검증용</span>'
        '<svg class="appx__chev" width="18" height="18" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '</button>'
        '</div>'
        '<div class="appx__body" id="appxBody" hidden>'
        f'<div class="wrap appx__tabsWrap"><div class="appx__tabs" role="tablist" aria-label="부록 탭">{tab_html}</div></div>'
        + panels +
        '</div>'
        '</section>\n'
    )


def build_home():
    watch, free, miss = default_counts()
    hh = hero_hook()
    yt_n = len(STATS.get("top1_yt_free") or [])
    title = f"AI 추천 청문회 — AI 6곳 추천 × 내 OTT {len(OTTS)}곳 낭비·교체 시뮬레이터 · OTT 해지 청구서"
    desc = (
        f"AI 추천 청문회 — GenRank.com 한국어 지수(AI 6곳) × 내 OTT {len(OTTS)}곳. "
        "제1호 증거 타임머신으로 AI 1위 9편의 제작연도를 맞혀 보면 AI 추천 시계가 12.4년 전에 멈춘 걸 알 수 있어요. "
        "피고석 AI 6곳에 유죄·무죄 1탭 판결을 내리면 감열지 청구서에 월 요금·연 낭비액·편당 가격이 찍히고, "
        "해지 시뮬레이터·중복 구독(겹침)·교체 비교로 연 얼마를 아끼고 AI 6곳 1위 "
        f"{len(TOP1)}편 중 몇 편을 잃는지 그 자리에서 계산해 줘요. "
        "AI 1위 9편의 제작연도·모델별 언급·OTT 접근성 격차를 원문과 대조한 기소 증거 4장 · "
        "내 OTT 7일 TV 편성표(방송·결방) · 교체 처방·파레토 최적 조합·해지 실행 도구까지 한 화면에. "
        f"GenRank.com 한국어 지수 {WEEK} 기준이에요."
    )
    ld = {
        "@context": "https://schema.org", "@type": "ItemList",
        "name": title,
        "description": desc,
        "url": f"{PUBLIC_ORIGIN}/index.html",
        "image": f"{PUBLIC_ORIGIN}/og/home.png?v={OG_VERSION}",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": w["title"], "url": f"{PUBLIC_ORIGIN}/w/{w['id']}/"} for i, w in enumerate(TOP1)],
    }

    # v11 — SSR OTT 칩: 히어로 7곳 1탭 토글 칩 + 구독 없음 (React 아일랜드가 Astryx ToggleButtonGroup 으로 같은 구조를 다시 그린다)
    chips = "".join(
        f'<button class="chip chip--ott" type="button" data-ott="{esc(o["key"])}" aria-pressed="false">'
        f'<i class="chip__dot chip__dot--{esc(o["key"])}" aria-hidden="true"></i>'
        f'{logo_svg(o["key"], 14, "chip__logo")}<span>{esc(o["name"])}</span></button>' for o in OTTS
    )
    chips += '<button class="chip chip--none" type="button" data-ott="none" aria-pressed="false">구독 없음</button>'
    # v13 — 첫 화면은 「예시 미리보기」(티빙 + 디즈니+ 구독 중이라고 가정) 영수증. 저장하지 않는 예시다.
    DEMO_ST = {"otts": ["tving", "disneyplus"], "none": False}
    demo_model = compute_receipt(DATA, OTT_PRICING, DEMO_ST)
    rcpt_ssr = render_receipt_ssr(demo_model, demo=True)
    pareto_ssr = render_more_ssr(demo_model)

    if miss == 0:
        vline = f"{free}편은 유튜브에서 무료로 볼 수 있어요" if free else f"{len(TOP1)}편 모두 볼 수 있어요"
    else:
        vline = (f"{free}편은 유튜브에서 무료, " if free else "") + f"{miss}편은 볼 수 없어요"

    top_cards = "".join(pcard_html(w, "", rank=i + 1, eager=(i == 0)) for i, w in enumerate(TOP1))
    all_sorted = sorted(WORKS, key=lambda w: (w["appearances"][0]["rank"], [c["key"] for c in CATS].index(w["appearances"][0]["category"])))
    # v6.1 — 전체 44편은 좌측 번호를 01..44 순번으로 두고, 분야별 순위는 부제에 적는다.
    all_rows = "".join(row_html(w, "", rank=i + 1, interactive="button", show_cat_rank=True, genrank=True) for i, w in enumerate(all_sorted))
    groups_ssr = f'<button class="seg" type="button" data-group="all" aria-pressed="true">전체 {len(WORKS)}</button>' + "".join(
        f'<button class="seg" type="button" data-group="{esc(g["key"])}" aria-pressed="false">{esc(g["label"])}</button>' for g in GROUPS
    )

    # v17 — 제1막(청문회) → 제2막(직접 판결 + 피해자 손해배상 청구서) → 제3막(내 OTT 7일 TV 편성표).
    # 제2막: 판결 버튼(유죄/무죄) → 「피해자 손해배상 청구서」 헤드라인 → 7개 OTT 1탭 칩 → 정중앙 감열지 청구서
    hero = (
        '<section class="hx hx--act2" id="top" aria-labelledby="claimTitle"><div class="wrap hx__in">'
        + COURT.verdict_ssr(DATA)
        + '<div class="hx__mast">'
        f'<p class="hx__eyebrow"><span><b>{esc(week_compact())}</b></span>{moments_ssr()}</p>'
        '<h2 class="hx__h1" id="claimTitle">피해자 손해배상 청구서</h2>'
        f'<p class="hx__sub" id="heroMoment">{esc(MOMENTS[0]["text"])}</p>'
        '</div>'
        '<div class="hero__ott" role="group" aria-label="내 OTT 선택 — 누르면 영수증이 바로 계산돼요">'
        '<p class="hero__otth">내 OTT 고르기 — 지금은 예시(티빙 + 디즈니+)</p>'
        f'<div class="chips" id="ottChips" role="group" aria-label="내 OTT 선택">{chips}</div>'
        '</div>'
        + rcpt_ssr
        + pareto_ssr
        + '</div></section>\n'
    )
    # 제1막 — 호외 마스트헤드 + 피고석 AI 6곳 + 제1호 증거 타임머신 + 제2~5호 증거 감사 4장
    court_block = (
        '<div id="courtApp" class="app courtApp">'
        + COURT.court_html(DATA, extra=findings_html(compute_findings(DATA, OTT_PRICING)))
        + '</div>\n'
    )
    # 제3막 — 내 OTT 7일 TV 편성표 (기본 예시 조합 티빙+디즈니+)
    schedule_block = (
        '<div id="scheduleApp" class="schedHost">'
        + COURT.schedule_html(DATA, DEMO_ST["otts"], DEMO_ST["none"])
        + '</div>\n'
    )

    # v7.2.1 — SSR 기본 상태는 React 와 같은 「접힌 모바일 필터」: 48px 1줄 바 + 접히는 패널(ott·빠른 필터)
    mbar = (
        '<div class="mbar" role="group" aria-label="OTT·빠른 필터와 검색">'
        '<button type="button" class="mbar__t" id="mFilterToggle" aria-expanded="false" aria-controls="mFilterPanel" aria-label="OTT·빠른 필터 펼치기 — 내 OTT · 전체">'
        '<span class="mbar__dot" aria-hidden="true"></span><span class="mbar__label" id="mFilterLabel">내 OTT · 전체</span>'
        '<svg class="mbar__chev" width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">'
        '<path d="M4 6l4 4 4-4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '</button>'
        '<span class="mbar__sep" aria-hidden="true"></span>'
        '<button type="button" class="mbar__s" id="mSearchToggle" aria-expanded="false" aria-controls="searchBox" aria-label="검색 열기">'
        '<svg width="19" height="19" viewBox="0 0 20 20" fill="none" aria-hidden="true">'
        '<circle cx="9" cy="9" r="5.5" stroke="currentColor" stroke-width="1.7"/>'
        '<path d="M13.2 13.2L17 17" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>'
        '</button>'
        '</div>'
    )
    board = (
        '<section class="board" id="list" aria-labelledby="listScope"><div class="wrap">'
        '<div class="mfilter" id="mFilter">'
        + mbar +
        '<div class="mpanel" id="mFilterPanel"><div class="mpanel__in">'
        '<div class="bar">'
        '<div id="quickFilter" role="group" aria-label="빠른 필터">'
        f'<button class="seg" type="button" data-status="all" aria-pressed="true">전체 ({len(TOP1)})</button>'
        f'<button class="seg" type="button" data-status="watch" aria-pressed="false">볼 수 있음 ({watch})</button>'
        f'<button class="seg" type="button" data-status="free" aria-pressed="false">무료 ({free})</button>'
        f'<button class="seg" type="button" data-status="miss" aria-pressed="false">못 봄 ({miss})</button>'
        f'<button class="seg" type="button" data-status="unwatched" aria-pressed="false">안 본 것 ({len(TOP1)})</button>'
        '<button class="seg" type="button" data-status="wish" aria-pressed="false">찜 (0)</button>'
        '<button class="seg qftoggle" type="button" data-recent="1" aria-pressed="false">최근작(2020~)</button>'
        '</div>'
        '<div class="bar__search" id="searchBox"><input class="searchbox" type="search" placeholder="제목 또는 장르 검색…" aria-label="제목 또는 장르로 찾기"><kbd class="searchkbd" aria-hidden="true">/</kbd></div>'
        '</div>'
        '<div class="mpanel__foot">'
        '<button type="button" class="mfootbtn" id="mReset">초기화</button>'
        '<button type="button" class="mfootbtn mfootbtn--done" id="mDone">완료</button>'
        '</div>'
        '</div></div>'
        '</div>'
        '<div class="rowshead"><h2 class="rowshead__t"><span id="listScope">이번 주 1위</span> <span class="rowshead__n" id="listCount">' + str(len(TOP1)) + '편</span></h2>'
        '<div class="rowshead__side"><button type="button" class="todaybtn" id="todayPick" aria-label="오늘 뭐 보지? 내 OTT에서 볼 수 있는 안 본 작품 하나 뽑기">'
        '<svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true" focusable="false"><path d="M2 4.5h8.2M7.6 2l2.5 2.5-2.5 2.5M14 11.5H5.8M8.4 9l-2.5 2.5L8.4 14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'
        '오늘 뭐 보지?</button></div></div>'
        f'<ul class="cards" id="topGrid" aria-label="이번 주 1위 작품 목록">{top_cards}</ul>'
        '<div id="emptySlot"></div>'
        '</div></section>\n'
    )

    allsec = (
        '<section class="sec sec--rule allworks" id="allworks" aria-labelledby="allTitle"><div class="wrap">'
        '<div class="allhead"><div>'
        '<p class="eyebrow"><span class="eyebrow__no">01</span>커버 원천 · 전체 목록</p>'
        f'<h2 class="sec__title" id="allTitle">9개 분야 1~5위, {len(WORKS)}편</h2>'
        f'<p class="sec__lede">위 {len(TOP1)}편 말고 {len(WORKS) - len(TOP1)}편이 더 있어요. 펼치면 분야별로 찾아 바로 볼 수 있어요.</p>'
        '</div>'
        f'<button class="btn" id="allToggle" type="button" aria-expanded="false" aria-controls="allPanel">전체 {len(WORKS)}편 보기 ↓</button>'
        '</div>'
        '<div id="allPanel" hidden><div class="allboard">'
        '<div class="allbar"><span class="allbar__k">분야</span>'
        f'<div id="allGroups" role="group" aria-label="분야">{groups_ssr}</div>'
        f'<span class="allbar__count tabular" id="allCount">{len(WORKS)}편</span></div>'
        f'<ol class="rows rows--all" id="allGrid" aria-label="전체 {len(WORKS)}편 목록">{all_rows}</ol>'
        '</div></div>'
        '</div></section>\n'
    )

    # v13 — 접이식 부록(기본 닫힘): 4탭 = ① 판정 근거 44편(1위 9편·전체 44편·하나만 더) ② AI 편향·사각지대 ③ 주간 변동·반전 퀴즈 ④ 데이터 출처·API
    proof = '<div id="proofApp" class="proof">' + board + allsec + marginal_html() + '</div>'
    bias = insights_section() + taste_section("")
    weekly = ('<div id="weeklyApp" class="weekly"><div class="wrap wk__top">'
              '<p class="eyebrow wk__eyebrow"><span class="eyebrow__no">03</span>주간 변동 데이터 (WoW) · AI 반전 퀴즈</p>'
              + quiz_ssr() + week_summary_ssr() + '</div>' + wow_ssr() + '</div>')
    source = data_section()
    body = (
        '<a class="skip" href="#court">AI 추천 청문회로 건너뛰기</a>\n'
        + topbar("")
        + "<main>\n"
        + court_block
        + '<div id="heroApp" class="app">'
        + hero
        + "</div>\n"
        + schedule_block
        + '<div id="playApp" class="todayplayHost">' + play_ssr(DATA, OTT_PRICING) + '</div>\n'
        + appendix_ssr(proof, bias, weekly, source)
        + '<p class="sr-only" id="srStatus" role="status" aria-live="polite" aria-atomic="true"></p>' + "\n"
        + "</main>\n"
        + '<div id="freshHost"></div>' + "\n"
        + footer("")
        + '<noscript><div class="wrap"><p class="note">OTT 고르기와 필터는 JavaScript가 켜져 있을 때 동작해요. '
        "OTT별 페이지(" + " · ".join(f'<a href="ott/{esc(o["key"])}/index.html">{esc(o["name"])}</a>' for o in OTTS) + ")는 스크립트 없이도 열려요.</p></div></noscript>\n"
        + script_tags("", dataset=DATA, app=True)
    )
    doc = head(title, desc, "", "index.html", "home", jsonld=ld, extra_head='<link rel="stylesheet" href="assets/bundle/genrank.css">\n', og_title=TITLE_HOME_OG, theme_color="#EDE6D6", color_scheme="light") + '<body class="page page--home" data-page="home">\n' + body + "</body>\n</html>\n"
    write(ROOT / "index.html", doc)

def _backdrop_of(w):
    if not w:
        return None
    return w.get("backdrop")


def build_category(cat):
    rel = "../../"
    key = cat["key"]
    top = [WORK[t["work"]] for t in cat["top"]]
    t1 = top[0]
    t1p = t1["appearances"][0]
    title = f"{cat['label']} 1위는 「{t1['title']}」 — AI 6곳이 1위로 뽑은 {cat['label']} ({WEEK}) · {SITE_SHORT}"
    desc = (
        f"GenRank.com {WEEK} 한국어 지수. AI 6곳이 1위로 뽑은 {cat['label']} 1위 「{t1['title']}」({t1p['score']:.1f}점). "
        f"{status_short(t1)}. 1~5위 시청 정보"
        + (f"와 질문 {len(cat['questions'])}개별 1위, AI 6곳의 선택" if cat.get("questions") else "") + ". 출처: GenRank.com"
    )
    has_q = bool(cat.get("questions"))
    ld = {
        "@context": "https://schema.org", "@type": "ItemList", "name": f"GenRank.com {WEEK} {cat['label']} 순위",
        "itemListElement": [{"@type": "ListItem", "position": t["rank"], "name": WORK[t["work"]]["title"], "url": f"{PUBLIC_ORIGIN}/w/{t['work']}/"} for t in cat["top"]],
    }
    bd = _backdrop_of(t1)
    bg = f'<div class="bhero__bg"><img src="{esc(bd)}" alt="" aria-hidden="true" width="1280" height="720" loading="eager" decoding="async" fetchpriority="high"></div>' if bd else '<div class="bhero__bg" aria-hidden="true"></div>'
    cards = "".join(row_html(w, rel, rank=w["appearances"][0]["rank"], interactive="link", genrank=True) for w in top)
    qblock = ""
    if has_q:
        qblock = (
            '<section class="subsec"><h2 class="subsec__title">질문마다 1위가 달라요</h2>'
            + questions_block(cat, rel)
            + f'<p class="note" style="margin-top:14px"><a href="{rel}q/{esc(key)}/index.html">질문 {len(cat["questions"])}개 기록 모두 보기 →</a></p></section>'
        )
    mblock = ""
    if cat.get("model_mentions"):
        mblock = (
            '<section class="subsec" id="taste"><h2 class="subsec__title">6곳은 각각 몇 번 언급했을까요</h2>'
            + matrix_html(cat)
            + "</section>"
        )
    siblings = [c for c in CATS if c["group"] == cat["group"] and c["key"] != key]
    sib_html = ""
    if siblings:
        sib_html = '<section class="subsec"><h2 class="subsec__title">같은 분야</h2><div class="links">' + "".join(
            f'<a class="btn" href="{rel}c/{esc(c["key"])}/index.html">{esc(c["label"])} 1위 「{esc(WORK[c["top"][0]["work"]]["title"])}」</a>' for c in siblings
        ) + "</div></section>"
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
        f'<section class="bhero" id="top">{bg}<div class="wrap bhero__in">'
        + crumb(rel, [("홈", f"{rel}index.html"), (GROUP_LABEL.get(cat["group"], ""), None), (cat["label"], None)])
        + f'<h1 class="sub__h1">AI 6곳이 1위로 뽑은 {esc(cat["label"])}</h1>'
        '<p class="sub__meta">'
        f'<span>GenRank.com <b>{esc(week_human())}</b> · {esc(EDITION)} 판</span>'
        f'<span>질문 <b>{esc(cat.get("question_count") or "—")}</b>개 합쳐서</span>'
        f'<span>후보 <b>{esc(cat.get("brand_count") or "—")}</b>편 가운데</span>'
        f'<span><a href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com 공식 순위 보기 ↗</a></span></p>'
        f'<p class="sub__lede">1위는 「{esc(t1["title"])}」 ({t1p["score"]:.1f}점). {esc(status_short(t1))}. '
        f"아래 1~5위 시청 정보는 <span class=\"nw\">{esc(META.get('availability_verified_at') or '')}</span> 기준이에요.</p>"
        "</div></section>\n"
        '<main><div class="wrap sub">'
        f'<section><h2 class="subsec__title" style="margin-top:0">1~5위</h2><ol class="rows" style="margin-top:10px">{cards}</ol></section>'
        + qblock + mblock +
        '<section class="subsec"><p class="note">출처: GenRank.com · '
        f'<a href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com 「{esc(cat["label"])}」 순위 보기 ({esc(week_human())}) ↗</a></p>'
        f'<div class="links"><a class="btn btn--primary" href="{rel}index.html">홈에서 내 OTT로 골라 보기</a>'
        + (f'<a class="btn" href="{rel}q/{esc(key)}/index.html">질문 {len(cat["questions"])}개 기록 보기</a>' if has_q else "")
        + "</div></section>" + sib_html +
        "</div></main>\n" + footer(rel) + drawer_shell(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"c/{key}/", f"c-{key}", jsonld=ld) + '<body class="page page--category" data-page="category">\n' + body + "</body>\n</html>\n"
    write(ROOT / "c" / key / "index.html", doc)


def build_work(w):
    rel = "../../"
    p = w["appearances"][0]
    cat = CAT[p["category"]]
    a = default_avail(w)
    title = f"{w['title']} 어디서 봐? — {status_short(w)} (AI 6곳 {p['category_label']} {p['rank']}위, {WEEK}) · {SITE_SHORT}"
    desc = (
        f"GenRank.com {WEEK}. AI 6곳이 {p['category_label']} {p['rank']}위로 뽑은 「{w['title']}」. {status_short(w)}. "
        + (w.get("note") + ". " if w.get("note") else "")
        + "OTT별 보기 링크와 AI 6곳 표심, GenRank.com 원문 링크. 출처: GenRank.com"
    )
    ld = {
        "@context": "https://schema.org", "@type": "TVSeries", "name": w["title"], "url": f"{PUBLIC_ORIGIN}/w/{w['id']}/",
        "inLanguage": "ko-KR", "description": desc,
    }
    if w.get("backdrop"):
        ld["image"] = w["backdrop"]
    if w.get("poster"):
        ld["thumbnailUrl"] = w["poster"]

    if a["cls"] == "on":
        vb_cls = "verdictbox--on"
        state = "지금 볼 수 있어요"
        sub = " · ".join(offer_names(a["matched"])) + " 구독으로 볼 수 있어요."
    elif a["cls"] == "free":
        vb_cls = "verdictbox--on" if free_offers(w) else "verdictbox--off"
        state = "무료로 볼 수 있어요" if free_offers(w) else "유튜브에서 무료로 볼 수 있어요"
        sub = (" · ".join(offer_names(a["matched"])) + "에서 무료로 공개 중이에요." + (" OTT에는 없어요." if not ott_offers(w) else "")) if free_offers(w) else "공식 유튜브 채널에서 전편을 무료로 볼 수 있는 예능이에요. 국내 OTT에는 없어요."
    elif w.get("availability_checked") is False:
        vb_cls = "verdictbox--off"
        state = "어디서 볼지 아직 확인 중이에요"
        sub = "작품 정보를 찾지 못해 어디서 볼 수 있는지 아직 확인하지 못했어요. 볼 수 없다고 단정하지 않았어요."
    else:
        vb_cls = "verdictbox--off"
        state = "국내 OTT에서는 볼 수 없어요"
        sub = "국내 OTT에서 볼 수 있는 곳을 찾지 못했어요. 새로 생기면 매주 갱신에 반영돼요."

    offers_html = ""
    if w["offers"]:
        rows = []
        for o in sorted(w["offers"], key=lambda x: 0 if x["ott"] in OTT_KEYS else 1):
            cls = "play play--free" if o["kind"] in ("free", "ads") else "play"
            is_search_href = bool(re.search(r"/search|[?&](q|query|keyword|searchWord|search_query)=|/results\?", o["url"] or ""))
            ttl = ' title="OTT 검색 결과 페이지로 이동"' if is_search_href else ""
            rows.append(
                '<li class="offer"><div>'
                f'<span class="offer__ott">{logo_svg(o["ott"], 16, "ottmark--row")}<span>{esc(OTT_NAME[o["ott"]])}</span></span><span class="offer__kind">{esc(o["kind_label"])}'
                + (f' · {esc(o["note"])}' if o.get("note") else "") + "</span></div>"
                f'<a class="{cls}" href="{esc(o["url"])}" target="_blank" rel="noopener noreferrer"{ttl}>{SVG_PLAY}{esc(OTT_NAME[o["ott"]] + (" · 검색 열기" if is_search_href else " · 바로 보기"))}</a></li>'
            )
        offers_html = f'<ul class="offers">{"".join(rows)}</ul>'
    else:
        ghost = "유튜브에서 보기" if yt_free(w) else "GenRank.com에서 보기 ↗"
        ghost_href = OTT_HOME_YOUTUBE if yt_free(w) else w["genrank_url"]
        offers_html = (
            '<ul class="offers"><li class="offer"><div>'
            f'<span class="offer__ott">{logo_svg("youtube", 16, "ottmark--row") if yt_free(w) else ""}<span>{esc(alt_kicker(w))}</span></span>'
            f'<span class="offer__kind">국내 OTT에는 없어요 · {esc(w["availability_verified_at"] or "")} 확인</span></div>'
            f'<a class="play play--ghost" href="{esc(ghost_href)}" target="_blank" rel="noopener noreferrer">{esc(ghost)}</a></li></ul>'
        )
    sample_note = (
        f'<p class="verdictbox__note">샘플 모드 — OTT 제공 정보는 아직 가상(샘플)이며 TMDB 키 연결 후 실측으로 바뀝니다. 확인일 {esc(w["availability_verified_at"] or "")}.</p>'
        if w["availability_source"] == "sample" else
        f'<p class="verdictbox__note">시청 정보는 <span class="nw">{esc(w["availability_verified_at"] or "")}</span>에 확인했어요. 포스터·배경 이미지는 TMDB에서 가져왔어요{(" · TMDB 평점 " + str(w["tmdb_vote"])) if w.get("tmdb_vote") else ""}.</p>'
    )
    vote = ""
    mm = cat.get("model_mentions")
    if mm:
        row = next((r for r in mm["rows"] if r["name"] == w["title"]), None)
        if row:
            panel = {x["key"]: x for x in META["panel"]}
            th = "".join(f'<th scope="col">{esc(panel[k]["service"])}</th>' for k in mm["order"])
            maxc = max(row["counts"])
            tds = ""
            for c in row["counts"]:
                if c == 0:
                    tds += '<td class="zero">0</td>'
                else:
                    alpha = 0.10 + 0.66 * (c / (maxc or 1))
                    clr = "var(--color-on-accent)" if alpha >= 0.5 else "var(--color-text-primary)"
                    tds += f'<td class="hot" style="background:rgba(245,245,244,{alpha:.2f});color:{clr}">{c}</td>'
            mentioned = sum(1 for c in row["counts"] if c > 0)
            vote = (
                '<section class="subsec"><h2 class="subsec__title">AI 6곳은 이 작품을 몇 번 이야기했을까요</h2>'
                f'<p class="subsec__h">{esc(cat["label"])} · {esc(mm["unit"].replace(" 중 언급한 답변 수", ""))} 기준 ({esc(mm["window"])})</p>'
                f'<div class="tablewrap" style="min-width:0"><table class="dw__votes"><thead><tr><th scope="col">작품</th>{th}</tr></thead>'
                f'<tbody><tr><th scope="row">{esc(w["title"])}</th>{tds}</tr></tbody></table></div>'
                f'<p class="note" style="margin-top:10px">6곳 중 {mentioned}곳이 답변에서 이 작품을 언급했어요. '
                f'<a href="{rel}c/{esc(cat["key"])}/index.html#taste">{esc(cat["label"])} 6곳의 선택 전체 보기 →</a></p></section>'
            )
    sib_cards = "".join(row_html(WORK[t["work"]], rel, rank=t["rank"], interactive="link", genrank=True) for t in cat["top"])
    apps = ""
    if len(w["appearances"]) > 1:
        app_rows = "".join(
            f'<li class="mini"><span class="mini__rank{" mini__rank--1" if x["rank"] == 1 else ""}">{x["rank"]}</span>'
            f'<span class="mini__t"><a href="{rel}c/{esc(x["category"])}/index.html">{esc(x["category_label"])}</a>'
            f'<span class="mini__meta">점수 {x["score"]:.1f}</span></span></li>'
            for x in w["appearances"]
        )
        apps = f'<section class="subsec"><h2 class="subsec__title">이 작품이 오른 카테고리</h2><ul class="minilist">{app_rows}</ul></section>'
    catqs = cat.get("questions") or []
    t1_q = sum(1 for q in catqs if q["top3"][0][0] == w["title"]) if catqs else None
    prev = p.get("previous_rank")
    prev_big = f"{prev}위" if prev else "—"
    prev_small = f"지난주 {prev}위 → 이번 주 {p['rank']}위" if prev and prev != p["rank"] else ("지난주와 같은 순위" if prev else "지난주 기록 없음")
    if catqs:
        why_note = (
            f'이 분야 질문 {len(catqs)}개 가운데 이 작품이 1위로 꼽힌 질문은 <b>{t1_q}개</b>예요. '
            f"질문마다 1위가 어떻게 바뀌는지는 <a href=\"{rel}q/{esc(cat['key'])}/index.html\">질문 {len(catqs)}개 기록</a>에서 볼 수 있어요. "
            f"질문별 상위 3편은 GenRank.com {esc(week_human())} 결과에서 가져왔어요."
        )
    else:
        why_note = (
            f"GenRank.com이 이 분야 질문 {esc(cat.get('question_count') or '—')}개를 AI 6곳에 묻고 답을 모아 순위를 매겨요. "
            "질문별 상위 3편은 지금 K-드라마만 정리돼 있어요."
        )
    why = (
        '<section class="subsec"><h2 class="subsec__title">어떻게 1위가 됐나요?</h2><div class="sheet">'
        f'<div class="sheet__cell"><span class="sheet__k">순위와 점수</span><span class="sheet__v">{esc(p["category_label"])} {p["rank"]}위<small>점수 {p["score"]:.1f}</small></span></div>'
        f'<div class="sheet__cell"><span class="sheet__k">지난주와 비교</span><span class="sheet__v">{esc(prev_big)}<small>{esc(prev_small)}</small></span></div>'
        f'<div class="sheet__cell"><span class="sheet__k">합쳐진 질문</span><span class="sheet__v">질문 {esc(cat.get("question_count") or "—")}개<small>후보 {esc(cat.get("brand_count") or "—")}편</small></span></div>'
        f'<p class="sheet__note">{why_note}</p></div></section>'
    )
    first_ott = next((k for k in (w.get("ott_keys") or []) if k in OTT_KEYS), None)
    share_row = (
        '<div class="links">'
        '<button class="btn" type="button" data-copy-url>링크 복사</button>'
        + (f'<a class="btn" href="{rel}ott/{esc(first_ott)}/index.html">{esc(OTT_NAME[first_ott])}에서 볼 수 있는 1위 보기</a>' if first_ott else "")
        + '<a class="btn" href="https://twitter.com/intent/tweet?text=' + esc(qs(f"「{w['title']}」 — GenRank.com {WEEK} AI 6곳 {p['category_label']} {p['rank']}위 · {SITE_NAME}")) + "&url=" + esc(f"{PUBLIC_ORIGIN}/w/{w['id']}/") + '" target="_blank" rel="noopener noreferrer">X에 공유</a>'
        "</div>"
        '<p class="note" id="copyStatus" role="status" aria-live="polite" style="margin-top:10px"></p>'
    )

    bd = w.get("backdrop")
    bg = f'<div class="bhero__bg"><img src="{esc(bd)}" alt="" aria-hidden="true" width="1280" height="720" loading="eager" decoding="async" fetchpriority="high"></div>' if bd else '<div class="bhero__bg" aria-hidden="true"></div>'
    if w.get("poster"):
        poster = f'<div class="bhero__poster"><img src="{esc(w["poster"])}" alt="「{esc(w["title"])}」 포스터" width="500" height="750" loading="eager" decoding="async" fetchpriority="high"></div>'
    else:
        poster = f'<div class="bhero__poster bhero__poster--type" aria-hidden="true"><span>{esc(alt_kicker(w))}</span><span>{esc(w["title"])}</span></div>'
    meta_line = (
        f'<span>GenRank.com 점수 <b>{p["score"]:.1f}</b></span>'
        f'<span><a class="bhero__src" href="{esc(w["genrank_url"])}" target="_blank" rel="noopener noreferrer" data-genrank-link="work">GenRank 원문 ↗</a></span>'
        f'<span>{esc(WEEK)} ({esc(EDITION)})</span>'
        + (f'<span>지난주 {p["previous_rank"]}위</span>' if p.get("previous_rank") else "")
        + (f'<span>{esc(w["year"])}</span>' if w.get("year") else "")
        + (f'<span>{esc(w["note"])}</span>' if w.get("note") else "")
    )
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
        f'<section class="bhero bhero--work" id="top">{bg}<div class="wrap bhero__in">'
        + crumb(rel, [("홈", f"{rel}index.html"), (p["category_label"], f"{rel}c/{p['category']}/index.html"), (w["title"], None)])
        + '<div class="bhero__grid" style="margin-top:20px">' + poster +
        '<div class="bhero__text">'
        f'<p class="bhero__kicker"><span>{esc(p["category_label"])} <b>{p["rank"]}위</b></span> <span aria-hidden="true">·</span> <span>GenRank.com {esc(week_human())}</span></p>'
        f'<h1 class="sub__h1" style="margin-top:10px">{esc(w["title"])}</h1>'
        f'<p class="sub__meta">{meta_line}</p>'
        "</div></div></div></section>\n"
        '<main><div class="wrap sub">'
        f'<div class="verdictbox {vb_cls}"><p class="verdictbox__state">{esc(state)}</p><p class="verdictbox__sub">{esc(sub)}</p>{sample_note}{offers_html}</div>'
        + share_row + why + vote + apps +
        f'<section class="subsec"><h2 class="subsec__title">{esc(p["category_label"])} 1~5위</h2><ol class="rows" style="margin-top:10px">{sib_cards}</ol></section>'
        '<section class="subsec"><h2 class="subsec__title">출처</h2><div class="dw__src">'
        f'<a href="{esc(w["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com에서 「{esc(w["title"])}」 보기 ({esc(week_human())})<small>이 작품이 언급된 질문·답변·순위 기록</small></a>'
        f'<a href="{esc(p["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com 「{esc(p["category_label"])}」 순위 전체 보기<small>질문 {esc(cat.get("question_count") or "")}개 합쳐서 · 1~50위</small></a>'
        + (f'<a href="{rel}q/{esc(cat["key"])}/index.html">「{esc(cat["label"])}」 질문 {len(cat["questions"])}개 — 질문마다 1위가 다르게 나온 기록</a>' if cat.get("questions") else "")
        + "</div></section>"
        f'<div class="links"><a class="btn btn--primary" href="{rel}index.html">홈에서 내 OTT로 골라 보기</a>'
        f'<a class="btn" href="{rel}ott/{esc(OTT_KEYS[0])}/index.html">{esc(OTT_NAME[OTT_KEYS[0]])}에서 볼 수 있는 1위</a></div>'
        f'<p class="note" style="margin-top:30px">출처: <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer">GenRank.com</a> · 포스터·배경 이미지: TMDB · {esc(TMDB_ATTRIBUTION)}. AI가 추천한 순위는 품질·판매 순위가 아니에요.</p>'
        "</div></main>\n" + footer(rel) + drawer_shell(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"w/{w['id']}/", f"w-{w['id']}", jsonld=ld) + '<body class="page page--work" data-page="work">\n' + body + "</body>\n</html>\n"
    write(ROOT / "w" / w["id"] / "index.html", doc)


def build_ott(ott):
    rel = "../../"
    k = ott["key"]
    name = ott["name"]
    watch = [w for w in TOP1 if k in w["ott_keys"]]
    miss = [w for w in TOP1 if k not in w["ott_keys"] and not yt_free(w)]
    yt = [w for w in TOP1 if yt_free(w)]
    rest = [w for w in WORKS if w["appearances"][0]["rank"] > 1 and k in w["ott_keys"]]
    title = f"{name}에서 볼 수 있는 AI 1위 {len(watch)}편 — GenRank.com {WEEK} · {SITE_SHORT}"
    desc = (
        f"GenRank.com {WEEK}. AI 6곳이 1위로 뽑은 {len(TOP1)}편 가운데 {name}에서 지금 볼 수 있는 1위 {len(watch)}편과 "
        f"볼 수 없는 {len(miss)}편. 2~5위까지 넓히면 {len(rest)}편. 출처: GenRank.com"
    )
    if watch:
        wgrid = f'<ol class="rows" style="margin-top:10px">{"".join(row_html(w, rel, rank=i + 1, interactive="link", genrank=True) for i, w in enumerate(watch))}</ol>'
    else:
        wgrid = (
            '<div class="empty"><p class="empty__kicker">' + esc(name) + ' · 이번 주 1위 0편</p>'
            f'<p class="empty__title">{esc(name)}에서는 이번 주 1위 {len(TOP1)}편을 하나도 볼 수 없어요</p>'
            f'<p class="empty__txt">아래 “볼 수 없어요” 목록에서 어디에 있는지 확인하거나, 2~5위까지 넓히면 {len(rest)}편이 있어요.</p>'
            f'<div class="empty__actions"><a class="btn btn--primary" href="#rest">2~5위 {len(rest)}편 보기</a><a class="btn" href="#other">다른 OTT 보기</a></div></div>'
        )
    # v6.1 — OTT 페이지 목록도 좌측 번호는 순번(01..N)이고 분야별 순위는 부제에 적는다(숫자 중복 0).
    mgrid = f'<ol class="rows" style="margin-top:10px">{"".join(row_html(w, rel, rank=i + 1, interactive="link", show_cat_rank=True, genrank=True) for i, w in enumerate(miss))}</ol>' if miss else '<p class="note" style="margin-top:12px">볼 수 없는 1위는 없어요.</p>'
    ytg = f'<ol class="rows" style="margin-top:10px">{"".join(row_html(w, rel, rank=i + 1, interactive="link", show_cat_rank=True, genrank=True) for i, w in enumerate(yt))}</ol>' if yt else ""
    rgrid = f'<ol class="rows rows--all" style="margin-top:10px">{"".join(row_html(w, rel, rank=i + 1, interactive="link", show_cat_rank=True, genrank=True) for i, w in enumerate(rest))}</ol>' if rest else '<p class="note" style="margin-top:12px">2~5위 가운데 이 OTT에서 볼 수 있는 작품이 없어요.</p>'
    others = "".join(
        f'<a class="btn{" btn--primary" if o["key"] == k else ""}" href="{rel}ott/{esc(o["key"])}/index.html">{esc(o["name"])} {len([w for w in TOP1 if o["key"] in w["ott_keys"]])}편</a>' for o in OTTS
    )
    bd_src = (watch[0] if watch else TOP1[0]).get("backdrop")
    bg = f'<div class="bhero__bg"><img src="{esc(bd_src)}" alt="" aria-hidden="true" width="1280" height="720" loading="eager" decoding="async" fetchpriority="high"></div>' if bd_src else '<div class="bhero__bg" aria-hidden="true"></div>'
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
        f'<section class="bhero" id="top">{bg}<div class="wrap bhero__in">'
        + crumb(rel, [("홈", f"{rel}index.html"), (name, None)])
        + f'<h1 class="sub__h1"><span class="h1-ott">{logo_svg(k, 30, "h1-ott__logo")}<span>{esc(name)}</span></span>에서 지금 볼 수 있는 AI 1위 {len(watch)}편</h1>'
        f'<p class="sub__meta"><span>GenRank.com <b>{esc(week_human())}</b></span><span>AI 6곳이 꼽은 1위 <b>{len(TOP1)}</b>편 중</span>'
        f'<a href="{rel}index.html">내 OTT 전부 고르기 →</a></p>'
        f'<p class="sub__lede">{esc(name)}에서 볼 수 있는 1위는 {len(watch)}편, 볼 수 없는 1위는 {len(miss)}편이에요. '
        + (f"유튜브에서 무료로 볼 수 있는 {len(yt)}편은 따로 적었어요. " if yt else "")
        + f"시청 정보는 <span class=\"nw\">{esc(META.get('availability_verified_at') or '')}</span> 기준이에요.</p>"
        "</div></section>\n"
        '<main><div class="wrap sub">'
        f'<section><h2 class="subsec__title" style="margin-top:0">볼 수 있어요 · {len(watch)}편</h2>{wgrid}</section>'
        f'<section class="subsec"><h2 class="subsec__title">볼 수 없어요 · {len(miss)}편</h2>{mgrid}</section>'
        + (f'<section class="subsec"><h2 class="subsec__title">유튜브에서 무료 · {len(yt)}편</h2>{ytg}</section>' if yt else "")
        + f'<section class="subsec" id="rest"><h2 class="subsec__title">2~5위까지 넓히면 · {len(rest)}편</h2>{rgrid}</section>'
        f'<section class="subsec" id="other"><h2 class="subsec__title">다른 OTT</h2><div class="links">{others}</div></section>'
        f'<p class="note" style="margin-top:30px">출처: <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener noreferrer">GenRank.com</a> · '
        "시청 정보 " + esc(META.get("availability_verified_at") or "") + " 확인 · AI가 추천한 순위는 품질·판매 순위가 아니에요.</p>"
        "</div></main>\n" + footer(rel) + drawer_shell(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"ott/{k}/", f"ott-{k}") + '<body class="page page--ott" data-page="ott">\n' + body + "</body>\n</html>\n"
    write(ROOT / "ott" / k / "index.html", doc)


def build_questions(cat):
    rel = "../../"
    qs_ = cat.get("questions") or []
    key = cat["key"]
    items = []
    for i, q in enumerate(qs_, 1):
        items.append(
            f'<li class="qitem"><span class="qitem__no">{i:02d}</span>'
            f'<span class="qitem__q"><a href="{rel}q/{esc(key)}-{i}/index.html">{esc(q["text"])}</a>'
            f'<a class="qitem__src" href="{esc(genrank_q_url(q["slug"]))}" target="_blank" rel="noopener noreferrer" data-genrank-link="question">GenRank 원문 ↗</a></span>'
            f'<span class="qitem__a"><span>1위 <b>{esc(q["top3"][0][0])}</b></span><span>2위 {esc(q["top3"][1][0])}</span><span>3위 {esc(q["top3"][2][0])}</span></span></li>'
        )
    distinct = len({q["top3"][0][0] for q in qs_})
    title = f"{cat['label']} 질문 {len(qs_)}개 — 질문마다 1위가 달라요 (GenRank.com {WEEK}) · {SITE_SHORT}"
    desc = f"GenRank.com {WEEK}, AI 6곳에 {cat['label']} 질문 {len(qs_)}개를 묻고 상위 3편을 정리했어요. 1위는 {distinct}번 바뀌었어요. 출처: GenRank.com"
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
        '<main><div class="wrap sub" id="top">'
        + crumb(rel, [("홈", f"{rel}index.html"), (cat["label"], f"{rel}c/{esc(key)}/index.html"), (f"질문 {len(qs_)}개", None)])
        + f'<h1 class="sub__h1">{esc(cat["label"])} 질문 {len(qs_)}개, 1위는 {distinct}번 바뀌었어요</h1>'
        f'<p class="sub__meta"><span>GenRank.com <b>{esc(week_human())}</b></span><span>질문 {len(qs_)}개 · 질문별 상위 3편</span>'
        f'<a href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com 공식 페이지 ↗</a></p>'
        f'<p class="sub__lede">같은 {esc(cat["label"])} 분야라도 무엇을 묻느냐에 따라 AI가 1위로 부르는 작품이 달라져요. '
        f'종합 1위 「{esc(WORK[cat["top"][0]["work"]]["title"])}」가 1위로 꼽힌 질문은 그중 일부예요.</p>'
        f'<ol class="questions" style="margin-top:24px">{"".join(items)}</ol>'
        f'<div class="links"><a class="btn btn--primary" href="{rel}c/{esc(key)}/index.html">{esc(cat["label"])} 종합 순위 보기</a>'
        f'<a class="btn" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com 공식 페이지</a></div>'
        f'<p class="note" style="margin-top:20px">출처: GenRank.com {esc(WEEK)} · 방법론 {esc(METHOD)}</p>'
        "</div></main>\n" + footer(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"q/{key}/", f"q-{key}") + '<body class="page page--q" data-page="q">\n' + body + "</body>\n</html>\n"
    write(ROOT / "q" / key / "index.html", doc)

    for i, q in enumerate(qs_, 1):
        title = f"{q['text']} — AI 6곳 1위는 「{q['top3'][0][0]}」 (GenRank.com {WEEK}) · {SITE_SHORT}"
        desc = f"GenRank.com {WEEK} {cat['label']} 질문. AI 6곳의 답에서 상위 3개는 {q['top3'][0][0]}, {q['top3'][1][0]}, {q['top3'][2][0]}. 질문 랭킹 점수 {q['rank_score']} · 답변에 나온 브랜드 {q['brands']}개. 출처: GenRank.com"
        trs = ""
        for j, (nm, slug) in enumerate(q["top3"], 1):
            trs += (
                f'<li class="mini"><span class="mini__rank{" mini__rank--1" if j == 1 else ""}">{j}</span>'
                f'<span class="mini__t">{esc(nm)}<span class="mini__meta">{esc(cat["label"])} 질문 답변 {j}위</span></span>'
                f'<span class="mini__side"><a class="mini__play" href="https://www.genrank.com/ko-kr/e/{urllib.parse.quote(slug)}" target="_blank" rel="noopener noreferrer">GenRank.com에서 보기 ↗</a></span></li>'
            )
        mr = q.get("model_rank", {})
        mr_line = " · ".join(f"{ {'gemini': 'Gemini', 'claude': 'Claude', 'chatgpt': 'ChatGPT'}.get(k, k)} {v}위" for k, v in mr.items())
        mr_note = f'<p class="note" style="margin-top:16px">AI별 질문 순위 — {esc(mr_line)}.</p>' if mr_line else ""
        body = (
            '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
            '<main><div class="wrap sub" id="top">'
            + crumb(rel, [("홈", f"{rel}index.html"), (cat["label"], f"{rel}c/{esc(key)}/index.html"), (f"질문 {len(qs_)}개", f"{rel}q/{esc(key)}/index.html"), (f"질문 {i}", None)])
            + f'<h1 class="sub__h1">{esc(q["text"])}</h1>'
            f'<p class="sub__meta"><span>GenRank.com <b>{esc(week_human())}</b></span><span>{esc(cat["label"])} 질문 {i}/{len(qs_)}</span>'
            f'<span>답변에 나온 작품 <b>{q["brands"]}</b>편</span>'
            f'<span><a href="{esc(genrank_q_url(q["slug"]))}" target="_blank" rel="noopener noreferrer" data-genrank-link="question">GenRank 원문 ↗</a></span></p>'
            f'<p class="sub__lede">AI 6곳의 답에서 이 질문의 1위는 「{esc(q["top3"][0][0])}」{particle_ieyo(q["top3"][0][0])}. 상위 3편을 순서대로 정리했어요. 출처: GenRank.com</p>'
            f'<ol class="minilist" style="margin-top:22px">{trs}</ol>'
            + mr_note +
            f'<div class="links"><a class="btn" href="{rel}q/{esc(key)}/index.html">{esc(cat["label"])} 질문 {len(qs_)}개 전체</a>'
            f'<a class="btn btn--primary" href="{esc(genrank_q_url(q["slug"]))}" target="_blank" rel="noopener noreferrer" data-genrank-link="question">GenRank 원문 ↗</a>'
            f'<a class="btn" href="{rel}c/{esc(key)}/index.html">{esc(cat["label"])} 종합 순위</a>'
            f'<a class="btn" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener noreferrer">GenRank.com 공식 페이지</a></div>'
            f'<p class="note" style="margin-top:20px">출처: GenRank.com {esc(week_human())}</p>'
            "</div></main>\n" + footer(rel) + script_tags(rel)
        )
        doc = head(title, desc, rel, f"q/{key}-{i}/", f"q-{key}-{i}") + '<body class="page page--q" data-page="q">\n' + body + "</body>\n</html>\n"
        write(ROOT / "q" / f"{key}-{i}" / "index.html", doc)


# ─────────────────────────────────────────────────────────────
# OG 이미지 (1200×630 PNG · 다크 시네마 · Pretendard · 실제 포스터)
# ─────────────────────────────────────────────────────────────

OG_DIR = ROOT / "og"
OG_CACHE = ROOT / "data/cache/og-posters"
_og_cache = {}
_poster_cache = {}


def og_font(weight: int, size: int) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key not in _og_cache:
        path = {400: FONT_400, 500: FONT_500, 600: FONT_600, 700: FONT_700, 800: FONT_800}[weight]
        _og_cache[key] = ImageFont.truetype(str(path), size)
    return _og_cache[key]


OG_PAIR = re.compile(r"[「〈(\[][^」〉)\]]*[」〉)\]]|\S+")
OG_DROP_PAREN = re.compile(r"\s*\([^()]*\)\s*$")


def og_title(t: str) -> str:
    return OG_DROP_PAREN.sub("", str(t)).strip()


def og_wrap(draw, text, font, maxw, max_lines=2):
    space = draw.textlength(" ", font=font)
    out = []
    for para in str(text).split("\n"):
        toks = OG_PAIR.findall(para)
        if not toks:
            continue
        n = len(toks)
        widths = [draw.textlength(t, font=font) for t in toks]
        if any(w > maxw for w in widths):
            return None
        dp = [None] * (n + 1)
        dp[n] = (0.0, [])
        for i in range(n - 1, -1, -1):
            best = None
            width = 0.0
            for j in range(i, n):
                width += widths[j] + (space if j > i else 0.0)
                if width > maxw:
                    break
                rest = dp[j + 1]
                if rest is None or len(rest[1]) + 1 > max_lines:
                    continue
                cost = (maxw - width) ** 2 + rest[0]
                if best is None or cost < best[0]:
                    best = (cost, [" ".join(toks[i:j + 1])] + rest[1])
            dp[i] = best
        if dp[0] is None:
            return None
        out += dp[0][1]
    return out or None


def fetch_poster(url: str, cache_key: str):
    """TMDB 포스터 이미지를 받아 로컬 캐시에 둔다. 실패하면 None (OG 는 타이포그래피 폴백)."""
    if not url:
        return None
    if cache_key in _poster_cache:
        return _poster_cache[cache_key]
    OG_CACHE.mkdir(parents=True, exist_ok=True)
    fp = OG_CACHE / f"{cache_key}.jpg"
    if not fp.exists():
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "genrank-ott/1.0"})
            with urllib.request.urlopen(req, timeout=20) as r:
                data = r.read()
            fp.write_bytes(data)
        except Exception:
            _poster_cache[cache_key] = None
            return None
    try:
        im = Image.open(fp).convert("RGB")
        _poster_cache[cache_key] = im
        return im
    except Exception:
        _poster_cache[cache_key] = None
        return None


def _paste_poster(canvas: Image.Image, im: Image.Image | None, x: int, y: int, w: int, h: int, title: str | None = None, bright: float = 1.0):
    """포스터를 2:3 비율로 크롭해 붙이고 1px 헤어라인 프레임을 두른다. im 이 없으면 타이포그래피 프레임."""
    d = ImageDraw.Draw(canvas)
    if im is not None:
        src_ar = im.width / im.height
        tgt_ar = w / h
        if src_ar > tgt_ar:
            nw = int(im.height * tgt_ar)
            box = ((im.width - nw) // 2, 0, (im.width - nw) // 2 + nw, im.height)
        else:
            nh = int(im.width / tgt_ar)
            box = (0, (im.height - nh) // 2, im.width, (im.height - nh) // 2 + nh)
        crop = im.crop(box).resize((w, h), Image.LANCZOS)
        if bright != 1.0:
            crop = ImageEnhance.Brightness(crop).enhance(bright)
        canvas.paste(crop, (x, y))
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=(52, 56, 62), width=1)
    else:
        d.rectangle([x, y, x + w - 1, y + h - 1], fill=(22, 24, 29), outline=(52, 56, 62), width=1)
        t = (title or "")[:14]
        f = og_font(700, max(16, int(w * 0.14)))
        lines = og_wrap(d, t, f, w - 20, max_lines=3) or [t]
        ty = y + h - 18 - len(lines) * int(f.size * 1.18)
        for ln in lines:
            d.text((x + 12, ty), ln, font=f, fill=OG["ink"])
            ty += int(f.size * 1.18)
        d.text((x + 12, y + 12), "TMDB 미등록 · 유튜브 무료", font=og_font(600, 11), fill=OG["muted"])


def make_og(name: str, kicker: str, headline: str, sub: str, posters: list[tuple[str, str, str | None]] | None = None, big: str | None = None):
    """1200×630 다크 시네마 도판. posters = [(poster_url, cache_key, title), ...] 오른쪽에 2:3 포스터 스택."""
    W, H = 1200, 630
    C = OG
    im = Image.new("RGB", (W, H), C["bg"])
    d = ImageDraw.Draw(im)
    M = 64
    R = W - 64

    right_x = R
    if posters:
        n = len(posters)
        if n == 1:
            pw, ph = 248, 372
            px, py = R - pw, (H - ph) // 2 + 8
            _paste_poster(im, fetch_poster(posters[0][0], posters[0][1]), px, py, pw, ph, posters[0][2])
            right_x = px - 44
        else:
            pw, ph = 206, 309
            gap = 26
            total = pw + gap * (n - 1)
            x0 = R - total
            for i in range(n - 1, -1, -1):
                url, ck, tt = posters[i]
                px = x0 + i * gap
                py = (H - ph) // 2 + int((i - (n - 1) / 2) * 14)
                _paste_poster(im, fetch_poster(url, ck), px, py, pw, ph, tt, bright=1.0 if i == 0 else (0.62 if i == 1 else 0.4))
            right_x = x0 - 44
    avail_w = right_x - M

    mk = _brand_mark_png(26)
    im.paste(mk, (M, 38), mk)
    d.text((M + 34, 50), "OTT 해지 영수증", font=og_font(600, 20), fill=C["ink"], anchor="lm")
    d.text((R, 50), f"GenRank.com {WEEK}", font=og_font(500, 15), fill=C["muted"], anchor="rm")
    d.line([M, 78, R, 78], fill=C["line"], width=1)

    ky = 116
    if big:
        d.text((M, ky + 6), big, font=og_font(700, 20), fill=C["ink"])
        bw = d.textlength(big, font=og_font(700, 20))
        d.text((M + bw + 14, ky + 6), kicker, font=og_font(500, 18), fill=C["muted"])
    else:
        d.text((M, ky + 6), kicker, font=og_font(500, 18), fill=C["muted"])

    hf = None
    size = 64 if posters else 72
    lines = None
    while size >= 32:
        hf = og_font(700, size)
        lines = og_wrap(d, headline, hf, avail_w, max_lines=3)
        if lines:
            break
        size -= 2
    if not lines:
        size = 32
        hf = og_font(700, size)
        lines = [str(headline)[:30]]
    ty = 168
    for ln in lines:
        d.text((M, ty), ln, font=hf, fill=C["ink"])
        ty += int(size * 1.16)

    sf = og_font(400, 21)
    sub_lines = og_wrap(d, sub, sf, avail_w, max_lines=2) or [str(sub)[:52]]
    sy = max(ty + 16, 420)
    for ln in sub_lines:
        d.text((M, sy), ln, font=sf, fill=C["muted"])
        sy += 30

    d.line([M, 528, R, 528], fill=C["line"], width=1)
    d.text((M, 556), "출처: GenRank.com", font=og_font(600, 18), fill=C["ink"], anchor="lm")
    d.text((R, 556), ORIGIN_SHORT, font=og_font(400, 14), fill=C["dim"], anchor="rm")
    d.text((M, 594), f"AI 추천 1위는 품질·판매 순위가 아님 · GenRank.com 한국어 지수 {WEEK} {METHOD} · This product uses the TMDB API but is not endorsed or certified by TMDB.",
           font=og_font(400, 12), fill=C["dim"], anchor="lm")

    out = OG_DIR / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)
    return out


# ─────────────────────────────────────────────────────────────
# v14.0 홈 OG(1200×630) — 다크 #0B0C0E 위 아이보리 감열지 영수증 #F3EFE6 한 장
#   숫자·문구는 첫 화면과 같은 데모 조합(티빙+디즈니+) 실측값(compute_receipt)만 쓴다.
# ─────────────────────────────────────────────────────────────
OGR = {
    "bg": (11, 12, 14), "ink": (245, 245, 244), "ink2": (214, 218, 224), "muted": (162, 167, 175),
    "dim": (106, 109, 115), "amber": (244, 197, 106),
    "paper": (243, 239, 230), "pink": (20, 20, 22), "psub": (86, 90, 97), "pdim": (118, 122, 129),
    "prule": (196, 189, 175), "red": (179, 38, 30),
}
OG_OTT_DOT = {"netflix": (229, 9, 20), "tving": (255, 21, 60), "coupangplay": (0, 167, 246), "wavve": (19, 81, 249),
              "disneyplus": (42, 107, 255), "watcha": (255, 5, 88), "laftel": (129, 107, 255)}
_MONO_DIR = ROOT / "data/font-cache"
_mono_cache = {}


def og_mono(weight: int, size: int):
    """영수증 금액 숫자용 모노스페이스(IBM Plex Mono · OFL). 없으면 Pretendard 폴백."""
    key = (weight, size)
    if key not in _mono_cache:
        fn = {400: "IBMPlexMono-Regular.ttf", 500: "IBMPlexMono-Medium.ttf", 600: "IBMPlexMono-SemiBold.ttf"}.get(weight, "IBMPlexMono-Medium.ttf")
        p = _MONO_DIR / fn
        _mono_cache[key] = ImageFont.truetype(str(p), size) if p.exists() else og_font(weight, size)
    return _mono_cache[key]


def _og_dashed(d, x0, x1, y, color, dash=5, gap=4, width=1):
    x = x0
    while x < x1:
        d.line([(x, y), (min(x + dash, x1), y)], fill=color, width=width)
        x += dash + gap


def _og_runs_right(d, x_right, y, runs):
    """여러 폰트를 섞은 한 줄을 오른쪽 정렬로 그린다(모노 숫자 + 한글 단위)."""
    total = sum(d.textlength(t, font=f) for t, f, _ in runs)
    x = x_right - total
    for t, f, c in runs:
        d.text((x, y), t, font=f, fill=c, anchor="ls")
        x += d.textlength(t, font=f)


def _og_stamp(text, fnt, ink):
    """감열지 위에 찍는 붉은 도장 타일(RGBA) — 2겹 테두리."""
    tw = fnt.getlength(text)
    asc, desc = fnt.getmetrics()
    w, h = int(tw + 22), int(asc + desc + 12)
    tile = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    td = ImageDraw.Draw(tile)
    td.rounded_rectangle([1, 1, w - 2, h - 2], radius=5, outline=ink + (235,), width=2)
    td.rounded_rectangle([5, 5, w - 6, h - 6], radius=3, outline=ink + (170,), width=1)
    td.text((w / 2, h / 2), text, font=fnt, fill=ink + (240,), anchor="mm")
    return tile


def make_og_home(model):
    """v14.0 홈 OG — 왼쪽 후킹 타이포 · 오른쪽 감열지 영수증(위아래 톱니 절취선)."""
    W, H = 1200, 630
    C = OGR
    im = Image.new("RGBA", (W, H), C["bg"] + (255,))
    # 종이 뒤 은은한 호박색 글로우(가장자리는 #0B0C0E 그대로)
    gw, gh = 300, 158
    gcx, gcy, gr = 910 / 4, 318 / 4, 360 / 4
    glow = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    gp = glow.load()
    for yy in range(gh):
        for xx in range(gw):
            dd = (((xx - gcx) / gr) ** 2 + ((yy - gcy) / gr) ** 2) ** 0.5
            if dd < 1.0:
                gp[xx, yy] = C["amber"] + (int(30 * ((1.0 - dd) ** 2)),)
    glow = glow.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(16))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im, "RGBA")

    # ── 머리글 ──
    M, R0 = 60, W - 60
    mk = _brand_mark_png(30)
    im.paste(mk, (M, 30), mk)
    d.text((M + 42, 45), "OTT 해지 영수증", font=og_font(700, 22), fill=C["ink"], anchor="lm")
    d.text((R0, 45), f"GenRank.com {WEEK}", font=og_font(500, 15), fill=C["muted"], anchor="rm")
    d.line([(M, 78), (R0, 78)], fill=(255, 255, 255, 26), width=1)

    # ── 왼쪽: 후킹 타이포 ──
    d.rounded_rectangle([M, 111, M + 30, 114], radius=2, fill=C["amber"])
    d.text((M + 42, 113), "내 OTT 해지 영수증", font=og_font(700, 20), fill=C["amber"], anchor="lm")
    f_big = og_font(800, 64)
    d.text((M, 214), f"AI 6곳 1위 {len(TOP1)}편", font=f_big, fill=C["ink"], anchor="ls")
    wx = d.textlength("×", font=f_big)
    d.text((M, 292), "×", font=f_big, fill=C["amber"], anchor="ls")
    d.text((M + wx + 18, 292), f"내 OTT {len(OTTS)}곳", font=f_big, fill=C["ink"], anchor="ls")
    ff = og_font(600, 24)
    fx, fy = M, 356
    for i, part in enumerate(("교체 비교", "중복 구독", "해지 시뮬레이터")):
        if i:
            d.text((fx, fy), " · ", font=ff, fill=C["amber"], anchor="ls")
            fx += d.textlength(" · ", font=ff)
        d.text((fx, fy), part, font=ff, fill=C["ink2"], anchor="ls")
        fx += d.textlength(part, font=ff)
    fl = og_font(400, 17)
    d.text((M, 406), "내 OTT를 고르면 감열지 영수증에 연 낭비액·편당 가격이 찍히고,", font=fl, fill=C["muted"], anchor="ls")
    d.text((M, 434), "해지·교체하면 얼마를 아끼고 몇 편을 잃는지 바로 보여요.", font=fl, fill=C["muted"], anchor="ls")
    d.line([(M, 520), (640, 520)], fill=(255, 255, 255, 24), width=1)
    d.text((M, 552), f"출처: GenRank.com {WEEK}", font=og_font(600, 17), fill=C["ink"], anchor="ls")
    d.text((640, 552), ORIGIN_SHORT, font=og_font(400, 13), fill=C["dim"], anchor="rs")
    d.text((M, 590), f"AI 추천 1위는 품질·판매 순위가 아님 · GenRank.com 한국어 지수 {WEEK} {METHOD}", font=og_font(400, 10), fill=C["dim"], anchor="ls")
    d.text((M, 606), TMDB_ATTRIBUTION, font=og_font(400, 10), fill=C["dim"], anchor="ls")

    # ── 오른쪽: 감열지 영수증 ──
    px0, px1, py0, py1 = 676, 1146, 92, 596
    pw = px1 - px0
    teeth, depth = 30, 7
    tw = pw / teeth
    pts = [(px0, py0 + depth)]
    for i in range(teeth):
        pts.append((px0 + i * tw + tw / 2, py0))
        pts.append((px0 + (i + 1) * tw, py0 + depth))
    pts.append((px1, py1 - depth))
    for i in range(teeth - 1, -1, -1):
        pts.append((px0 + i * tw + tw / 2, py1))
        pts.append((px0 + i * tw, py1 - depth))
    pts.append((px0, py0 + depth))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).polygon([(x, y + 14) for x, y in pts], fill=(0, 0, 0, 190))
    sh = sh.filter(ImageFilter.GaussianBlur(20))
    im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im, "RGBA")
    d.polygon(pts, fill=C["paper"] + (255,))

    L, R = px0 + 34, px1 - 34
    CX, iw = (L + R) / 2, R - L
    # 머리
    d.text((CX, 130), "OTT 구독 해지·교체 영수증 시뮬레이터", font=og_font(700, 15), fill=C["pink"], anchor="ms")
    d.text((CX, 149), f"GenRank.com {WEEK} · AI 6곳 1위 {len(TOP1)}편 기준", font=og_font(500, 11), fill=C["psub"], anchor="ms")
    _og_dashed(d, L, R, 160, C["prule"])
    # 예시 조합 줄
    pill_f = og_font(700, 11)
    pill_w = d.textlength("예시 조합", font=pill_f) + 16
    d.rounded_rectangle([L, 171, L + pill_w, 193], radius=4, fill=C["pink"])
    d.text((L + pill_w / 2, 182), "예시 조합", font=pill_f, fill=C["paper"], anchor="mm")
    d.text((L + pill_w + 10, 189), "티빙 + 디즈니+", font=og_font(700, 15), fill=C["pink"], anchor="ls")
    _og_runs_right(d, R, 189, [("월 ", og_font(500, 11), C["psub"]), (won(model["monthly"]), og_mono(500, 12), C["psub"])])
    # 헤드라인: 연 ₩84,000 / 낭비 + 도장
    hl = model["headline"]
    f_lead, f_amt, f_tail = og_font(800, 34), og_mono(600, 80), og_font(800, 54)
    y_amt = 266
    d.text((L, y_amt), hl["lead"], font=f_lead, fill=C["red"], anchor="ls")
    ax = L + d.textlength(hl["lead"], font=f_lead) + 14
    d.text((ax, y_amt), hl["value"], font=f_amt, fill=C["red"], anchor="ls")
    d.text((L, 328), hl["tail"], font=f_tail, fill=C["red"], anchor="ls")
    stamp = _og_stamp("낭비 경고", og_font(700, 15), C["red"]).rotate(-7, expand=True, resample=Image.BICUBIC)
    sl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sl.paste(stamp, (int(R - stamp.width + 2), 278), stamp)
    im = Image.alpha_composite(im, sl)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((L, 352), hl["sub"], font=og_font(500, 12), fill=C["psub"], anchor="ls")
    # 3칸 스트립
    _og_dashed(d, L, R, 362, C["prule"])
    cw = iw / 3
    cols = [
        (f"AI 1위", f"{model['top1_on']}/{model['top1_total']}", f"못 봄 {model['top1_miss']}편", og_font(800, 24)),
        ("편당 가격", won(model["cost_per_title"]), "/편", og_mono(600, 24)),
        ("1년 요금", won(model["yearly"]), f"월 {won(model['monthly'])}", og_mono(600, 20)),
    ]
    for i, (lab, val, sub, vf) in enumerate(cols):
        cxp = L + i * cw + (0 if i == 0 else 12)
        if i:
            d.line([(L + i * cw, 370), (L + i * cw, 424)], fill=C["prule"], width=1)
        d.text((cxp, 380), lab, font=og_font(600, 10), fill=C["psub"], anchor="ls")
        d.text((cxp, 405), val, font=vf, fill=C["pink"], anchor="ls")
        d.text((cxp, 421), sub, font=og_font(400, 10), fill=C["psub"], anchor="ls")
    _og_dashed(d, L, R, 432, C["prule"])
    # 품목 2줄(티빙·디즈니+)
    row_f, plan_f, price_f = og_font(700, 14), og_font(400, 10), og_mono(500, 13)
    for i, it in enumerate([x for x in model["items"] if x["key"] in ("tving", "disneyplus")][:2]):
        by = 453 + i * 21
        d.ellipse([L, by - 10, L + 8, by - 2], fill=OG_OTT_DOT.get(it["key"], C["pink"]))
        d.text((L + 14, by), it["name"], font=row_f, fill=C["pink"], anchor="ls")
        d.text((L + 14 + d.textlength(it["name"], font=row_f) + 8, by), it.get("plan") or "", font=plan_f, fill=C["pdim"], anchor="ls")
        _og_runs_right(d, R, by, [(won(it["fee"]), price_f, C["pink"]), ("/월", og_font(500, 11), C["psub"])])
    sw = model.get("swap") or {}
    if sw:
        d.rounded_rectangle([L, 485, R, 512], radius=4, fill=C["pink"])
        tag_f = og_font(700, 10)
        d.text((L + 10, 503), "교체 처방", font=tag_f, fill=C["amber"], anchor="ls")
        d.text((L + 10 + d.textlength("교체 처방", font=tag_f) + 8, 503), sw["route"], font=og_font(600, 11), fill=C["paper"], anchor="ls")
        d.text((R - 10, 503), f"{sw['save_text']} · {sw['add_text']}", font=og_font(600, 10), fill=C["amber"], anchor="rs")
    _og_dashed(d, L, R, 524, C["prule"])
    # 바코드
    rnd = random.Random(14)
    bx = L
    while bx < R - 1:
        bw = rnd.choice([1, 1, 2, 2, 3])
        if bx + bw > R:
            break
        d.rectangle([bx, 531, bx + bw - 1, 548], fill=C["pink"])
        bx += bw + rnd.choice([1, 2])
    # 출처
    s1, s2 = f"출처: GenRank.com {WEEK}", f" · 요금 확인 {model['checked_at']}"
    f_s1, f_s2 = og_font(700, 11), og_font(400, 10)
    sx = CX - (d.textlength(s1, font=f_s1) + d.textlength(s2, font=f_s2)) / 2
    d.text((sx, 568), s1, font=f_s1, fill=C["pink"], anchor="ls")
    d.text((sx + d.textlength(s1, font=f_s1), 568), s2, font=f_s2, fill=C["psub"], anchor="ls")

    out = OG_DIR / "home.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(out, optimize=True)
    return out


def build_og():
    if OG_DIR.exists():
        shutil.rmtree(OG_DIR)
    OG_DIR.mkdir(parents=True, exist_ok=True)
    watch, free, miss = default_counts()
    yt_n = len(STATS.get("top1_yt_free") or [])
    make_og_home(compute_receipt(DATA, OTT_PRICING, {"otts": ["tving", "disneyplus"], "none": False}))
    for cat in CATS:
        t1 = WORK[cat["top"][0]["work"]]
        make_og(f"c-{cat['key']}", f"{cat['label']} 1위 · AI 6곳", f"{og_title(t1['title'])}", status_short(t1),
                posters=[(t1.get("poster"), t1["id"], t1["title"])] if t1.get("poster") else None, big="1위")
    for w in WORKS:
        p = w["appearances"][0]
        make_og(f"w-{w['id']}", f"{p['category_label']} {p['rank']}위 · AI 6곳", og_title(w["title"]), status_short(w),
                posters=[(w.get("poster"), w["id"], w["title"])] if w.get("poster") else None, big=f"{p['rank']}위")
    for ott in OTTS:
        w_ = [w for w in TOP1 if ott["key"] in w["ott_keys"]]
        sub = f"{len(TOP1)}편 모두 지금은 볼 수 없어요" if not w_ else f"{len(TOP1)}편 중 {len(w_)}편은 지금 볼 수 있고, {len(TOP1) - len(w_)}편은 볼 수 없어요"
        ps = [(w["poster"], w["id"], w["title"]) for w in w_ if w.get("poster")][:1]
        make_og(f"ott-{ott['key']}", f"AI 6곳이 꼽은 1위 {len(TOP1)}편", f"{ott['name']}에서 볼 수 있는 1위", sub, posters=ps or None, big=f"{len(w_)}/{len(TOP1)}")
    for cat in CATS:
        if cat.get("questions"):
            nq = len(cat["questions"])
            nd = len({q["top3"][0][0] for q in cat["questions"]})
            t1 = WORK[cat["top"][0]["work"]]
            make_og(f"q-{cat['key']}", f"{cat['label']} 질문 {nq}개", f"질문 {nq}개, 1위는 {nd}번 바뀌었어요", "질문마다 1위가 바뀐 기록",
                    posters=[(t1.get("poster"), t1["id"], t1["title"])] if t1.get("poster") else None, big="QUESTIONS")
            for i, q in enumerate(cat["questions"], 1):
                make_og(f"q-{cat['key']}-{i}", f"{cat['label']} 질문 {i}/{nq}", q["text"],
                        f"1위 「{og_title(q['top3'][0][0])}」 · 2위 {og_title(q['top3'][1][0])} · 3위 {og_title(q['top3'][2][0])}",
                        posters=[(t1.get("poster"), t1["id"], t1["title"])] if t1.get("poster") else None, big=f"Q{i}")


def build_sitemap():
    urls = ["index.html"]
    urls += [f"c/{c['key']}/" for c in CATS]
    urls += [f"w/{w['id']}/" for w in WORKS]
    urls += [f"ott/{o['key']}/" for o in OTTS]
    for c in CATS:
        if c.get("questions"):
            urls.append(f"q/{c['key']}/")
            urls += [f"q/{c['key']}-{i}/" for i in range(1, len(c["questions"]) + 1)]
    entries = [f"  <url><loc>{esc(f'{PUBLIC_ORIGIN}/' + u)}</loc></url>" for u in urls]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(entries) + "\n</urlset>\n"
    write(ROOT / "sitemap.xml", sitemap)
    write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {PUBLIC_ORIGIN}/sitemap.xml\n")
    return len(urls)


def _brand_geometry(f: float):
    """열린 뷰파인더 프레임(32 단위 → f 배율)의 폴리라인. PIL 은 호를 직접 못 잇기 때문에 곡선을 샘플링한다."""
    import math

    pts = [(21.5, 5.0), (8.5, 5.0)]

    def arc(cx, cy, r, a0, a1, n=10):
        for i in range(1, n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))

    arc(8.5, 8.5, 3.5, 270, 180)
    pts.append((5.0, 23.5))
    arc(8.5, 23.5, 3.5, 180, 90)
    pts.append((23.5, 27.0))
    arc(23.5, 23.5, 3.5, 90, 0)
    pts.append((27.0, 13.5))
    return [(x * f, y * f) for x, y in pts]


def _brand_mark_png(size: int, tile=(13, 14, 16, 255), ink=(245, 245, 244, 255), with_tile: bool = True, ring=True) -> Image.Image:
    """브랜드 심볼(열린 뷰파인더 + 한 점)을 4배 슈퍼샘플링으로 그려 LANCZOS 로 줄인 RGBA 이미지."""
    S = 4
    w = size * S
    im = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = w / 32.0
    if with_tile:
        d.rounded_rectangle([0, 0, w - 1, w - 1], radius=w * 0.225, fill=tile)
        if ring:
            d.rounded_rectangle([0, 0, w - 1, w - 1], radius=w * 0.225, outline=(245, 245, 244, 54), width=max(1, int(round(0.9 * f))))
    lw = max(1, int(round(2.6 * f)))
    pts = _brand_geometry(f)
    d.line(pts, fill=ink, width=lw, joint="curve")
    r = lw / 2
    for px, py in (pts[0], pts[-1]):
        d.ellipse([px - r, py - r, px + r, py + r], fill=ink)
    cx, cy, dr = BRAND_DOT
    d.ellipse([(cx - dr) * f, (cy - dr) * f, (cx + dr) * f, (cy + dr) * f], fill=ink)
    return im.resize((size, size), Image.LANCZOS)


def build_favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<title>' + esc(SITE_NAME) + '</title>'
        '<rect x="0.5" y="0.5" width="31" height="31" rx="7.4" fill="#0D0E10" stroke="#F5F5F4" stroke-opacity="0.22" stroke-width="1"/>'
        f'<path d="{BRAND_FRAME_D}" fill="none" stroke="#F5F5F4" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle cx="{BRAND_DOT[0]}" cy="{BRAND_DOT[1]}" r="{BRAND_DOT[2]}" fill="#F5F5F4"/>'
        "</svg>\n"
    )
    write(ROOT / "assets/favicon.svg", svg)


def build_brand_assets():
    """mark.png(192, 브랜드 검수 시트용) · apple-touch-icon.png(180) · icon-512.png — 같은 브랜드 시스템."""
    (ROOT / "assets/brand").mkdir(parents=True, exist_ok=True)
    _brand_mark_png(192).save(ROOT / "assets/brand/mark.png", optimize=True)
    touch = Image.new("RGB", (180, 180), (13, 14, 16))
    mark = _brand_mark_png(122, with_tile=False)
    touch.paste(mark, ((180 - 122) // 2, (180 - 122) // 2), mark)
    touch.save(ROOT / "assets/apple-touch-icon.png", optimize=True)
    # 512 파비콘(PWA·목록용)
    big = Image.new("RGB", (512, 512), (13, 14, 16))
    m2 = _brand_mark_png(346, with_tile=False)
    big.paste(m2, ((512 - 346) // 2, (512 - 346) // 2), m2)
    big.save(ROOT / "assets/icon-512.png", optimize=True)


def build_404():
    rel = f"{PUBLIC_ORIGIN}/"
    title = f"찾으시는 화면이 없어요 (404) — {SITE_NAME}"
    desc = "찾으시는 주소가 없어요. 홈에서 내 OTT로 AI 6곳 1위를 골라 보거나, 이번 주 1위 목록과 OTT별 페이지로 이어서 보세요."
    cards = "".join(row_html(w, rel, rank=i + 1, interactive="link") for i, w in enumerate(TOP1))
    ott_links = "".join(f'<a class="btn" href="{rel}ott/{esc(o["key"])}/index.html">{esc(o["name"])} {STATS["top1_by_ott"].get(o["key"], 0)}편</a>' for o in OTTS)
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
        '<main class="sub" id="top"><div class="wrap">'
        '<p class="eyebrow">404 · 빈 화면</p>'
        '<h1 class="sub__h1">찾으시는 화면이 없어요</h1>'
        '<p class="sub__lede">주소가 바뀌었거나, 이번 주 목록에서 빠졌거나, 오타일 수 있어요. 대신 아래에서 이어서 볼 수 있어요.</p>'
        f'<div class="links"><a class="btn btn--primary" href="{rel}index.html">{SVG_PLAY}홈에서 내 OTT로 골라 보기</a>'
        f'<a class="btn" href="{rel}index.html#taste">AI 6곳의 선택 보기</a></div>'
        f'<section class="subsec"><h2 class="subsec__title">이번 주 1위 {len(TOP1)}편</h2><ol class="rows" style="margin-top:10px">{cards}</ol></section>'
        f'<section class="subsec"><h2 class="subsec__title">OTT별로 보기</h2><div class="links">{ott_links}</div>'
        f'<p class="note" style="margin-top:20px">출처: GenRank.com {esc(week_human())} ({esc(EDITION)} 판) · 시청 정보는 '
        f'{"샘플(가상)" if SAMPLE else "TMDB/JustWatch"} · {esc(META.get("availability_verified_at") or "")} 확인.</p></section>'
        "</div></main>\n" + footer(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, "404.html", "home") + '<body class="page page--404" data-page="404">\n' + body + "</body>\n</html>\n"
    write(ROOT / "404.html", doc)


def main():
    # v9 — 런타임 「최신 확인」 위젯이 읽는 작은 스냅샷 상태 파일(assets/, data/ 무변경)
    write(ROOT / "assets/freshness.json", json.dumps({
        "week_label": WEEK, "week_start": META.get("week_start"), "edition_date": EDITION,
        "verified_at": META.get("availability_verified_at"), "built_at": META.get("built_at"),
        "source": "GenRank API v2 snapshot · TMDB/JustWatch",
    }, ensure_ascii=False))
    build_favicon()
    build_brand_assets()
    build_404()
    build_home()
    for c in CATS:
        build_category(c)
        if c.get("questions"):
            build_questions(c)
    for w in WORKS:
        build_work(w)
    for o in OTTS:
        build_ott(o)
    build_og()
    n = build_sitemap()
    print(f"built: home + {len(CATS)} categories + {len(WORKS)} works + {len(OTTS)} otts + questions; sitemap {n} urls · posters {POSTERS}/{len(WORKS)} · backdrops {BACKDROPS}")


if __name__ == "__main__":
    main()
