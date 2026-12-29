#!/usr/bin/env python3
"""Static site generator for 《1위인데, 못 봅니다》 — 멀티플렉스 예매 보드판.

Reads data/dataset.json (built by scripts/build_dataset.py) and writes:
  index.html, c/{key}/, w/{id}/, ott/{key}/, q/{key}/, q/{key}-{n}/
  og/*.png (1200x630), sitemap.xml, robots.txt, favicon, 404.html

디자인: 진짜 한국 멀티플렉스(CGV·메가박스) 예매 앱 — 클린 화이트 + 쿨그레이 서피스 + 시네마 레드 1점.
  · 단일 컨테이너 --wrap(1120px) 안에서 모든 섹션 좌/우 엣지 정렬
  · Pretendard 단일 서체(tabular-nums는 숫자에만)
  · 히어로 = 9석 미니 상영관 좌석표(SCREEN 아래 3×3 좌석, 좌석=이번 주 1위 1편)
All content is baked into the first HTML (no client fetch) so search engines read it.
Run:  python3 scripts/build_site.py
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import urllib.parse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))

# 배포 뒤 실제 주소로 바꾼다 (canonical / og:url / sitemap 에만 쓰이고, 내부 링크는 전부 상대 경로)
PUBLIC_ORIGIN = "https://layr8x.github.io/genrank-ott"
ORIGIN_SHORT = PUBLIC_ORIGIN.replace("https://", "").replace("http://", "").rstrip("/")

# 6곳 표심 표에서 좁은 화면용 짧은 이름
PANEL_SHORT = {
    "chatgpt": "ChatGPT",
    "naver_briefing": "네이버 브리핑",
    "claude": "Claude",
    "gemini": "Gemini",
    "google_aio": "구글 개요",
    "naver_tab": "네이버 AI탭",
}
PANEL_TINY = {
    "chatgpt": "챗GPT",
    "naver_briefing": "네이버",
    "claude": "클로드",
    "gemini": "Gemini",
    "google_aio": "구글",
    "naver_tab": "AI탭",
}
# 좌석 타일·목록에 쓰는 2~4자 카테고리 표기
CAT_TAG = {
    "content-tv-kdramas": "K-드라마",
    "content-tv-drama": "드라마",
    "content-tv-comedy": "코미디",
    "content-tv-jdramas": "일드",
    "content-tv-anime": "애니",
    "content-tv-reality": "리얼리티",
    "content-tv-talk": "토크쇼",
    "content-tv-docseries": "다큐",
    "content-tv-variety": "예능",
}

SITE = DATA["site"]
META = DATA["meta"]
OTTS = DATA["otts"]
PROVIDERS = DATA["providers"]
OTT_KEYS = [o["key"] for o in OTTS]
PROVIDER = {p["key"]: p for p in PROVIDERS}
OTT_NAME = {p["key"]: p["name"] for p in PROVIDERS}
CATS = DATA["categories"]
WORKS = DATA["works"]
WORK = {w["id"]: w for w in WORKS}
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

# OG(Pillow)가 읽는 로컬 TTF — scripts/build_fonts.py 가 서브셋한 Pretendard 정적 인스턴스
FONT_DIR = ROOT / "assets/fonts"
FONT_400 = FONT_DIR / "og-pretendard-400.ttf"
FONT_500 = FONT_DIR / "og-pretendard-500.ttf"
FONT_600 = FONT_DIR / "og-pretendard-600.ttf"
FONT_700 = FONT_DIR / "og-pretendard-700.ttf"
FONT_800 = FONT_DIR / "og-pretendard-800.ttf"

# OG 도판 색 — style.css 와 같은 화이트·쿨그레이·시네마 레드·딥틸
OG_COL = {
    "bg": (255, 255, 255),
    "surface": (244, 245, 247),
    "surf2": (233, 236, 241),
    "ink": (17, 19, 24),
    "ink2": (43, 48, 59),
    "muted": (85, 91, 102),
    "faint": (107, 114, 128),
    "line": (229, 231, 235),
    "line2": (209, 213, 219),
    "red": (220, 38, 38),
    "ok": (15, 118, 110),
    "ok_soft": (204, 251, 241),
    "off": (233, 235, 239),
    "off_ink": (107, 114, 128),
}


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def qs(s) -> str:
    return urllib.parse.quote(str(s))


def clean_query(title: str) -> str:
    t = re.sub(r"\s*\(.*?\)\s*", " ", title)
    t = re.sub(r"[〈〉<>]", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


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


def default_avail(w):
    """OTT를 아직 고르지 않은 기본 상태(국내 OTT 전체 기준)의 좌석 판정.
    on = 내가 가진 OTT에서 볼 수 있음 · free = 구독 없이 무료 공개 · off = 볼 수 없음."""
    oo = ott_offers(w)
    fr = free_offers(w)
    if oo:
        return {"cls": "on", "k": "볼 수 있음", "v": " · ".join(offer_names(oo)), "matched": oo}
    if fr:
        return {"cls": "free", "k": "무료", "v": " · ".join(offer_names(fr)), "matched": fr}
    if w.get("availability_checked") is False:
        return {"cls": "off", "k": "확인 안 됨", "v": "TMDB에서 작품을 찾지 못함", "matched": []}
    return {"cls": "off", "k": "못 봄", "v": "국내 OTT 없음", "matched": []}


def particle_eun(title: str) -> str:
    """「제목」 뒤에 붙는 조사 — 받침 있으면 은, 없으면 는."""
    if not title:
        return "은"
    o = ord(title[-1])
    if 0xAC00 <= o <= 0xD7A3:
        return "은" if (o - 0xAC00) % 28 else "는"
    return "은"


def status_short(w):
    """제목·설명용 짧은 상태 문구."""
    oo = ott_offers(w)
    fr = free_offers(w)
    if oo:
        return " · ".join(offer_names(oo)) + "에서 볼 수 있음"
    if fr:
        return " · ".join(offer_names(fr)) + " 무료 공개 (OTT 없음)"
    if w.get("availability_checked") is False:
        return "OTT 제공 정보 확인 안 됨"
    return "국내 OTT 제공 정보 없음"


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


SVG_PLAY = '<svg viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path d="M2 1l9 5-9 5z"/></svg>'
SVG_MARK = (
    '<svg viewBox="0 0 28 28" aria-hidden="true" focusable="false">'
    '<rect width="28" height="28" rx="7" fill="#DC2626"/>'
    '<rect x="5" y="6.5" width="18" height="8.5" rx="1.6" fill="#fff"/>'
    '<rect x="5" y="17" width="5" height="4.5" rx="1.2" fill="#fff"/>'
    '<rect x="11.5" y="17" width="5" height="4.5" rx="1.2" fill="#fff"/>'
    '<rect x="18" y="17" width="5" height="4.5" rx="1.2" fill="#fff"/>'
    "</svg>"
)


def head(page_title: str, desc: str, rel: str, path: str, og: str, jsonld: dict | None = None, extra_head: str = "") -> str:
    canonical = f"{PUBLIC_ORIGIN}/{path}"
    og_url = f"{PUBLIC_ORIGIN}/og/{og}.png"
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
        '<meta name="theme-color" content="#FFFFFF">\n'
        '<meta name="color-scheme" content="light dark">\n'
        '<meta property="og:type" content="website">\n'
        f'<meta property="og:site_name" content="{esc(SITE["name"])}">\n'
        f'<meta property="og:title" content="{esc(page_title)}">\n'
        f'<meta property="og:description" content="{esc(desc)}">\n'
        f'<meta property="og:url" content="{esc(canonical)}">\n'
        f'<meta property="og:image" content="{esc(og_url)}">\n'
        '<meta property="og:image:width" content="1200">\n'
        '<meta property="og:image:height" content="630">\n'
        '<meta property="og:locale" content="ko_KR">\n'
        '<meta name="twitter:card" content="summary_large_image">\n'
        f'<meta name="twitter:title" content="{esc(page_title)}">\n'
        f'<meta name="twitter:description" content="{esc(desc)}">\n'
        f'<meta name="twitter:image" content="{esc(og_url)}">\n'
        f'<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">\n'
        f'<link rel="preload" href="{rel}assets/fonts/pretendard-var.woff2" as="font" type="font/woff2" crossorigin>\n'
        '<script>try{if(localStorage.getItem("gr-ott:theme")==="dark")document.documentElement.setAttribute("data-theme","dark")}catch(e){}</script>\n'
        f'<link rel="stylesheet" href="{rel}assets/style.css">\n'
        + extra_head
        + ld
        + "</head>\n"
    )


def jsonld_site() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": SITE["name"],
        "url": f"{PUBLIC_ORIGIN}/",
        "description": SITE["tagline"],
        "inLanguage": "ko-KR",
    }


def modebar() -> str:
    """맨 위 1줄 공지 바 — 아주 작고 단정한 #F4F5F7 띠, 내부는 .wrap 정렬."""
    if SAMPLE:
        tag = "샘플 OTT 정보"
        txt = (
            f"GenRank 순위·질문·표심은 {esc(WEEK)} 공개 페이지 실측 · OTT 제공 정보(어디서 보나)는 아직 샘플(가상)이며 TMDB 키 연결 후 실측으로 바뀝니다."
        )
    else:
        tag = "실측"
        txt = f"GenRank.com API {esc(WEEK)} 스냅샷과 TMDB 국내 제공 정보로 만들었습니다."
    return (
        '<div class="notice" role="note"><div class="wrap notice__in">'
        f'<span class="notice__tag">{esc(tag)}</span>'
        f'<span class="notice__txt">{txt}</span>'
        "</div></div>\n"
    )


def topbar(rel: str) -> str:
    """1줄 예매 앱 헤더 — 좌: 브랜드 · 중앙: 섹션 이동 · 우: 극장 모드 토글."""
    return (
        '<header class="hdr"><div class="wrap hdr__in">'
        f'<a class="brand" href="{rel}index.html" aria-label="{esc(SITE["name"])} 홈">'
        f'<span class="brand__mark">{SVG_MARK}</span>'
        f'<span class="brand__name">{esc(SITE["name"])}</span></a>'
        '<nav class="nav" aria-label="주요">'
        f'<a href="{rel}index.html#list">상영표</a>'
        f'<a class="nav__sm" href="{rel}index.html#addone">1곳 더 구독</a>'
        f'<a class="nav__sm" href="{rel}index.html#taste">6곳의 답</a>'
        f'<a class="nav__xs" href="{rel}index.html#data">데이터</a>'
        "</nav>"
        '<div class="hdr__right">'
        '<a class="gn" href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com <span aria-hidden="true">↗</span></a>'
        '<button type="button" class="modetog" id="themeToggle" aria-pressed="false" aria-label="극장 모드 (어두운 상영관)">'
        '<span class="modetog__dot" aria-hidden="true"></span>극장 모드</button>'
        "</div></div></header>\n"
    )


def footer(rel: str) -> str:
    src_line = (
        f"OTT 제공 정보는 <b>샘플(가상)</b> · 확인일 {esc(META.get('availability_verified_at') or '')}. TMDB 키 연결 후 "
        "TMDB/JustWatch 실측으로 교체됩니다. "
        if SAMPLE
        else f"OTT 제공 정보: TMDB/JustWatch 실측 · 확인일 {esc(META.get('availability_verified_at') or '')}. "
    )
    genrank_src = "공개 페이지에서 2026-12-30 확인 (API 스냅샷으로 교체 가능)" if META["genrank_source"] == "public-pages" else "GenRank.com API v2 스냅샷"
    return (
        '<footer class="foot"><div class="wrap">'
        '<div class="foot__top">'
        f'<a class="brand brand--foot" href="{rel}index.html">{SVG_MARK}<span class="brand__name">{esc(SITE["name"])}</span></a>'
        '<nav class="foot__links" aria-label="안내 링크">'
        '<a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">출처: GenRank.com</a>'
        '<a href="https://www.genrank.com/ko-kr/data" target="_blank" rel="noopener">데이터 &amp; API</a>'
        '<a href="https://www.genrank.com/api/v2/docs.md" target="_blank" rel="noopener">API 문서</a>'
        '<a href="https://www.genrank.com/ko-kr/contest" target="_blank" rel="noopener">공모전 2027</a>'
        f'<a href="{esc(SITE["repo"])}" target="_blank" rel="noopener">GitHub</a>'
        "</nav></div>"
        f'<p class="foot__meta">GenRank.com 한국어 지수 {esc(WEEK)} · 에디션 {esc(EDITION)} · 방법론 {esc(METHOD)} · OTT 제공 정보 확인일 {esc(META.get("availability_verified_at") or "")}</p>'
        "<details class=\"foot__disc\"><summary>AI 도구와 쓴 범위 · 데이터 출처 · 고지</summary>"
        '<table class="disclosure"><tbody>'
        "<tr><th>AI 코딩 도구</th><td>Claude Code (Anthropic) — 코드 작성·테스트·문구 초안 보조. 기획·기능 결정·디자인 방향·최종 검수는 사람.</td></tr>"
        f"<tr><th>GenRank.com</th><td>AI 추천 지수 한국어 ({esc(WEEK)}, 방법론 {esc(METHOD)}) — 카테고리 순위·질문별 1~3위·AI 6곳 언급 수. {esc(genrank_src)}. 출처 표시 조건으로 이용(GenRank.com 이용약관 §3).</td></tr>"
        "<tr><th>TMDB · JustWatch</th><td>국내 OTT 제공 정보(구독·무료·대여·구매). This product uses the TMDB API but is not endorsed or certified by TMDB. This product uses the TMDB API to show watch providers data provided by JustWatch.</td></tr>"
        "<tr><th>외부 링크</th><td>각 OTT의 검색 주소로 넘겨 해당 작품을 찾습니다. 제휴·광고 없음.</td></tr>"
        "<tr><th>글꼴</th><td>Pretendard 한 서체(© 2021 Kil Hyung-jin, OFL 1.1) — 제목·본문·숫자 모두 이 서체로 통일했습니다. 이 사이트에 쓰인 글자만 추려 woff2 한 벌로 동봉(assets/fonts/, 외부 CDN 없음).</td></tr>"
        "</tbody></table></details>"
        f'<p class="foot__fine">{src_line}'
        "이 서비스는 GenRank.com과 제휴하지 않았습니다. AI가 추천한 순위는 품질·판매 순위가 아니며, 같은 카테고리·같은 주 안에서만 비교할 수 있습니다. "
        "작품 소개·OTT 정보는 바뀔 수 있어 확인일을 함께 적습니다.</p>"
        "</div></footer>\n"
    )


def script_tags(rel: str, dataset: dict | None = None) -> str:
    out = ""
    if dataset is not None:
        payload = json.dumps(dataset, ensure_ascii=False).replace("</", "<\\/")
        out += f'<script id="dataset" type="application/json">{payload}</script>\n'
    out += f'<script src="{rel}assets/app.js" defer></script>\n'
    return out


def drawer_shell(rel: str) -> str:
    return (
        '<div class="scrim" id="scrim" hidden></div>'
        '<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-labelledby="drawerTitle" hidden>'
        '<button class="drawer__close" id="drawerClose" type="button">닫기</button>'
        '<div class="drawer__body" id="drawerBody"></div>'
        "</aside>\n"
    )


def state_html(w) -> str:
    """상태 줄 — 볼 수 있음(틸) / 무료(레드) / 못 봄(그레이)."""
    a = default_avail(w)
    return (
        f'<p class="state state--{a["cls"]}" data-state><i aria-hidden="true"></i>'
        f'<b>{esc(a["k"])}</b><span>{esc(a["v"])}</span></p>'
    )


def actions_html(w) -> str:
    """오른쪽 회차 버튼 — [OTT · 바로 보기] 또는 [상영 없음] + 어디서 보기."""
    a = default_avail(w)
    h = ""
    if a["cls"] in ("on", "free") and a["matched"]:
        o = a["matched"][0]
        cls = "btnwatch btnwatch--free" if a["cls"] == "free" else "btnwatch"
        h += f'<a class="{cls}" href="{esc(o["url"])}" target="_blank" rel="noopener">{SVG_PLAY}{esc(OTT_NAME[o["ott"]])} · 바로 보기</a>'
    else:
        h += '<span class="btnwatch btnwatch--off" aria-disabled="true">상영 없음</span>'
    h += (
        f'<button class="more" type="button" data-open="{esc(w["id"])}" aria-haspopup="dialog" '
        f'aria-controls="drawer" aria-label="{esc(w["title"])} 어디서 보는지 자세히">어디서 보기</button>'
    )
    return h


def votes_row(w):
    """K-드라마 등 공개된 AI 6곳 언급 수가 있는 작품만 (없으면 None — 지어내지 않는다)."""
    p = w["appearances"][0]
    cat = CAT.get(p["category"]) or {}
    mm = cat.get("model_mentions")
    if not mm:
        return None
    for r in mm["rows"]:
        if r["name"] == w["title"]:
            return mm, r
    return None


def votes_html(w) -> str:
    """AI 6곳 합의도 — 6칸 미니 바 + N/6곳 추천 (실데이터 있는 작품만)."""
    got = votes_row(w)
    if not got:
        return ""
    mm, r = got
    panel = {x["key"]: x for x in META["panel"]}
    counts = r["counts"]
    mx = max(counts) or 1
    cells, labels = [], []
    for k, c in zip(mm["order"], counts):
        nm = panel.get(k, {}).get("service", k)
        labels.append(f"{nm} {c}회")
        if c == 0:
            cl = "v0"
        else:
            ratio = c / mx
            cl = "v1" if ratio <= .34 else ("v2" if ratio <= .62 else ("v3" if ratio < 1 else "v4"))
        cells.append(f'<i class="{cl}"></i>')
    mentioned = sum(1 for c in counts if c > 0)
    return (
        f'<span class="agree" title="{esc(" · ".join(labels))}">'
        '<span class="agree__lbl">AI 6곳 합의</span>'
        f'<span class="agree__bars" aria-hidden="true">{"".join(cells)}</span>'
        f'<span class="agree__txt"><b>{mentioned}</b>/{len(counts)}곳 추천</span></span>'
    )


def ticket_ssr(w, rel: str) -> str:
    """상영시간표 한 줄(SSR) — app.js의 ticketHTML과 같은 구조."""
    p = w["appearances"][0]
    a = default_avail(w)
    rest = p["rank"] > 1
    moved = ""
    if p.get("previous_rank") and p["previous_rank"] != p["rank"]:
        moved = f'<span class="show__up">지난주 {p["previous_rank"]}위에서 {p["rank"]}위</span>'
    extra = ""
    if w.get("year"):
        extra += f"<span>{esc(w['year'])}</span>"
    if w.get("note"):
        extra += f"<span>{esc(w['note'])}</span>"
    return (
        f'<li class="show show--{a["cls"]}{" show--rest" if rest else ""}" data-work="{esc(w["id"])}" '
        f'data-rank="{p["rank"]}" data-group="{esc(p["group"])}">'
        f'<span class="badge{" badge--rest" if rest else ""}" aria-hidden="true"><b>{p["rank"]}</b>위</span>'
        '<div class="show__main">'
        '<p class="show__meta">'
        f'<a class="show__cat" href="{rel}c/{esc(p["category"])}/index.html">{esc(p["category_label"])}</a>'
        f'<span>점수 {p["score"]:.1f}</span>{moved}'
        "</p>"
        f'<h3 class="show__title"><a href="{rel}w/{esc(w["id"])}/index.html">{esc(w["title"])}</a></h3>'
        f'<p class="show__sub">{extra}{votes_html(w)}</p>'
        "</div>"
        f'<div class="show__side">{state_html(w)}<div class="show__acts">{actions_html(w)}</div></div>'
        "</li>"
    )


def mini_row(w, rel: str, show_stamp=True) -> str:
    """안쪽 페이지의 한 줄 상영 목록."""
    p = w["appearances"][0]
    a = default_avail(w)
    side = ""
    if show_stamp:
        side += f'<span class="tag tag--{a["cls"]}">{esc(a["k"])} · {esc(a["v"])}</span>'
    if a["cls"] in ("on", "free") and a["matched"]:
        o = a["matched"][0]
        cls = "mini__play mini__play--free" if a["cls"] == "free" else "mini__play"
        side += f'<a class="{cls}" href="{esc(o["url"])}" target="_blank" rel="noopener">{SVG_PLAY}{esc(OTT_NAME[o["ott"]])} · 바로 보기</a>'
    else:
        side += '<span class="mini__none">상영 없음</span>'
    return (
        '<li class="mini">'
        f'<span class="mini__rank{" mini__rank--1" if p["rank"] == 1 else ""}">{p["rank"]}</span>'
        f'<span class="mini__t"><a href="{rel}w/{esc(w["id"])}/index.html">{esc(w["title"])}</a></span>'
        f'<span class="mini__meta">{esc(p["category_label"])} · 점수 {p["score"]:.1f}'
        + (f' · 지난주 {p["previous_rank"]}위' if p.get("previous_rank") and p["previous_rank"] != p["rank"] else "")
        + (f' · {esc(w.get("note") or "")}' if w.get("note") else "")
        + "</span>"
        f'<span class="mini__side">{side}</span>'
        "</li>"
    )


def matrix_example(mm, short: bool = False) -> str:
    """히트맵 설명에 쓰는 실제 예 — 데이터에서 가장 많이 언급된 행을 골라 문장을 만든다."""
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


def matrix_html(cat) -> str:
    """AI 6곳 표심 히트맵 — 틸 단색 5단계 · 열(모델)/행(작품) 눌러 보기 · 불일치 순 정렬."""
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
        f'<th scope="col"><button class="heat__col" type="button" data-heat-col="{i}" data-name="{esc(panel[k]["service"])}" aria-pressed="false">'
        f'<span class="heat__long">{esc(panel[k]["service"])}</span><span class="heat__short">{esc(PANEL_SHORT.get(k, panel[k]["service"]))}</span>'
        f'<span class="heat__tiny">{esc(PANEL_TINY.get(k, PANEL_SHORT.get(k, panel[k]["service"])))}</span>'
        f'<small>{esc(panel[k]["model"].replace("Naver AI ", "").replace("Google AI ", ""))}</small></button></th>'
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
                tds.append(f'<td class="zero" data-c="{ci}">0</td>')
            else:
                tds.append(f'<td class="h{lvl(c)}" data-c="{ci}"><b>{c}</b></td>')
        rows.append(
            f'<tr data-heat-row="{idx}" data-zero="{zeros}" data-spread="{spread}">'
            f'<th scope="row"><button class="heat__row" type="button" data-heat-row="{idx}" aria-pressed="false">{esc(r["name"])}</button></th>'
            + "".join(tds)
            + f'<td class="hagree"><span class="agree__m"><b>{mentioned}</b>/{len(counts)}</span><span class="agree__z">0회 <b>{zeros}</b>곳</span></td></tr>'
        )
    legend = (
        '<div class="heat__legend" aria-label="색 범례">'
        '<span class="heat__lg"><i class="h0"></i>0회</span>'
        f'<span class="heat__lg"><i class="h1"></i>1–{b1}</span>'
        f'<span class="heat__lg"><i class="h2"></i>{b1 + 1}–{b2}</span>'
        f'<span class="heat__lg"><i class="h3"></i>{b2 + 1}–{b3}</span>'
        f'<span class="heat__lg"><i class="h4"></i>{b3 + 1}–{maxc}</span>'
        f'<span class="heat__lgu">{esc(mm["unit"])}</span>'
        "</div>"
    )
    return (
        '<div class="heat" data-heat>'
        '<div class="heat__bar">'
        + legend
        + '<div class="switch heat__sort" role="group" aria-label="정렬">'
        '<button class="seg" type="button" data-heat-sort="rank" aria-pressed="true">순위 순</button>'
        '<button class="seg" type="button" data-heat-sort="split" aria-pressed="false">불일치 순</button>'
        "</div></div>"
        '<div class="tablewrap"><table class="matrix matrix--heat">'
        '<caption class="blocktitle">AI 6곳이 이 작품을 언급한 답변 수'
        f'<small>{esc(cat["label"])} 상위 {len(mm["rows"])}개 · {esc(mm["window"])} · 칸이 진할수록 많이 언급 · 칸이나 이름을 눌러 보세요</small></caption>'
        f'<thead><tr><th scope="col" class="heat__corner">작품</th>{thead}<th scope="col" class="heat__agreeh">언급</th></tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        '<p class="heat__detail" id="heatDetail" aria-live="polite"><span class="heat__hint">칸을 누르면 그 AI의 표심을, 작품 이름을 누르면 그 작품의 6곳 표심을 보여 드립니다. '
        f"{esc(matrix_example(mm, short=True))}</span></p>"
        "</div>"
    )


def questions_block(cat, rel: str) -> str:
    """질문별 1위 역전 보드 — 질문 8개 타일 + 선택한 질문의 상위 3개 패널(전부 SSR, JS는 전환만)."""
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
            prows.append(
                f'<li class="podium__row{cls}"><span class="podium__r">{j}</span>'
                f'<span class="podium__name">{esc(name)}</span>{tag}</li>'
            )
        if pos == 1:
            cmp_ = f'종합 1위 「{esc(overall)}」가 이 질문에서도 1위입니다.'
        elif pos:
            cmp_ = f'종합 1위 「{esc(overall)}」는 이 질문에서 <b>{pos}위</b>입니다.'
        else:
            cmp_ = f'종합 1위 「{esc(overall)}」는 이 질문의 상위 3개에 없습니다.'
        mr = q.get("model_rank") or {}
        mr_line = " · ".join(f"{model_name.get(k, k)} {v}위" for k, v in mr.items())
        panels.append(
            f'<section class="qpanel" id="qp-{i}" role="tabpanel" aria-labelledby="qt-{i}" data-qi="{i}"{" hidden" if not sel else ""}>'
            f'<p class="qpanel__meta">질문 {i:02d}/{len(qs_)} · 질문 랭킹 점수 {q["rank_score"]} · 답변에 나온 브랜드 {q["brands"]}개'
            + (f" · 모델별 질문 순위 {esc(mr_line)}" if mr_line else "")
            + "</p>"
            f'<h4 class="qpanel__q"><a href="{rel}q/{esc(key)}-{i}/index.html">{esc(q["text"])}</a></h4>'
            f'<ol class="podium">{"".join(prows)}</ol>'
            f'<p class="qpanel__cmp">{cmp_}</p>'
            f'<div class="qpanel__links"><a class="btn" href="{rel}q/{esc(key)}-{i}/index.html">이 질문의 답변 자세히 보기 →</a></div>'
            "</section>"
        )
    return (
        '<div class="qboard" data-qboard>'
        f'<h3 class="blocktitle">질문 {len(qs_)}개, 1위는 {distinct}번 달랐다<small>GenRank.com이 매주 같은 질문을 6곳에 묻습니다. 질문이 바뀌면 1위도 바뀝니다. 질문을 누르면 그 질문의 상위 3개가 열립니다.</small></h3>'
        f'<p class="qboard__stat">질문 {len(qs_)}개 가운데 <b>{distinct}개</b>에서 1위가 서로 달랐습니다. 카테고리 종합 1위 「{esc(overall)}」가 1위로 꼽힌 질문은 {len(qs_)}개 중 <b>{t1_count}개</b>입니다.</p>'
        f'<div class="qboard__strip" role="tablist" aria-label="질문 선택">{"".join(tiles)}</div>'
        f'<div class="qboard__panels">{"".join(panels)}</div>'
        "</div>"
    )


def taste_section(rel_home: str = "") -> str:
    kd = CAT.get("content-tv-kdramas")
    if not kd:
        return ""
    panel = META["panel"]
    panel_html = "".join(
        f'<span><b>{esc(p["service"])}</b> {esc(p["model"])} {p["weight"]}%</span>' for p in panel
    )
    qs_ = kd.get("questions") or []
    distinct = len({q["top3"][0][0] for q in qs_})
    return (
        '<section class="sec sec--band" id="taste" aria-labelledby="tasteTitle"><div class="wrap">'
        '<p class="eyebrow">AI 6곳 표심</p>'
        '<h2 class="sec__title" id="tasteTitle">"1위"는 6곳이 같은 답을 냈다는 뜻이 아닙니다</h2>'
        '<p class="sec__lede">GenRank.com은 한국어 지수에서 AI 서비스 6곳에 같은 질문을 매주 묻고, 언급 횟수와 순서를 가중 합산해 카테고리 순위를 만듭니다. '
        f'<b>K-드라마 상위 10개 작품</b>의 6곳 표심을 히트맵으로, <b>질문 {len(qs_)}개에서 1위가 {distinct}번 바뀐 기록</b>을 질문 보드로 정리했습니다. 칸과 질문을 눌러 보세요.</p>'
        f'<div class="panel-list">{panel_html}</div>'
        f'<div class="taste-heat">{matrix_html(kd)}</div>'
        f'<p class="note">칸의 숫자는 AI 서비스마다 {esc(kd["model_mentions"]["unit"]) if kd.get("model_mentions") else "답변"}입니다. '
        f'0인 칸은 빈칸으로 두었습니다. {esc(matrix_example(kd.get("model_mentions")))} 출처: GenRank.com {esc(WEEK)}.</p>'
        f'<div class="taste-q">{questions_block(kd, rel_home)}</div>'
        f'<p class="note">다른 카테고리의 6곳 표심과 질문별 결과는 GenRank.com API <code>/questions/{{slug}}/results</code>로 받아 주 1회 갱신합니다. '
        + ("지금은 K-드라마만 공개 페이지에서 확인한 값입니다. " if META["genrank_source"] == "public-pages" else "지금은 K-드라마만 API v2에서 받은 값입니다. ")
        + f'<a href="{esc(kd["genrank_url"])}" target="_blank" rel="noopener">GenRank.com K-드라마 순위 ↗</a></p>'
        "</div></section>\n"
    )


def _min_cover() -> list[str]:
    """OTT에 있는 1위 작품을 모두 덮는 최소 OTT 조합(2^7 탐색)."""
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


def sharecard_html() -> str:
    """내 성적표(입장권) 이미지 저장 — 캔버스 미리보기 + PNG 저장 + 문구 복사."""
    watch, free, miss = default_counts()
    return (
        '<section class="share" id="sharecard" aria-labelledby="shareTitle" data-site-url="' + esc(ORIGIN_SHORT) + '">'
        '<div class="wrap"><div class="share__in">'
        '<div class="share__prev">'
        '<canvas class="share__canvas" id="shareCanvas" width="1080" height="1350" role="img" '
        'aria-label="내 OTT 성적표 입장권 이미지 미리보기"></canvas>'
        "</div>"
        '<div class="share__body">'
        '<p class="eyebrow">내 성적표 저장 · 1080×1350 PNG</p>'
        '<h2 class="sec__title" id="shareTitle">이 결과를 입장권 한 장으로</h2>'
        f'<p class="share__line" id="shareLine"><span class="share__scope">국내 OTT 전체 기준</span> '
        f'AI 6곳이 1위로 뽑은 {len(TOP1)}편 중 <strong>{miss}편 못 봄</strong> — OTT를 고르면 「내 OTT: 넷플릭스」처럼 그림과 문구가 바로 바뀝니다.</p>'
        '<div class="share__acts">'
        '<button class="btn btn--primary share__save" id="shareSave" type="button">성적표 이미지 저장 <span>PNG 1080×1350</span></button>'
        '<button class="btn" id="shareCopy" type="button">성적표 문구 복사</button>'
        '<button class="btn" id="shareNative" type="button" hidden>공유…</button>'
        "</div>"
        '<p class="share__status" id="shareStatus" role="status" aria-live="polite"></p>'
        "</div>"
        "</div></div></section>\n"
    )


def marginal_html() -> str:
    """OTT 1개 더 구독하면? — 관 추가 계산기 껍데기(첫 HTML에는 OTT 7곳 1위 편수로 채워 둔다)."""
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
        titles = [w["title"] for w in TOP1 if k in w["ott_keys"]]
        newtxt = (" · ".join(titles[:2]) + (f" 외 {len(titles) - 2}편" if len(titles) > 2 else "")) if titles else "새로 열리는 1위 없음"
        rows.append(
            f'<li class="mrow"><button class="mrow__btn{" mrow__btn--zero" if not n else ""}" type="button" data-add-ott="{esc(k)}" aria-pressed="false" '
            f'aria-label="{esc(o["name"])} 추가 — 1위 {n}편 새로 열림, 1~5위 {all_counts.get(k, 0)}편">'
            f'<span class="mrow__name">{esc(o["name"])}</span>'
            f'<span class="mrow__gain"><span class="mrow__delta"><b>+{n}</b>편 열림</span>'
            f'<span class="mrow__track"><i style="width:{pct}%"></i></span>'
            f'<small>1~5위 +{all_counts.get(k, 0)}편</small></span>'
            f'<span class="mrow__new">{esc(newtxt)}</span>'
            f'<span class="mrow__cta" aria-hidden="true">추가</span>'
            "</button></li>"
        )
    cover = _min_cover()
    cover_names = " · ".join(OTT_NAME[k] for k in cover)
    no_ott = len(STATS["top1_no_ott"])
    return (
        '<section class="sec addone" id="addone" aria-labelledby="addOneTitle"><div class="wrap">'
        '<p class="eyebrow">관 추가하기</p>'
        '<h2 class="sec__title" id="addOneTitle">OTT 한 곳을 더하면, 1위가 몇 편 새로 열릴까</h2>'
        '<p class="sec__lede">지금 고른 OTT를 기준으로 남은 곳마다 <b>새로 열리는 1위</b>를 세어 순서대로 늘어놓았습니다. 한 줄을 누르면 그 자리에서 하나 더해 보고, 또 눌러 빼 볼 수 있습니다.</p>'
        '<div class="marginal__board">'
        '<div class="marginal__now">'
        '<span class="marginal__nowk">지금 구독 중</span>'
        '<div class="marginal__chips" id="addOneNow"><span class="marginal__nochip">아직 없음 — OTT를 하나 고르면 다음 후보를 계산합니다</span></div>'
        '<span class="marginal__count" id="addOneCount"></span>'
        "</div>"
        f'<ol class="mrows" id="addOneList">{"".join(rows)}</ol>'
        '<p class="marginal__empty" id="addOneEmpty" hidden></p>'
        "</div>"
        '<p class="marginal__status" id="addOneStatus" role="status" aria-live="polite"></p>'
        f'<p class="marginal__cover"><b>다 보려면 최소 {len(cover)}곳</b> — OTT에 있는 1위 {len(TOP1) - no_ott}편을 한 번에 보려면 {esc(cover_names)}. '
        f'나머지 {no_ott}편은 국내 OTT에 없습니다.</p>'
        f'<p class="note">계산 기준: GenRank.com {esc(WEEK)} AI 6곳 합의 1위 {len(TOP1)}편과 이 사이트의 OTT 제공 정보'
        + ("(샘플)" if SAMPLE else "(TMDB/JustWatch 실측)")
        + '입니다. "새로 열림"은 지금 고른 OTT에서는 볼 수 없고 그 OTT에는 있는 1위 작품 수입니다. 아래쪽 <b>1~5위까지</b> 수치는 '
        + f'{len(WORKS)}편 전체 기준입니다. 출처: GenRank.com</p>'
        "</div></section>\n"
    )


def data_section() -> str:
    oo = STATS["top1_by_ott"]
    by_ott = " · ".join(f"{OTT_NAME[k]} {v}편" for k, v in oo.items())
    unchecked = [w for w in WORKS if w.get("availability_checked") is False]
    unchecked_note = (
        f' TMDB에서 작품을 찾지 못한 {len(unchecked)}편({" · ".join("「" + esc(w["title"]) + "」" for w in unchecked[:10])})은 '
        f'"확인 안 됨"으로 표시하고 없음으로 세지 않습니다.'
        if unchecked else ""
    )
    tmdb_note = (
        f'<p class="note">OTT 제공 정보는 TMDB/JustWatch 국내(KR) 제공처 기준입니다. TMDB 국내 제공처 목록에 라프텔과 유튜브가 없어 라프텔은 0편으로 표시되고 유튜브 무료 공개는 잡히지 않습니다.{unchecked_note}</p>'
        if not SAMPLE else ""
    )
    return (
        '<section class="sec" id="data" aria-labelledby="dataTitle"><div class="wrap">'
        '<p class="eyebrow">데이터</p>'
        '<h2 class="sec__title" id="dataTitle">어디서 왔고, 언제 다시 바뀌는가</h2>'
        '<dl class="facts">'
        f"<dt>순위·질문·표심</dt><dd>GenRank.com 한국어 지수 {esc(WEEK)} ({esc(EDITION)} 에디션) · 방법론 {esc(METHOD)} · "
        + ("공개 페이지에서 2026-12-30 확인" if META["genrank_source"] == "public-pages" else "API v2 스냅샷")
        + ' · <a href="https://www.genrank.com/ko-kr/data" target="_blank" rel="noopener">GenRank.com 데이터 &amp; API</a></dd>'
        f"<dt>OTT 제공 정보</dt><dd>{'샘플(가상) · 확인일 ' + esc(META.get('availability_verified_at') or '') + ' · TMDB 키 연결 후 실측으로 교체' if SAMPLE else 'TMDB/JustWatch 실측 · 확인일 ' + esc(META.get('availability_verified_at') or '')}</dd>"
        "<dt>언제 바뀌나</dt><dd>GenRank 한국어 지수는 주간 측정입니다(일요일에 새 주 시작). 이 서비스는 매주 <b>월요일 06:00 KST</b>에 새 주를 읽어 다시 배포합니다. "
        "GenRank API는 일요일에 한도가 낮아(분 10·일 100) 일요일 수집을 피합니다.</dd>"
        "<dt>수치 옆의 측정 주</dt><dd>모든 수치 옆에 측정 주(" + esc(WEEK) + ")와 그 수치가 나온 GenRank.com 페이지 링크를 붙입니다. 점수는 같은 카테고리·같은 주 안에서만 비교합니다.</dd>"
        '<dt>AI 추천의 뜻</dt><dd>"1위"는 6곳이 같은 질문에 그 작품을 가장 자주·앞서 언급했다는 뜻입니다. 품질이나 판매 순위가 아닙니다.</dd>'
        "</dl>"
        f'<p class="note">이번 주 1위 {len(TOP1)}편의 국내 OTT 분포 — {esc(by_ott)}. 한 곳에서만 볼 수 있는 1위 {len(STATS["top1_single_ott"])}편.</p>'
        + tmdb_note +
        '<div class="links">'
        '<a class="btn" href="https://www.genrank.com/ko-kr/contest" target="_blank" rel="noopener">GenRank.com 개발·영상 공모전 2027</a>'
        '<a class="btn" href="https://www.genrank.com/ko-kr/data" target="_blank" rel="noopener">GenRank.com 데이터 &amp; API</a>'
        '<a class="btn" href="https://www.genrank.com/api/v2/docs.md" target="_blank" rel="noopener">API v2 문서</a>'
        "</div>"
        "</div></section>\n"
    )


def finding_html() -> str:
    no_ott = [WORK[i] for i in STATS["top1_no_ott"]]
    parts = []
    for w in no_ott:
        fr = free_offers(w)
        if fr:
            parts.append(f'「{esc(w["title"])}」{particle_eun(w["title"])} {esc(offer_names(fr)[0])}에 무료 공개')
        else:
            parts.append(f'「{esc(w["title"])}」{particle_eun(w["title"])} 어디에도 없음')
    by_ott = STATS["top1_by_ott"]
    top_ott_key = max(by_ott, key=lambda k: by_ott[k])
    changed = STATS["changed_top1"]
    chg = ""
    if changed:
        c = changed[0]
        chg = f' <b>이번 주 1위가 바뀐 곳</b>: {esc(c["category_label"])} — {esc(c["old_title"] or "")} → {esc(c["new_title"])}.'
    return (
        '<section class="wrap finding" aria-labelledby="findingTitle">'
        '<div class="finding__box">'
        '<p class="finding__num" aria-hidden="true">'
        f'{len(no_ott)}<small>/{len(TOP1)}</small><span>국내 OTT 어디에도 없음</span></p>'
        '<div class="finding__body">'
        '<h2 class="finding__title" id="findingTitle">이번 주 발견</h2>'
        f'<p class="finding__main">AI 6곳이 1위로 뽑은 {len(TOP1)}편 가운데 <strong>{len(no_ott)}편</strong>은 국내 OTT 어디에도 없습니다.'
        + (" " + " · ".join(parts) + "." if parts else "")
        + "</p>"
        f'<p class="finding__sub"><b>{esc(OTT_NAME[top_ott_key])}</b> 하나로 {len(TOP1)}편 중 {by_ott[top_ott_key]}편을 볼 수 있고, '
        f'{len(STATS["top1_single_ott"])}편은 한 곳에서만 볼 수 있습니다.{chg}</p>'
        "</div></div></section>\n"
    )


def seatmap_html() -> str:
    """9석 미니 상영관 좌석표(SSR 기본 상태) — SCREEN 아래 3×3, 좌석 1개 = 이번 주 1위 1편."""
    rows = []
    for r_i, letter in enumerate("ABC"):
        seats = []
        for c_i in range(3):
            i = r_i * 3 + c_i
            w = TOP1[i]
            p = w["appearances"][0]
            a = default_avail(w)
            code = f"{letter}{c_i + 1}"
            tag = CAT_TAG.get(p["category"], p["category_label"][:4])
            label = f'{code} 좌석 · {w["title"]} · {p["category_label"]} 1위 · {a["k"]} · {a["v"]}'
            seats.append(
                f'<button class="seat seat--{a["cls"]}" type="button" data-seat="{esc(w["id"])}" '
                f'aria-label="{esc(label)}" aria-haspopup="dialog" aria-controls="drawer">'
                f'<span class="seat__top"><span class="seat__code">{code}</span><span class="seat__cat">{esc(tag)}</span></span>'
                f'<span class="seat__title">{esc(w["title"])}</span></button>'
            )
        rows.append(
            f'<div class="seatrow"><span class="seatrow__lbl" aria-hidden="true">{letter}</span>{"".join(seats)}</div>'
        )
    return "".join(rows)


def book_html() -> str:
    watch, free, miss = default_counts()
    return (
        '<aside class="book" aria-label="9석 좌석 현황판">'
        '<div class="book__top"><span class="book__tag">SCREEN 01</span>'
        f'<span class="book__week">{esc(WEEK)} · 1위 {len(TOP1)}편</span></div>'
        '<div class="screen" aria-hidden="true"></div>'
        '<p class="screen__lbl" aria-hidden="true">SCREEN</p>'
        f'<div class="seats" id="seatmap" role="group" aria-label="AI 6곳 합의 1위 {len(TOP1)}편 좌석표 — 좌석을 누르면 작품 정보가 열립니다">'
        f"{seatmap_html()}</div>"
        '<div class="legend" aria-label="좌석 색 범례">'
        '<span><i class="lg lg--on"></i>볼 수 있음</span>'
        '<span><i class="lg lg--free"></i>무료</span>'
        '<span><i class="lg lg--off"></i>못 봄</span>'
        "</div>"
        '<div class="book__figs">'
        f'<div class="fig fig--on"><span class="fig__num" id="cntWatch">{watch}</span><span class="fig__lbl">볼 수 있음</span></div>'
        f'<div class="fig fig--off"><span class="fig__num" id="cntMiss">{miss}</span><span class="fig__lbl">못 봄</span></div>'
        f'<div class="fig fig--free"><span class="fig__num" id="cntFree">{free}</span><span class="fig__lbl">무료</span></div>'
        "</div>"
        '<div class="ratio" aria-hidden="true">'
        f'<span class="ratio__seg ratio__seg--on" id="barOn" style="flex-grow:{watch}"></span>'
        f'<span class="ratio__seg ratio__seg--free" id="barFree" style="flex-grow:{free}"></span>'
        f'<span class="ratio__seg ratio__seg--off" id="barOff" style="flex-grow:{miss}"></span>'
        "</div>"
        '<p class="book__scope" id="boardScope">OTT를 아직 고르지 않음 — 국내 OTT 전체 기준</p>'
        f'<p class="book__line" id="boardLine">OTT를 하나 고르면 내 기준으로 바로 다시 셉니다. 아래 <strong>{len(TOP1)}편</strong>의 국내 제공 현황을 먼저 보여 드립니다.</p>'
        "</aside>"
    )


# ─────────────────────────────────────────────────────────────
# 페이지 쓰기
# ─────────────────────────────────────────────────────────────

def write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_home():
    title = f"{SITE['name']} — AI 6곳이 1위로 뽑은 {len(TOP1)}편, 내 OTT에 있나?"
    no_ott = len(STATS["top1_no_ott"])
    watch, free, miss = default_counts()
    desc = (
        f"GenRank.com {WEEK}. AI 6곳이 1위로 뽑은 드라마·애니·예능 {len(TOP1)}편 가운데 "
        f"내 OTT에서 지금 볼 수 있는 것과 없는 것을 9석 좌석표와 상영시간표로 가려 주고, 볼 수 있으면 ▶ 바로 보기로 잇습니다. "
        f"{len(TOP1)}편 중 {no_ott}편은 국내 OTT 어디에도 없습니다."
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"AI 6곳이 1위로 뽑은 작품 {len(TOP1)}편 ({WEEK})",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": w["title"], "url": f"{PUBLIC_ORIGIN}/w/{w['id']}/"}
            for i, w in enumerate(TOP1)
        ],
    }
    chips = "".join(
        f'<button class="chip" type="button" data-ott="{esc(o["key"])}" aria-pressed="false">{esc(o["name"])}</button>' for o in OTTS
    )
    chips += '<button class="chip chip--none" type="button" data-ott="none" aria-pressed="false">다 없다</button>'
    tabs = (
        f'<button class="tab" type="button" data-status="all" aria-pressed="true">전체 <span>{len(TOP1)}</span></button>'
        f'<button class="tab" type="button" data-status="watch" aria-pressed="false">볼 수 있음 <span>{watch}</span></button>'
        f'<button class="tab" type="button" data-status="miss" aria-pressed="false">못 봄 <span>{miss}</span></button>'
        f'<button class="tab" type="button" data-status="free" aria-pressed="false">무료 <span>{free}</span></button>'
    )
    pills = '<button class="pill" type="button" data-group="all" aria-pressed="true">전체</button>' + "".join(
        f'<button class="pill" type="button" data-group="{esc(g["key"])}" aria-pressed="false">{esc(g["label"])}</button>' for g in GROUPS
    )
    tickets = "".join(ticket_ssr(w, "") for w in TOP1)
    body = (
        '<a class="skip" href="#list">상영표로 건너뛰기</a>\n'
        + modebar()
        + topbar("")
        + "<main>\n"
        '<section class="hero" id="top"><div class="wrap hero__in">'
        '<div class="hero__lead">'
        f'<p class="kicker"><span class="kicker__tag">{esc(WEEK)}</span><span>AI 6곳 합의 1위 <b>{len(TOP1)}편</b></span><span class="kicker__sep" aria-hidden="true"></span><span>출처 GenRank.com</span></p>'
        f'<h1 class="hero__h1" id="h1">AI 6곳이 1위로 뽑은 {len(TOP1)}편,<br><span class="hero__em" id="heroOtt">내 OTT</span>에서 지금 볼 수 있나?</h1>'
        f'<p class="hero__lede">OTT를 고르면 GenRank.com이 AI 6곳의 답을 합산해 1위로 꼽은 {len(TOP1)}편 가운데 '
        "<b>지금 볼 수 있는 좌석</b>과 <b>없는 좌석</b>을 9석 좌석표로 바로 가려 드립니다.</p>"
        '<div class="picker" role="group" aria-labelledby="pickerLabel">'
        '<p class="picker__label" id="pickerLabel">내 OTT 선택 <span class="picker__hint">여러 곳 고를 수 있어요 · 이 기기에 저장됩니다</span></p>'
        f'<div class="chips" id="ottChips">{chips}</div>'
        "</div>"
        f'<p class="hero__meta"><span>GenRank.com 한국어 지수 {esc(WEEK)}</span><span>방법론 {esc(METHOD)}</span>'
        f'<span>OTT 정보 {"샘플(가상)" if SAMPLE else "TMDB 실측"} · 확인일 {esc(META.get("availability_verified_at") or "")}</span></p>'
        "</div>"
        + book_html()
        + "</div></section>\n"
        + finding_html()
        + '<section class="feed" id="list" aria-labelledby="listTitle">'
        '<div class="wrap feed__head">'
        '<div class="feed__headl"><p class="eyebrow">이번 주 상영표</p>'
        f'<h2 class="sec__title" id="listTitle">이번 주 1위 <span class="sec__count" id="listCount">{len(TOP1)}편</span></h2></div>'
        '<div class="switch" role="group" aria-label="범위">'
        '<button class="seg" type="button" data-scope="top1" aria-pressed="true">1위만</button>'
        '<button class="seg" type="button" data-scope="all" aria-pressed="false">1~5위까지</button>'
        "</div></div>"
        '<div class="filterbar"><div class="wrap filterbar__in">'
        f'<div class="tabs" role="group" aria-label="상태">{tabs}</div>'
        f'<div class="groups" role="group" aria-label="분야">{pills}</div>'
        "</div></div>"
        '<div class="wrap feed__body">'
        f'<ol class="shows" id="tickets">{tickets}</ol>'
        '<div class="empty" id="empty" hidden><p class="empty__kicker" id="emptyKicker"></p><p class="empty__title" id="emptyTitle"></p><p class="empty__txt" id="emptyTxt"></p>'
        '<div class="empty__actions" id="emptyActions"></div><p class="empty__sub" id="fallbackTitle" hidden></p><ul class="fallback" id="fallback"></ul></div>'
        '<p class="feed__note"><b>AI 6곳 합의도</b> — 6칸 막대는 AI 6곳이 답변에서 그 작품을 언급한 횟수(공개된 K-드라마 상위 10편만 표시 · 0회는 빈칸). '
        '자세한 표심은 <a href="#taste">6곳의 답</a>에서.</p>'
        "</div></section>\n"
        '<p class="sr-only" id="srStatus" role="status" aria-live="polite" aria-atomic="true"></p>'
        + marginal_html()
        + sharecard_html()
        + taste_section("")
        + data_section()
        + "</main>\n"
        + footer("")
        + drawer_shell("")
        + "<noscript><div class=\"wrap\"><p class=\"note\">OTT 선택과 필터는 JavaScript가 켜져 있을 때 동작합니다. "
        "OTT별 페이지(" + " · ".join(f'<a href="ott/{esc(o["key"])}/index.html">{esc(o["name"])}</a>' for o in OTTS) + ")는 스크립트 없이도 열립니다.</p></div></noscript>\n"
        + script_tags("", dataset=DATA)
    )
    html_doc = (
        head(title, desc, "", "index.html", "home", jsonld=ld)
        + '<body class="page page--home" data-page="home">\n'
        + body
        + "</body>\n</html>\n"
    )
    write(ROOT / "index.html", html_doc)


def build_category(cat):
    rel = "../../"
    key = cat["key"]
    top = [WORK[t["work"]] for t in cat["top"]]
    t1 = top[0]
    t1p = t1["appearances"][0]
    title = f"{cat['label']} 1위는 「{t1['title']}」 — AI 6곳이 1위로 뽑은 {cat['label']} ({WEEK})"
    desc = (
        f"GenRank.com {WEEK} 한국어 지수. AI 6곳이 1위로 뽑은 {cat['label']} 1위 「{t1['title']}」({t1p['score']:.1f}점). "
        f"{status_short(t1)}. 1~5위 국내 OTT 현황"
        + (f"과 질문 {len(cat['questions'])}개별 1위, AI 6곳 표심" if cat.get("questions") else "")
        + ". 출처: GenRank.com"
    )
    has_q = bool(cat.get("questions"))
    ld = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"GenRank.com {WEEK} {cat['label']} 순위",
        "itemListElement": [
            {"@type": "ListItem", "position": t["rank"], "name": WORK[t["work"]]["title"], "url": f"{PUBLIC_ORIGIN}/w/{t['work']}/"}
            for t in cat["top"]
        ],
    }
    items = "".join(mini_row(w, rel) for w in top)
    qblock = ""
    if has_q:
        distinct = len({q["top3"][0][0] for q in cat["questions"]})
        qblock = (
            '<section class="subsec">'
            '<h2 class="subsec__title">AI 6곳 합의 vs 불일치</h2>'
            + questions_block(cat, rel)
            + f'<p class="note"><a href="{rel}q/{esc(key)}/index.html">질문별 기록 전체 보기 →</a></p>'
            + "</section>"
        )
    mblock = ""
    if cat.get("model_mentions"):
        mblock = (
            '<section class="subsec" id="taste"><h2 class="subsec__title">AI 6곳 표심</h2>'
            f"{matrix_html(cat)}"
            f'<p class="note">{esc(cat["label"])} 상위 10개 작품을 6곳이 각각 몇 번 언급했는지 보여 줍니다. 0인 칸이 곧 불일치입니다. 출처: GenRank.com {esc(WEEK)}.</p>'
            "</section>"
        )
    siblings = [c for c in CATS if c["group"] == cat["group"] and c["key"] != key]
    sib_html = ""
    if siblings:
        sib_html = (
            '<section class="subsec"><h2 class="subsec__title">같은 분야</h2><div class="links">'
            + "".join(
                f'<a class="btn" href="{rel}c/{esc(c["key"])}/index.html">{esc(c["label"])} 1위 「{esc(WORK[c["top"][0]["work"]]["title"])}」</a>'
                for c in siblings
            )
            + "</div></section>"
        )
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + modebar() + topbar(rel) +
        '<main><div class="wrap sub" id="top">'
        f'<nav class="crumb" aria-label="위치"><a href="{rel}index.html">홈</a><span aria-hidden="true">/</span>'
        f'<a href="{rel}index.html">{esc(GROUP_LABEL.get(cat["group"], ""))}</a><span aria-hidden="true">/</span><span>{esc(cat["label"])}</span></nav>'
        f'<h1 class="sub__h1">AI 6곳이 1위로 뽑은 {esc(cat["label"])}</h1>'
        '<p class="sub__meta">'
        f'<span>GenRank.com <b>{esc(WEEK)}</b> ({esc(EDITION)})</span>'
        f'<span>질문 <b>{esc(cat.get("question_count") or "")}</b>개 합산</span>'
        f'<span>브랜드 <b>{esc(cat.get("brand_count") or "")}</b>개 순위</span>'
        f'<span>방법론 {esc(METHOD)}</span>'
        f'<span><a href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 원문 순위 ↗</a></span>'
        "</p>"
        f'<p class="sub__lede">1위는 「{esc(t1["title"])}」 ({t1p["score"]:.1f}점). {esc(status_short(t1))}. '
        "아래 1~5위의 국내 OTT 제공 현황은 " + ("샘플(가상) · 확인일 " + esc(META.get("availability_verified_at") or "") if SAMPLE else "TMDB 실측 · 확인일 " + esc(META.get("availability_verified_at") or "")) + "입니다.</p>"
        f'<ol class="minilist" style="margin-top:26px">{items}</ol>'
        + qblock + mblock +
        '<section class="subsec"><p class="note">출처: GenRank.com · '
        f'<a href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 「{esc(cat["label"])}」 순위 ({esc(WEEK)}) ↗</a></p>'
        f'<div class="links"><a class="btn btn--primary" href="{rel}index.html">홈에서 내 OTT로 1위 거르기</a>'
        + (f'<a class="btn" href="{rel}q/{esc(key)}/index.html">질문 {len(cat["questions"])}개 기록</a>' if has_q else "")
        + "</div></section>"
        + sib_html +
        "</div></main>\n" + footer(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"c/{key}/", f"c-{key}", jsonld=ld) + f'<body class="page page--category" data-page="category">\n' + body + "</body>\n</html>\n"
    write(ROOT / "c" / key / "index.html", doc)


def build_work(w):
    rel = "../../"
    p = w["appearances"][0]
    cat = CAT[p["category"]]
    a = default_avail(w)
    title = f"{w['title']} 어디서 봐? — {status_short(w)} (AI 6곳 {p['category_label']} {p['rank']}위, {WEEK})"
    desc = (
        f"GenRank.com {WEEK}. AI 6곳이 {p['category_label']} {p['rank']}위로 뽑은 「{w['title']}」. {status_short(w)}. "
        + (w.get("note") + ". " if w.get("note") else "")
        + "OTT별 보기 링크와 AI 6곳 표심, GenRank.com 원문 링크. 출처: GenRank.com"
    )
    ld = {
        "@context": "https://schema.org",
        "@type": "TVSeries" if p["group"] in ("kdrama", "global", "anime") or p["category"].endswith(("talk", "variety", "reality", "docseries")) else "CreativeWork",
        "name": w["title"],
        "url": f"{PUBLIC_ORIGIN}/w/{w['id']}/",
        "inLanguage": "ko-KR",
        "description": desc,
    }
    # 판정 상자
    if a["cls"] in ("on", "free"):
        vb_cls = "verdictbox--on"
        state = "지금 볼 수 있습니다" if a["cls"] == "on" else "무료로 볼 수 있습니다"
        sub = " · ".join(offer_names(a["matched"])) + ("에서 구독으로 볼 수 있습니다." if a["cls"] == "on" else "에서 무료로 공개 중입니다.") + (" OTT에는 없습니다." if a["cls"] == "free" and not ott_offers(w) else "")
    elif w.get("availability_checked") is False:
        vb_cls = "verdictbox--off"
        state = "OTT 제공 정보를 확인하지 못했습니다"
        sub = "TMDB에서 이 작품을 찾지 못해 국내 OTT 제공 정보를 확인하지 못했습니다. 있는지 없는지 단정하지 않습니다."
    else:
        vb_cls = "verdictbox--off"
        state = "국내 OTT에서 볼 수 없습니다"
        sub = "국내 OTT 제공 정보가 확인되지 않았습니다. 제공처가 생기면 주 1회 갱신에서 반영됩니다."
    offers_html = ""
    if w["offers"]:
        rows = []
        for o in sorted(w["offers"], key=lambda x: 0 if x["ott"] in OTT_KEYS else 1):
            cls = "play play--free" if o["kind"] in ("free", "ads") else "play"
            rows.append(
                '<li class="offer">'
                f'<div><span class="offer__ott">{esc(OTT_NAME[o["ott"]])}</span><span class="offer__kind">{esc(o["kind_label"])}'
                + (f' · {esc(o["note"])}' if o.get("note") else "")
                + "</div>"
                f'<a class="{cls}" href="{esc(o["url"])}" target="_blank" rel="noopener">{SVG_PLAY}{esc(OTT_NAME[o["ott"]] + " · 바로 보기")}</a>'
                "</li>"
            )
        offers_html = f'<ul class="offers">{"".join(rows)}</ul>'
    else:
        offers_html = (
            '<ul class="offers"><li class="offer"><div>'
            '<span class="offer__ott">확인된 곳 없음</span>'
            '<span class="offer__kind">국내 OTT 제공 정보 확인 안 됨 · 확인일 ' + esc(w["availability_verified_at"] or "") + "</span></div>"
            f'<a class="play play--ghost" href="{esc(w["genrank_url"])}" target="_blank" rel="noopener">GenRank.com에서 이 작품 보기 ↗</a></li></ul>'
        )
    sample_note = (
        '<p class="verdictbox__note">샘플 모드 — OTT 제공 정보는 아직 가상(샘플)이며 TMDB 키 연결 후 실측으로 바뀝니다. 확인일 '
        + esc(w["availability_verified_at"] or "") + ".</p>"
        if w["availability_source"] == "sample" else
        '<p class="verdictbox__note">OTT 제공 정보 확인일 ' + esc(w["availability_verified_at"] or "") + " (TMDB/JustWatch).</p>"
    )
    # 표심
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
                    alpha = 0.10 + 0.72 * (c / (maxc or 1))
                    clr = "var(--on-ink)" if alpha >= 0.5 else "var(--ink)"
                    tds += f'<td class="hot" style="background:rgba(var(--heat-rgb),{alpha:.2f});color:{clr}">{c}</td>'
            mentioned = sum(1 for c in row["counts"] if c > 0)
            vote = (
                '<section class="subsec"><h2 class="subsec__title">AI 6곳 표심</h2>'
                f'<p class="subsec__h">{esc(cat["label"])} · {esc(mm["unit"])} ({esc(mm["window"])})</p>'
                f'<div style="overflow-x:auto"><table class="dw__votes"><thead><tr><th scope="col">작품</th>{th}</tr></thead>'
                f'<tbody><tr><th scope="row">{esc(w["title"])}</th>{tds}</tr></tbody></table></div>'
                f'<p class="note">6곳 중 {mentioned}곳이 답변에서 이 작품을 언급했습니다. '
                f'<a href="{rel}c/{esc(cat["key"])}/index.html#taste">{esc(cat["label"])} 표심 전체 보기 →</a></p></section>'
            )
    # 같은 카테고리 1~5위
    sibs = "".join(mini_row(WORK[t["work"]], rel) for t in cat["top"])
    apps = ""
    if len(w["appearances"]) > 1:
        app_rows = "".join(
            f'<li class="mini"><span class="mini__rank{" mini__rank--1" if x["rank"] == 1 else ""}">{x["rank"]}</span>'
            f'<span class="mini__t"><a href="{rel}c/{esc(x["category"])}/index.html">{esc(x["category_label"])}</a></span>'
            f'<span class="mini__meta">점수 {x["score"]:.1f}</span></li>'
            for x in w["appearances"]
        )
        apps = f'<section class="subsec"><h2 class="subsec__title">이 작품이 오른 카테고리</h2><ul class="minilist">{app_rows}</ul></section>'
    # 왜 1위였나 — 실제 값만으로 만든 에디토리얼 시트
    catqs = cat.get("questions") or []
    t1_q = sum(1 for q in catqs if q["top3"][0][0] == w["title"]) if catqs else None
    prev = p.get("previous_rank")
    prev_big = f"{prev}위" if prev else "—"
    prev_small = f"지난주 {prev}위 → {p['rank']}위" if prev and prev != p["rank"] else ("순위 유지" if prev else "지난주 기록 없음")
    if catqs:
        why_note = (
            f'이 분야 질문 {len(catqs)}개 가운데 이 작품이 1위로 꼽힌 질문은 <b>{t1_q}개</b>입니다. '
            f"질문마다 1위가 어떻게 바뀌는지는 <a href=\"{rel}q/{esc(cat['key'])}/index.html\">질문 {len(catqs)}개 보드</a>에서 보실 수 있습니다. "
            f"질문별 상위 3개는 GenRank.com {esc(WEEK)} 질문 결과에서 확인한 값입니다."
        )
    else:
        why_note = (
            f"이 분야는 GenRank.com이 질문 {esc(cat.get('question_count') or '—')}개를 AI 6곳에 묻고 답을 합산해 순위를 냅니다. "
            "질문별 상세는 K-드라마만 제공하며, 다른 분야는 지어내지 않습니다."
        )
    why = (
        '<section class="subsec"><h2 class="subsec__title">왜 1위였나</h2>'
        '<div class="sheet">'
        f'<div class="sheet__cell"><span class="sheet__k">순위 · 점수</span><span class="sheet__v">{esc(p["category_label"])} {p["rank"]}위<small>점수 {p["score"]:.1f}</small></span></div>'
        f'<div class="sheet__cell"><span class="sheet__k">지난주 대비</span><span class="sheet__v">{esc(prev_big)}<small>{esc(prev_small)}</small></span></div>'
        f'<div class="sheet__cell"><span class="sheet__k">질문 합산</span><span class="sheet__v">질문 {esc(cat.get("question_count") or "—")}개<small>브랜드 {esc(cat.get("brand_count") or "—")}개</small></span></div>'
        f'<p class="sheet__note">{why_note}</p>'
        "</div></section>"
    )
    first_ott = next((k for k in (w.get("ott_keys") or []) if k in OTT_KEYS), None)
    share_row = (
        '<div class="links">'
        '<button class="btn" type="button" data-copy-url>이 작품 링크 복사</button>'
        + (f'<a class="btn" href="{rel}ott/{esc(first_ott)}/index.html">{esc(OTT_NAME[first_ott])}에서 볼 수 있는 1위</a>' if first_ott else "")
        + '<a class="btn" href="https://twitter.com/intent/tweet?text=' + esc(qs(f"「{w['title']}」 — GenRank.com {WEEK} AI 6곳 {p['category_label']} {p['rank']}위 · 1위인데, 못 봅니다")) + '&url=' + esc(f"{PUBLIC_ORIGIN}/w/{w['id']}/") + '" target="_blank" rel="noopener">X에 공유</a>'
        "</div>"
        '<p class="note" id="copyStatus" role="status" aria-live="polite"></p>'
    )
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + modebar() + topbar(rel) +
        '<main><div class="wrap sub" id="top">'
        f'<nav class="crumb" aria-label="위치"><a href="{rel}index.html">홈</a><span aria-hidden="true">/</span>'
        f'<a href="{rel}c/{esc(p["category"])}/index.html">{esc(p["category_label"])}</a><span aria-hidden="true">/</span><span>{esc(w["title"])}</span></nav>'
        f'<h1 class="sub__h1">{esc(w["title"])}</h1>'
        '<p class="sub__meta">'
        f'<span><b>{esc(p["category_label"])} {p["rank"]}위</b></span>'
        f'<span>GenRank 점수 <b>{p["score"]:.1f}</b></span>'
        f'<span>{esc(WEEK)} ({esc(EDITION)})</span>'
        + (f'<span>지난주 {p["previous_rank"]}위</span>' if p.get("previous_rank") else "")
        + (f'<span>{esc(w["year"])}</span>' if w.get("year") else "")
        + (f'<span>{esc(w["note"])}</span>' if w.get("note") else "")
        + "</p>"
        f'<div class="verdictbox {vb_cls}">'
        f'<p class="verdictbox__state">{esc(state)}</p>'
        f'<p class="verdictbox__sub">{esc(sub)}</p>'
        f"{sample_note}"
        f"{offers_html}"
        "</div>"
        + share_row
        + why
        + '<section class="subsec"><h2 class="subsec__title">출처 · 측정 주</h2>'
        '<div class="dw__src">'
        f'<a href="{esc(w["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 「{esc(w["title"])}」 엔티티 ({esc(WEEK)})<small>이 작품이 언급된 질문·답변·순위 기록</small></a>'
        f'<a href="{esc(p["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 「{esc(p["category_label"])}」 카테고리 순위 ({esc(WEEK)})<small>질문 {esc(cat.get("question_count") or "")}개 합산 · 1~50위</small></a>'
        + (f'<a href="{rel}q/{esc(cat["key"])}/index.html">「{esc(cat["label"])}」 질문 {len(cat["questions"])}개 — 질문마다 1위</a>' if cat.get("questions") else "")
        + "</div></section>"
        + vote + apps +
        f'<section class="subsec"><h2 class="subsec__title">{esc(p["category_label"])} 1~5위</h2><ol class="minilist">{sibs}</ol>'
        f'<div class="links"><a class="btn btn--primary" href="{rel}index.html">홈에서 내 OTT로 거르기</a>'
        f'<a class="btn" href="{rel}ott/{esc(OTT_KEYS[0])}/index.html">{esc(OTT_NAME[OTT_KEYS[0]])} 1위 보기</a></div></section>'
        f'<p class="note" style="margin-top:30px">출처: <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com</a> · '
        "AI가 추천한 순위는 품질·판매 순위가 아닙니다.</p>"
        "</div></main>\n" + footer(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"w/{w['id']}/", f"w-{w['id']}", jsonld=ld) + '<body class="page page--work" data-page="work">\n' + body + "</body>\n</html>\n"
    write(ROOT / "w" / w["id"] / "index.html", doc)


def build_ott(ott):
    rel = "../../"
    k = ott["key"]
    name = ott["name"]
    watch = [w for w in TOP1 if k in w["ott_keys"]]
    miss = [w for w in TOP1 if k not in w["ott_keys"]]
    rest = [w for w in WORKS if w["appearances"][0]["rank"] > 1 and k in w["ott_keys"]]
    title = f"{name}에서 볼 수 있는 AI 1위 {len(watch)}편 — GenRank.com {WEEK}"
    desc = (
        f"GenRank.com {WEEK}. AI 6곳이 1위로 뽑은 {len(TOP1)}편 가운데 {name}에서 지금 볼 수 있는 1위 {len(watch)}편과 "
        f"없는 {len(miss)}편. 2~5위까지 넓히면 {len(rest)}편. 출처: GenRank.com"
    )
    if watch:
        wlist_html = f'<ol class="minilist">{"".join(mini_row(w, rel) for w in watch)}</ol>'
    else:
        wlist_html = (
            '<div class="empty">'
            f'<p class="empty__kicker">{esc(name)} · 이번 주 1위 0편</p>'
            f'<p class="empty__title">{esc(name)}에서는 이번 주 AI 1위 {len(TOP1)}편을 하나도 볼 수 없습니다</p>'
            f'<p class="empty__txt">아래 “못 봄” 목록에서 어디에 있는지 확인하거나, 2~5위까지 넓히면 {len(rest)}편이 있습니다.</p>'
            f'<div class="empty__actions"><a class="btn btn--primary" href="#rest">2~5위 {len(rest)}편 보기</a>'
            '<a class="btn" href="#other">다른 OTT 보기</a></div>'
            "</div>"
        )
    mlist = "".join(mini_row(w, rel) for w in miss)
    rlist = "".join(mini_row(w, rel) for w in rest)
    others = "".join(
        f'<a class="btn{" btn--primary" if o["key"] == k else ""}" href="{rel}ott/{esc(o["key"])}/index.html">{esc(o["name"])} {len([w for w in TOP1 if o["key"] in w["ott_keys"]])}편</a>'
        for o in OTTS
    )
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + modebar() + topbar(rel) +
        '<main><div class="wrap sub" id="top">'
        f'<nav class="crumb" aria-label="위치"><a href="{rel}index.html">홈</a><span aria-hidden="true">/</span><span>{esc(name)}</span></nav>'
        f'<h1 class="sub__h1">{esc(name)}에서 지금 볼 수 있는<br>AI 1위 {len(watch)}편</h1>'
        f'<p class="sub__meta"><span>GenRank.com <b>{esc(WEEK)}</b></span><span>AI 6곳 합의 1위 <b>{len(TOP1)}</b>편 중</span>'
        f'<a href="{rel}index.html">내 OTT 전부 고르기 →</a></p>'
        f'<p class="sub__lede">{esc(name)}에서 볼 수 있는 1위는 {len(watch)}편, 없는 1위는 {len(miss)}편입니다. '
        "없는 1위는 어디에 있는지 함께 적었습니다. " + ("OTT 제공 정보는 샘플(가상) · 확인일 " + esc(META.get("availability_verified_at") or "") + "." if SAMPLE else "OTT 제공 정보 확인일 " + esc(META.get("availability_verified_at") or "") + ".") + "</p>"
        f'<section class="subsec"><h2 class="subsec__title">볼 수 있음 · {len(watch)}편</h2>{wlist_html}</section>'
        f'<section class="subsec"><h2 class="subsec__title">못 봄 · {len(miss)}편</h2><ol class="minilist">{mlist}</ol></section>'
        f'<section class="subsec" id="rest"><h2 class="subsec__title">2~5위까지 넓히면 · {len(rest)}편</h2><ol class="minilist">{rlist}</ol></section>'
        f'<section class="subsec" id="other"><h2 class="subsec__title">다른 OTT</h2><div class="links">{others}</div></section>'
        f'<p class="note" style="margin-top:30px">출처: <a href="https://www.genrank.com/ko-kr" target="_blank" rel="noopener">GenRank.com</a> · '
        "OTT 제공 정보 확인일 " + esc(META.get("availability_verified_at") or "") + " · AI가 추천한 순위는 품질·판매 순위가 아닙니다.</p>"
        "</div></main>\n" + footer(rel) + script_tags(rel)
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
            f'<span class="qitem__q"><a href="{rel}q/{esc(key)}-{i}/index.html">{esc(q["text"])}</a></span>'
            f'<span class="qitem__a"><span>1위 <b>{esc(q["top3"][0][0])}</b></span><span>2위 {esc(q["top3"][1][0])}</span><span>3위 {esc(q["top3"][2][0])}</span></span></li>'
        )
    distinct = len({q["top3"][0][0] for q in qs_})
    title = f"{cat['label']} 질문 {len(qs_)}개 — 질문마다 1위가 달랐다 (GenRank.com {WEEK})"
    desc = f"GenRank.com {WEEK}, AI 6곳에 {cat['label']} 질문 {len(qs_)}개를 묻고 상위 3개를 정리했습니다. 1위는 {distinct}번 바뀌었습니다. 출처: GenRank.com"
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + modebar() + topbar(rel) +
        '<main><div class="wrap sub" id="top">'
        f'<nav class="crumb"><a href="{rel}index.html">홈</a><span aria-hidden="true">/</span>'
        f'<a href="{rel}c/{esc(key)}/index.html">{esc(cat["label"])}</a><span aria-hidden="true">/</span><span>질문 {len(qs_)}개</span></nav>'
        f'<h1 class="sub__h1">{esc(cat["label"])} 질문 {len(qs_)}개,<br>1위는 {distinct}번 달랐다</h1>'
        f'<p class="sub__meta"><span>GenRank.com <b>{esc(WEEK)}</b></span><span>질문 {len(qs_)}개 · 질문별 상위 3개</span>'
        f'<a href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 원문 ↗</a></p>'
        f'<p class="sub__lede">같은 {esc(cat["label"])} 카테고리라도 어떤 질문을 던지느냐에 따라 AI가 1위로 부르는 작품이 달라집니다. '
        f'카테고리 종합 1위 「{esc(WORK[cat["top"][0]["work"]]["title"])}」가 1위로 꼽힌 질문은 그중 일부입니다.</p>'
        f'<ol class="questions" style="margin-top:24px">{"".join(items)}</ol>'
        f'<div class="links"><a class="btn btn--primary" href="{rel}c/{esc(key)}/index.html">{esc(cat["label"])} 종합 순위 보기</a>'
        f'<a class="btn" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 질문 원문</a></div>'
        f'<p class="note">출처: GenRank.com {esc(WEEK)} · 방법론 {esc(METHOD)}</p>'
        "</div></main>\n" + footer(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, f"q/{key}/", f"q-{key}") + '<body class="page page--q" data-page="q">\n' + body + "</body>\n</html>\n"
    write(ROOT / "q" / key / "index.html", doc)

    for i, q in enumerate(qs_, 1):
        title = f"{q['text']} — AI 6곳 1위는 「{q['top3'][0][0]}」 (GenRank.com {WEEK})"
        desc = (
            f"GenRank.com {WEEK} {cat['label']} 질문. AI 6곳의 답에서 상위 3개는 {q['top3'][0][0]}, {q['top3'][1][0]}, {q['top3'][2][0]}. "
            f"질문 랭킹 점수 {q['rank_score']} · 답변에 나온 브랜드 {q['brands']}개. 출처: GenRank.com"
        )
        trs = ""
        for j, (nm, slug) in enumerate(q["top3"], 1):
            trs += (
                f'<li class="mini"><span class="mini__rank{" mini__rank--1" if j == 1 else ""}">{j}</span>'
                f'<span class="mini__t">{esc(nm)}</span>'
                f'<span class="mini__meta">{esc(cat["label"])} 질문 답변 {j}위</span>'
                f'<span class="mini__side"><a class="mini__play" href="https://www.genrank.com/ko-kr/e/{urllib.parse.quote(slug)}" target="_blank" rel="noopener">GenRank.com에서 보기 ↗</a></span></li>'
            )
        mr = q.get("model_rank", {})
        mr_line = " · ".join(f"{ {'gemini': 'Gemini', 'claude': 'Claude', 'chatgpt': 'ChatGPT'}.get(k, k)} {v}위" for k, v in mr.items())
        mr_note = (f'<p class="note">이 질문의 카테고리 내 질문 순위 — {esc(mr_line)}. (같은 카테고리 질문들 사이에서 이 질문이 AI에게 얼마나 자주·앞서 물어졌는지)</p>'
                   if mr_line else "")
        body = (
            '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + modebar() + topbar(rel) +
            '<main><div class="wrap sub" id="top">'
            f'<nav class="crumb"><a href="{rel}index.html">홈</a><span aria-hidden="true">/</span>'
            f'<a href="{rel}c/{esc(key)}/index.html">{esc(cat["label"])}</a><span aria-hidden="true">/</span>'
            f'<a href="{rel}q/{esc(key)}/index.html">질문 {len(qs_)}개</a><span aria-hidden="true">/</span><span>질문 {i}</span></nav>'
            f'<h1 class="sub__h1">{esc(q["text"])}</h1>'
            f'<p class="sub__meta"><span>GenRank.com <b>{esc(WEEK)}</b></span><span>{esc(cat["label"])} 질문 {i}/{len(qs_)}</span>'
            f'<span>질문 랭킹 점수 <b>{q["rank_score"]}</b></span><span>답변에 나온 브랜드 <b>{q["brands"]}</b>개</span></p>'
            f'<p class="sub__lede">AI 6곳의 답을 합산했을 때 이 질문의 1위는 「{esc(q["top3"][0][0])}」입니다. '
            f'질문별 상위 3개가 나온 그대로입니다. 출처: GenRank.com</p>'
            f'<ol class="minilist" style="margin-top:22px">{trs}</ol>'
            + mr_note +
            f'<div class="links"><a class="btn" href="{rel}q/{esc(key)}/index.html">{esc(cat["label"])} 질문 {len(qs_)}개 전체</a>'
            f'<a class="btn" href="{rel}c/{esc(key)}/index.html">{esc(cat["label"])} 종합 순위</a>'
            f'<a class="btn" href="{esc(cat["genrank_url"])}" target="_blank" rel="noopener">GenRank.com 원문</a></div>'
            f'<p class="note">출처: GenRank.com {esc(WEEK)} · 방법론 {esc(METHOD)}</p>'
            "</div></main>\n" + footer(rel) + script_tags(rel)
        )
        doc = head(title, desc, rel, f"q/{key}-{i}/", f"q-{key}-{i}") + '<body class="page page--q" data-page="q">\n' + body + "</body>\n</html>\n"
        write(ROOT / "q" / f"{key}-{i}" / "index.html", doc)


# ─────────────────────────────────────────────────────────────
# OG 이미지 (1200×630 PNG, Pillow · Pretendard 단일 서체 · 멀티플렉스 입장권)
# ─────────────────────────────────────────────────────────────

OG_DIR = ROOT / "og"
_og_cache = {}


def og_font(weight: int, size: int) -> ImageFont.FreeTypeFont:
    key = (weight, size)
    if key not in _og_cache:
        path = {400: FONT_400, 500: FONT_500, 600: FONT_600, 700: FONT_700, 800: FONT_800}[weight]
        _og_cache[key] = ImageFont.truetype(str(path), size)
    return _og_cache[key]


OG_PAIR = re.compile(r"[「〈(\[][^」〉)\]]*[」〉)\]]|\S+")
OG_DROP_PAREN = re.compile(r"\s*\([^()]*\)\s*$")


def og_title(t: str) -> str:
    """OG 헤드라인용 제목 — 꼬리에 붙은 괄호 설명은 뺀다 (예: '진격의 거인 (애니메이션)' → '진격의 거인')."""
    return OG_DROP_PAREN.sub("", str(t)).strip()


def og_wrap(draw, text, font, maxw, max_lines=2):
    """공백 기준 줄바꿈. 「」〈〉() 안은 한 덩어리로 묶고, 줄 길이를 고르게 맞춘다(최소 제곱 잔여폭)."""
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


def _og_barcode(d, x, y, w, h, seed, fill):
    """실물 입장권 같은 결정적 바코드 — name 해시로 같은 그림은 늘 같게."""
    hsh = hashlib.sha256(seed.encode("utf-8")).digest()
    cx, i = x, 0
    while cx < x + w:
        b = hsh[i % len(hsh)]
        bw = 2 + (b % 4)
        gap = 2 + ((b >> 4) % 3)
        if cx + bw > x + w:
            break
        d.rectangle([cx, y, cx + bw - 1, y + h], fill=fill)
        cx += bw + gap
        i += 1


def _seat_states_for_ott(key: str | None):
    """좌석 9개 색 상태 — None 이면 기본(OTT 미선택: OTT 있으면 on, 무료 free, 나머지 off)."""
    out = []
    for w in TOP1:
        if key is None:
            out.append(default_avail(w)["cls"])
        elif key in w["ott_keys"]:
            out.append("on")
        elif free_offers(w):
            out.append("free")
        else:
            out.append("off")
    return out


def make_og(name, kicker, headline, sub, big=None, big_label=None, seats=None):
    """1200×630 공유 도판 — 화이트 예매 앱 + 시네마 레드 1점 + 오른쪽 멀티플렉스 입장권 카드(Pretendard 단일)."""
    W, H = 1200, 630
    C = OG_COL
    im = Image.new("RGB", (W, H), C["bg"])
    d = ImageDraw.Draw(im)
    M, R = 64, W - 64

    # 맨 위 시네마 레드 신호 띠
    d.rectangle([0, 0, W, 9], fill=C["red"])

    # 헤더 — 로고 마크 + 브랜드(좌) · 주차(우)
    d.rounded_rectangle([M, 38, M + 34, 72], radius=8, fill=C["red"])
    d.rounded_rectangle([M + 6, 44, M + 28, 55], radius=2, fill=C["bg"])
    for sx in (6, 14, 22):
        d.rounded_rectangle([M + sx, 59, M + sx + 5, 66], radius=1, fill=C["bg"])
    d.text((M + 48, 56), "1위인데, 못 봅니다", font=og_font(700, 27), fill=C["ink"], anchor="ls")
    d.text((R, 56), f"제{WEEK} · GenRank.com", font=og_font(600, 19), fill=C["muted"], anchor="rs")
    d.rectangle([M, 90, R, 91], fill=C["line"])

    # 오른쪽 입장권 카드
    CX0, CX1 = 772, R
    CY0, CY1 = 122, 574
    card_w = CX1 - CX0
    d.rounded_rectangle([CX0, CY0, CX1, CY1], radius=26, fill=C["bg"], outline=C["line2"], width=2)
    # 카드 상단 짙은 띠 (위 모서리만 둥글게)
    d.rounded_rectangle([CX0, CY0, CX1, CY0 + 62], radius=26, fill=C["ink"])
    d.rectangle([CX0, CY0 + 34, CX1, CY0 + 62], fill=C["ink"])
    # SCREEN 01 알약 + 주차
    tag_f = og_font(700, 18)
    tw = d.textlength("SCREEN 01", font=tag_f)
    d.rounded_rectangle([CX0 + 18, CY0 + 16, CX0 + 18 + tw + 24, CY0 + 46], radius=15, fill=C["red"])
    d.text((CX0 + 18 + 12, CY0 + 31), "SCREEN 01", font=tag_f, fill=C["bg"], anchor="lm")
    d.text((CX1 - 18, CY0 + 31), WEEK, font=og_font(600, 17), fill=(156, 163, 175), anchor="rm")

    y = CY0 + 78
    if seats:
        sw, sh, gap = (card_w - 2 * 18 - 2 * 10) / 3, 42, 10
        for i, st in enumerate(seats[:9]):
            r_i, c_i = divmod(i, 3)
            sx = CX0 + 18 + c_i * (sw + gap)
            sy = y + r_i * (sh + gap)
            fill = {"on": C["ok"], "free": C["red"], "off": C["off"]}[st]
            d.rounded_rectangle([sx, sy, sx + sw, sy + sh], radius=10, fill=fill)
            tcol = C["bg"] if st != "off" else C["faint"]
            d.text((sx + sw / 2, sy + sh / 2 + 1), str(i + 1), font=og_font(700, 19), fill=tcol, anchor="mm")
        y += 3 * sh + 2 * gap + 16

    big_bottom = CY1 - 74
    if big:
        size = 96
        while size > 40:
            f = og_font(800, size)
            if d.textlength(big, font=f) <= card_w - 44:
                break
            size -= 2
        f = og_font(800, size)
        avail_h = big_bottom - y - (36 if big_label else 0)
        cy = y + avail_h / 2
        d.text(((CX0 + CX1) / 2, cy), big, font=f, fill=C["ink"], anchor="mm")
        if big_label:
            d.text(((CX0 + CX1) / 2, big_bottom - 20), big_label, font=og_font(600, 18), fill=C["muted"], anchor="mm")

    # 카드 하단 절취선 + 바코드
    for bx in range(CX0 + 18, CX1 - 18, 12):
        d.rectangle([bx, CY1 - 56, min(bx + 6, CX1 - 18), CY1 - 56], fill=C["line2"])
    _og_barcode(d, CX0 + 22, CY1 - 44, card_w - 44, 26, name, C["ink"])

    # 왼쪽 글줄
    avail = CX0 - 44 - M
    kf = og_font(700, 18)
    kw = d.textlength(kicker, font=kf)
    d.rounded_rectangle([M, 120, M + min(kw + 28, avail), 152], radius=16, fill=C["surface"])
    d.text((M + 14, 136), kicker, font=kf, fill=C["ok"], anchor="lm")

    size, lines, hf = 64, None, None
    while size >= 34:
        hf = og_font(800, size)
        lines = og_wrap(d, headline, hf, avail, max_lines=2)
        if lines:
            break
        size -= 2
    if not lines:
        size = 34
        hf = og_font(800, size)
        lines = og_wrap(d, headline, hf, avail, max_lines=3) or [str(headline)]
    ty = 176
    for ln in lines:
        d.text((M, ty), ln, font=hf, fill=C["ink"], anchor="la")
        ty += int(size * 1.2)

    sf = og_font(500, 24)
    sub_lines = og_wrap(d, sub, sf, avail, max_lines=2) or [str(sub)[:44]]
    sy = max(ty + 20, 396)
    for ln in sub_lines:
        d.text((M, sy), ln, font=sf, fill=C["muted"], anchor="la")
        sy += 34

    # 왼쪽 하단 — 출처
    d.rectangle([M, 486, CX0 - 44, 487], fill=C["line"])
    d.rounded_rectangle([M, 508, M + 11, 519], radius=3, fill=C["red"])
    d.text((M + 20, 520), "출처: GenRank.com", font=og_font(700, 24), fill=C["ink"], anchor="ls")
    d.text((CX0 - 44, 520), ORIGIN_SHORT, font=og_font(500, 16), fill=C["faint"], anchor="rs")

    # 바닥 고지
    fine = f"AI 추천 1위는 품질·판매 순위가 아님 · GenRank.com 한국어 지수 {WEEK} {METHOD} · OTT 제공 정보는 {'샘플(가상)' if SAMPLE else 'TMDB 실측'}"
    d.text((M, 598), fine, font=og_font(400, 14), fill=C["faint"], anchor="ls")

    out = OG_DIR / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, optimize=True)
    return out


def build_og():
    if OG_DIR.exists():
        shutil.rmtree(OG_DIR)
    OG_DIR.mkdir(parents=True, exist_ok=True)
    no_ott = len(STATS["top1_no_ott"])
    watch, free, miss = default_counts()
    make_og(
        "home",
        f"GenRank.com {WEEK} · AI 6곳 합의 1위 {len(TOP1)}편",
        "AI 6곳이 1위로 뽑은 9편,\n내 OTT에 있나?",
        f"{len(TOP1)}편 중 {no_ott}편은 국내 OTT 어디에도 없습니다 · 무료 {free}편",
        big=f"{watch}/{len(TOP1)}", big_label=f"지금 볼 수 있음 · 무료 {free} · 못 봄 {miss}",
        seats=_seat_states_for_ott(None),
    )
    for cat in CATS:
        t1 = WORK[cat["top"][0]["work"]]
        make_og(f"c-{cat['key']}", f"{cat['label']} 1위 · GenRank.com {WEEK}", f"「{og_title(t1['title'])}」", status_short(t1), big="1위", big_label=f"{cat['label']} · AI 6곳 합의")
    for w in WORKS:
        p = w["appearances"][0]
        make_og(f"w-{w['id']}", f"{p['category_label']} {p['rank']}위 · GenRank.com {WEEK}", og_title(w["title"]), status_short(w), big=f"{p['rank']}위", big_label=f"{p['category_label']} · AI 6곳")
    for ott in OTTS:
        states = _seat_states_for_ott(ott["key"])
        watch_w = states.count("on")
        free_n, off_n = states.count("free"), states.count("off")
        sub = f"{len(TOP1)}편 모두 지금은 볼 수 없습니다" if not watch_w else f"{len(TOP1)}편 중 {watch_w}편은 지금 볼 수 있고, {len(TOP1) - watch_w}편은 없습니다"
        make_og(
            f"ott-{ott['key']}", f"GenRank.com {WEEK} · AI 6곳 합의 1위 {len(TOP1)}편", f"{ott['name']}에서 볼 수 있는 1위", sub,
            big=f"{watch_w}/{len(TOP1)}", big_label=f"지금 볼 수 있음 · 무료 {free_n} · 못 봄 {off_n}", seats=states,
        )
    for cat in CATS:
        if cat.get("questions"):
            nq = len(cat["questions"])
            nd = len({q["top3"][0][0] for q in cat["questions"]})
            make_og(f"q-{cat['key']}", f"{cat['label']} 질문 {nq}개 · GenRank.com {WEEK}", f"질문 {nq}개, 1위는 {nd}번 달랐다", "질문마다 1위가 바뀐 기록", big=f"Q{nq}", big_label=f"{cat['label']} · 1위 {nd}번 변경")
            for i, q in enumerate(cat["questions"], 1):
                make_og(f"q-{cat['key']}-{i}", f"GenRank.com {WEEK} · {cat['label']} 질문 {i}/{nq}", q["text"], f"1위 「{og_title(q['top3'][0][0])}」 · 2위 {og_title(q['top3'][1][0])} · 3위 {og_title(q['top3'][2][0])}", big=f"Q{i}", big_label=f"{cat['label']} 질문 {i}/{nq}")


def build_sitemap():
    urls = ["index.html"]
    urls += [f"c/{c['key']}/" for c in CATS]
    urls += [f"w/{w['id']}/" for w in WORKS]
    urls += [f"ott/{o['key']}/" for o in OTTS]
    for c in CATS:
        if c.get("questions"):
            urls.append(f"q/{c['key']}/")
            urls += [f"q/{c['key']}-{i}/" for i in range(1, len(c["questions"]) + 1)]
    entries = []
    for u in urls:
        loc = f"{PUBLIC_ORIGIN}/" + (u if u.endswith("/") else u)
        entries.append(f"  <url><loc>{esc(loc)}</loc></url>")
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(entries) + "\n</urlset>\n"
    write(ROOT / "sitemap.xml", sitemap)
    robots = f"User-agent: *\nAllow: /\n\nSitemap: {PUBLIC_ORIGIN}/sitemap.xml\n"
    write(ROOT / "robots.txt", robots)
    return len(urls)


def build_favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28">'
        '<rect width="28" height="28" rx="7" fill="#DC2626"/>'
        '<rect x="5" y="6.5" width="18" height="8.5" rx="1.6" fill="#fff"/>'
        '<rect x="5" y="17" width="5" height="4.5" rx="1.2" fill="#fff"/>'
        '<rect x="11.5" y="17" width="5" height="4.5" rx="1.2" fill="#fff"/>'
        '<rect x="18" y="17" width="5" height="4.5" rx="1.2" fill="#fff"/>'
        "</svg>\n"
    )
    write(ROOT / "assets/favicon.svg", svg)


def build_404():
    # 404 는 어느 깊이의 주소에서도 열릴 수 있어(GitHub Pages 가 요청 경로 끝에 그대로 보여 준다)
    # 모든 자산·링크를 배포 원본의 절대 주소로 박는다.
    rel = f"{PUBLIC_ORIGIN}/"
    title = "그 쪽에는 아무것도 없습니다 (404) — 1위인데, 못 봅니다"
    desc = "찾으시는 주소가 없습니다. 홈에서 내 OTT로 AI 6곳 1위를 거르거나, 이번 주 1위 목록과 OTT별 페이지로 이어서 보세요."
    rows = "".join(mini_row(w, rel) for w in TOP1)
    ott_links = "".join(
        f'<a class="btn" href="{rel}ott/{esc(o["key"])}/index.html">{esc(o["name"])} {STATS["top1_by_ott"].get(o["key"], 0)}편</a>' for o in OTTS
    )
    body = (
        '<a class="skip" href="#top">본문으로 건너뛰기</a>\n' + topbar(rel) +
        '<main class="p404" id="top"><div class="wrap sub">'
        '<p class="eyebrow">404 · 상영 없는 자리</p>'
        '<h1 class="sub__h1">그 쪽에는 아무것도 없습니다</h1>'
        '<p class="sub__lede">주소가 바뀌었거나, 이번 주 지수에서 빠졌거나, 오타일 수 있습니다. 대신 아래에서 바로 이어서 보세요.</p>'
        '<div class="p404__box">'
        '<span class="p404__num" aria-hidden="true">404</span>'
        '<div class="p404__body">'
        f'<p class="p404__kicker">GenRank.com {esc(WEEK)} · 1위 {len(TOP1)}편</p>'
        '<p class="p404__title">이 주소에 걸린 상영표가 없습니다</p>'
        f'<p class="p404__meta">찾으시던 작품은 이번 주 1위 {len(TOP1)}편 가운데 있을 수 있습니다. 아래 목록에서 고르거나, 홈에서 내 OTT를 골라 한 번에 거르세요.</p>'
        '<div class="p404__acts">'
        f'<a class="btnwatch" href="{rel}index.html">{SVG_PLAY}홈에서 내 OTT로 거르기</a>'
        f'<a class="btn" href="{rel}index.html#taste">6곳 표심 · 질문 보드 보기</a>'
        "</div></div></div>"
        f'<section class="subsec"><h2 class="subsec__title">이번 주 1위 {len(TOP1)}편</h2><ol class="minilist">{rows}</ol></section>'
        '<section class="subsec"><h2 class="subsec__title">OTT별로 보기</h2>'
        f'<div class="links">{ott_links}</div>'
        f'<p class="note">출처: GenRank.com {esc(WEEK)} ({esc(EDITION)} 에디션, 방법론 {esc(METHOD)}) · OTT 제공 정보는 '
        f'{"샘플(가상)" if SAMPLE else "TMDB/JustWatch 실측"} · 확인일 {esc(META.get("availability_verified_at") or "")}.</p></section>'
        "</div></main>\n" + footer(rel) + script_tags(rel)
    )
    doc = head(title, desc, rel, "404.html", "home") + '<body class="page page--404" data-page="404">\n' + body + "</body>\n</html>\n"
    write(ROOT / "404.html", doc)


def main():
    build_favicon()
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
    print(f"built: home + {len(CATS)} categories + {len(WORKS)} works + {len(OTTS)} otts + questions; sitemap {n} urls")


if __name__ == "__main__":
    main()
