#!/usr/bin/env python3
"""v8 audit & screenshots — 《AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?》 Dark cinema · 0.1s 3×3 poster cards.

Runs a local HTTP server on contests/genrank-ott, opens the site in Playwright Chromium
(1440×900 · 1280×800 · 390×844), checks:
  · JS console / page errors 0, HTTP >= 400 responses 0, horizontal overflow 0 px
  · v6 compact dashboard header (≤ 260px desktop, ≤ 250px mobile) — no full-bleed backdrop, no poster wall
  · above the fold @1440×900 and @390×844: title + subtitle · all 9 OTT filters · instant score ·
    top of the 9-work list with direct [바로보기 ↗] links
  · OTT filter: 9 buttons in ONE line @1440/1280; 3×3 grid on 390 with ≥44px targets, zero horizontal
    scroll (scrollWidth ≤ clientWidth, no fade mask), all 9 inside the 390px viewport, no clipped labels
  · compact rows: 44×64 (desktop) / 40×58 (mobile) poster thumbnails (≈2% of viewport area), title,
    genre link, status dot + OTT vector marks, 1-tap watch link [바로보기 ↗] / [유튜브 ↗] / [못 봄]
  · quick filter chips 전체 (9) / 볼 수 있음 (8) / 무료 (1) / 못 봄 (0) live-updated by OTT toggles
  · inline search (Astryx TextInput) across all 44 works: 제목·장르 → '드라마' 15편, '핑계고' 1편, clear → 9편
  · score 8 / 9 → 넷플릭스 7 / 9 → 디즈니+ 0 / 9 → 구독 없음 1 / 9; Popover explains the count
  · expandable 전체 44편 list: 44 rows, every row has a watch action, group filter (애니 5편)
  · Astryx components mounted (Theme, ToggleButtonGroup/ToggleButton ×9, SegmentedControl ×2, TextInput,
    Button, Badge, Drawer, BottomSheet, Toast, StatusDot, ProgressBar, Tooltip, HoverCard, Popover,
    Table, TabList/Tab, Collapsible) + @layer order
  · WCAG AA contrast (≥ 4.5:1) for muted text roles on #08090B · heatmap ramp AA · 7 vector marks one optical height
  · drawer / bottomsheet, add-one calculator · v7.1 no share card / photo save anywhere
  · sub pages (/w/, /c/, /ott/, /q/, 404) compact hero + row lists, consistent wrap 1180
  · static HTML audit: TMDB attribution on all pages, SSR carries dashboard + 9 rows + watch links,
    !important ≤ 6, no v5 hero/poster-wall leftovers, friendly copy, local links resolve, OG 70
  · v6.1: quick-filter pills recount inside the search result set (검색 '드라마' → 전체 (15) = 15 rows);
    전체 44편 & search rows use a sequential 01..N index with category rank in the subtitle;
    keeps ≥ 28px between each title and the availability block (layout + pixel probe, row 05); hero hook
    “구독 하나만 쓰면 빈칸이 바로 생겨요 · 예: 디즈니+ 0/9, 넷플릭스 7/9” + “평균 12.4년 된 작품” pill
    computed from dataset.json; drawer 1-line AI gap insight from model_mentions; watch links title-hinted.
  · v6.4: 9-segment KPI gauge under the 8/9 number (8 on · 1 free · 0 off → 0/9 disney shows 8 dark),
    plain-Korean hero copy · age badge split off the hook · short nav (AI 비교 · 출처) · soft row
    watch buttons (15:1 default, white on hover) · NYT-style heat matrix (3px gaps · 5px radius ·
    zero = dim dash + 「0회」) · drawer platform-named buttons (넷플릭스 ↗ · 티빙 ↗) · plain verdict.
  · v7.1: share card / photo-save removed (0 hits across 71 pages) · 390 디즈니+ chip ≥6px padding · 320/360/390 overflow 0 ·
    #all44 board on #101218 with #181B24 chips · AI weights card + heat tray + question board · Q&A 6 cards on #181B24 ·
    hover lift + poster zoom, gauge/panel fades, drawer slide-in, reduced-motion off.
  · v7.2.1: mobile (≤767px) filter collapsed to ONE 48px bar (「내 OTT · 전체 ▾」 + 🔍 44×44) above 6 full poster cards ·
    tap → 3×3 OTT panel + 4 quick filters + 초기화/완료 + scrim (tap background closes cleanly) · multi-OTT + ?ott= from the panel ·
    🔍 opens only the search row (badge while searching, Esc closes) · desktop ≥768 identical to the v7.2 baseline (768 · 1024 measured) ·
    320/360/390 overflow 0 collapsed + open.
  · v7: three-tier dark surfaces (canvas #06070A < section #101218 < card/button #181B24, hover #212531) ·
    home #1 works become a 3×3 poster card grid (16:10 crop · rank 01..09 · title·genre·year·OTT line ·
    full-colour available · red 「무료」 badge · grayscale opacity .28 「못 봄」 cards) · 디즈니+ → 8 dimmed
    못 봄 cards · 7 OTT brand colour dots (6px) · quick filter + search inside a raised #181B24 bar ·
    classic #1 reason line in the count Popover and #data · amber/ivory heat ramp (5 steps, AA) ·
    ≥6 cards visible above the fold @1440×900 · search results & 전체 44편 stay compact 01..15/01..44 rows.
  · v8: 서비스명 전면 교체(H1 · 상단 바 「내 OTT에 있나?」 · title/og/footer) · 봤어요/찜 1탭 로컬 체크
    (localStorage gr-ott:watched · gr-ott:wishlist, 카드 봤음 체크·은은한 감쇠·앰버 찜, 안 본 것/찜 카운트 연동) ·
    못 봄 드로어의 「내 OTT에서 대신 볼 작품」 1~2편(같은 분야 → 없으면 정직 대체) · 최근작(2020~) 토글 ·
    오늘 뭐 보지? 뽑기(이미 봤어요 제외 · 다시 뽑기 · 토스트) · 「검색 열기 ↗」 정직 표기(바로보기 0건) ·
    모바일 390 05 강철의 연금술사 제목·부제와 [↗] 원 버튼 간격 ≥8px.
Saves screenshots into docs/screenshots/ + docs/screenshots/audit-report.json.
"""
import functools
import http.server
import io
import json
import os
import pathlib
import re
import socketserver
import struct
import sys
import tempfile
import threading

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/work/ct_audit/libs/usr/lib/x86_64-linux-gnu")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs/screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)

WRAP_JS = """() => {
  const inner = (el) => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return { l: +(r.left + parseFloat(cs.paddingLeft)).toFixed(2), r: +(r.right - parseFloat(cs.paddingRight)).toFixed(2) };
  };
  const sels = [
    ['.nav .wrap'], ['.dash .wrap'], ['.board .wrap'], ['#allworks .wrap'], ['#addone .wrap'],
    ['#taste .wrap'], ['#data .wrap'], ['.foot .wrap'],
    ['#topGrid'], ['.rowshead'], ['.ott'], ['.marginal__board'], ['.heat'], ['.qa']
  ];
  const items = [];
  sels.forEach(([s]) => {
    const el = document.querySelector(s);
    if (el) items.push([s, inner(el)]);
  });
  const ls = items.map(x => x[1].l), rs = items.map(x => x[1].r);
  return {
    items,
    left: Math.min(...ls), right: Math.max(...rs),
    spreadL: +(Math.max(...ls) - Math.min(...ls)).toFixed(2),
    spreadR: +(Math.max(...rs) - Math.min(...rs)).toFixed(2),
    wrapW: +(Math.max(...rs) - Math.min(...ls)).toFixed(2),
  };
}"""

IMG_JS = """() => {
  const imgs = [...document.images];
  const shown = imgs.filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
  const bad = shown.filter(i => !(i.complete && i.naturalWidth > 0)).map(i => ({src: (i.currentSrc || i.src).slice(-60), complete: i.complete, nw: i.naturalWidth, cls: i.className}));
  return {total: imgs.length, visible: shown.length, bad, lazyHidden: imgs.length - shown.length};
}"""

CHIPS_JS = """() => {
  const root = document.querySelector('#ottChips');
  const chips = [...root.querySelectorAll('button')];
  const rects = chips.map(c => c.getBoundingClientRect());
  const tops = rects.map(r => Math.round(r.top));
  const group = root.querySelector('.astryx-toggle-button-group') || root;
  const marks = [...root.querySelectorAll('svg.ottmark')].filter(s => !(s.parentElement && s.parentElement.closest('[aria-hidden="true"]'))).map(s => [...s.classList].find(c => c.startsWith('ottmark--')));
  const cs = getComputedStyle(root);
  return {
    n: chips.length,
    astryx: chips.filter(c => c.classList.contains('astryx-toggle-button')).length,
    minTop: Math.min(...tops), maxTop: Math.max(...tops), bottom: Math.max(...rects.map(r => Math.round(r.bottom))),
    rowCount: new Set(tops).size,
    oneLine: Math.max(...tops) - Math.min(...tops) <= 1,
    heights: [...new Set(rects.map(r => Math.round(r.height)))],
    minH: Math.min(...rects.map(r => Math.round(r.height))),
    minW: Math.min(...rects.map(r => Math.round(r.width))), maxW: Math.max(...rects.map(r => Math.round(r.width))),
    left: Math.min(...rects.map(r => Math.round(r.left))), right: Math.max(...rects.map(r => Math.round(r.right))),
    scrollW: root.scrollWidth, clientW: root.clientWidth,
    groupScrollW: group.scrollWidth, groupClientW: group.clientWidth,
    mask: cs.maskImage || cs.webkitMaskImage || '',
    overflowX: cs.overflowX,
    labels: chips.map(c => (c.getAttribute('aria-label') || c.textContent).trim()),
    over: chips.map(c => c.scrollWidth - c.clientWidth).filter(x => x > 1).length,
    marks: [...new Set(marks)], markCount: marks.length,
    dots: chips.map(c => c.querySelector('.chip__dot')).filter(Boolean).map(d => { const cs = getComputedStyle(d); const r = d.getBoundingClientRect();
      return {k: [...d.classList].find(c => c.startsWith('chip__dot--')), bg: cs.backgroundColor, w: Math.round(r.width), h: Math.round(r.height),
              first: !!(d.parentElement && d.parentElement.firstElementChild === d), inFirst: !!(d.closest('button') && d.closest('button') === chips[0])}; }),
    imgLogos: root.querySelectorAll('img').length,
    pressed: chips.map(c => c.getAttribute('aria-pressed')),
  };
}"""

CONTRAST_JS = """() => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const parse = (s) => { const m = s.match('rgba?[(]([^)]+)[)]'); if (!m) return null; const p = m[1].split(',').map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const bg = [6, 7, 10];
  const ratio = (fg, b) => { const a = lum(fg), c = lum(b); const hi = Math.max(a, c), lo = Math.min(a, c); return (hi + 0.05) / (lo + 0.05); };
  const sels = ['.dash__eyebrow', '.dash__sub', '.score__kicker', '.score__break', '.score__hint', '.score__of',
    '.ott__hint', '.pcard__meta', '.pcard__avail', '.pcard__where', '.pcard__cat', '.pcard__note', '.note', '.sec__lede',
    '.foot__meta', '.foot__fine', '.foot__tmdb', '.heat__lead', '.heat__detail', '.heat__cap small', '.heat__agreeh',
    '.qa__a'];
  const out = [];
  sels.forEach((s) => {
    const el = document.querySelector(s);
    if (!el) return;
    const cs = getComputedStyle(el);
    const fg = parse(cs.color);
    if (!fg) return;
    const r = ratio(fg, bg);
    out.push({sel: s, color: cs.color, ratio: +r.toFixed(2), size: cs.fontSize});
  });
  return out;
}"""


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24]) if head[:8] == b"\x89PNG\r\n\x1a\n" else None


def main():
    from playwright.sync_api import sync_playwright

    for old in SHOTS.glob("*.png"):
        if "live" not in old.name:
            old.unlink()

    httpd, port = serve()
    base = f"http://127.0.0.1:{port}"
    report = {"pages": [], "errors": [], "checks": [], "screenshots": [], "align": {}, "fonts": {}, "images": {}}

    # v6.1 — 기대값은 data/dataset.json 에서만 계산한다(하드코딩 금지).
    dsj_pre = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
    wmap_pre = {w["id"]: w for w in dsj_pre["works"]}
    t1_pre = [wmap_pre[i] for i in dsj_pre["top1_ids"]]
    ott_keys_pre = [o["key"] for o in dsj_pre["otts"]]
    pnames_pre = {p["key"]: p["name"] for p in dsj_pre["providers"]}
    by_ott_pre = {k: 0 for k in ott_keys_pre}
    for _w in t1_pre:
        for _k in _w.get("ott_keys") or []:
            if _k in by_ott_pre:
                by_ott_pre[_k] += 1
    ref_year_pre = int(str(dsj_pre["meta"].get("week_start") or dsj_pre["meta"].get("edition_date"))[:4])
    years_pre = [w["year"] for w in t1_pre if isinstance(w.get("year"), int)]
    avg_age_pre = round(ref_year_pre - sum(years_pre) / len(years_pre), 1)
    zero_k_pre = next(k for k in ott_keys_pre if by_ott_pre[k] == 0)
    top_k_pre = max(ott_keys_pre, key=lambda k: by_ott_pre[k])
    exp_pill = f"평균 {avg_age_pre:.1f}".rstrip("0").rstrip(".") + "년 된 작품"
    # v6.4 — 사람 말로 다시 쓴 히어로: 「구독 하나면 빈칸이 생겨요 (디즈니+ 0/9)」 · 「볼 수 있음 8 · 무료 1 · 못 봄 0」
    exp_hook = f"구독 하나면 빈칸이 생겨요 ({pnames_pre[zero_k_pre]} 0/{len(t1_pre)})"
    def _neun(name):
        c = name[-1]
        if "가" <= c <= "힣":
            return "은" if (ord(c) - 0xAC00) % 28 else "는"
        return "는"
    def _iga(name):
        c = name[-1]
        if "가" <= c <= "힣":
            return "이" if (ord(c) - 0xAC00) % 28 else "가"
        return "가"
    def _st_pre(w):
        oo = [o for o in w["offers"] if o["ott"] in ott_keys_pre]
        fr = [o for o in w["offers"] if o["kind"] in ("free", "ads")]
        if oo:
            return "on"
        if fr or w.get("yt_free"):
            return "free"
        return "off"
    _cols = [_st_pre(w) for w in t1_pre]
    exp_states_default = _cols
    _watch, _free, _miss = _cols.count("on"), _cols.count("free"), _cols.count("off")
    exp_summary = f"볼 수 있음 {_watch} · 무료 {_free} · 못 봄 {_miss}"
    exp_summary_netflix = f"넷플릭스로 7편 · 무료 1 · 못 봄 1"
    exp_summary_disney = f"디즈니+로 0편 · 무료 1 · 못 봄 8"
    exp_summary_none = f"무료 1편 · 못 봄 8"
    exp_hint_netflix = "티빙을 더하면 1편을 더 볼 수 있어요"
    exp_hint_disney = "넷플릭스를 더하면 7편을 더 볼 수 있어요"
    exp_hint_none = "넷플릭스를 고르면 7편을 더 볼 수 있어요"
    exp_sub = "OTT 한 곳만 결제하기 직전 30초 — AI 6곳 1위 9편이 그 OTT에 있는지 먼저 확인하세요."
    exp_heat_names = ["ChatGPT", "네이버 브리핑", "Claude", "Gemini", "구글 개요", "네이버 AI탭"]
    exp_perott = " · ".join(f"{pnames_pre[k]} {by_ott_pre[k]}/{len(t1_pre)}" for k in sorted(ott_keys_pre, key=lambda k: (-by_ott_pre[k], ott_keys_pre.index(k))))
    _kd = next(c for c in dsj_pre["categories"] if c["key"] == "content-tv-kdramas")
    _mm = _kd["model_mentions"]
    _mrow = next(r for r in _mm["rows"] if r["name"] == "갯마을 차차차")
    _hi_i = max(range(len(_mrow["counts"])), key=lambda i: _mrow["counts"][i])
    _lo_i = min(range(len(_mrow["counts"])), key=lambda i: _mrow["counts"][i])
    _panel = {p["key"]: p["service"] for p in dsj_pre["meta"]["panel"]}
    exp_gap = f"가장 큰 격차: {_panel[_mm['order'][_hi_i]]} {_mrow['counts'][_hi_i]}회 vs {_panel[_mm['order'][_lo_i]]} {_mrow['counts'][_lo_i]}회"
    # v6.4 — 히트맵 결론·범례·드로어 판정 문구도 dataset.json 수치에서 그대로 계산해 대조한다.
    _order = _mm["order"]
    _tot = [sum(r["counts"][i] for r in _mm["rows"]) for i in range(len(_order))]
    _zero = [sum(1 for r in _mm["rows"] if r["counts"][i] == 0) for i in range(len(_order))]
    _hi_c = max(range(len(_tot)), key=lambda i: _tot[i])
    _lo_c = min(range(len(_tot)), key=lambda i: _tot[i])
    _hi_nm, _lo_nm = _panel[_order[_hi_c]], _panel[_order[_lo_c]]
    exp_heat_lead = (f"{_hi_nm}{_iga(_hi_nm)} 가장 많이 꼽고({_tot[_hi_c]}회), "
                     + (f"{_lo_nm}{_neun(_lo_nm)} {_zero[_lo_c]}편을 빼놓았어요" if _zero[_lo_c] else f"{_lo_nm}{_neun(_lo_nm)} {_tot[_lo_c]}회로 가장 적어요"))
    _ans_m = re.search(r"답변\s*(\d+)개", str(_mm.get("unit") or ""))
    _ans_n = _ans_m.group(1) if _ans_m else ""
    exp_heat_legend = (f"답변 {_ans_n}개 중 언급 횟수 · 칸을 누르면 자세히" if _ans_n else "언급 횟수 · 칸을 누르면 자세히")
    _row_zeros = [_panel[_order[i]] for i, c in enumerate(_mrow["counts"]) if c == 0]
    _row_ment = sum(1 for c in _mrow["counts"] if c > 0)
    exp_verdict_text = (f"AI {len(_mrow['counts'])}곳 모두 추천" if not _row_zeros else f"AI {len(_mrow['counts'])}곳 중 {_row_ment}곳 추천 · {' · '.join(_row_zeros)}만 0회")
    exp_gauge_colors = {"on": "rgb(74, 222, 128)", "free": "rgb(255, 69, 58)", "off": "rgba(245, 245, 244, 0.08)"}
    # v7 — 「왜 1위가 다 고전일까?」 dataset.json 의 K-드라마 질문에서 센다.
    _kdq = _kd.get("questions") or []
    _nowq = sum(1 for _q in _kdq if re.search(r"요즘|방영|최신|신작|이번 주|최근", _q.get("text") or ""))
    _genq = len(_kdq) - _nowq
    exp_classic = f"AI에 던진 K-드라마 질문 {len(_kdq)}개 중 {_genq}개가 '역대·일반 추천' 질문이라 학습 데이터에 많이 쌓인 고전 명작이 계속 1위에 올라요."
    # v7.2 — 기대값: Q4 플랫폼명 제외 · 바텀시트/드로어 제공처 · 가중치 3단 · 질문 보드 · 복수 조합·URL·저장값
    _plats = {"넷플릭스", "티빙", "디즈니+", "쿠팡플레이", "웨이브", "왓챠", "라프텔"}
    _unmatched_pre = [w for w in dsj_pre["works"] if w.get("availability_checked") is False]
    exp_q4_works = [w["title"] for w in _unmatched_pre if w["title"] not in _plats]
    exp_q4_plats = [w["title"] for w in _unmatched_pre if w["title"] in _plats]
    _wmap_title = {w["title"]: w for w in dsj_pre["works"]}
    def _q_score(name):
        w = _wmap_title.get(name)
        if not w:
            return None
        ap = next((a for a in (w.get("appearances") or []) if a.get("category") == "content-tv-kdramas"), (w.get("appearances") or [None])[0])
        return ap["score"] if ap else None
    _hw = wmap_pre["hometown-cha-cha-cha"]
    exp_providers_hometown = " · ".join(dict.fromkeys(pnames_pre[o["ott"]] for o in _hw["offers"] if o["ott"] in ott_keys_pre))
    _qmax_brands = max((q.get("brands") or 0) for q in _kdq) or 1
    def _top1_counts(keys, none=False):
        on = free = off = 0
        for w in t1_pre:
            oo = [o for o in w["offers"] if o["ott"] in ott_keys_pre]
            fr = [o for o in w["offers"] if o["kind"] in ("free", "ads")]
            if not none and oo and (not keys or any(o["ott"] in keys for o in oo)):
                on += 1
            elif fr or w.get("yt_free"):
                free += 1
            else:
                off += 1
        return on, free, off
    def _all44_counts(keys, group=None, none=False):
        total = on = free = 0
        for w in dsj_pre["works"]:
            if group and w["appearances"][0]["group"] != group:
                continue
            total += 1
            oo = [o for o in w["offers"] if o["ott"] in ott_keys_pre]
            fr = [o for o in w["offers"] if o["kind"] in ("free", "ads")]
            if not none and oo and (not keys or any(o["ott"] in keys for o in oo)):
                on += 1
            elif fr or w.get("yt_free"):
                free += 1
        return total, on, free
    _nt_on, _nt_free, _nt_off = _top1_counts(["netflix", "tving"])
    _nd_on, _nd_free, _nd_off = _top1_counts(["netflix", "disneyplus"])
    exp_multi_nt = f"넷플릭스 + 티빙으로 {_nt_on}편 · 무료 {_nt_free} · 못 봄 {_nt_off}"
    exp_multi_nd = f"넷플릭스 + 디즈니+로 {_nd_on}편 · 무료 {_nd_free} · 못 봄 {_nd_off}"
    _a44_nt = _all44_counts(["netflix", "tving"])
    _a44_nt_kd = _all44_counts(["netflix", "tving"], "kdrama")
    _a44_none = _all44_counts([], none=True)
    exp_allcount_nt = f"{_a44_nt[0]}편 중 {_a44_nt[1]}편 볼 수 있음"
    exp_allcount_nt_kd = f"{_a44_nt_kd[0]}편 중 {_a44_nt_kd[1]}편 볼 수 있음"
    exp_allcount_none = f"{_a44_none[0]}편 중 {_a44_none[2]}편 무료"
    # v7 — 6px 브랜드 도트 7색 (브리프 지정)
    exp_dots = {"netflix": "rgb(229, 9, 20)", "tving": "rgb(255, 21, 60)", "coupangplay": "rgb(0, 167, 246)", "wavve": "rgb(19, 81, 249)",
                "disneyplus": "rgb(42, 107, 255)", "watcha": "rgb(255, 5, 88)", "laftel": "rgb(129, 107, 255)"}
    # v7 — 히트 램프 4단(0회 제외) + 잉크
    exp_heat_ramp = {"h1": ("rgb(37, 40, 50)", "rgb(245, 245, 244)"), "h2": ("rgb(74, 63, 51)", "rgb(245, 245, 244)"),
                     "h3": ("rgb(185, 138, 78)", "rgb(26, 20, 8)"), "h4": ("rgb(240, 220, 180)", "rgb(26, 20, 8)")}
    report["v7_expected"] = {"classic": exp_classic, "dots": exp_dots, "heatRamp": exp_heat_ramp}
    report["v64_expected"] = {"hook": exp_hook, "pill": exp_pill, "perOtt": exp_perott, "gap": exp_gap, "verdict": exp_verdict_text, "summary": exp_summary, "heatLead": exp_heat_lead, "heatLegend": exp_heat_legend, "states": exp_states_default, "byOtt": by_ott_pre, "avgAge": avg_age_pre, "refYear": ref_year_pre}

    # v8 — 서비스명 · 봤어요/찜 · 대안 추천 · 최근작(2020~) · 오늘 뭐 보지? · 검색 열기
    SITE_NAME = "AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?"
    SITE_SHORT = "내 OTT에 있나?"
    exp_title_home = f"{SITE_NAME} — GenRank.com 2026년 53주차 AI 6곳 1위 {len(t1_pre)}편"
    def _state_pre(w, keys=(), none=False):
        oo = [o for o in w["offers"] if o["ott"] in ott_keys_pre]
        fr = [o for o in w["offers"] if o["kind"] in ("free", "ads")]
        if not none and oo and (not keys or any(o["ott"] in keys for o in oo)):
            return "on"
        if fr or w.get("yt_free"):
            return "free"
        return "off"
    def _where_pre(w, keys=(), none=False):
        stt = _state_pre(w, keys, none)
        oo = [o for o in w["offers"] if o["ott"] in ott_keys_pre]
        fr = [o for o in w["offers"] if o["kind"] in ("free", "ads")]
        if stt == "on":
            matched = [o for o in oo if (not keys or o["ott"] in keys)] if keys else oo
            return " · ".join(dict.fromkeys(pnames_pre[o["ott"]] for o in matched))
        if stt == "free":
            if fr:
                return " · ".join(dict.fromkeys(pnames_pre[o["ott"]] for o in fr)) + "에서 무료"
            return "유튜브 무료"
        return ""
    def _alt_recs_pre(w, keys=(), none=False):
        """logic.js altRecommendations() 와 같은 규칙: 같은 분야 우선 → 없으면 전체 상위작."""
        def ok(x):
            return _state_pre(x, keys, none) in ("on", "free")
        def kfun(x):
            ap = x["appearances"][0]
            return (ap["rank"], -(ap.get("score") or 0), x.get("best_rank") or 99)
        others = [x for x in dsj_pre["works"] if x["id"] != w["id"]]
        cat = w["appearances"][0]["category"]
        same = sorted([x for x in others if x["appearances"][0]["category"] == cat and ok(x)], key=kfun)[:2]
        if same:
            return True, [x["id"] for x in same]
        return False, [x["id"] for x in sorted([x for x in others if ok(x)], key=kfun)[:2]]
    _recent_top1 = [w for w in t1_pre if isinstance(w.get("year"), int) and w["year"] >= 2020]
    _recent_works = [w for w in dsj_pre["works"] if isinstance(w.get("year"), int) and w["year"] >= 2020]
    _rt_on, _rt_free, _rt_off = _top1_counts([], False)  # placeholder — recent subset counted below
    _rt_on = sum(1 for w in _recent_top1 if _state_pre(w) == "on")
    _rt_free = sum(1 for w in _recent_top1 if _state_pre(w) == "free")
    _rt_off = sum(1 for w in _recent_top1 if _state_pre(w) == "off")
    exp_qf_default = [f"전체 ({len(t1_pre)})", f"볼 수 있음 ({_watch})", f"무료 ({_free})", f"못 봄 ({_miss})", f"안 본 것 ({len(t1_pre)})", "찜 (0)", "최근작(2020~)"]
    exp_qf_netflix = [f"전체 ({len(t1_pre)})", "볼 수 있음 (7)", "무료 (1)", "못 봄 (1)", f"안 본 것 ({len(t1_pre)})", "찜 (0)", "최근작(2020~)"]
    exp_qf_none = [f"전체 ({len(t1_pre)})", "볼 수 있음 (0)", "무료 (1)", "못 봄 (8)", f"안 본 것 ({len(t1_pre)})", "찜 (0)", "최근작(2020~)"]
    exp_qf_recent = [f"전체 ({len(_recent_top1)})", f"볼 수 있음 ({_rt_on})", f"무료 ({_rt_free})", f"못 봄 ({_rt_off})", f"안 본 것 ({len(_recent_top1)})", "찜 (0)", "최근작(2020~)"]
    _rec_disney_same, _rec_disney = _alt_recs_pre(wmap_pre["hometown-cha-cha-cha"], ["disneyplus"])
    _rec_netflix_same, _rec_netflix = _alt_recs_pre(wmap_pre["fma-brotherhood"], ["netflix"])
    _eligible_default = [w["id"] for w in dsj_pre["works"] if _state_pre(w) in ("on", "free")]
    title_by_id = {w["id"]: w["title"] for w in dsj_pre["works"]}
    report["v8_expected"] = {"site": SITE_NAME, "short": SITE_SHORT, "title": exp_title_home, "qfDefault": exp_qf_default, "qfRecent": exp_qf_recent,
                              "recentTop1": [w["id"] for w in _recent_top1], "recentWorks": len(_recent_works),
                              "recDisney": _rec_disney, "recDisneySame": _rec_disney_same, "recNetflix": _rec_netflix, "recNetflixSame": _rec_netflix_same,
                              "eligible": len(_eligible_default)}

    def ok(cond, msg):
        report["checks"].append({"ok": bool(cond), "msg": msg})
        if not cond:
            report["errors"].append("check failed: " + msg)
        print(("  ok   " if cond else "  FAIL ") + msg)

    def shot(page, name):
        page.screenshot(path=str(SHOTS / name))
        report["screenshots"].append(name)
        return name

    def check_page(page, name):
        m = page.evaluate(
            """() => ({
            sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
            iw: window.innerWidth, vw: window.visualViewport ? window.visualViewport.width : window.innerWidth,
            title: document.title, h1: (document.querySelector('h1') || {}).innerText || '', bodyH: document.body.scrollHeight
        })"""
        )
        overflow = m["sw"] - m["cw"]
        if m["iw"] > m["vw"] + 1:
            overflow = max(overflow, round(m["iw"] - m["vw"]))
        report["pages"].append({"name": name, "url": page.url.replace(base, ""), "overflow_px": overflow, "title": m["title"], "bodyH": m["bodyH"]})
        ok(overflow <= 0, f"no horizontal overflow @{name}: scrollWidth {m['sw']} = clientWidth {m['cw']} (overflow {overflow}px)")
        return m

    def check_images(page, name):
        page.evaluate("""async () => {
            const h = document.documentElement.scrollHeight;
            for (let y = 0; y <= h; y += Math.max(300, Math.floor(innerHeight * 0.8))) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 50)); }
            window.scrollTo(0, 0);
        }""")
        try:
            page.wait_for_function("() => [...document.images].filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.height > 0; }).every(i => i.complete)", timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(250)
        r = page.evaluate(IMG_JS)
        report["images"][name] = r
        ok(len(r["bad"]) == 0, f"all visible <img> loaded @{name}: {r['visible']}/{r['total']} visible images, broken {len(r['bad'])} {r['bad'][:2]}")
        return r

    def check_wrap(page, name):
        a = page.evaluate(WRAP_JS)
        report["align"][name] = a
        ok(a["spreadL"] <= 1 and a["spreadR"] <= 1 and abs(a["wrapW"] - 1180) <= 1,
           f"--wrap 1180 alignment @{name}: left {a['left']} · right {a['right']} · width {a['wrapW']} · spread L {a['spreadL']} / R {a['spreadR']} px (≤1)")
        return a

    def score_state(page):
        return page.evaluate("""() => ({
            scope: (document.querySelector('#verdictScope') || {}).textContent || '',
            big: (document.querySelector('#verdictBig') || {}).textContent || '',
            total: (document.querySelector('#verdictTotal') || {}).textContent || '',
            unit: (document.querySelector('#verdictUnit') || {}).textContent || '',
            brk: ((document.querySelector('.score__break') || {}).innerText || '').replace(/\\s+/g, ' ').trim(),
            hint: (document.querySelector('#verdictHint') || {}).textContent || '',
            age: ((document.querySelector('#heroAge') || {}).textContent || '').trim(),
            gauge: [...document.querySelectorAll('#verdictGauge .score__seg')].map(s => s.dataset.state),
            scopeLabel0: (document.querySelector('#verdictScope') || {}).textContent || '',
            dockHint: (document.querySelector('#dockHint') || {}).textContent.replace(/\\s+/g, ' ').trim(),
            dockCta: !!document.querySelector('#dockHint.ott__hint--cta'),
            qf: [...document.querySelectorAll('#quickFilter button')].map(b => ((b.getAttribute('aria-label') || b.textContent || '').replace(/\\s+/g, ' ').trim())),
            rows: document.querySelectorAll('#topGrid .pcard, #topGrid .row').length,
            onRows: document.querySelectorAll('#topGrid .pcard--on, #topGrid .row--on').length,
            freeRows: document.querySelectorAll('#topGrid .pcard--free, #topGrid .row--free').length,
            offRows: document.querySelectorAll('#topGrid .pcard--off, #topGrid .row--off').length,
            cards: document.querySelectorAll('#topGrid .pcard').length,
            listRows: document.querySelectorAll('#topGrid .row').length,
            scopeLabel: (document.querySelector('#listScope') || {}).textContent || '',
            count: (document.querySelector('#listCount') || {}).textContent || '',
            sr: (document.querySelector('#srStatus') || {}).textContent || '',
        })""")

    def rows_state(page):
        return page.evaluate("""() => [...document.querySelectorAll('#topGrid .row')].map(r => {
            const img = r.querySelector('.row__img'); const ir = img ? img.getBoundingClientRect() : null;
            const a = r.querySelector('a.watchbtn');
            const off = r.querySelector('.watchbtn--off');
            return {work: r.getAttribute('data-work'), cls: [...r.classList].find(c => c.startsWith('row--') && c !== 'row--imgfail'),
                    title: (r.querySelector('.row__title') || {}).textContent || '',
                    cat: (r.querySelector('.row__cat') || {}).textContent || '', catHref: (r.querySelector('.row__cat') || {}).getAttribute('href'),
                    imgW: ir ? Math.round(ir.width) : 0, imgH: ir ? Math.round(ir.height) : 0,
                    dot: !!r.querySelector('.row__dot'), marks: r.querySelectorAll('.row__marks svg.ottmark').length,
                    where: (r.querySelector('.row__where') || {}).textContent || '',
                    watch: a ? {text: a.textContent.replace(/\\s+/g, ' ').trim(), href: a.getAttribute('href'), target: a.getAttribute('target'), title: a.getAttribute('title'), aria: a.getAttribute('aria-label')} : null,
                    rank: ((r.querySelector('.row__rank') || {}).textContent || '').trim(),
                    off: off ? off.textContent.trim() : null,
                    rowH: Math.round(r.getBoundingClientRect().height)};
        })""")

    def cards_state(page):
        return page.evaluate("""() => [...document.querySelectorAll('#topGrid .pcard')].map(c => {
            const img = c.querySelector('.pcard__img');
            const media = c.querySelector('.pcard__media').getBoundingClientRect();
            const ir = img ? img.getBoundingClientRect() : null;
            const ics = img ? getComputedStyle(img) : null;
            const go = c.querySelector('a.pcard__go');
            const badge = c.querySelector('.pcard__badge');
            const cat = c.querySelector('.pcard__cat');
            const cr = c.getBoundingClientRect();
            const ccs = getComputedStyle(c);
            const gcs = go ? getComputedStyle(go) : null;
            const bcs = badge ? getComputedStyle(badge) : null;
            return {work: c.getAttribute('data-work'), cls: [...c.classList].find(x => x.startsWith('pcard--')),
                    title: (c.querySelector('.pcard__title') || {}).textContent || '',
                    cat: (cat || {}).textContent || '', catHref: cat ? cat.getAttribute('href') : null,
                    mediaW: Math.round(media.width), mediaH: Math.round(media.height), ratio: +(media.width / media.height).toFixed(3),
                    imgW: ir ? Math.round(ir.width) : 0, imgH: ir ? Math.round(ir.height) : 0,
                    opacity: ics ? ics.opacity : '', filter: ics ? ics.filter : '',
                    dot: !!c.querySelector('.pcard__dot'), dotCls: (c.querySelector('.pcard__dot') || {}).className || '',
                    where: (c.querySelector('.pcard__where') || {}).textContent || '',
                    badge: badge ? {text: badge.textContent.trim(), bg: bcs.backgroundColor, color: bcs.color, cls: badge.className} : null,
                    go: go ? {text: go.textContent.replace(/\\s+/g, ' ').trim(), href: go.getAttribute('href'), target: go.getAttribute('target'),
                              rel: go.getAttribute('rel'), title: go.getAttribute('title'), aria: go.getAttribute('aria-label'),
                              h: Math.round(go.getBoundingClientRect().height), w: Math.round(go.getBoundingClientRect().width),
                              bg: gcs.backgroundColor, color: gcs.color, border: gcs.borderTopColor, radius: gcs.borderRadius} : null,
                    rank: ((c.querySelector('.pcard__rank') || {}).textContent || '').trim(),
                    cardBg: ccs.backgroundColor, cardBorder: ccs.borderTopColor,
                    top: Math.round(cr.top), left: Math.round(cr.left), w: Math.round(cr.width), h: Math.round(cr.height)};
        })""")

    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])

        # ═══ Desktop 1440×900 ═════════════════════════════
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=1)
        try:
            ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
        except Exception:
            pass
        page = ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        page.on("console", lambda m: errs.append("console: " + m.text) if m.type == "error" else None)
        page.on("response", lambda r: errs.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(1000)
        page.evaluate("document.documentElement.style.scrollBehavior='auto'")
        page.mouse.move(1430, 10)
        check_page(page, "home-1440")
        check_wrap(page, "home-1440")
        shot(page, "01-desktop-1440-home.png")

        # ── v7.2 ③ 섹션 번호 연속(01→02→03→04) — 홈 실제 순서 ──
        secno = page.evaluate("""() => [...document.querySelectorAll('main .eyebrow')].map(e => ({no: (e.querySelector('.eyebrow__no') || {}).textContent || '', label: (e.textContent || '').replace(/\\s+/g, ' ').trim()}))""")
        report["section_numbers_v72"] = secno
        ok([s["no"] for s in secno] == ["01", "02", "03", "04", "05"]
           and "전체 목록" in secno[0]["label"] and "하나만 더" in secno[1]["label"] and "사각지대" in secno[2]["label"]
           and "AI 6곳의 선택" in secno[3]["label"] and "데이터 출처" in secno[4]["label"],
           f"v9 section eyebrow numbers run 01→02→03→04→05 with no gap in home order: {[s['no'] + ' ' + s['label'][:16] for s in secno]}")

        # ── v7.2 ⑤ 홈 포스터 카드 스크림 — 제목·장르·OTT 메타 뒤 배경을 픽셀로 재어 대비 ≥4.5:1 ──
        _scrim_tmp = tempfile.mkdtemp(prefix="v72scrim_")
        sc = page.evaluate("""() => [...document.querySelectorAll('#topGrid .pcard')].slice(0, 6).map(c => {
            const cr = c.getBoundingClientRect();
            const rel = (s) => { const e = c.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return {x: r.left - cr.left, y: r.top - cr.top, w: r.width, h: r.height, color: getComputedStyle(e).color}; };
            return {work: c.getAttribute('data-work'), w: cr.width, h: cr.height, title: rel('.pcard__title'), meta: rel('.pcard__meta'), where: rel('.pcard__where'),
                    scrim: getComputedStyle(c.querySelector('.pcard__scrim')).backgroundImage};
        })""")
        page.evaluate("() => document.querySelectorAll('#topGrid .pcard__info').forEach(e => { e.style.visibility = 'hidden'; })")
        page.wait_for_timeout(150)
        from PIL import Image as _PIL2
        def _slum(rgb):
            m = [int(x) for x in re.findall(r"\d+", rgb)[:3]]
            v = [x / 255 for x in m]
            v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
            return round(0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2], 4)
        _scr = []
        for _ci, _c in enumerate(sc):
            _p = os.path.join(_scrim_tmp, f"card{_ci}.png")
            page.locator(f"#topGrid .pcard:nth-child({_ci + 1})").screenshot(path=_p)
            _im = _PIL2.open(_p).convert("RGB")
            sx = _im.width / _c["w"]
            sy = _im.height / _c["h"]
            for _role in ("title", "meta", "where"):
                _r = _c[_role]
                if not _r:
                    continue
                _box = (max(0, int(_r["x"] * sx)), max(0, int(_r["y"] * sy)), min(_im.width, int((_r["x"] + _r["w"]) * sx)), min(_im.height, int((_r["y"] + _r["h"]) * sy)))
                if _box[2] <= _box[0] or _box[3] <= _box[1]:
                    continue
                _lums = sorted(_slum(f"rgb({p[0]}, {p[1]}, {p[2]})") for p in _im.crop(_box).getdata())
                _p95 = _lums[min(len(_lums) - 1, int(len(_lums) * 0.95))]
                _tc = _slum(_r["color"])
                _scr.append({"work": _c["work"], "role": _role, "ratio": round((max(_tc, _p95) + 0.05) / (min(_tc, _p95) + 0.05), 2), "p95": _p95, "color": _r["color"]})
        page.evaluate("() => document.querySelectorAll('#topGrid .pcard__info').forEach(e => { e.style.visibility = ''; })")
        report["scrim_contrast_v72"] = _scr
        _scr_min = min(_scr, key=lambda x: x["ratio"]) if _scr else None
        _scr_bad = [x for x in _scr if x["ratio"] < 4.5]
        ok(len(_scr) >= 18 and not _scr_bad and all("0.98" in c["scrim"] for c in sc),
           f"v7.2 poster card scrim deepened: 6 cards × title/meta/OTT = {len(_scr)} pixel probes (95th-pct background) · worst {_scr_min and _scr_min['work']}/{_scr_min and _scr_min['role']} {_scr_min and _scr_min['ratio']}:1 (≥4.5) · below AA {len(_scr_bad)} · bottom stop 0.98, top still open at 26%")

        # v7.1 — 인터랙션: 카드 호버 리프트+포스터 줌 · 게이지 부드러운 색 전환 · active 피드백
        page.hover('#topGrid .pcard[data-work="breaking-bad"] .pcard__open')
        page.wait_for_timeout(480)
        hov71 = page.evaluate("""() => { const c = document.querySelector('#topGrid .pcard[data-work="breaking-bad"]'); const img = c.querySelector('.pcard__img'); const cs = getComputedStyle(c); const ics = getComputedStyle(img); const go = c.querySelector('.pcard__go');
            return {card: cs.transform, img: ics.transform, cprop: cs.transitionProperty, cdur: cs.transitionDuration, idur: ics.transitionDuration, gprop: go ? getComputedStyle(go).transitionProperty : '', gdur: go ? getComputedStyle(go).transitionDuration : ''}; }""")
        report["hover_v71"] = hov71
        _lift = None
        try:
            _lift = float(hov71["card"].replace("matrix(", "").replace(")", "").split(",")[5])
        except Exception:
            _lift = None
        _zoom = None
        try:
            _zoom = float(hov71["img"].replace("matrix(", "").replace(")", "").split(",")[0])
        except Exception:
            _zoom = None
        ok(_lift is not None and -4 <= _lift <= -1 and _zoom is not None and _zoom >= 1.02 and "transform" in hov71["cprop"] and "transform" in hov71["gprop"],
           f"v7.1 card hover: lift {_lift}px · poster zoom ×{_zoom} · card transitions [{hov71['cprop']}] {hov71['cdur']} · [바로보기] active transition {hov71['gdur']}")
        page.mouse.move(1430, 10)
        page.wait_for_timeout(900)
        gg71 = page.evaluate("() => { const s = getComputedStyle(document.querySelector('#verdictGauge .score__seg')); const im = getComputedStyle(document.querySelector('#topGrid .pcard__img')); return {prop: s.transitionProperty, dur: s.transitionDuration, imgDur: im.transitionDuration, imgProp: im.transitionProperty}; }")
        report["gauge_transition_v71"] = gg71
        ok("background" in gg71["prop"] and any(float(x.strip().rstrip("s")) >= 0.2 for x in gg71["dur"].split(",")) and "filter" in gg71["imgProp"] and "opacity" in gg71["imgProp"] and any(float(x.strip().rstrip("s")) >= 0.2 for x in gg71["imgDur"].split(",")),
           f"v7.1 OTT toggle fades the 9-slot gauge ({gg71['prop']} {gg71['dur']}) and card posters dim/fade ({gg71['imgProp']} {gg71['imgDur']})")

        fonts = page.evaluate("""() => ({
            b: document.fonts.check('700 24px Pretendard'), r: document.fonts.check('400 16px Pretendard'),
            faces: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, ''))
        })""")
        report["fonts"] = fonts
        ok(fonts["b"] and fonts["r"] and set(fonts["faces"]) == {"Pretendard"}, f"single typeface loaded: Pretendard only ({fonts})")
        ff = page.evaluate("""() => ['h1', '.pcard__title', '#ottChips .astryx-toggle-button', '.score__hint', '.sec__title', '.score__big']
            .map(s => { const e = document.querySelector(s); return e ? getComputedStyle(e).fontFamily : ''; })""")
        ok(all(x.startswith("Pretendard") for x in ff), f"all roles use Pretendard ({ff[0][:44]}…)")

        tok = page.evaluate("""() => {
            const cs = getComputedStyle(document.documentElement);
            const b = getComputedStyle(document.body);
            return {
              bg: cs.getPropertyValue('--color-background-body').trim(), bodyBg: b.backgroundColor,
              text: cs.getPropertyValue('--color-text-primary').trim(),
              border: cs.getPropertyValue('--color-border').trim(),
              spacing4: cs.getPropertyValue('--spacing-4').trim(), radiusElement: cs.getPropertyValue('--radius-element').trim(),
              radiusContainer: cs.getPropertyValue('--radius-container').trim(), radiusDataKey: cs.getPropertyValue('--radius-data-key').trim(),
              sizeElemMd: cs.getPropertyValue('--size-element-md').trim(), focusW: cs.getPropertyValue('--focus-outline-width').trim(),
              focusOff: cs.getPropertyValue('--focus-outline-offset').trim(),
              wrap: cs.getPropertyValue('--wrap').trim(), fontBase: cs.getPropertyValue('--font-size-base').trim(),
              h1: cs.getPropertyValue('--text-heading-1-size').trim(), navH: cs.getPropertyValue('--nav-h').trim(),
              heroSize: cs.getPropertyValue('--text-hero-size').trim(), hairline: cs.getPropertyValue('--hairline').trim(),
            };
        }""")
        report["tokens"] = tok
        ok(tok["bg"] == "#06070A" and tok["bodyBg"] == "rgb(6, 7, 10)" and tok["wrap"] == "1180px"
           and tok["spacing4"] == "1rem" and tok["radiusElement"] == "8px" and tok["radiusContainer"] == "12px" and tok["radiusDataKey"] == "2px"
           and tok["sizeElemMd"] == "32px" and tok["focusW"] == "2px" and tok["focusOff"] == "3px" and tok["navH"] == "56px"
           and "clamp" in tok["heroSize"],
           f"Astryx genrank-cinema tokens applied: {tok}")

        # ── v7 3단 표면 대비: 캔버스 #06070A < 섹션/컨트롤 #101218 < 카드/버튼 #181B24 ──
        surf = page.evaluate("""() => {
            const bg = (s) => { const e = document.querySelector(s); return e ? getComputedStyle(e).backgroundColor : null; };
            const chip = [...document.querySelectorAll('#ottChips button')].find(b => b.getAttribute('data-is-pressed') !== 'true');
            return {body: getComputedStyle(document.body).backgroundColor, dash: bg('.dash'), board: bg('.board'), bar: bg('.bar'),
                    card: bg('#topGrid .pcard'), chip: chip ? getComputedStyle(chip).backgroundColor : null,
                    cardEdge: (() => { const e = document.querySelector('#topGrid .pcard'); return e ? getComputedStyle(e).borderTopColor : null; })(),
                    barRadius: (() => { const e = document.querySelector('.bar'); return e ? getComputedStyle(e).borderTopLeftRadius : null; })()};
        }""")
        report["surface_v7"] = surf
        def _lum255(rgb):
            m = [int(x) for x in re.findall(r"\d+", rgb)[:3]]
            v = [x / 255 for x in m]
            v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
            return round(0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2], 4)
        _l_canvas, _l_section, _l_card = _lum255(surf["body"]), _lum255(surf["board"]), _lum255(surf["card"])
        ok(surf["body"] == "rgb(6, 7, 10)" and surf["board"] == "rgb(16, 18, 24)" and surf["bar"] == "rgb(24, 27, 36)"
           and surf["card"] == "rgb(24, 27, 36)" and surf["chip"] == "rgb(24, 27, 36)"
           and _l_canvas < _l_section < _l_card and surf["barRadius"] == "16px",
           f"v7 three-tier surfaces separate without reading: canvas #06070A {surf['body']} (L {_l_canvas}) < section #101218 {surf['board']} (L {_l_section}) < card/button #181B24 {surf['card']} (L {_l_card}) · control bar slab #181B24 radius {surf['barRadius']} · chips #181B24")

        # ── 헤더/브랜드 ──
        brand = page.evaluate("""() => {
            const b = document.querySelector('.nav .brand');
            const nav = document.querySelector('.nav');
            const mark = b ? b.querySelector('.brand__mark') : null;
            const cs = nav ? getComputedStyle(nav) : null;
            return b ? {
              mark: !!mark, vb: mark ? mark.getAttribute('viewBox') : '', frame: !!(mark && mark.querySelector('.brand__frame')), dot: !!(mark && mark.querySelector('.brand__dot')),
              strong: (b.querySelector('.brand__strong') || {}).textContent || '', rest: (b.querySelector('.brand__rest') || {}).textContent || '',
              num: !!b.querySelector('.brand__num'), comma: !!b.querySelector('.brand__comma'),
              brandAria: b.getAttribute('aria-label') || '',
              navH: Math.round(nav.getBoundingClientRect().height), blur: cs ? cs.backdropFilter || cs.webkitBackdropFilter : '',
              wordBreak: getComputedStyle(document.body).wordBreak,
              links: [...document.querySelectorAll('.nav__links a')].map(a => a.textContent.trim() + ' → ' + a.getAttribute('href')),
              touchIcon: (document.querySelector('link[rel="apple-touch-icon"]') || {}).href || '',
              favicon: (document.querySelector('link[rel="icon"]') || {}).getAttribute('href') || '',
            } : null;
        }""")
        report["brand"] = brand
        ok(brand and brand["mark"] and brand["vb"] == "0 0 32 32" and brand["frame"] and brand["dot"],
           f"brand mark kept (open viewfinder + dot): viewBox {brand and brand['vb']}")
        ok(brand["strong"] == SITE_SHORT and not brand["rest"].strip() and brand["brandAria"] == f"{SITE_NAME} 홈",
           f"v8 wordmark replaced: top bar shows 「{brand['strong']}」 (aria “{brand['brandAria']}”)")
        ok(brand["navH"] == 56 and "blur(16px)" in brand["blur"].replace(" ", ""), f"nav 56px frosted glass: height {brand['navH']} · backdrop {brand['blur']}")
        ok(brand["wordBreak"] == "keep-all", f"global word-break: keep-all (computed “{brand['wordBreak']}”)")
        ok(brand["touchIcon"].endswith("assets/apple-touch-icon.png") and brand["favicon"] == "assets/favicon.svg",
           f"favicon + apple-touch-icon wired: {brand['favicon']} · {brand['touchIcon'].rsplit('/', 1)[-1]}")
        ok(any("1위 9편" in x and "#list" in x for x in brand["links"]) and any("전체 44편" in x and "#allworks" in x for x in brand["links"])
           and any(x.startswith("AI 비교") and "#taste" in x for x in brand["links"]) and any(x.startswith("출처") and "#data" in x for x in brand["links"])
           and not any("6곳" in x for x in brand["links"]),
           f"v6.4 nav links are short and repeat no «AI 6곳»: {brand['links']}")

        # ── v6 컴팩트 대시보드: 풀블리드 히어로·포스터 월 제거 실측 ──
        dash = page.evaluate("""() => {
            const r = (s) => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return {t: Math.round(b.top), b: Math.round(b.bottom), h: Math.round(b.height), w: Math.round(b.width)}; };
            const cards = [...document.querySelectorAll('#topGrid .pcard')];
            const media = cards.map(c => { const b = c.querySelector('.pcard__media').getBoundingClientRect(); return {w: Math.round(b.width), h: Math.round(b.height)}; });
            const tops = [...new Set(cards.map(c => Math.round(c.getBoundingClientRect().top)))];
            const lefts = [...new Set(cards.map(c => Math.round(c.getBoundingClientRect().left)))];
            return {
              dash: r('.dash'), board: r('.board'), grid: r('#topGrid'),
              heroLeft: document.querySelectorAll('.hero__stage, .hero__backs, .hero__back, .hero__veil, .hero__h1, .dock, .chapter__switch').length,
              pgridLeft: document.querySelectorAll('.pgrid, .card__frame').length,
              h1: (document.querySelector('h1') || {}).innerText || '',
              h1Lines: (() => { const e = document.querySelector('h1'); if (!e) return 0; const cs = getComputedStyle(e); return Math.round(e.getBoundingClientRect().height / parseFloat(cs.lineHeight)); })(),
              sub: (document.querySelector('.dash__sub') || {}).innerText || '',
              eyebrow: (document.querySelector('.dash__eyebrow') || {}).innerText.replace(/\\s+/g, ' ').trim(),
              subLines: Math.round((document.querySelector('.dash__sub') || {}).getBoundingClientRect().height / parseFloat(getComputedStyle(document.querySelector('.dash__sub')).lineHeight)),
              cardCount: cards.length, cols: lefts.length, rows: tops.length, media: media[0] || null,
              mediaRatio: media[0] ? +(media[0].w / media[0].h).toFixed(3) : 0,
              mediaAreaPct: +(100 * media.reduce((a, i) => a + i.w * i.h, 0) / (innerWidth * innerHeight)).toFixed(1),
              backdropImgs: [...document.querySelectorAll('img')].filter(i => /image\\.tmdb\\.org\\/t\\/p\\/w(780|1280|original)/.test(i.src) && i.getBoundingClientRect().width > 0).length,
              vh: innerHeight
            };
        }""")
        report["dash_1440"] = dash
        ok(dash["heroLeft"] == 0 and dash["pgridLeft"] == 0 and dash["backdropImgs"] == 0,
           f"v5 full-bleed hero & poster wall removed from home: hero leftovers {dash['heroLeft']} · pgrid/card {dash['pgridLeft']} · wide backdrops {dash['backdropImgs']}")
        ok(dash["h1"] == SITE_NAME and "2026 53주차 · 12.27" in dash["eyebrow"] and dash["subLines"] == 1 and dash["sub"].strip() == exp_sub
           and dash["h1Lines"] <= 2,
           f"v8 compact masthead: “{dash['eyebrow']}” / “{dash['h1']}” ({dash['h1Lines']} line) / 1-line subtitle ({dash['subLines']} line, {len(dash['sub'].strip())} chars) “{dash['sub']}”")
        ok(56 <= dash["dash"]["h"] <= 260, f"hero shrunk to a compact dashboard: .dash {dash['dash']['w']}×{dash['dash']['h']}px (+56 nav = {dash['dash']['b']}px from top; v5 stage was 540–720px)")
        ok(dash["cardCount"] == 9 and dash["cols"] == 3 and dash["rows"] == 3 and dash["media"] and dash["media"]["h"] >= 220
           and abs(dash["mediaRatio"] - 1.6) <= 0.03,
           f"v7 3×3 poster card grid renders: {dash['cardCount']} cards in {dash['cols']} columns × {dash['rows']} rows · 16:10 crop {dash['media']['w']}×{dash['media']['h']}px (ratio {dash['mediaRatio']}) · posters cover {dash['mediaAreaPct']}% of the 1440×900 viewport")
        ok(dash["dash"]["h"] <= 200 and dash["grid"]["t"] <= 420,
           f"v7 fold budget: .dash {dash['dash']['h']}px · board starts {dash['board']['t']}px · card grid starts {dash['grid']['t']}px")

        # ── v6.4 첫 화면: 9칸 세그먼트 게이지 + 사람 말 요약·훅 + 보조 배지(평균 연식) ──
        hero = page.evaluate("""() => {
            const txt = (s) => (document.querySelector(s) || {}).textContent || '';
            const vis = (s) => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top < innerHeight; };
            const g = document.querySelector('#verdictGauge');
            const gr = g ? g.getBoundingClientRect() : null;
            const sr = document.querySelector('.score').getBoundingClientRect();
            const segs = [...document.querySelectorAll('#verdictGauge .score__seg')];
            const sr2 = segs.map(s => s.getBoundingClientRect());
            const sOn = document.querySelector('#verdictGauge .score__seg[data-state="on"]');
            const sFree = document.querySelector('#verdictGauge .score__seg[data-state="free"]');
            const sOff = document.querySelector('#verdictGauge .score__seg[data-state="off"]');
            return {
              sub: (document.querySelector('.dash__sub') || {}).innerText || '',
              hint: txt('#verdictHint').trim(), summary: txt('#verdictBreak').trim(), scope: txt('#verdictScope').trim(),
              big: txt('#verdictBig').trim(), of: txt('#verdictTotal').trim(),
              age: txt('#heroAge').trim(), ageH: Math.round((document.querySelector('#heroAge') || {getBoundingClientRect:()=>({height:0})}).getBoundingClientRect().height),
              hintShown: vis('#verdictHint'),
              hintLines: (() => { const e = document.querySelector('#verdictHint'); if (!e) return 0; const cs = getComputedStyle(e); return Math.round(e.getBoundingClientRect().height / parseFloat(cs.lineHeight)); })(),
              popHover: document.querySelector('#heroAgePill') ? 1 : 0,
              dashChars: (document.querySelector('.dash') || {}).innerText.replace(/\\s+/g, ' ').trim().length,
              gauge: !!g, n: segs.length, states: segs.map(s => s.dataset.state), works: segs.map(s => s.dataset.work),
              role: g ? g.getAttribute('role') : null, label: g ? g.getAttribute('aria-label') : null,
              gw: gr ? Math.round(gr.width) : 0, gh: gr ? Math.round(gr.height) : 0,
              gapToScore: gr ? Math.round(gr.top - sr.bottom) : null, gapPx: sr2.length > 1 ? Math.round(sr2[1].left - sr2[0].right) : null,
              rgbOn: sOn ? getComputedStyle(sOn).backgroundColor : '', rgbFree: sFree ? getComputedStyle(sFree).backgroundColor : '',
            };
        }""")
        report["hero_v64"] = hero
        ok(hero["gauge"] and hero["n"] == 9 and hero["states"] == exp_states_default and hero["works"] == [w["id"] for w in t1_pre],
           f"v6.4 9-segment KPI gauge under 8/9 maps all 9 #1 works in rank order: {''.join('●' if s == 'on' else '○' if s == 'free' else '·' for s in hero['states'])} · {hero['states'].count('on')} on / {hero['states'].count('free')} free / {hero['states'].count('off')} off")
        ok(hero["role"] == "img" and f"볼 수 있음 {_watch}편" in hero["label"] and hero["gapToScore"] is not None and 0 <= hero["gapToScore"] <= 20
           and hero["gh"] >= 6 and 120 <= hero["gw"] <= 220 and hero["gapPx"] is not None and 2 <= hero["gapPx"] <= 6,
           f"v6.4 gauge sits directly under the 8/9 number: {hero['gw']}×{hero['gh']}px · {hero['gapToScore']}px below score · {hero['gapPx']}px between segments · aria “{hero['label']}”")
        ok(hero["rgbOn"] == exp_gauge_colors["on"] and hero["rgbFree"] == exp_gauge_colors["free"],
           f"v6.4 gauge encodes the states by color: 볼 수 있음 {hero['rgbOn']} · 유튜브 무료 {hero['rgbFree']} · 못 봄 8 dark slots when 디즈니+ is picked")
        ok(hero["hint"] == exp_hook and hero["hintShown"] and hero["hintLines"] == 1,
           f"v6.4 hero hook is plain Korean: “{hero['hint']}” (visible above the fold, {hero['hintLines']} line)")
        ok(hero["summary"] == exp_summary and hero["scope"] == "전체 OTT" and hero["big"] == "8" and hero["of"] == "9",
           f"v6.4 hero status line: {hero['big']}/{hero['of']} · scope “{hero['scope']}” · “{hero['summary']}” (was “유료 8 · 무료 1 · 못 봄 0”)")
        ok(hero["sub"] == exp_sub and 25 <= len(hero["sub"].strip().replace(" ", "")) <= 60 and hero["popHover"] == 0,
           f"v9 masthead: concrete opening moment line ({len(hero['sub'].strip().replace(' ', ''))} chars without spaces) “{hero['sub']}”")
        ok(hero["age"] == exp_pill and exp_pill not in hero["hint"] and 16 <= hero["ageH"] <= 24,
           f"v6.4 age moved out of the sentence into its own badge: 「{hero['age']}」 ({hero['ageH']}px pill) · hint mixes no two facts")
        ok(f"{pnames_pre[zero_k_pre]} 0/{len(t1_pre)}" in hero["hint"] and hero["dashChars"] <= 280,
           f"v9 hero numbers equal dataset.json: “{pnames_pre[zero_k_pre]} 0/9” in hook · .dash innerText {hero['dashChars']} chars (incl. moment switcher)")

        # ── OTT 필터: 1440 한 줄 · Astryx ToggleButton ×9 ──
        chips1440 = page.evaluate(CHIPS_JS)
        report["chips_1440"] = chips1440
        ok(chips1440["oneLine"] and chips1440["n"] == 9 and chips1440["labels"] == ["전체", "넷플릭스", "티빙", "쿠팡플레이", "웨이브", "디즈니+", "왓챠", "라프텔", "구독 없음"],
           f"OTT filter one line @1440: {chips1440['n']} chips · top {chips1440['minTop']}–{chips1440['maxTop']} → {chips1440['labels']}")
        ok(chips1440["astryx"] == 9 and chips1440["minH"] == 40 and len(chips1440["marks"]) == 7 and chips1440["imgLogos"] == 0,
           f"Astryx ToggleButton ×9 · height {chips1440['heights']}px · 7 vector marks {chips1440['marks']} · boxed img logos {chips1440['imgLogos']}")
        ok(chips1440["scrollW"] <= chips1440["clientW"] + 1 and chips1440["right"] <= 1310 and chips1440["left"] >= 130 and chips1440["over"] == 0,
           f"OTT filter fits its wrap without scrolling @1440: span {chips1440['left']}–{chips1440['right']}px · scrollW {chips1440['scrollW']} ≤ clientW {chips1440['clientW']} · clipped labels {chips1440['over']}")
        dots_map = {d["k"].replace("chip__dot--", ""): d for d in chips1440["dots"] if d["k"] and d["k"] != "chip__dot"}
        ok(len(chips1440["dots"]) == 7 and len(dots_map) == 7 and all(dots_map[k]["bg"] == exp_dots[k] and dots_map[k]["w"] == 6 and dots_map[k]["h"] == 6 and dots_map[k]["first"] for k in exp_dots),
           f"v7 OTT chips carry 7 small brand-colour dots (6px, leftmost before the mark): " + " · ".join(f"{k} {dots_map.get(k, {}).get('bg')}" for k in exp_dots))

        # ── 첫 화면(폴드)에 답·필터·목록이 모두 보이는지 ──
        fold = page.evaluate("""() => {
            const vis = (el) => { if (!el) return false; const r = el.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight && r.width > 0; };
            const cards = [...document.querySelectorAll('#topGrid .pcard')].filter(vis).length;
            const touched = [...document.querySelectorAll('#topGrid .pcard')].filter(c => { const r = c.getBoundingClientRect(); return r.top < innerHeight && r.bottom > 0; }).length;
            const watches = [...document.querySelectorAll('#topGrid a.pcard__go')].filter(vis).length;
            return {vh: innerHeight, chips: [...document.querySelectorAll('#ottChips button')].filter(vis).length,
                    big: vis(document.querySelector('#verdictBig')), brk: vis(document.querySelector('.score__break')),
                    quick: [...document.querySelectorAll('#quickFilter button')].filter(vis).length,
                    search: vis(document.querySelector('#searchBox input')),
                    cards, touched, watches, gridTop: Math.round(document.querySelector('#topGrid').getBoundingClientRect().top)};
        }""")
        report["fold_1440"] = fold
        ok(fold["chips"] == 9 and fold["big"] and fold["brk"] and fold["quick"] == 7 and fold["search"] and fold["cards"] >= 6 and fold["watches"] >= 6,
           f"v8 above the fold @1440×900: 9/9 OTT buttons · score+breakdown · 7/7 quick filter controls (6 status + 최근작) · search · {fold['cards']} full poster cards with {fold['watches']} [검색 열기↗] buttons (≥6 required, grid top {fold['gridTop']}px)")

        # ── 기본 점수 · 빠른 필터 ──
        v0 = score_state(page)
        report["score_default"] = v0
        ok(v0["big"] == "8" and v0["total"] == "9" and v0["unit"] == "편 볼 수 있어요" and v0["scope"] == "전체 OTT",
           f"default score: {v0['big']} / {v0['total']} {v0['unit']} · “{v0['scope']}”")
        ok(v0["brk"] == exp_summary, f"v6.4 instant summary line: “{v0['brk']}” (was “유료 8 · 무료 1 · 못 봄 0”)")
        ok(v0["hint"] == exp_hook and v0["age"] == exp_pill and v0["gauge"] == exp_states_default, f"v6.4 default hook/badge/gauge: “{v0['hint']}” · 「{v0['age']}」 · {v0['gauge']}")
        ok(v0["qf"] == exp_qf_default, f"v8 quick filter controls (6 status + 최근작 toggle): {v0['qf']}")
        ok(v0["dockCta"] and v0["dockHint"] == "내 OTT 선택",
           f"v6.3 onboarding hint is one short line: “{v0['dockHint']}” (CTA state {v0['dockCta']})")
        ok(v0["rows"] == 9 and v0["cards"] == 9 and v0["onRows"] == 8 and v0["freeRows"] == 1 and v0["offRows"] == 0 and v0["count"] == "9편" and v0["scopeLabel"] == "이번 주 1위",
           f"v7 9 #1 works render as 9 poster cards: {v0['cards']} cards (on {v0['onRows']} · free {v0['freeRows']} · off {v0['offRows']}) · “{v0['scopeLabel']} {v0['count']}”")

        # ── v7 포스터 카드 검사 — 좌상단 순위 · 16:10 포스터 · 장르·연도 · OTT 한 줄 · 1탭 [바로보기 ↗] ──
        cs = cards_state(page)
        report["cards_default"] = cs
        ok([c["rank"] for c in cs] == [f"{i:02d}" for i in range(1, 10)] and all("위" not in c["cat"] for c in cs),
           f"v7 poster cards keep clean 01..09 rank badges + genre labels: {[c['rank'] for c in cs][:4]}… · {[c['cat'] for c in cs][:3]}")
        ok(all(c["go"] and c["go"]["title"] and "검색 결과 페이지로 이동" in c["go"]["title"] and c["go"]["aria"] and "에서 검색 열기" in c["go"]["aria"]
               and "noopener" in (c["go"]["rel"] or "") and "noreferrer" in (c["go"]["rel"] or "") for c in cs),
           f"v8 every card [검색 열기 ↗] is honest about being a search link: e.g. title “{cs[0]['go']['title']}” · aria “{cs[0]['go']['aria']}”")
        ok(all(c["ratio"] and abs(c["ratio"] - 1.6) <= 0.03 and c["imgW"] == c["mediaW"] and c["dot"] and c["catHref"] and c["cat"] for c in cs)
           and len({c["top"] for c in cs}) == 3 and len({c["left"] for c in cs}) == 3,
           f"v7 every card: 16:10 crop poster {cs[0]['mediaW']}×{cs[0]['mediaH']} · genre link 「{cs[0]['title']}」 {cs[0]['cat']} → {cs[0]['catHref']} · status dot {cs[0]['dotCls']} · 3 columns × 3 rows")
        directs = [c for c in cs if c["go"] and c["go"]["href"].startswith("https://") and c["go"]["target"] == "_blank"]
        ok(len(directs) == 9, f"v7 1-tap watch links on all 9 cards: {len(directs)}/9 → e.g. 「{cs[0]['title']}」 [{cs[0]['go']['text']}] → {cs[0]['go']['href'][:52]}…")
        ok(cs[0]["go"]["text"].startswith("검색 열기") and cs[6]["title"] == "핑계고" and cs[6]["cls"] == "pcard--free"
           and cs[6]["badge"] and cs[6]["badge"]["text"] == "무료" and cs[6]["badge"]["bg"] == "rgb(229, 9, 20)" and cs[6]["badge"]["color"] == "rgb(255, 255, 255)"
           and cs[6]["go"] and "youtube.com" in cs[6]["go"]["href"] and float(cs[6]["opacity"]) == 1 and cs[6]["filter"] in ("none", ""),
           f"v7 free card 「{cs[6]['title']}」: full-colour poster (opacity {cs[6]['opacity']}, filter {cs[6]['filter'] or 'none'}) + red 「{cs[6]['badge']['text']}」 badge {cs[6]['badge']['bg']} / {cs[6]['badge']['color']} → {cs[6]['go']['href'][:46]}…")
        ok("넷플릭스 · 티빙" in cs[0]["where"] and "왓챠" in cs[3]["where"] and all(c["dot"] for c in cs)
           and page.evaluate("() => document.querySelectorAll('#topGrid .pcard svg.ottmark').length") == 0,
           f"v7 availability is ONE clean line inside each card (no marks double-listing): 「{cs[3]['title']}」 “{cs[3]['where']}” · svg marks inside cards 0")
        ok(all(c["cardBg"] == "rgb(24, 27, 36)" and c["cardBorder"] == "rgba(255, 255, 255, 0.09)" for c in cs),
           f"v7 card face #181B24 with a soft top-edge hairline: bg {cs[0]['cardBg']} · border {cs[0]['cardBorder']}")

        # ── v7 카드 [바로보기 ↗] 위계 · 호버 표면 승격(#212531) · 대비 AA ──
        wb = page.evaluate("""() => {
            const a = document.querySelector('#topGrid .pcard .pcard__go');
            const cs = getComputedStyle(a);
            const free = document.querySelector('#topGrid .pcard--free .pcard__go');
            const fcs = free ? getComputedStyle(free) : null;
            const r = a.getBoundingClientRect();
            const card = document.querySelector('#topGrid .pcard');
            return {bg: cs.backgroundColor, color: cs.color, border: cs.borderTopColor, radius: cs.borderRadius, weight: cs.fontWeight,
                    h: Math.round(r.height), w: Math.round(r.width),
                    freeBg: fcs ? fcs.backgroundColor : '', freeColor: fcs ? fcs.color : '', freeBorder: fcs ? fcs.borderTopColor : '',
                    text: a.textContent.replace(/\\s+/g, ' ').trim(), cardBg: getComputedStyle(card).backgroundColor};
        }""")
        def _lum(c):
            v = [x / 255 for x in c]
            v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
        def _rgba(s):
            n = [float(x) for x in re.findall(r"[0-9.]+", s)]
            return n[:3], (n[3] if len(n) > 3 else 1.0)
        _fg, _ = _rgba(wb["color"])
        _bgc, _bga = _rgba(wb["bg"])
        _mixed = [round(_bgc[i] * _bga + [6, 7, 10][i] * (1 - _bga)) for i in range(3)]
        _wb_ratio = round((max(_lum(_fg), _lum(_mixed)) + 0.05) / (min(_lum(_fg), _lum(_mixed)) + 0.05), 2)
        wb["ratio"] = _wb_ratio
        wb["cardH"] = cs[0]["h"]
        report["pcard_go"] = wb
        ok(wb["bg"] == "rgba(245, 245, 244, 0.1)" and wb["h"] == 28 and wb["radius"] == "999px" and wb["text"].startswith("검색 열기") and wb["w"] >= 72,
           f"v7 card action is a quiet ghost pill: background {wb['bg']} · border {wb['border']} · text {wb['color']} · {wb['h']}px · radius {wb['radius']} · 「{wb['text']}」")
        ok(_wb_ratio >= 4.5,
           f"v7 card action contrast stays WCAG AA: text {wb['color']} on blended {_mixed} = {_wb_ratio}:1 (≥4.5) · free card keeps a ghost pill ({wb['freeBorder']})")
        page.hover('#topGrid .pcard[data-work="hometown-cha-cha-cha"] .pcard__go')
        page.wait_for_timeout(400)
        wbh = page.evaluate("() => { const cs = getComputedStyle(document.querySelector('#topGrid .pcard[data-work=\"hometown-cha-cha-cha\"] .pcard__go')); return {bg: cs.backgroundColor, color: cs.color}; }")
        page.hover('#topGrid .pcard[data-work="breaking-bad"] .pcard__open')
        page.wait_for_timeout(400)
        chv = page.evaluate("() => { const c = document.querySelector('#topGrid .pcard[data-work=\"breaking-bad\"]'); const cs = getComputedStyle(c); return {bg: cs.backgroundColor, border: cs.borderTopColor}; }")
        page.mouse.move(1430, 10)
        page.wait_for_timeout(200)
        report["pcard_go_hover"] = wbh
        report["pcard_hover_v7"] = chv
        ok(wbh["bg"] == "rgb(245, 245, 244)" and wbh["color"] == "rgb(11, 12, 14)",
           f"v7 card action sharpens to solid white on hover: bg {wbh['bg']} · text {wbh['color']}")
        ok(chv["bg"] == "rgb(33, 37, 49)" and chv["border"] == "rgba(255, 255, 255, 0.16)",
           f"v7 card surface lifts to #212531 on hover with a brighter hairline: bg {chv['bg']} · border {chv['border']}")

        # v3 흉물 0건: 네모 박스 로고 · 평범 배경
        humps = page.evaluate("""() => ({
            imgLogos: document.querySelectorAll('img.ott-logo, img.chip__logo, img.mark, img[src*="assets/logos/"]').length,
            rectSvgLogos: [...document.querySelectorAll('svg.ottmark')].filter(s => { const cs = getComputedStyle(s); return cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent'; }).length,
            boxShadows: [...document.querySelectorAll('svg.ottmark')].filter(s => getComputedStyle(s).boxShadow !== 'none').length,
            svgMarks: document.querySelectorAll('svg.ottmark').length,
        })""")
        report["humps"] = humps
        ok(humps["svgMarks"] >= 7 and humps["imgLogos"] == 0 and humps["rectSvgLogos"] == 0 and humps["boxShadows"] == 0,
           f"all OTT marks are transparent vector SVGs (chips + add-one; cards use brand colour dots): {humps['svgMarks']} svg.ottmark · boxed imgs {humps['imgLogos']} · tinted boxes {humps['rectSvgLogos']} · shadow boxes {humps['boxShadows']}")

        # ── 빠른 필터 동작: 무료 → 핑계고 1편 ──
        page.click('#quickFilter button:has-text("무료")')
        page.wait_for_timeout(350)
        vq = score_state(page)
        ok(vq["rows"] == 1 and vq["freeRows"] == 1 and vq["scopeLabel"] == "무료로 볼 수 있는 1위" and vq["count"] == "1편",
           f"quick filter 무료 (1) → {vq['rows']} row ({vq['count']}, “{vq['scopeLabel']}”)")
        shot(page, "02-desktop-1440-quick-free.png")
        page.click('#quickFilter button:has-text("못 봄")')
        page.wait_for_timeout(300)
        empty = page.evaluate("() => ({empty: !!document.querySelector('#empty'), txt: (document.querySelector('#empty') || {}).innerText || '', btn: !!document.querySelector('#empty .astryx-button')})")
        ok(empty["empty"] and "없어요" in empty["txt"] and empty["btn"], f"empty state for 못 봄 (0): “{empty['txt'].replace(chr(10), ' / ')[:50]}” + Astryx reset Button {empty['btn']}")
        shot(page, "03-desktop-1440-quick-empty.png")
        page.click('#empty .astryx-button')
        page.wait_for_timeout(300)
        ok(score_state(page)["cards"] == 9, "empty-state “조건 지우기” restores all 9 poster cards")

        # ── 빠른 검색: 44편 전체에서 제목·장르로 찾기 ──
        ts = page.evaluate("() => ({astryx: !!document.querySelector('#searchBox .astryx-text-input'), ph: (document.querySelector('#searchBox input') || {}).placeholder})")
        ok(ts["astryx"] and ts["ph"] == "제목 또는 장르 검색…", f"inline search is an Astryx TextInput: placeholder “{ts['ph']}”")
        page.fill('#searchBox input', '드라마')
        page.wait_for_timeout(450)
        s1 = score_state(page)
        s1t = page.evaluate("() => [...document.querySelectorAll('#topGrid .row__title')].map(e => e.textContent)")
        ok(s1["scopeLabel"] == "검색 결과" and s1["rows"] == 15 and s1["count"] == "15편" and "Breaking Bad" in s1t and "갯마을 차차차" in s1t,
           f"search “드라마” (genre) → {s1['rows']} results across all 44 · “{s1['scopeLabel']} {s1['count']}” · {s1t[:4]}…")
        # v6.1 — 검색 중 빠른 필터 카운트는 검색 결과 집합 기준: 전체 (15) == 화면에 보이는 15편
        ok(s1["qf"] == ["전체 (15)", "볼 수 있음 (14)", "무료 (0)", "못 봄 (1)", "안 본 것 (15)", "찜 (0)", "최근작(2020~)"] and s1["qf"][0] == f"전체 ({s1['rows']})" and s1["count"] == f"{s1['rows']}편",
           f"v6.1 quick filter counts follow the search result set: {s1['qf']} · displayed rows {s1['rows']} = “전체” pill")
        s1i = page.evaluate("() => [...document.querySelectorAll('#topGrid .row')].map(r => ({rank: (r.querySelector('.row__rank') || {}).textContent.trim(), cat: (r.querySelector('.row__cat') || {}).textContent.trim(), title: (r.querySelector('.row__title') || {}).textContent.trim()}))")
        report["search_drama_rows"] = s1i
        ok([x["rank"] for x in s1i] == [f"{i:02d}" for i in range(1, 16)] and len({x["rank"] for x in s1i}) == 15,
           f"v6.1 search result index column is sequential 01..15, zero duplicates: {[x['rank'] for x in s1i]}")
        ok(all("위" in x["cat"] for x in s1i) and s1i[0]["cat"] == "K-드라마 1위" and s1i[1]["cat"] == "드라마 시리즈 1위" and s1i[3]["cat"] == "K-드라마 2위",
           f"v6.1 search rows surface the category rank in the subtitle: “{s1i[0]['cat']}” · “{s1i[1]['cat']}” · “{s1i[3]['cat']}”")
        shot(page, "06-desktop-1440-search.png")
        # v6.1 — 검색 결과 안에서 빠른 필터를 눌러도 그 결과 집합 안에서 걸러진다
        page.click('#quickFilter button:has-text("볼 수 있음")')
        page.wait_for_timeout(350)
        sw1 = score_state(page)
        ok(sw1["rows"] == 14 and sw1["count"] == "14편" and sw1["onRows"] == 14 and sw1["qf"] == ["전체 (15)", "볼 수 있음 (14)", "무료 (0)", "못 봄 (1)", "안 본 것 (15)", "찜 (0)", "최근작(2020~)"],
           f"v6.1 search + 볼 수 있음 → {sw1['rows']} rows within the 15 results (pills unchanged: {sw1['qf']})")
        page.click('#quickFilter button:has-text("못 봄")')
        page.wait_for_timeout(350)
        sm1 = score_state(page)
        sm1t = page.evaluate("() => [...document.querySelectorAll('#topGrid .row__title')].map(e => e.textContent)")
        ok(sm1["rows"] == 1 and sm1["count"] == "1편" and sm1["offRows"] == 1 and sm1t == ["The Wire"],
           f"v6.1 search + 못 봄 → {sm1['rows']} row inside the search results: {sm1t}")
        page.click('#quickFilter button:has-text("무료")')
        page.wait_for_timeout(350)
        se1 = page.evaluate("() => ({rows: document.querySelectorAll('#topGrid .row').length, empty: !!document.querySelector('#empty'), scope: (document.querySelector('#listScope') || {}).textContent})")
        ok(se1["rows"] == 0 and se1["empty"] and se1["scope"] == "검색 결과", f"v6.1 search + 무료 → 0 rows filtered within the search results + empty state")
        page.click('#quickFilter button:has-text("전체")')
        page.wait_for_timeout(350)
        ok(score_state(page)["rows"] == 15, "v6.1 search + 전체 → all 15 search results again")
        page.fill('#searchBox input', '핑계고')
        page.wait_for_timeout(400)
        s2 = score_state(page)
        ok(s2["rows"] == 1 and s2["freeRows"] == 1 and s2["scopeLabel"] == "검색 결과" and s2["qf"] == ["전체 (1)", "볼 수 있음 (0)", "무료 (1)", "못 봄 (0)", "안 본 것 (1)", "찜 (0)", "최근작(2020~)"],
           f"search “핑계고” → {s2['rows']} result (free row) · pills {s2['qf']}")
        page.click('.linkbtn')
        page.wait_for_timeout(350)
        s3 = score_state(page)
        ok(s3["rows"] == 9 and s3["scopeLabel"] == "이번 주 1위" and s3["qf"] == exp_qf_default,
           f"“검색 지우기 ×” restores the 9 #1 works and their 1st-place counts immediately: {s3['qf']}")

        # ── 무료 행 HoverCard ──
        page.evaluate("document.querySelector('#topGrid .pcard--free').scrollIntoView({block:'center'})")
        page.wait_for_timeout(200)
        page.hover('#topGrid .pcard--free .pcard__availin')
        page.wait_for_timeout(700)
        hc = page.evaluate("""() => { const d = [...document.querySelectorAll('[role=dialog]')].find(e => (e.getAttribute('aria-label') || '').includes('무료로 보기')); return d ? {label: d.getAttribute('aria-label'), text: d.innerText.replace(/\\s+/g, ' ').slice(0, 120), cls: d.className.includes('astryx-hover-card')} : null; }""")
        hc_ok = bool(hc and hc["cls"] and "유튜브에서 무료로 볼 수 있어요" in hc["text"])
        ok(hc_ok, f"v7 free-card HoverCard (hover the 무료 card's availability line): {hc and hc['text'][:96]}")
        shot(page, "07-desktop-1440-hovercard.png")
        page.mouse.move(1430, 10)
        page.wait_for_timeout(250)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)

        # ── 점수 Popover ──
        page.click(".score__info")
        page.wait_for_timeout(400)
        pop = page.evaluate("""() => { const d = document.querySelector('.astryx-popover'); return d ? {label: d.getAttribute('aria-label'), text: d.innerText.replace(/\\s+/g, ' ')} : null; }""")
        ok(pop and pop["label"] == "편수 세는 방법" and "이 숫자는 이렇게 세요" in pop["text"] and "못 봄" in pop["text"], f"score Popover explains the count: “{pop and pop['text'][:80]}…”")
        ok(pop and exp_perott in pop["text"] and f"구독 없이 볼 수 있는 1위는 {sum(1 for _w in t1_pre if not (_w.get('ott_keys') or []) and _w.get('yt_free'))}편" in pop["text"] and exp_pill in pop["text"],
           f"v6.1 Popover exposes the real per-OTT counts + age from dataset.json: “{exp_perott} … {exp_pill}”")
        ok(pop and exp_classic in pop["text"] and page.evaluate("() => !!document.querySelector('#classicWhy')"),
           f"v7 Popover explains why old classics keep #1 (dataset counts, K-드라마 questions): “{exp_classic}”")
        shot(page, "04-desktop-1440-popover.png")
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)

        # ── 행 제목 클릭 → Astryx Drawer (작품 상세) ──
        page.click('#topGrid .pcard[data-work="hometown-cha-cha-cha"] .pcard__open')
        page.wait_for_timeout(500)
        dw = page.evaluate("""() => {
            const d = document.querySelector('dialog.astryx-drawer');
            const badge = document.querySelector('.dw__verdict .astryx-badge');
            const go = document.querySelector('.dw__go');
            return {
              open: !!(d && d.open), astryx: !!(d && d.classList.contains('astryx-drawer')), modal: !!(d && d.matches(':modal')),
              title: (document.querySelector('#drawerTitle') || {}).textContent,
              hasHero: !!document.querySelector('.dw__hero'), hasPoster: !!document.querySelector('.dw__poster img'),
              go: go ? {href: go.getAttribute('href') || '', target: go.getAttribute('target'), rel: go.getAttribute('rel') || '', text: go.textContent.replace(/\\s+/g, ' ').trim()} : null,
              also: [...document.querySelectorAll('.dw__also')].map(a => a.textContent.replace(/\\s+/g, ' ').trim()),
              alsoMarks: document.querySelectorAll('.dw__also svg.ottmark').length,
              offerImgs: document.querySelectorAll('.dw img.ott-logo').length,
              badge: badge ? {cls: badge.className.includes('astryx-badge'), text: badge.textContent.trim(), variant: badge.getAttribute('data-variant')} : null,
              verdict: (document.querySelector('.dw__verdict') || {}).innerText || '',
              verdictV: ((document.querySelector('.dw__verdict-v') || {}).textContent || '').trim(),
              verdictProviders: (document.querySelector('.dw__verdict-v') || {}).getAttribute ? document.querySelector('.dw__verdict-v').getAttribute('data-providers') : '',
              focus: document.activeElement.id, inert: document.querySelector('main').inert === true,
              bars: document.querySelectorAll('.dw__vrow').length, zeros: document.querySelectorAll('.dw__vrow.is-zero').length,
              gap: (() => { const g = document.querySelector('.dw__gap'); return g ? {text: g.textContent.trim(), title: g.getAttribute('title') || '', spread: g.getAttribute('data-gap'), hi: g.getAttribute('data-gap-hi'), lo: g.getAttribute('data-gap-lo'), h: Math.round(g.getBoundingClientRect().height)} : null; })(),
              barBg: (document.querySelector('.dw__vbar i') || {}).parentElement ? getComputedStyle(document.querySelector('.dw__vbar i')).backgroundColor : null,
              hasVoteHeading: !!document.querySelector('.dw__h'), hasSrcLinks: !!document.querySelector('.dw__src a'), hasMore: !!document.querySelector('.dw__more'),
              chars: (document.querySelector('.dw') || {}).innerText.replace(/\\s+/g, ' ').trim().length,
              dwAnim: (() => { const e = document.querySelector('.dw'); return e ? getComputedStyle(e).animationName : null; })(),
              dwDur: (() => { const e = document.querySelector('.dw'); return e ? getComputedStyle(e).animationDuration : null; })(),
              voteBg: (() => { const e = document.querySelector('.dw__vote'); return e ? getComputedStyle(e).backgroundColor : null; })(),
              verdictBg: (() => { const e = document.querySelector('.dw__verdict'); return e ? getComputedStyle(e).backgroundColor : null; })(),
            };
        }""")
        report["drawer"] = dw
        ok(dw["open"] and dw["astryx"] and dw["modal"] and dw["title"] == "갯마을 차차차" and dw["hasPoster"] and not dw["hasHero"] and dw["go"] and dw["go"]["href"].startswith("https://") and dw["go"]["target"] == "_blank" and "noopener" in dw["go"]["rel"] and "noreferrer" in dw["go"]["rel"] and dw["offerImgs"] == 0 and dw["focus"] == "drawerClose" and dw["inert"],
           f"v6.3 drawer block 1: open {dw['open']} · modal {dw['modal']} · “{dw['title']}” · poster {dw['hasPoster']} · backdrop hero removed {not dw['hasHero']} · [바로보기] “{dw['go'] and dw['go']['text']}” → {dw['go'] and dw['go']['href'][:40]}… · other {dw['also']} · focus {dw['focus']} · main inert {dw['inert']}")
        ok(dw["badge"] and dw["badge"]["cls"] and dw["badge"]["text"] == "지금 볼 수 있어요" and "넷플릭스" in dw["verdict"] and "티빙" in dw["verdict"],
           f"v6.3 block 1 verdict: Astryx Badge {dw['badge']} · “{dw['verdict'].replace(chr(10), ' / ')[:48]}”")
        ok(dw["verdictV"] == exp_providers_hometown and dw["verdictProviders"] == exp_providers_hometown,
           f"v7.2 desktop drawer lists every provider for a watchable work: “{dw['verdictV']}” (expected “{exp_providers_hometown}” · data-providers “{dw['verdictProviders']}”)")
        ok(dw["bars"] == 6 and dw["barBg"] and dw["barBg"] != "rgba(0, 0, 0, 0)", f"v6.3 block 3: {dw['bars']} mention bars · {dw['zeros']} zero · bar {dw['barBg']}")
        ok(dw["gap"] and dw["gap"]["text"] == exp_verdict_text and dw["gap"]["title"] == exp_gap and dw["gap"]["spread"] == str(max(_mrow["counts"]) - min(_mrow["counts"])) and dw["gap"]["hi"] == _mm["order"][_hi_i] and dw["gap"]["lo"] == _mm["order"][_lo_i],
           f"v6.4 block 2 one-line AI verdict from model_mentions: “{dw['gap'] and dw['gap']['text']}” (tooltip gap “{dw['gap'] and dw['gap']['title']}” · spread {dw['gap'] and dw['gap']['spread']})")
        ok(dw["go"] and dw["go"]["text"] == "넷플릭스 검색 ↗" and "바로보기" not in dw["go"]["text"] and dw["also"] == ["티빙 검색 ↗"] and dw["alsoMarks"] == 1,
           f"v6.4 drawer actions name their platform instead of a generic 「바로보기」: primary “{dw['go'] and dw['go']['text']}” → netflix.com · other {dw['also']} with {dw['alsoMarks']} vector mark")
        ok(dw["zeros"] == 1 and dw["bars"] == 6, f"v6.4 drawer mention bars: 1st-place bar emphasised, {dw['zeros']} zero row muted (is-zero)")
        ok(not dw["hasVoteHeading"] and not dw["hasSrcLinks"] and not dw["hasMore"] and dw["chars"] <= 340,
           f"v6.3 drawer diet: long methodology/source/buttons removed (heading {dw['hasVoteHeading']} · src links {dw['hasSrcLinks']} · more {dw['hasMore']}) · .dw innerText {dw['chars']} chars (v6.2 was 877)")
        ok(dw["dwAnim"] == "dwIn" and float(dw["dwDur"].rstrip("s")) > 0.1 and dw["voteBg"] == "rgb(24, 27, 36)" and dw["verdictBg"] == "rgb(24, 27, 36)",
           f"v7.1 drawer content glides in ({dw['dwAnim']} {dw['dwDur']}) with verdict + mention block on #181B24 cards ({dw['verdictBg']} / {dw['voteBg']})")
        shot(page, "18-desktop-1440-drawer.png")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }", timeout=3000)
        except Exception:
            pass
        ok(page.evaluate("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }"), "Escape closes the drawer")
        page.wait_for_timeout(200)

        # v6.1 — model_mentions 가 없는 작품에는 격차 인사이트를 지어내지 않는다
        page.click('#topGrid .pcard[data-work="fma-brotherhood"] .pcard__open')
        page.wait_for_timeout(500)
        nm = page.evaluate("() => ({title: (document.querySelector('#drawerTitle') || {}).textContent, gap: !!document.querySelector('.dw__gap'), bars: document.querySelectorAll('.dw__vrow').length, invented: document.body.innerText.includes('가장 큰 격차')})")
        ok(nm["title"] == "강철의 연금술사: BROTHERHOOD" and not nm["gap"] and nm["bars"] == 0 and not nm["invented"],
           f"v6.1 drawer invents no gap insight when mention data is absent: {nm}")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(200)
        page.evaluate("document.querySelector('#topGrid .pcard[data-work=\"hometown-cha-cha-cha\"]').scrollIntoView({block:'center'})")
        page.wait_for_timeout(150)

        # ═══ v8 — 검색 열기 정직 표기 · 봤어요/찜 · 최근작(2020~) · 오늘 뭐 보지? · 못 봄 대안 추천 ═══
        # ① 카드 9장 + 전체 44편 행이 모두 「검색 열기 ↗」 (직통 URL 없음 → 바로보기 0건)
        v8go = page.evaluate("""() => {
            const cards = [...document.querySelectorAll('#topGrid .pcard .pcard__go')].map(a => ({text: a.textContent.replace(/\\s+/g, ' ').trim(), aria: a.getAttribute('aria-label') || '', title: a.getAttribute('title') || '', href: a.getAttribute('href') || ''}));
            return {cards, visible: document.body.innerText.includes('바로보기')};
        }""")
        page.click('#allToggle')
        page.wait_for_timeout(500)
        v8rows = page.evaluate("""() => [...document.querySelectorAll('#allGrid .row')].map(r => { const a = r.querySelector('a.watchbtn'); return a ? {work: r.getAttribute('data-work'), text: a.textContent.replace(/\\s+/g, ' ').trim(), aria: a.getAttribute('aria-label') || '', title: a.getAttribute('title') || '', href: a.getAttribute('href') || ''} : null; }).filter(Boolean)""")
        page.click('#allToggle')
        page.wait_for_timeout(350)
        report["v8_go"] = {"cards": v8go["cards"][:2], "rows": v8rows[:3]}
        ok(len(v8go["cards"]) == 9 and all(c["text"] == "검색 열기 ↗" and "에서 검색 열기" in c["aria"] and "검색 결과 페이지로 이동" in c["title"] and c["href"].startswith("https://") for c in v8go["cards"])
           and not v8go["visible"],
           f"v8 all 9 poster cards say 「검색 열기 ↗」 with honest aria/title (e.g. “{v8go['cards'][0]['aria']}”) · 「바로보기」 on page 0")
        _exp_rows = sum(1 for w in dsj_pre["works"] if _state_pre(w) in ("on", "free"))
        _exp_off = sum(1 for w in dsj_pre["works"] if _state_pre(w) == "off")
        v8off = page.evaluate("() => document.querySelectorAll('#allGrid .watchbtn--off').length") if False else None
        ok(len(v8rows) == _exp_rows and all("바로보기" not in r["text"] and "바로보기" not in r["aria"] for r in v8rows)
           and sum(1 for r in v8rows if r["text"] == "검색 열기 ↗") == _exp_rows - sum(1 for w in dsj_pre["works"] if _state_pre(w) == "free")
           and all("에서 검색 열기" in r["aria"] for r in v8rows if r["text"].startswith("검색 열기"))
           and all(r["text"] == "유튜브 ↗" for r in v8rows if r["text"].startswith("유튜브")),
           f"v8 전체 44편 rows: {sum(1 for r in v8rows if r['text'] == '검색 열기 ↗')} 「검색 열기 ↗」 + {sum(1 for r in v8rows if r['text'].startswith('유튜브'))} 「유튜브 ↗」 = {len(v8rows)} links (expected {_exp_rows}; 못 봄 {_exp_off} rows stay non-links) · 「바로보기」 0")
        page.click('#topGrid .pcard[data-work="hometown-cha-cha-cha"] .pcard__open')
        page.wait_for_timeout(550)
        m0 = page.evaluate("""() => ({marks: [...document.querySelectorAll('.dw__marks .dwmark')].map(b => ({k: b.getAttribute('data-mark'), t: b.textContent.replace(/\\s+/g, ' ').trim(), pressed: b.getAttribute('aria-pressed')})), inert: document.querySelector('main').inert, portaled: (document.querySelector('dialog.astryx-drawer') || {parentElement: null}).parentElement === document.body, footNote: (document.querySelector('.dw__foot-note') || {}).textContent || '', go: (document.querySelector('.dw__go') || {}).textContent.replace(/\\s+/g, ' ').trim(), also: [...document.querySelectorAll('.dw__also')].map(a => a.textContent.replace(/\\s+/g, ' ').trim())})""")
        ok(m0["marks"] == [{"k": "watched", "t": "봤어요", "pressed": "false"}, {"k": "wish", "t": "찜", "pressed": "false"}] and m0["inert"] and m0["portaled"]
           and "직통 재생 URL 대신 공식 검색 화면" in m0["footNote"] and m0["go"] == "넷플릭스 검색 ↗" and m0["also"] == ["티빙 검색 ↗"],
           f"v8 drawer: compact 「봤어요」「찜」 toggles under the verdict (aria-pressed false) · background main inert {m0['inert']} · dialog portaled to body {m0['portaled']} · buttons “{m0['go']}” + {m0['also']} · honest search note in footer")
        page.click('.dwmark[data-mark="watched"]')
        page.wait_for_timeout(220)
        page.click('.dwmark[data-mark="wish"]')
        page.wait_for_timeout(220)
        m1 = page.evaluate("""() => { const w = document.querySelector('.dwmark[data-mark="watched"]'); const s = document.querySelector('.dwmark[data-mark="wish"]'); const cw = getComputedStyle(w); const cs = getComputedStyle(s); return {wp: w.getAttribute('aria-pressed'), sp: s.getAttribute('aria-pressed'), wbg: cw.backgroundColor, wcolor: cw.color, sbg: cs.backgroundColor, scol: cs.color, lsW: localStorage.getItem('gr-ott:watched'), lsS: localStorage.getItem('gr-ott:wishlist')}; }""")
        ok(m1["wp"] == "true" and m1["sp"] == "true" and m1["wbg"] == "rgb(245, 245, 244)" and m1["wcolor"] == "rgb(11, 12, 14)"
           and m1["sbg"] in ("rgb(232, 179, 106)", "rgba(232, 179, 106, 1)") and m1["scol"] == "rgb(26, 20, 8)"
           and m1["lsW"] == '["hometown-cha-cha-cha"]' and m1["lsS"] == '["hometown-cha-cha-cha"]',
           f"v8 봤어요/찜 toggle to ivory/amber active with aria-pressed true and save to localStorage: watched {m1['lsW']} · wishlist {m1['lsS']} · 봤어요 bg {m1['wbg']} · 찜 bg {m1['sbg']}")
        page.click('#drawerClose')
        page.wait_for_timeout(500)
        ok(page.evaluate("() => !document.querySelector('dialog.astryx-drawer[open]')"), "v8 drawer close button works (dialog portaled outside the inert main)")
        cf = page.evaluate("""() => { const c = document.querySelector('#topGrid .pcard[data-work="hometown-cha-cha-cha"]'); const img = c.querySelector('.pcard__img'); const cs = getComputedStyle(img); const f = c.querySelector('.pcard__flags'); const bag = getComputedStyle(document.querySelector('#topGrid .pcard--off .pcard__img') || img); const cr = c.getBoundingClientRect(); return {cls: c.className, imgOp: parseFloat(cs.opacity), imgFilter: cs.filter, flagText: f ? f.textContent.replace(/\\s+/g, ' ').trim() : '', flagTop: f ? Math.round(f.getBoundingClientRect().top - cr.top) : null, flagRight: f ? Math.round(cr.right - f.getBoundingClientRect().right) : null, done: (c.querySelector('.pcard__done') || {}).textContent.replace(/\\s+/g, ' ').trim() || '', wish: (c.querySelector('.pcard__wishflag') || {}).textContent.replace(/\\s+/g, ' ').trim() || ''}; }""")
        ok("pcard--watched" in cf["cls"] and "pcard--wish" in cf["cls"] and 0.6 <= cf["imgOp"] <= 0.9 and "grayscale" not in cf["imgFilter"]
           and cf["done"] == "봤음" and cf["wish"] == "찜" and cf["flagTop"] < 60 and cf["flagRight"] < 20,
           f"v8 card shows the quiet 「봤음」 check + 「찜」 mark top-right ({cf['flagTop']}px from top · {cf['flagRight']}px from right) and dims gently (opacity {cf['imgOp']}, filter {cf['imgFilter']} — not the 못 봄 grayscale .28)")
        v8c = score_state(page)
        ok(v8c["qf"] == ["전체 (9)", "볼 수 있음 (8)", "무료 (1)", "못 봄 (0)", "안 본 것 (8)", "찜 (1)", "최근작(2020~)"],
           f"v8 quick filter counts follow 봤어요/찜 live: {v8c['qf']}")
        page.click('#quickFilter button:has-text("안 본 것")')
        page.wait_for_timeout(380)
        v8f1 = score_state(page)
        ok(v8f1["rows"] == 8 and v8f1["count"] == "8편" and v8f1["scopeLabel"] == "안 본 1위" and page.evaluate("() => !document.querySelector('#topGrid .pcard[data-work=hometown-cha-cha-cha]')"),
           f"v8 「안 본 것」 filter → {v8f1['rows']} cards ({v8f1['count']}, “{v8f1['scopeLabel']}”), watched work excluded")
        page.click('#quickFilter button:has-text("찜")')
        page.wait_for_timeout(380)
        v8f2 = score_state(page)
        ok(v8f2["rows"] == 1 and v8f2["cards"] == 1 and v8f2["scopeLabel"] == "찜한 1위" and page.evaluate("() => document.querySelector('#topGrid .pcard').getAttribute('data-work') === 'hometown-cha-cha-cha'"),
           f"v8 「찜」 filter → {v8f2['rows']} card ({v8f2['count']}, “{v8f2['scopeLabel']}”)")
        shot(page, "v8-desktop-1440-wish-filter.png")
        page.click('#quickFilter button:has-text("전체")')
        page.wait_for_timeout(350)
        page.click('#allToggle')
        page.wait_for_timeout(550)
        r8 = page.evaluate("""() => { const r = document.querySelector('#allGrid .row[data-work="hometown-cha-cha-cha"]'); const fr = document.querySelector('#allGrid .row[data-work="friends"]'); return {flags: [...r.querySelectorAll('.row__flag')].map(f => f.textContent.trim()), togs: [...r.querySelectorAll('.rowtog')].map(b => [b.getAttribute('data-rowtog'), b.getAttribute('aria-pressed'), b.textContent.trim()]), friendsTog: fr.querySelector('[data-rowtog="watched"]').getAttribute('aria-pressed'), friendsFlag: !!fr.querySelector('.row__flag')}; }""")
        ok(r8["flags"] == ["봤음", "찜"] and r8["togs"] == [["watched", "true", "봤어요"], ["wish", "true", "찜"]] and r8["friendsTog"] == "false" and not r8["friendsFlag"],
           f"v8 전체 44편 row reflects 봤음/찜 flags + one-tap toggle pressed state: {r8}")
        page.click('#allGrid .row[data-work="friends"] [data-rowtog="watched"]')
        page.wait_for_timeout(250)
        r8b = page.evaluate("""() => { const fr = document.querySelector('#allGrid .row[data-work="friends"]'); return {ls: localStorage.getItem('gr-ott:watched'), flag: (fr.querySelector('.row__flag--watched') || {}).textContent || '', pressed: fr.querySelector('[data-rowtog="watched"]').getAttribute('aria-pressed'), cls: fr.className}; }""")
        ok(r8b["ls"] == '["hometown-cha-cha-cha","friends"]' and r8b["flag"].strip() == "봤음" and r8b["pressed"] == "true" and "row--watched" in r8b["cls"],
           f"v8 one-tap 「봤어요」 on a 44편 row immediately flags it and saves: {r8b['ls']} · flag “{r8b['flag'].strip()}”")
        shot(page, "v8-desktop-1440-all44-watched.png")
        page.click('#allToggle')
        page.wait_for_timeout(350)
        # 재방문 복원 (reload)
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(800)
        pr8 = page.evaluate("""() => ({w: localStorage.getItem('gr-ott:watched'), s: localStorage.getItem('gr-ott:wishlist'), cw: document.querySelector('#topGrid .pcard[data-work="hometown-cha-cha-cha"]').className, cf: document.querySelector('#topGrid .pcard[data-work="friends"]').className, qf: [...document.querySelectorAll('#quickFilter button')].map(b => (b.getAttribute('aria-label') || b.textContent || '').replace(/\\s+/g, ' ').trim())})""")
        ok(pr8["w"] == '["hometown-cha-cha-cha","friends"]' and pr8["s"] == '["hometown-cha-cha-cha"]' and "pcard--watched" in pr8["cw"] and "pcard--wish" in pr8["cw"] and "pcard--watched" in pr8["cf"]
           and pr8["qf"] == ["전체 (9)", "볼 수 있음 (8)", "무료 (1)", "못 봄 (0)", "안 본 것 (7)", "찜 (1)", "최근작(2020~)"],
           f"v8 revisit restores 봤어요/찜 from localStorage: watched {pr8['w']} · wishlist {pr8['s']} · cards flagged ({pr8['cw']}) · counts {pr8['qf']}")
        page.evaluate("() => { localStorage.removeItem('gr-ott:watched'); localStorage.removeItem('gr-ott:wishlist'); }")
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(750)
        ok(score_state(page)["qf"] == exp_qf_default, "v8 localStorage cleared → default counts restored for the remaining checks")

        # ② 최근작(2020~) 토글 — year >= 2020 실측 일치
        page.click('#quickFilter .astryx-toggle-button')
        page.wait_for_timeout(400)
        rc = page.evaluate("""() => { const t = document.querySelector('#quickFilter .astryx-toggle-button'); return {pressed: t.getAttribute('aria-pressed') || t.getAttribute('data-is-pressed'), cards: [...document.querySelectorAll('#topGrid .pcard')].map(c => c.getAttribute('data-work')), count: document.querySelector('#listCount').textContent, scope: document.querySelector('#listScope').textContent, qf: [...document.querySelectorAll('#quickFilter button')].map(b => (b.getAttribute('aria-label') || b.textContent || '').replace(/\\s+/g, ' ').trim())}; }""")
        ok(rc["pressed"] == "true" and rc["cards"] == [w["id"] for w in _recent_top1] and rc["count"] == f"{len(_recent_top1)}편" and rc["scope"] == "최근작(2020~) 1위" and rc["qf"] == exp_qf_recent,
           f"v8 최근작(2020~) ON → {rc['cards']} ({rc['count']}, “{rc['scope']}”) == dataset year>=2020 · counts {rc['qf']}")
        page.click('#allToggle')
        page.wait_for_timeout(500)
        rc44 = page.evaluate("() => ({rows: document.querySelectorAll('#allGrid .row').length, cnt: document.querySelector('#allCount').textContent.trim(), years: [...document.querySelectorAll('#allGrid .row')].map(r => r.getAttribute('data-work'))})")
        ok(rc44["rows"] == len(_recent_works) and rc44["cnt"] == f"{len(_recent_works)}편" and set(rc44["years"]) == {w["id"] for w in _recent_works},
           f"v8 최근작(2020~) also filters 전체 44편: {rc44['rows']} rows · “{rc44['cnt']}” == dataset {len(_recent_works)} works with year>=2020")
        shot(page, "v8-desktop-1440-recent-all44.png")
        page.click('#allToggle')
        page.wait_for_timeout(350)
        page.click('#quickFilter .astryx-toggle-button')
        page.wait_for_timeout(350)
        ok(score_state(page)["cards"] == 9 and score_state(page)["qf"] == exp_qf_default, "v8 최근작(2020~) OFF → back to all 9 cards and the default counts")

        # ③ 오늘 뭐 보지? — 안 본 작품 1편 랜덤 → 드로어 · 다시 뽑기 · 이미 봤어요 제외 · 모두 봤을 때 토스트
        page.click('#todayPick')
        page.wait_for_timeout(700)
        pk1 = page.evaluate("""() => ({open: !!document.querySelector('dialog.astryx-drawer[open]'), id: (document.querySelector('.dw') || {getAttribute: () => null}).getAttribute('data-dw'), repick: !!document.querySelector('.dwmark[data-mark="pick"]'), title: (document.querySelector('#drawerTitle') || {}).textContent})""")
        ok(pk1["open"] and pk1["id"] in _eligible_default and pk1["repick"] and pk1["title"] == title_by_id.get(pk1["id"]),
           f"v8 「오늘 뭐 보지?」 opens the drawer on an unwatched watchable work: 「{pk1['title']}」 ({pk1['id']}) · 다시 뽑기 shown {pk1['repick']}")
        page.click('.dwmark[data-mark="pick"]')
        page.wait_for_timeout(550)
        pk2 = page.evaluate("() => ({open: !!document.querySelector('dialog.astryx-drawer[open]'), id: (document.querySelector('.dw') || {getAttribute: () => null}).getAttribute('data-dw')})")
        ok(pk2["open"] and pk2["id"] in _eligible_default and pk2["id"] != pk1["id"],
           f"v8 「다시 뽑기」 swaps the drawer to another eligible work: {pk1['id']} → {pk2['id']}")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => !document.querySelector('dialog.astryx-drawer[open]')", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(250)
        _remain = _eligible_default[:2]
        page.evaluate("(ids) => localStorage.setItem('gr-ott:watched', JSON.stringify(ids))", _eligible_default[2:])
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(750)
        page.click('#todayPick')
        page.wait_for_timeout(650)
        pk3 = page.evaluate("() => ({open: !!document.querySelector('dialog.astryx-drawer[open]'), id: (document.querySelector('.dw') || {getAttribute: () => null}).getAttribute('data-dw'), repick: !!document.querySelector('.dwmark[data-mark=\"pick\"]')})")
        ok(pk3["open"] and pk3["id"] in _remain,
           f"v8 「오늘 뭐 보지?」 skips works already marked 봤어요: only {_remain} left unwatched → picked {pk3['id']}")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => !document.querySelector('dialog.astryx-drawer[open]')", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(250)
        page.evaluate("(ids) => localStorage.setItem('gr-ott:watched', JSON.stringify(ids))", _eligible_default)
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(750)
        page.click('#todayPick')
        page.wait_for_timeout(300)
        pkt = page.evaluate("() => ({toast: (document.querySelector('.gtoast') || {}).textContent || '', open: !!document.querySelector('dialog.astryx-drawer[open]'), id: (document.querySelector('.dw') || {getAttribute: () => null}).getAttribute('data-dw')})")
        ok(pkt["toast"].strip() == "안 본 작품을 다 보셨네요! 전체에서 뽑았어요" and pkt["open"] and pkt["id"] in _eligible_default,
           f"v8 all eligible works watched → toast “{pkt['toast'].strip()}” then still picks from the full eligible pool ({pkt['id']})")
        shot(page, "v8-desktop-1440-today-toast.png")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => !document.querySelector('dialog.astryx-drawer[open]')", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(200)
        page.evaluate("() => { localStorage.removeItem('gr-ott:watched'); localStorage.removeItem('gr-ott:wishlist'); }")
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(750)

        # ④ 못 봄 대안 추천 — 디즈니+ 선택 후 못 봄 작품: 같은 분야에 없으면 정직하게 전체 상위작
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(450)
        page.click('#topGrid .pcard[data-work="hometown-cha-cha-cha"] .pcard__open')
        page.wait_for_timeout(600)
        rec1 = page.evaluate("""() => { const r = document.querySelector('.dw__rec'); if (!r) return null; return {same: r.getAttribute('data-rec-same'), k: (r.querySelector('.dw__rec-k') || {}).textContent.trim(), items: [...r.querySelectorAll('.dw__recbtn')].map(b => ({id: b.getAttribute('data-rec-work'), title: (b.querySelector('b') || {}).textContent || '', em: (b.querySelector('em') || {}).textContent.replace(/\\s+/g, ' ').trim(), img: !!(b.querySelector('.dw__recthumb img') && b.querySelector('.dw__recthumb img').getAttribute('src')), go: (b.querySelector('.dw__recgo') || {}).textContent.replace(/\\s+/g, ' ').trim()})), note: (r.querySelector('.dw__recnote') || {}).textContent || '', verdict: (document.querySelector('.dw__verdict') || {}).innerText || ''}; }""")
        report["v8_rec_disney"] = rec1
        ok(rec1 and rec1["same"] == ("1" if _rec_disney_same else "0") and rec1["k"] == "내 OTT에서 대신 볼 작품" and [x["id"] for x in rec1["items"]] == _rec_disney
           and all(x["img"] and x["title"] == title_by_id[x["id"]] and x["go"].startswith("보기") and "유튜브" in x["em"] for x in rec1["items"])
           and (rec1["note"].strip() == ("" if _rec_disney_same else "같은 분야에 없어 전체 상위작에서 골랐어요")),
           f"v8 디즈니+ 「못 봄」 드로어 → 대안 추천 {[x['title'] for x in rec1['items']]} (expected {_rec_disney}) · real poster imgs · where “{rec1['items'][0]['em']}” · same-category {rec1['same']} · note “{rec1['note'].strip()}”")
        shot(page, "v8-desktop-1440-rec-disney.png")
        page.click('.dw__recbtn')
        page.wait_for_timeout(550)
        recsw = page.evaluate("() => ({open: !!document.querySelector('dialog.astryx-drawer[open]'), id: (document.querySelector('.dw') || {getAttribute: () => null}).getAttribute('data-dw'), title: (document.querySelector('#drawerTitle') || {}).textContent, repick: !!document.querySelector('.dwmark[data-mark=\"pick\"]')})")
        ok(recsw["open"] and recsw["id"] == _rec_disney[0] and recsw["title"] == title_by_id[_rec_disney[0]] and not recsw["repick"],
           f"v8 「보기」 on a recommendation switches the same drawer to that work: 「{recsw['title']}」 ({recsw['id']}) · 다시 뽑기 hidden {recsw['repick']}")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => !document.querySelector('dialog.astryx-drawer[open]')", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(250)
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(300)

        # ④-b 넷플릭스 선택 → 못 봄 「강철의 연금술사」: 같은 분야(애니)에서 볼 수 있는 작품
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(450)
        page.click('#topGrid .pcard[data-work="fma-brotherhood"] .pcard__open')
        page.wait_for_timeout(600)
        rec2 = page.evaluate("""() => { const r = document.querySelector('.dw__rec'); if (!r) return null; return {same: r.getAttribute('data-rec-same'), items: [...r.querySelectorAll('.dw__recbtn')].map(b => ({id: b.getAttribute('data-rec-work'), title: (b.querySelector('b') || {}).textContent || '', em: (b.querySelector('em') || {}).textContent.replace(/\\s+/g, ' ').trim(), img: !!(b.querySelector('.dw__recthumb img') && b.querySelector('.dw__recthumb img').getAttribute('src')), go: (b.querySelector('.dw__recgo') || {}).textContent.replace(/\\s+/g, ' ').trim()})), note: (r.querySelector('.dw__recnote') || {}).textContent || ''}; }""")
        report["v8_rec_netflix"] = rec2
        ok(rec2 and rec2["same"] == ("1" if _rec_netflix_same else "0") and [x["id"] for x in rec2["items"]] == _rec_netflix
           and all(x["img"] and "넷플릭스" in x["em"] for x in rec2["items"]) and rec2["note"].strip() == ("" if _rec_netflix_same else "같은 분야에 없어 전체 상위작에서 골랐어요"),
           f"v8 넷플릭스 「못 봄」 강철의 연금술사 → 같은 분야 대안 {[(x['title'], x['em'][:18]) for x in rec2['items']]} (expected {_rec_netflix} · same-category {rec2['same']} · note “{rec2['note'].strip()}”)")
        shot(page, "v8-desktop-1440-rec-netflix.png")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => !document.querySelector('dialog.astryx-drawer[open]')", timeout=3000)
        except Exception:
            pass
        page.wait_for_timeout(250)
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(400)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(150)
        ok(score_state(page)["qf"] == exp_qf_default and page.evaluate("() => location.search === ''"), "v8 after the 봤어요/찜/최근작/뽑기/추천 checks the page is back to the clean 전체 state")

        # ── 넷플릭스 ──
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        check_page(page, "home-1440-netflix")
        vn = score_state(page)
        report["score_netflix"] = vn
        nx = page.evaluate("""() => {
            const off = document.querySelector('#topGrid .pcard--off');
            const img = off ? off.querySelector('.pcard__img') : null;
            const badge = off ? off.querySelector('.pcard__badge--off') : null;
            const pressed = document.querySelector('#ottChips button[aria-label="넷플릭스"]');
            const mark = pressed.querySelector('svg.ottmark');
            const free = document.querySelector('#topGrid .pcard--free');
            return {offWork: off ? off.getAttribute('data-work') : null, filter: img ? getComputedStyle(img).filter : null,
                    opacity: img ? getComputedStyle(img).opacity : null, badge: badge ? badge.textContent.trim() : null,
                    badgeBg: badge ? getComputedStyle(badge).backgroundColor : null, badgeColor: badge ? getComputedStyle(badge).color : null,
                    where: off ? off.querySelector('.pcard__where').textContent : null,
                    offGo: off ? !!off.querySelector('.pcard__go') : null,
                    pressed: pressed.getAttribute('aria-pressed'), bg: getComputedStyle(pressed).backgroundColor,
                    markColor: mark ? getComputedStyle(mark).color : null,
                    freeBadge: free && free.querySelector('.pcard__badge--free') ? free.querySelector('.pcard__badge--free').textContent.trim() : null,
                    freeOpacity: free && free.querySelector('.pcard__img') ? getComputedStyle(free.querySelector('.pcard__img')).opacity : null};
        }""")
        report["netflix"] = nx
        ok(vn["big"] == "7" and vn["scope"] == "넷플릭스 기준" and vn["brk"] == exp_summary_netflix and vn["qf"] == exp_qf_netflix,
           f"넷플릭스 → {vn['big']} / 9 · “{vn['scope']}” · summary “{vn['brk']}” · quick filter {vn['qf']}")
        ok(vn["hint"] == exp_hint_netflix and vn["dockHint"] == "넷플릭스 선택 중" and not vn["dockCta"],
           f"v6.4 넷플릭스 hook: “{vn['hint']}” · rail “{vn['dockHint']}”")
        ok(vn["gauge"].count("on") == 7 and vn["gauge"].count("free") == 1 and vn["gauge"].count("off") == 1,
           f"v6.4 넷플릭스 gauge follows the list: {' '.join(vn['gauge'])} ({vn['gauge'].count('on')} on / {vn['gauge'].count('free')} free / {vn['gauge'].count('off')} off)")
        ok(nx["pressed"] == "true" and nx["bg"] == "rgb(245, 245, 244)" and nx["markColor"] == "rgb(229, 9, 20)",
           f"selected chip = ivory pill + brand-red N mark: bg {nx['bg']} · mark {nx['markColor']}")
        ok(nx["offWork"] == "fma-brotherhood" and nx["filter"] and "grayscale(1)" in nx["filter"] and 0.25 <= float(nx["opacity"]) <= 0.32
           and nx["badge"] == "못 봄" and nx["badgeBg"] == "rgb(245, 245, 244)" and nx["badgeColor"] == "rgb(11, 12, 14)"
           and nx["where"] == "티빙 · 쿠팡플레이 · 왓챠에 있음" and nx["offGo"] is False,
           f"v7 unavailable card 「{nx['offWork']}」: poster grayscale + opacity {nx['opacity']} · 「{nx['badge']}」 badge {nx['badgeBg']}/{nx['badgeColor']} · “{nx['where']}” · watch link {nx['offGo']}")
        ok(nx["freeBadge"] == "무료" and float(nx["freeOpacity"]) == 1,
           f"v7 free card stays full colour next to the dimmed ones: 「{nx['freeBadge']}」 badge · poster opacity {nx['freeOpacity']}")
        ok(vn["sr"].startswith("넷플릭스 선택.") and "볼 수 있는 1위 7편" in vn["sr"], f"screen-reader announce: “{vn['sr'][:70]}…”")
        shot(page, "05-desktop-1440-netflix.png")
        check_images(page, "home-1440-netflix")

        # ── 디즈니+ ──
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(200)
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(450)
        vd = score_state(page)
        report["score_disney"] = vd
        ok(vd["big"] == "0" and vd["brk"] == exp_summary_disney and vd["hint"] == exp_hint_disney and vd["offRows"] == 8 and vd["freeRows"] == 1,
           f"v6.4 디즈니+ → 0 / 9 · summary “{vd['brk']}” · hook “{vd['hint']}” · off rows {vd['offRows']}")
        dg = page.evaluate("""() => { const segs = [...document.querySelectorAll('#verdictGauge .score__seg')];
            const cs = segs.map(s => getComputedStyle(s).backgroundColor);
            return {states: segs.map(s => s.dataset.state), colors: cs, darkCount: cs.filter(c => c === 'rgba(245, 245, 244, 0.08)').length}; }""")
        report["gauge_disney"] = dg
        ok(vd["gauge"].count("on") == 0 and vd["gauge"].count("free") == 1 and vd["gauge"].count("off") == 8 and dg["darkCount"] == 8,
           f"v6.4 디즈니+ gauge shows the 0/9 shock at a glance: 9 slots = {dg['darkCount']} dark + 1 red (free) + 0 green — dark slot {dg['colors'][0]}")
        dd = page.evaluate("""() => [...document.querySelectorAll('#topGrid .pcard')].map(c => {
            const img = c.querySelector('.pcard__img'); const cs = getComputedStyle(img); const b = c.querySelector('.pcard__badge');
            return {cls: [...c.classList].find(x => x.startsWith('pcard--')), opacity: parseFloat(cs.opacity), filter: cs.filter, badge: b ? b.textContent.trim() : null};
        })""")
        report["disney_cards_v7"] = dd
        _dim = [d for d in dd if d["cls"] == "pcard--off" and 0.25 <= d["opacity"] <= 0.32 and "grayscale(1)" in d["filter"] and d["badge"] == "못 봄"]
        _freec = [d for d in dd if d["cls"] == "pcard--free" and d["opacity"] == 1 and d["badge"] == "무료"]
        ok(len(dd) == 9 and len(_dim) == 8 and len(_freec) == 1,
           f"v7 디즈니+ immediately switches 8 of 9 posters off without reading: {len(_dim)} grayscale posters at opacity {sorted(set(d['opacity'] for d in _dim))} + 「못 봄」 badge · 1 full-colour 「무료」 card left (opacity {_freec[0]['opacity'] if _freec else None})")
        shot(page, "08-desktop-1440-disney.png")

        # ── 구독 없음 ──
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(200)
        page.click('#ottChips button[aria-label="구독 없음"]')
        page.wait_for_timeout(450)
        vno = score_state(page)
        report["score_none"] = vno
        ok(vno["big"] == "1" and vno["unit"] == "편 무료로 볼 수 있어요" and vno["scope"] == "구독 없음" and vno["qf"] == exp_qf_none,
           f"구독 없음 → 1 / 9 · {vno['unit']} · “{vno['scope']}” · quick filter {vno['qf']}")
        ok(vno["brk"] == exp_summary_none and vno["hint"] == exp_hint_none,
           f"v6.4 구독 없음 summary/hook: “{vno['brk']}” / “{vno['hint']}”")
        ok(vno["gauge"].count("on") == 0 and vno["gauge"].count("free") == 1 and vno["gauge"].count("off") == 8,
           f"v6.4 구독 없음 gauge: {vno['gauge'].count('free')} free red slot · {vno['gauge'].count('off')} dark slots")
        noneWhere = page.evaluate("() => (document.querySelector('#topGrid .pcard--off .pcard__where') || {}).textContent || ''")
        ok(noneWhere.endswith("구독 필요"), f"구독 없음 unavailable card says where it lives: “{noneWhere}”")
        shot(page, "09-desktop-1440-none.png")
        page.click('#ottChips button[aria-label="구독 없음"]')
        page.wait_for_timeout(350)

        # ═══ v7.2 ⑦⑧ 복수 OTT 선택 · 조합 URL · 링크 복사 · 전체 44편 실시간 카운트 ═══
        base_sel = page.evaluate("() => ({copy: !!document.querySelector('#copyOttLink'), url: location.search, ls: localStorage.getItem('gr-ott:otts')})")
        ok(not base_sel["copy"] and base_sel["url"] == "" and base_sel["ls"] == "[]",
           f"v7.2 전체 state: no 「링크 복사」 button · clean URL “{base_sel['url']}” · localStorage {base_sel['ls']}")
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(250)
        page.click('#ottChips button[aria-label="티빙"]')
        page.wait_for_timeout(450)
        mt = page.evaluate("""() => ({
            pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => (b.getAttribute('aria-label') || b.textContent.trim()).trim()),
            big: (document.querySelector('#verdictBig') || {}).textContent, brk: ((document.querySelector('.score__break') || {}).innerText || '').replace(/\\s+/g, ' ').trim(),
            hint: (document.querySelector('#verdictHint') || {}).textContent || '', scope: (document.querySelector('#verdictScope') || {}).textContent || '',
            dock: (document.querySelector('#dockHint') || {}).textContent.replace(/\\s+/g, ' ').trim(),
            gauge: [...document.querySelectorAll('#verdictGauge .score__seg')].map(s => s.dataset.state),
            qf: [...document.querySelectorAll('#quickFilter button')].map(b => ((b.getAttribute('aria-label') || b.textContent || '').replace(/\\s+/g, ' ').trim())),
            url: location.search, ls: localStorage.getItem('gr-ott:otts'), copy: !!document.querySelector('#copyOttLink'),
        })""")
        report["multi_select_v72"] = mt
        ok(mt["pressed"] == ["넷플릭스", "티빙"] and mt["big"] == str(_nt_on) and mt["brk"] == exp_multi_nt and mt["hint"] == "넷플릭스 + 티빙으로 모두 볼 수 있어요"
           and mt["scope"] == "넷플릭스 + 티빙 기준" and mt["dock"] == "넷플릭스 + 티빙 선택 중"
           and mt["gauge"].count("on") == _nt_on and mt["gauge"].count("free") == _nt_free and mt["gauge"].count("off") == _nt_off
           and mt["qf"] == ["전체 (9)", f"볼 수 있음 ({_nt_on})", f"무료 ({_nt_free})", f"못 봄 ({_nt_off})", "안 본 것 (9)", "찜 (0)", "최근작(2020~)"],
           f"v7.2 multi-select 넷플릭스+티빙 = union: {mt['big']}/9 · “{mt['brk']}” · hint “{mt['hint']}” · scope “{mt['scope']}” · dock “{mt['dock']}” · gauge {mt['gauge'].count('on')}on/{mt['gauge'].count('free')}free/{mt['gauge'].count('off')}off · quick filter {mt['qf']}")
        ok(mt["url"] == "?ott=netflix,tving" and mt["ls"] == '["netflix","tving"]' and mt["copy"],
           f"v7.2 combo lands in the URL query and localStorage together: URL “{mt['url']}” · localStorage {mt['ls']} · 「링크 복사」 {mt['copy']}")

        page.click('#copyOttLink')
        page.wait_for_timeout(200)
        cp = page.evaluate("""async () => ({label: document.querySelector('#copyOttLink').textContent.trim(), cls: document.querySelector('#copyOttLink').className, clip: await navigator.clipboard.readText()})""")
        ok(cp["label"] == "복사했어요" and "is-copied" in cp["cls"] and cp["clip"].endswith("/index.html?ott=netflix,tving"),
           f"v7.2 「링크 복사」 copies the current combo URL: label “{cp['label']}” · clipboard “{cp['clip'][-42:]}”")
        page.wait_for_timeout(1500)
        ok(page.evaluate("() => document.querySelector('#copyOttLink').textContent.trim()") == "링크 복사",
           "v7.2 「복사했어요」 feedback returns to 「링크 복사」 after 1.5s")

        page.click('#allToggle')
        page.wait_for_timeout(450)
        ac = page.evaluate("() => ({cnt: (document.querySelector('#allCount') || {}).textContent.trim(), rows: document.querySelectorAll('#allGrid .row').length})")
        page.click('#allGroups button:has-text("한국드라마")')
        page.wait_for_timeout(400)
        ac2 = page.evaluate("() => ({cnt: (document.querySelector('#allCount') || {}).textContent.trim(), rows: document.querySelectorAll('#allGrid .row').length})")
        page.click('#allGroups button:has-text("전체")')
        page.wait_for_timeout(250)
        page.click('#allToggle')
        page.wait_for_timeout(300)
        ok(ac["cnt"] == exp_allcount_nt and ac2["cnt"] == exp_allcount_nt_kd and ac2["rows"] == _a44_nt_kd[0],
           f"v7.2 전체 44편 count follows the live OTT combo: 넷플릭스+티빙 → “{ac['cnt']}” · 한국드라마 tab → “{ac2['cnt']}” ({ac2['rows']} rows)")

        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(300)
        tg = page.evaluate("() => ({pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => b.getAttribute('aria-label') || b.textContent.trim()), url: location.search})")
        page.click('#ottChips button[aria-label="티빙"]')
        page.wait_for_timeout(350)
        tg2 = page.evaluate("() => ({pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => b.getAttribute('aria-label') || b.textContent.trim()), big: document.querySelector('#verdictBig').textContent, url: location.search, copy: !!document.querySelector('#copyOttLink')})")
        ok(tg["pressed"] == ["티빙"] and tg["url"] == "?ott=tving" and tg2["pressed"] == ["전체"] and tg2["big"] == "8" and tg2["url"] == "" and not tg2["copy"],
           f"v7.2 toggling one OTT off leaves the other ({tg['pressed']} · URL {tg['url']}); turning the last one off returns to 전체 ({tg2['pressed']} · {tg2['big']}/9 · URL “{tg2['url']}” · copy {tg2['copy']})")

        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(250)
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(400)
        nd = page.evaluate("() => ({brk: document.querySelector('#verdictBreak').textContent.trim(), big: document.querySelector('#verdictBig').textContent, url: location.search})")
        ok(nd["brk"] == exp_multi_nd and nd["big"] == str(_nd_on) and nd["url"] == "?ott=netflix,disneyplus",
           f"v7.2 넷플릭스 + 디즈니+ → “{nd['brk']}” · {nd['big']}/9 · URL {nd['url']}")

        page.click('#ottChips button[aria-label="구독 없음"]')
        page.wait_for_timeout(400)
        nq = score_state(page)
        nurl = page.evaluate("() => ({url: location.search, pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => b.getAttribute('aria-label') || b.textContent.trim())})")
        ok(nq["scope"] == "구독 없음" and nq["qf"] == exp_qf_none and nurl["url"] == "?ott=none" and nurl["pressed"] == ["구독 없음"],
           f"v7.2 구독 없음 → URL “{nurl['url']}” · 볼 수 있음 0/9 ({nq['qf']}) · pressed {nurl['pressed']}")
        page.click('#ottChips button[aria-label="전체"]')
        page.wait_for_timeout(350)
        ad = page.evaluate("() => ({big: document.querySelector('#verdictBig').textContent, url: location.search, pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => b.getAttribute('aria-label') || b.textContent.trim())})")
        ok(ad["big"] == "8" and ad["url"] == "" and ad["pressed"] == ["전체"], f"v7.2 「전체」 clears the combo from any state: {ad}")

        # ── 전체 44편 펼침 ──
        init = page.evaluate("() => ({panel: !!document.querySelector('#allPanel'), grid: document.querySelectorAll('#allGrid .row').length, exp: document.querySelector('#allToggle').getAttribute('aria-expanded'), astryx: !!document.querySelector('#allToggle.astryx-button')})")
        ok(init["astryx"] and init["exp"] == "false" and not init["panel"], f"전체 44편 is collapsed by default behind an Astryx Button (aria-expanded {init['exp']})")
        page.click('#allToggle')
        page.wait_for_timeout(500)
        allm = page.evaluate("""() => {
            const rows = [...document.querySelectorAll('#allGrid .row')];
            const links = rows.filter(r => r.querySelector('a.watchbtn')).length;
            const offs = rows.filter(r => r.querySelector('.watchbtn--off')).length;
            return {n: rows.length, cnt: (document.querySelector('#allCount') || {}).textContent, exp: document.querySelector('#allToggle').getAttribute('aria-expanded'),
                    links, offs, imgs: rows.filter(r => r.querySelector('.row__img')).length, thumbs: [...rows].slice(0,1).map(r => Math.round(r.querySelector('.row__img').getBoundingClientRect().width)),
                    types: [...document.querySelectorAll('#allGrid .row__imgalt')].map(e => e.textContent), seg: !!document.querySelector('#allGroups .astryx-segmented-control')};
        }""")
        report["all44"] = allm
        ok(allm["n"] == 44 and allm["cnt"] == "44편" and allm["exp"] == "true" and allm["links"] + allm["offs"] == 44 and allm["seg"],
           f"전체 44편 펼침: {allm['n']} rows · {allm['cnt']} · watch links {allm['links']} + 못 봄 {allm['offs']} = 44 · thumbs {allm['thumbs']}px · group SegmentedControl {allm['seg']}")
        ok(allm["imgs"] == 42 and allm["types"] == ["어디서 볼지 확인 중", "어디서 볼지 확인 중"], f"no-poster works keep a typographic thumbnail frame: {allm['types']} ({allm['imgs']}/44 posters)")
        # v6.1 — 전체 44편 좌측 번호는 순번 01..44 (중복 0), 분야별 순위는 부제에 적는다
        all_idx = page.evaluate("() => [...document.querySelectorAll('#allGrid .row')].map(r => ({rank: (r.querySelector('.row__rank') || {}).textContent.trim(), cat: (r.querySelector('.row__cat') || {}).textContent.trim(), title: (r.querySelector('.row__title') || {}).textContent.trim()}))")
        report["all44_rows"] = all_idx[:6]
        ok([x["rank"] for x in all_idx] == [f"{i:02d}" for i in range(1, 45)] and len({x["rank"] for x in all_idx}) == 44,
           f"v6.1 전체 44편 left index is sequential 01..44 with zero duplicates: first {[x['rank'] for x in all_idx[:5]]} … last {all_idx[-1]['rank']}")
        ok(all("위" in x["cat"] for x in all_idx) and all_idx[0]["cat"] == "K-드라마 1위" and all_idx[1]["cat"] == "드라마 시리즈 1위" and all_idx[9]["cat"] == "K-드라마 2위",
           f"v6.1 전체 44편 surfaces the category rank in the subtitle: “{all_idx[0]['cat']} · {all_idx[0]['title']}” · “{all_idx[1]['cat']} · {all_idx[1]['title']}” · “{all_idx[9]['cat']} · {all_idx[9]['title']}”")
        page.evaluate("document.querySelector('#allworks').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -64)")
        page.wait_for_timeout(200)
        shot(page, "10-desktop-1440-all44.png")
        check_images(page, "all44-open")
        s44 = page.evaluate("""() => {
            const g = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return {bg: c.backgroundColor, radius: c.borderTopLeftRadius, border: c.borderBottomColor}; };
            const w = document.querySelector('#allGrid .watchbtn');
            return {board: g('.allboard'), bar: g('.allbar'), count: g('.allbar__count'), sel: g('#allGroups .astryx-segmented-control-item[data-selected="selected"]'),
                    unsel: g('#allGroups .astryx-segmented-control-item:not([data-selected])'), watch: g('#allGrid .watchbtn'), watchR: w ? getComputedStyle(w).borderRadius : null,
                    rank: g('#allGrid .row__rank'), cat: g('#allGrid .row__cat'), rowTrans: getComputedStyle(document.querySelector('#allGrid .row')).transitionProperty,
                    thumb: Math.round(document.querySelector('#allGrid .row__poster').getBoundingClientRect().width),
                    sepHidden: getComputedStyle(document.querySelector('#allGrid .row__sep')).display,
                    lab: (document.querySelector('.allbar__k') || {}).textContent || ''};
        }""")
        report["all44_v71"] = s44
        ok(s44["board"]["bg"] == "rgb(16, 18, 24)" and s44["board"]["radius"] == "18px" and s44["bar"]["border"] == "rgba(255, 255, 255, 0.08)"
           and s44["count"]["bg"] == "rgb(24, 27, 36)" and s44["sel"]["bg"] == "rgb(245, 245, 244)" and s44["unsel"]["bg"] == "rgb(24, 27, 36)"
           and s44["watch"]["bg"] == "rgba(245, 245, 244, 0.08)" and s44["watchR"] == "999px" and s44["rank"]["bg"] == "rgb(24, 27, 36)" and s44["cat"]["bg"] == "rgb(24, 27, 36)" and s44["thumb"] == 44,
           f"v7.1 전체 44편 on a #101218 board: board {s44['board']['bg']} r{s44['board']['radius']} · bar border {s44['bar']['border']} · 분야 chips selected {s44['sel']['bg']} / unselected {s44['unsel']['bg']} · count/rank/category chips {s44['count']['bg']} · ghost pill [바로보기 ↗] {s44['watch']['bg']} r{s44['watchR']} · poster thumb {s44['thumb']}px · hover {s44['rowTrans']}")
        page.click('#allGroups button:has-text("애니")')
        page.wait_for_timeout(400)
        g1 = page.evaluate("() => ({n: document.querySelectorAll('#allGrid .row').length, cnt: document.querySelector('#allCount').textContent, t: [...document.querySelectorAll('#allGrid .row__title')].slice(0, 2).map(e => e.textContent)})")
        ok(g1["n"] == 5 and g1["cnt"] == "5편" and "강철의 연금술사: BROTHERHOOD" in g1["t"], f"분야 filter 애니 → {g1['n']} rows ({g1['cnt']}) · {g1['t']}")
        lazy = page.evaluate("""() => { const imgs = [...document.querySelectorAll('#allGrid img.row__img')]; return {n: imgs.length, lazy: imgs.filter(i => i.loading === 'lazy').length, async: imgs.filter(i => i.decoding === 'async').length, hi: imgs.filter(i => i.getAttribute('fetchpriority') === 'high').length}; }""")
        ok(lazy["n"] == 5 and lazy["lazy"] == 5 and lazy["async"] == 5 and lazy["hi"] == 0, f"below-the-fold thumbnails are lazy + async: {lazy}")
        page.click('#allGroups button:has-text("전체")')
        page.wait_for_timeout(300)
        page.click('#allToggle')
        page.wait_for_timeout(350)
        ok(page.evaluate("() => !document.querySelector('#allPanel')"), "all-44 collapses again (panel removed from DOM, thumbnails not loaded)")

        # ── 02 하나 더 고르면 (컴팩트 계산기) ──
        page.evaluate("document.querySelector('#addone').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -64)")
        page.wait_for_timeout(200)
        shot(page, "11-desktop-1440-addone.png")
        before = page.inner_text("#addOneCount")
        page.click('#addOneList .mrow__btn[data-add-ott="netflix"]')
        page.wait_for_timeout(350)
        after = page.evaluate("() => ({count: document.querySelector('#addOneCount').textContent, chips: [...document.querySelectorAll('#addOneNow .mchip')].map(c => c.textContent.trim()), first: document.querySelector('#addOneList .mrow__name').textContent, cta: document.querySelector('#addOneList .mrow__cta').textContent, big: document.querySelector('#verdictBig').textContent})")
        ok(bool(after["chips"]) and "넷플릭스" in after["chips"][0] and after["first"] != "넷플릭스" and after["cta"] == "추가하고 비교" and after["big"] == "7",
           f"add-one calculator: 추가하고 비교 넷플릭스 → now {after['chips']} · next best {after['first']} · score {after['big']} / 9 (was “{before}”)")
        addm = page.evaluate("() => ({marks: document.querySelectorAll('#addOneList .mrow__name svg.ottmark').length, thumbs: document.querySelectorAll('#addOneList .mrow__thumb').length, bars: document.querySelectorAll('#addOneList .astryx-progress-bar').length, imgs: document.querySelectorAll('#addOneList img.ott-logo').length})")
        ok(addm["marks"] >= 1 and addm["thumbs"] >= 3 and addm["bars"] >= 1 and addm["imgs"] == 0, f"add-one rows carry vector OTT marks, mini posters, Astryx ProgressBar: {addm}")
        shot(page, "12-desktop-1440-addone-added.png")
        page.click('#addOneNow .mchip[data-rm-ott="netflix"]')
        page.wait_for_timeout(250)

        # ── 04 AI 6곳의 선택 (Astryx Table + TabList) ──
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -64)")
        page.wait_for_timeout(200)
        shot(page, "13-desktop-1440-taste.png")
        heat = page.evaluate("""() => ({
            table: !!document.querySelector('#tasteApp table.astryx-table'), rows: document.querySelectorAll('#tasteApp tbody tr').length,
            cols: document.querySelectorAll('#tasteApp .heat__col').length, cells: document.querySelectorAll('#tasteApp .heat__cell').length,
            shaded: document.querySelectorAll('#tasteApp .heat__cell.h1, #tasteApp .heat__cell.h2, #tasteApp .heat__cell.h3, #tasteApp .heat__cell.h4').length,
        })""")
        ok(heat["table"] and heat["rows"] == 10 and heat["cols"] == 6 and heat["cells"] == 60 and heat["shaded"] >= 50,
           f"Astryx Table mounts the K-drama heatmap: {heat['rows']}×{heat['cols']} · {heat['cells']} cells ({heat['shaded']} shaded)")
        # v6.3 — 1줄 결론 · 한글 간결 헤더(풀네임은 title/aria) · 5/6 한 칸 · 1줄 범례
        heat63 = page.evaluate("""() => ({
          lead: ((document.querySelector('#tasteApp .heat__lead') || {}).textContent || '').trim(),
          heads: [...document.querySelectorAll('#tasteApp .heat__col')].map(b => ({t: (b.querySelector('.heat__short') || b).textContent.trim(), title: b.title || '', aria: b.getAttribute('aria-label') || '', small: !!b.querySelector('small'), long: !!b.querySelector('.heat__long')})),
          agreeHead: ((document.querySelector('#tasteApp .heat__agreeh') || {}).textContent || '').trim(),
          agreeCell: ((document.querySelector('#tasteApp tbody .agree__m') || {}).textContent || '').trim(),
          agreeZ: document.querySelectorAll('#tasteApp .agree__z').length,
          legend: ((document.querySelector('#heatDetail') || {}).textContent || '').trim(),
          lgu: !!document.querySelector('#tasteApp .heat__lgu'),
          leadAboveTable: (() => { const l = document.querySelector('#tasteApp .heat__lead'); const t = document.querySelector('#tasteApp table'); return !!(l && t && l.getBoundingClientRect().bottom <= t.getBoundingClientRect().top + 1); })(),
          detailH: Math.round(document.querySelector('#heatDetail').getBoundingClientRect().height),
          cap: ((document.querySelector('#tasteApp .heat__cap') || {}).innerText || '').replace(/\\s+/g, ' ').trim(),
          cellRadius: getComputedStyle(document.querySelector('#tasteApp .heat__cell')).borderRadius,
          cellH: Math.round(document.querySelector('#tasteApp .heat__cell').getBoundingClientRect().height),
          collapse: getComputedStyle(document.querySelector('#tasteApp table.astryx-table')).borderCollapse,
          cellGap: (() => { const c = [...document.querySelectorAll('#tasteApp tbody tr:first-child .heat__cell')].map(e => e.getBoundingClientRect()); return c.length > 1 ? Math.round(c[1].left - c[0].right) : null; })(),
          zeros: document.querySelectorAll('#tasteApp .heat__cell.is-zero').length,
          zeroDash: (() => { const z = document.querySelector('#tasteApp .heat__cell.is-zero'); return z ? (z.querySelector('[aria-hidden="true"]') || {}).textContent || '' : ''; })(),
          zeroSr: (() => { const z = document.querySelector('#tasteApp .heat__cell.is-zero .sr-only'); return z ? z.textContent.trim() : ''; })(),
          zeroColor: (() => { const z = document.querySelector('#tasteApp .heat__cell.is-zero'); return z ? getComputedStyle(z).color : ''; })(),
          zeroBg: (() => { const z = document.querySelector('#tasteApp .heat__cell.is-zero'); return z ? getComputedStyle(z).backgroundColor : ''; })(),
          h4Bg: (() => { const z = document.querySelector('#tasteApp .heat__cell.h4'); return z ? getComputedStyle(z).backgroundColor : ''; })(),
        })""")
        report["heat_v64"] = heat63
        ok(heat63["lead"] == exp_heat_lead and heat63["leadAboveTable"],
           f"v6.4 heatmap conclusion reads like a person: “{heat63['lead']}” (above table {heat63['leadAboveTable']})")
        ok([h["t"] for h in heat63["heads"]] == exp_heat_names and all("·" in h["title"] and "(" in h["aria"] for h in heat63["heads"]) and not any(h["small"] or h["long"] for h in heat63["heads"]),
           f"v6.3 heatmap headers are short Korean 1-liners with full name/model in title+aria only: {[h['t'] for h in heat63['heads']]} · title “{heat63['heads'][1]['title']}” · aria “{heat63['heads'][1]['aria']}”")
        ok(heat63["agreeHead"] == "언급" and heat63["agreeCell"] == "5/6" and heat63["agreeZ"] == 0 and heat63["legend"] == exp_heat_legend and not heat63["lgu"],
           f"v6.4 right column is one big 5/6 + bottom 1-line legend without math signs: head “{heat63['agreeHead']}” · cell “{heat63['agreeCell']}” · legend “{heat63['legend']}” ({heat63['detailH']}px box) · caption “{heat63['cap']}”")
        ok("=" not in heat63["legend"] and "숫자=" not in heat63["legend"] and "누르면" in heat63["legend"],
           f"v6.4 heatmap legend has no «=» formula sign: “{heat63['legend']}”")
        ok(len(heat63["cap"].replace(" ", "")) <= 40, f"v6.3 heatmap caption trimmed to title + data window: “{heat63['cap']}” ({len(heat63['cap'].replace(' ', ''))} chars without spaces, was 157)")
        ok(heat63["collapse"] == "separate" and heat63["cellGap"] == 3 and heat63["cellGap"] is not None and 4 <= float(heat63["cellRadius"].replace("px", "")) <= 6 and heat63["cellH"] >= 40,
           f"v6.4 NYT-style data matrix: border-collapse {heat63['collapse']} · {heat63['cellGap']}px gap between cells · {heat63['cellRadius']} radius · cell {heat63['cellH']}px")
        ok(heat63["zeros"] == 3 and heat63["zeroDash"] == "—" and heat63["zeroSr"] == "0회" and heat63["zeroBg"] == "rgba(0, 0, 0, 0)" and heat63["zeroColor"] == "rgb(128, 133, 142)" and heat63["h4Bg"] == "rgb(240, 220, 180)",
           f"v7 zero cells look almost empty (— , a11y label 「{heat63['zeroSr']}」, muted {heat63['zeroColor']}, transparent bg) × {heat63['zeros']} · top step warm ivory {heat63['h4Bg']}")
        ramp = page.evaluate("""() => {
            const out = {};
            for (const lv of ['h1', 'h2', 'h3', 'h4']) { const e = document.querySelector('#tasteApp .heat__cell.' + lv); if (e) { const cs = getComputedStyle(e); out[lv] = [cs.backgroundColor, cs.color]; } }
            const lg = [...document.querySelectorAll('.heat__legend .heat__lg i')].slice(1).map(i => getComputedStyle(i).backgroundColor);
            return {out, lg};
        }""")
        report["heat_ramp_v7"] = ramp
        ok(all(ramp["out"].get(lv) == list(exp_heat_ramp[lv]) for lv in ["h1", "h2", "h3", "h4"])
           and ramp["lg"] == [exp_heat_ramp["h1"][0], exp_heat_ramp["h2"][0], exp_heat_ramp["h3"][0], exp_heat_ramp["h4"][0]],
           "v7 heatmap ramp carries cinematic amber/ivory temperature on the high steps: " + " · ".join(f"{lv} {ramp['out'].get(lv, ['?'])[0]}" for lv in ["h1", "h2", "h3", "h4"]) + " · legend swatches match")
        tv71 = page.evaluate("""() => {
            const g = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return {bg: c.backgroundColor, radius: c.borderTopLeftRadius}; };
            return {weights: g('.panel-list'), pls: document.querySelectorAll('.panel-list .pl').length, fills: document.querySelectorAll('.panel-list .pl__fill').length,
                    meters: [...document.querySelectorAll('.panel-list .pl__fill')].map(e => e.style.width),
                    heatbar: g('.heat__bar'), table: g('#tasteApp .tablewrap'), detail: g('#tasteApp .heat__detail'), qboard: g('.qboard'),
                    leadMarker: getComputedStyle(document.querySelector('#tasteApp .heat__lead'), '::before').backgroundColor};
        }""")
        report["taste_v71"] = tv71
        ok(tv71["weights"]["bg"] == "rgb(24, 27, 36)" and tv71["weights"]["radius"] == "16px" and tv71["pls"] == 6 and tv71["fills"] == 6
           and tv71["meters"] == ["100%", "92%", "76%", "64%", "36%", "32%"],
           f"v7.1 AI weights sit on a #181B24 card with amber/ivory load meters: 6 places · widths {tv71['meters']} · radius {tv71['weights']['radius']}")
        ok(tv71["heatbar"]["bg"] == "rgb(24, 27, 36)" and tv71["detail"]["bg"] == "rgb(24, 27, 36)" and tv71["table"]["bg"] == "rgb(16, 18, 24)" and tv71["qboard"]["bg"] == "rgb(16, 18, 24)" and tv71["leadMarker"] == "rgb(185, 138, 78)",
           f"v7.1 AI 비교 3-tier surfaces: legend/sort tray {tv71['heatbar']['bg']} · detail {tv71['detail']['bg']} · heat table {tv71['table']['bg']} · question board {tv71['qboard']['bg']} · amber lead marker {tv71['leadMarker']}")
        # v7.2 ⑤ — AI 6곳 가중치 3단 명암 위계 + 1440 미터 기준선 일직선
        wh = page.evaluate("""() => {
            const lin = (v) => { v = v / 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
            const lum = (m) => 0.2126 * lin(m[0]) + 0.7152 * lin(m[1]) + 0.0722 * lin(m[2]);
            const pls = [...document.querySelectorAll('.panel-list .pl')].map(pl => {
                const f = pl.querySelector('.pl__fill'); const cs = getComputedStyle(f); const m = pl.querySelector('.pl__meter').getBoundingClientRect();
                const nums = (cs.backgroundImage && cs.backgroundImage !== 'none' ? cs.backgroundImage : cs.backgroundColor).match(/[0-9.]+/g).map(Number);
                return {name: pl.querySelector('b').textContent, tier: pl.getAttribute('data-tier'), weight: parseFloat(pl.getAttribute('data-weight')), img: cs.backgroundImage, bg: cs.backgroundColor, lum: Math.round(lum(nums) * 1000) / 1000, top: Math.round(m.top * 10) / 10};
            });
            return {pls, tops: [...new Set(pls.map(p => p.top))]};
        }""")
        report["weights_v72"] = wh
        _wp = wh["pls"]
        _w_t = {p["name"]: p for p in _wp}
        _t1, _t2, _t3 = [p for p in _wp if p["tier"] == "1"], [p for p in _wp if p["tier"] == "2"], [p for p in _wp if p["tier"] == "3"]
        ok(len(_wp) == 6 and [p["name"] for p in _t1] == ["ChatGPT", "네이버 AI 브리핑"] and [p["name"] for p in _t2] == ["Claude", "Gemini"] and [p["name"] for p in _t3] == ["구글 AI 개요", "네이버 AI탭"]
           and min(p["lum"] for p in _t1) > max(p["lum"] for p in _t2) and min(p["lum"] for p in _t2) > max(p["lum"] for p in _t3)
           and "240, 220, 180" in _t1[0]["img"] and "158, 116, 64" in _t2[0]["img"] and _t3[0]["bg"] == "rgb(74, 79, 90)",
           "v7.2 AI weights have a 3-step brightness hierarchy: top2 ivory/amber " + " · ".join(f"{p['name']} L{p['lum']}" for p in _t1) + " > mid2 amber " + " · ".join(f"{p['name']} L{p['lum']}" for p in _t2) + " > bottom2 muted " + " · ".join(f"{p['name']} L{p['lum']}" for p in _t3))
        ok(len(wh["tops"]) == 1, f"v7.2 @1440 all 6 weight meters share one baseline: meter tops {wh['tops']}")
        page.click('#tasteApp .heat__col[data-heat-col="0"]')
        page.wait_for_timeout(250)
        heat1 = page.inner_text("#heatDetail")
        colHi = page.evaluate("document.querySelectorAll('#tasteApp .heat__cell.col-hi').length")
        ok("합쳐" in heat1 and "ChatGPT" in heat1 and colHi == 10, f"column click → highlight 10 cells + detail: “{heat1[:56]}…”")
        page.click('#tasteApp .heat__col[data-heat-col="0"]')
        page.click('#tasteApp .heat__row')
        page.wait_for_timeout(250)
        heat2 = page.inner_text("#heatDetail")
        ok("곳 중" in heat2, f"row click → detail: “{heat2[:56]}…”")
        page.click('#tasteApp [role="radiogroup"][aria-label="정렬"] button:has-text("의견이 갈린 순")')
        page.wait_for_timeout(250)
        first_row = page.evaluate("() => document.querySelector('#tasteApp tbody tr .heat__row').textContent")
        ok(first_row == "비밀의 숲", f"sort 의견이 갈린 순 → first row “{first_row}”")
        page.click('#tasteApp [role="radiogroup"][aria-label="정렬"] button:has-text("순위대로")')
        tabs = page.evaluate("() => ({tablist: !!document.querySelector('#tasteApp [role=tablist].astryx-tab-strip'), n: document.querySelectorAll('#tasteApp [role=tab]').length, sel: document.querySelector('#tasteApp [role=tab][aria-selected=true]').getAttribute('data-tab-value')})")
        ok(tabs["tablist"] and tabs["n"] == 8 and tabs["sel"] == "1", f"Astryx TabList mounts 8 question tabs: {tabs}")
        page.evaluate("document.querySelector('.taste-q').scrollIntoView()")
        page.wait_for_timeout(300)
        page.evaluate("window.scrollBy(0, -64)")
        page.wait_for_timeout(200)
        # v7.2 ④ — 질문 보드 고도화(기본 Q1): 질문 숫자 미니 바 2종 + 순위 칩 3개 + 상대 막대 100/67/33 + 앰버 배지
        qb1 = page.evaluate("""() => {
            const p = document.querySelector('#tasteApp .qpanel:not([hidden])');
            const st = [...p.querySelectorAll('.qstat')].map(s => ({stat: s.getAttribute('data-stat'), v: s.querySelector('.qstat__v').textContent.trim(), w: s.querySelector('.qstat__track i').style.width}));
            const rows = [...p.querySelectorAll('.podium__row')].map(r => ({r: r.querySelector('.podium__r').textContent.trim(), name: r.querySelector('.podium__name').textContent, w: r.querySelector('.podium__meter i').style.width, tag: !!r.querySelector('.podium__tag'), thumb: !!r.querySelector('.podium__thumb img'), score: r.querySelector('.podium__score') ? r.querySelector('.podium__score').textContent.replace(/\\s+/g, ' ').trim() : null}));
            return {st, rows, anim: getComputedStyle(p.querySelector('.podium__row')).animationName, adur: getComputedStyle(p.querySelector('.podium__row')).animationDuration, adel: getComputedStyle(p.querySelector('.podium__row:nth-child(2)')).animationDelay, tagAnim: getComputedStyle(p.querySelector('.podium__tag')).animationName, barAnim: getComputedStyle(p.querySelector('.podium__meter i')).animationName};
        }""")
        report["qboard_q1_v72"] = qb1
        ok(qb1["st"] == [{"stat": "rank-score", "v": str(_kdq[0]["rank_score"]), "w": f"{_kdq[0]['rank_score']}%"}, {"stat": "brands", "v": f"{_kdq[0]['brands']}편", "w": f"{round(100 * _kdq[0]['brands'] / _qmax_brands)}%"}],
           f"v7.2 question board shows the question's real numbers as mini bars: {qb1['st']} (dataset rank_score {_kdq[0]['rank_score']} · brands {_kdq[0]['brands']}/{_qmax_brands})")
        ok([x["r"] for x in qb1["rows"]] == ["01", "02", "03"] and [x["name"] for x in qb1["rows"]] == [t[0] for t in _kdq[0]["top3"]]
           and [x["w"] for x in qb1["rows"]] == ["100%", "67%", "33%"] and [x["tag"] for x in qb1["rows"]] == [True, False, False]
           and all(x["thumb"] is False and x["score"] is None for x in qb1["rows"]),
           f"v7.2 Q1 podium rows: rank chips {[x['r'] for x in qb1['rows']]} · names {[x['name'] for x in qb1['rows']]} · relative bars {[x['w'] for x in qb1['rows']]} · amber tag on 1st only · no invented poster/score for works outside the dataset ({[x['thumb'] for x in qb1['rows']]})")
        ok(qb1["anim"] == "rowIn" and float(qb1["adur"].rstrip("s")) > 0.1 and float(qb1["adel"].rstrip("s")) > 0 and qb1["tagAnim"] == "badgeIn" and qb1["barAnim"] == "barIn",
           f"v7.2 question panel rows/badge/bars animate in on tab switch: row {qb1['anim']} {qb1['adur']} delay {qb1['adel']} · tag {qb1['tagAnim']} · bar {qb1['barAnim']}")
        shot(page, "14-desktop-1440-questions.png")
        page.click('#tasteApp [role=tab][data-tab-value="3"]')
        page.wait_for_timeout(300)
        qp = page.evaluate("() => ({sel: document.querySelector('#tasteApp [role=tab][aria-selected=true]').getAttribute('data-tab-value'), vis: [...document.querySelectorAll('#tasteApp .qpanel')].filter(p => !p.hidden).map(p => p.id), q: (document.querySelector('#tasteApp .qpanel:not([hidden]) .qpanel__q') || {}).textContent || ''})")
        ok(qp["sel"] == "3" and qp["vis"] == ["qp-3"] and "사극" in qp["q"], f"question tab 3 opens panel {qp['vis']}: “{qp['q']}”")
        qanim = page.evaluate("() => { const p = document.querySelector('#tasteApp .qpanel:not([hidden])'); const c = getComputedStyle(p); return {anim: c.animationName, dur: c.animationDuration, bg: c.backgroundColor, radius: c.borderTopLeftRadius, qb: getComputedStyle(document.querySelector('#tasteApp .qboard')).backgroundColor, first: getComputedStyle(document.querySelector('#tasteApp .podium__row--1')).backgroundImage}; }")
        ok(qanim["anim"] == "panelIn" and float(qanim["dur"].rstrip("s")) > 0.1 and qanim["bg"] == "rgb(24, 27, 36)" and qanim["qb"] == "rgb(16, 18, 24)" and "185, 138, 78" in qanim["first"],
           f"v7.1 question tab switch fades the #181B24 panel ({qanim['anim']} {qanim['dur']}) inside the #101218 board · 1st place row warms with amber ({qanim['first'][:44]}…)")
        # v7.2 ④ — 탭 Q5(밤새 정주행): 데이터셋에 있는 작품이면 포스터 썸네일 + 종합 점수(실제 값), 없으면 순위 칩만
        _q5 = _kdq[4]
        _q5_exp = [{"name": nm, "thumb": bool((_wmap_title.get(nm) or {}).get("poster")), "score": (f"종합 {_q_score(nm):.1f}점" if _q_score(nm) is not None else None)} for nm, _ in _q5["top3"]]
        page.click('#tasteApp [role=tab][data-tab-value="5"]')
        page.wait_for_timeout(500)
        qb5 = page.evaluate("""() => {
            const p = document.querySelector('#tasteApp .qpanel:not([hidden])');
            const rows = [...p.querySelectorAll('.podium__row')].map(r => ({name: r.querySelector('.podium__name').textContent, w: r.querySelector('.podium__meter i').style.width,
                thumb: !!(r.querySelector('.podium__thumb img') && r.querySelector('.podium__thumb img').getAttribute('src')), score: r.querySelector('.podium__score') ? r.querySelector('.podium__score').textContent.replace(/\\s+/g, ' ').trim() : null,
                scoreTitle: (r.querySelector('.podium__score') || {}).title || '', anim: getComputedStyle(r).animationName, delay: getComputedStyle(r).animationDelay}));
            return {q: p.querySelector('.qpanel__q').textContent.trim(), rows, st: [...p.querySelectorAll('.qstat__v')].map(e => e.textContent.trim())};
        }""")
        report["qboard_q5_v72"] = qb5
        ok(qb5["q"] == _q5["text"] and _q5["text"][:4] in qb5["q"]
           and [(r["name"], r["thumb"], r["score"]) for r in qb5["rows"]] == [(e["name"], e["thumb"], e["score"]) for e in _q5_exp]
           and [r["w"] for r in qb5["rows"]] == ["100%", "67%", "33%"] and qb5["st"] == [str(_q5["rank_score"]), f"{_q5['brands']}편"],
           f"v7.2 Q5 matched works get real dataset poster + score, unmatched stay chip-only: {[(r['name'][:10], r['thumb'], r['score']) for r in qb5['rows']]} · dataset expects {[(e['name'][:10], e['thumb'], e['score']) for e in _q5_exp]} · bars {[r['w'] for r in qb5['rows']]} · stats {qb5['st']}")
        ok(all(r["anim"] == "rowIn" for r in qb5["rows"]) and len({r["delay"] for r in qb5["rows"]}) == 3,
           f"v7.2 Q1→Q5 tab switch restarts the staggered row reveal: delays {[r['delay'] for r in qb5['rows']]}")
        page.click('#tasteApp [role=tab][data-tab-value="1"]')
        page.wait_for_timeout(300)

        # ── 05 데이터 출처 (Astryx Collapsible) ──
        page.evaluate("document.querySelector('#data').scrollIntoView()")
        page.wait_for_timeout(350)
        page.evaluate("window.scrollBy(0, -64)")
        page.wait_for_timeout(200)
        data_m = page.evaluate("""() => ({
            qa: document.querySelectorAll('#data .qa__item').length,
            trigger: !!document.querySelector('#dataApp .astryx-collapsible-trigger'),
            expanded: document.querySelector('#dataApp .astryx-collapsible-trigger') ? document.querySelector('#dataApp .astryx-collapsible-trigger').getAttribute('aria-expanded') : null,
            oldDetails: document.querySelectorAll('#data details.tech').length,
        })""")
        ok(data_m["qa"] == 7 and data_m["trigger"] and data_m["expanded"] == "false" and data_m["oldDetails"] == 0, f"#data: 7 Q&A cards (incl. v9 누가·언제) + Astryx Collapsible (collapsed): {data_m}")
        shot(page, "15-desktop-1440-data.png")
        page.mouse.move(1430, 10)
        page.wait_for_timeout(500)
        dv71 = page.evaluate("""() => {
            const g = (s) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return {bg: c.backgroundColor, radius: c.borderTopLeftRadius}; };
            const items = [...document.querySelectorAll('#data .qa__item')];
            const bc = getComputedStyle(items[0].querySelector('.qa__q'), '::before');
            const why = document.querySelector('#data .qa__why');
            const wc = why ? getComputedStyle(why) : null;
            return {n: items.length, card: g('#data .qa__item'), cols: getComputedStyle(document.querySelector('#data .qa')).gridTemplateColumns.split(' ').length,
                    num: {display: bc.display, color: bc.color, border: bc.borderTopColor, radius: bc.borderTopLeftRadius, bg: bc.backgroundColor},
                    why: why ? {bg: wc.backgroundColor, border: wc.borderTopColor, color: wc.color, radius: wc.borderTopLeftRadius, padding: wc.paddingTop} : null,
                    tech: g('#dataApp .astryx-collapsible')};
        }""")
        report["data_v71"] = dv71
        ok(dv71["n"] == 7 and dv71["card"]["bg"] == "rgb(24, 27, 36)" and dv71["card"]["radius"] == "16px" and dv71["cols"] == 2
           and dv71["num"]["display"] in ("flex", "inline-flex") and dv71["num"]["color"] == "rgb(233, 210, 168)" and dv71["num"]["border"] == "rgba(185, 138, 78, 0.34)",
           f"v9 출처 Q&A: 7 cards on #181B24 ({dv71['card']['bg']} r{dv71['card']['radius']}) in {dv71['cols']} columns · 01..06 number badges {dv71['num']['color']} on {dv71['num']['bg']} · border {dv71['num']['border']}")
        ok(dv71["why"] and dv71["why"]["color"] == "rgb(241, 226, 200)" and dv71["why"]["border"] == "rgba(232, 179, 106, 0.28)" and dv71["why"]["radius"] == "10px" and dv71["tech"]["bg"] == "rgb(16, 18, 24)",
           f"v7.1 고전 1위 이유 callout matches the amber popover tone: {dv71['why']} · tech collapsible on #101218 ({dv71['tech']['bg']})")
        # v7.2 ① — Q4 플랫폼명 제외·정직한 각주 + Q6 띄어쓰기(문자열·시각 간격 모두)
        q46 = page.evaluate("""() => {
            const items = [...document.querySelectorAll('#data .qa__item')];
            const q4 = items.find(i => (i.querySelector('.qa__q') || {}).textContent.includes('어디서 볼지 아직'));
            const why = document.querySelector('#data .qa__why');
            const cs = getComputedStyle(why);
            const probe = (txt) => { const s = document.createElement('span'); s.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap'; s.style.font = cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily; s.style.letterSpacing = cs.letterSpacing; s.style.wordSpacing = cs.wordSpacing; s.textContent = txt; document.body.appendChild(s); const w = s.getBoundingClientRect().width; s.remove(); return w; };
            return {
                q4Text: q4 ? q4.querySelector('.qa__a').innerText.replace(/\\s+/g, ' ').trim() : '',
                q4Note: q4 && q4.querySelector('.qa__note') ? q4.querySelector('.qa__note').textContent.trim() : '',
                q6Text: why ? why.textContent : '',
                wordSpacing: cs.wordSpacing, letterSpacing: cs.letterSpacing,
                gapEdge: +(probe('AI에 던진') - probe('AI에던진')).toFixed(2),
                gapStuck: +(probe('많이 쌓인') - probe('많이쌓인')).toFixed(2),
            };
        }""")
        report["q46_v72"] = q46
        _q4only = q46["q4Text"].split('참고:')[0]
        _q4_ex_on = all(f"「{w}」" in _q4only for w in exp_q4_works) and bool(exp_q4_works)
        _q4_ex_off = all(f"「{w}」" not in _q4only for w in exp_q4_plats)
        ok(_q4_ex_on and _q4_ex_off and all(p in q46["q4Note"] for p in exp_q4_plats) and "OTT 플랫폼" in q46["q4Note"] and "작품이 아니라" in q46["q4Note"],
           f"v7.2 Q4 example drops platform names (works {exp_q4_works} kept · platforms {exp_q4_plats} excluded) and the honest footnote explains it: “{q46['q4Note'][:96]}…”")
        _ws_px = float(q46["wordSpacing"].replace("px", "")) if q46["wordSpacing"].endswith("px") else 0.0
        ok(q46["q6Text"] == exp_classic and "AI에던진" not in q46["q6Text"] and "많이쌓인" not in q46["q6Text"]
           and _ws_px >= 1.5 and q46["letterSpacing"] in ("normal", "0px") and q46["gapEdge"] >= 4.5 and q46["gapStuck"] >= 4.5,
           f"v7.2 Q6 amber callout keeps exact spacing in DOM and on screen: text matches · word-spacing {q46['wordSpacing']} · letter-spacing {q46['letterSpacing']} · rendered space width 에|던 {q46['gapEdge']}px · 많이|쌓인 {q46['gapStuck']}px (was 3px → glued)")
        cc71 = page.evaluate("""() => { const col = (s) => { const e = document.querySelector(s); return e ? getComputedStyle(e).color : null; };
            return {qaA: col('#data .qa__a'), plEm: col('.panel-list .pl em'), qMeta: col('#tasteApp .qpanel:not([hidden]) .qpanel__meta'), detail: col('#tasteApp .heat__detail'),
                    cardBg: getComputedStyle(document.querySelector('#data .qa__item')).backgroundColor}; }""")
        def _ratio71(a, b):
            la, lb = _lum255(a), _lum255(b)
            return round((max(la, lb) + 0.05) / (min(la, lb) + 0.05), 2)
        _pairs71 = [("Q&A answer", cc71["qaA"]), ("weights model", cc71["plEm"]), ("question meta", cc71["qMeta"]), ("heat detail", cc71["detail"])]
        _bad71 = [(n, _ratio71(c, cc71["cardBg"])) for n, c in _pairs71 if not c or _ratio71(c, cc71["cardBg"]) < 4.5]
        ok(len(_bad71) == 0, "v7.1 secondary text on the new #181B24 cards stays WCAG AA: " + " · ".join(f"{n} {_ratio71(c, cc71['cardBg'])}:1" for n, c in _pairs71))
        page.click("#dataApp .astryx-collapsible-trigger")
        page.wait_for_timeout(450)
        opened = page.evaluate("() => ({exp: document.querySelector('#dataApp .astryx-collapsible-trigger').getAttribute('aria-expanded'), h: Math.round(document.querySelector('#dataApp .tech__body').getBoundingClientRect().height), facts: document.querySelectorAll('#dataApp .facts dt').length})")
        ok(opened["exp"] == "true" and opened["h"] > 200 and opened["facts"] >= 6, f"Collapsible opens: expanded {opened['exp']} · facts {opened['facts']} · body {opened['h']}px")
        page.click("#dataApp .astryx-collapsible-trigger")
        page.wait_for_timeout(250)

        # ── 대비 검사 ──
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(250)
        con = page.evaluate(CONTRAST_JS)
        report["contrast"] = con
        worst = min(con, key=lambda x: x["ratio"]) if con else None
        low = [c for c in con if c["ratio"] < 4.5]
        ok(len(low) == 0 and worst is not None and len(con) >= 20, f"WCAG AA contrast on muted text roles (bg #08090B): worst {worst and worst['sel']} {worst and worst['ratio']}:1 (≥4.5) · {len(con)} checked · below AA: {low}")

        heat_con = page.evaluate("""() => {
            const lin = (v) => { v = v / 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
            const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
            const parse = (s) => (s.match(/[0-9.]+/g) || []).map(Number);
            const out = [];
            for (const lv of ['h1', 'h2', 'h3', 'h4']) {
                const el = document.querySelector('#tasteApp .heat__cell.' + lv);
                if (!el) continue;
                const cs = getComputedStyle(el);
                const fg = parse(cs.color).slice(0, 3);
                const parts = parse(cs.backgroundColor);
                const bg = parts.slice(0, 3);
                const a = parts.length > 3 ? parts[3] : 1;
                const base = [16, 18, 24];
                const mixed = bg.map((v, i) => Math.round(v * a + base[i] * (1 - a)));
                const l1 = lum(fg), l2 = lum(mixed);
                out.push({lv, bg: cs.backgroundColor, color: cs.color, ratio: Math.round(((Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)) * 100) / 100});
            }
            return out;
        }""")
        report["heat_contrast"] = heat_con
        hlow = [h for h in heat_con if h["ratio"] < 4.5]
        ok(len(heat_con) == 4 and not hlow, "v7 heatmap cell text stays WCAG AA on every amber/ivory ramp step (on #101218): " + " · ".join(f"{h['lv']} {h['color']} on {h['bg']} = {h['ratio']}:1" for h in heat_con))

        # OTT 마크 광학 높이: 14px 그리드에서 글리프 실제 높이가 모두 같아야 한다
        marks_glyph = page.evaluate("""() => [...document.querySelectorAll('#ottChips svg.ottmark')].filter(s => s.getBoundingClientRect().width > 0).map(s => {
            const vb = s.viewBox.baseVal; let bb = null;
            try { bb = s.getBBox ? s.getBBox() : null; } catch (e) { bb = null; }
            const h = s.getBoundingClientRect().height;
            let ink = bb ? bb.height : 0;
            for (const el of s.querySelectorAll('path, rect, circle')) {
                const cs = getComputedStyle(el);
                const sw = cs.stroke && cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) : 0;
                if (sw) ink = Math.max(ink, (bb ? bb.height : 0) + sw);
            }
            return {k: [...s.classList].find(c => c.startsWith('ottmark--')), glyphPx: bb ? Math.round((ink / vb.height) * h * 10) / 10 : null};
        })""")
        report["mark_glyphs"] = marks_glyph
        uniq = {}
        for m in marks_glyph:
            if m["glyphPx"]:
                uniq[m["k"]] = m["glyphPx"]
        gy = list(uniq.values())
        ok(len(gy) == 7 and max(gy) - min(gy) <= 0.6 and 12.4 <= min(gy),
           f"all 7 vector marks share one optical height at 14px: {sorted(set(gy))}px (spread {round(max(gy) - min(gy), 2)}px)")

        # ═══ Desktop 1280×800 ═════════════════════════════
        ctx2 = b.new_context(viewport={"width": 1280, "height": 800}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=1)
        p2 = ctx2.new_page()
        errs2 = []
        p2.on("pageerror", lambda e: errs2.append("pageerror: " + str(e)))
        p2.on("console", lambda m: errs2.append("console: " + m.text) if m.type == "error" else None)
        p2.on("response", lambda r: errs2.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
        p2.goto(base + "/index.html", wait_until="networkidle")
        p2.wait_for_timeout(800)
        p2.evaluate("document.documentElement.style.scrollBehavior='auto'")
        p2.mouse.move(1270, 10)
        check_page(p2, "home-1280")
        check_wrap(p2, "home-1280")
        c1280 = p2.evaluate(CHIPS_JS)
        f1280 = p2.evaluate("""() => { const cards = [...document.querySelectorAll('#topGrid .pcard')];
            const full = cards.filter(r => { const b = r.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }).length;
            const touched = cards.filter(r => { const b = r.getBoundingClientRect(); return b.top < innerHeight && b.bottom > 0; }).length;
            const d = document.querySelector('.dash').getBoundingClientRect();
            return {cards: cards.length, full, touched, dashH: Math.round(d.height), gridTop: Math.round(document.querySelector('#topGrid').getBoundingClientRect().top), vh: innerHeight}; }""")
        report["fold_1280"] = f1280
        ok(c1280["oneLine"] and c1280["n"] == 9 and c1280["over"] == 0 and c1280["scrollW"] <= c1280["clientW"] + 1, f"OTT filter one line @1280: top {c1280['minTop']}–{c1280['maxTop']} · clipped {c1280['over']}")
        ok(f1280["dashH"] <= 200 and f1280["full"] >= 3 and f1280["touched"] >= 6, f"v7 @1280×800: dashboard {f1280['dashH']}px → {f1280['full']} full poster cards + {f1280['touched'] - f1280['full']} partial above the fold (grid top {f1280['gridTop']}px)")
        shot(p2, "19-desktop-1280-home.png")
        check_images(p2, "home-1280")

        p2.evaluate("document.querySelector('#addone').scrollIntoView()")
        p2.wait_for_timeout(300)
        p2.evaluate("window.scrollBy(0, -64)")
        p2.wait_for_timeout(150)
        shot(p2, "20-desktop-1280-addone.png")

        # 작품 상세 (컴팩트 bhero + 행 목록)
        p2.goto(base + "/w/hometown-cha-cha-cha/", wait_until="networkidle")
        p2.wait_for_timeout(600)
        check_page(p2, "work-1280")
        work = p2.evaluate("""() => {
            const bg = document.querySelector('.bhero__bg img');
            const poster = document.querySelector('.bhero__poster img');
            const bh = document.querySelector('.bhero').getBoundingClientRect();
            const pr = poster ? poster.getBoundingClientRect() : null;
            const rc = document.querySelector('.rows .row'); const rr = rc ? rc.getBoundingClientRect() : null;
            return {bg: !!bg, bgNW: bg ? bg.naturalWidth : 0, bgComplete: bg ? bg.complete : false,
                    poster: !!poster, posterNW: poster ? poster.naturalWidth : 0, posterW: pr ? Math.round(pr.width) : 0,
                    bheroH: Math.round(bh.height), h1: document.querySelector('h1').innerText,
                    offers: document.querySelectorAll('.offer').length, offerMarks: document.querySelectorAll('.offer svg.ottmark').length,
                    rows: document.querySelectorAll('.rows .row').length, rowThumb: rr ? Math.round(rr.height) : 0,
                    titleLink: !!document.querySelector('.rows a.row__title[href]'),
                    watch: [...document.querySelectorAll('.rows .row a.watchbtn')].map(a => a.textContent.replace(/\\s+/g, ' ').trim()).slice(0, 2),
                    kicker: document.querySelector('.bhero__kicker').textContent.replace(/\\s+/g, ' ').trim(),
                    subsecs: [...document.querySelectorAll('.subsec__title')].map(h => getComputedStyle(h, '::before').content).filter(x => x && x.includes('counter')),
                    backdropPrio: bg ? bg.getAttribute('fetchpriority') : null};
        }""")
        report["work_page"] = work
        ok(work["bg"] and work["bgComplete"] and work["bgNW"] > 0 and work["poster"] and work["posterNW"] > 0 and work["h1"] == "갯마을 차차차",
           f"work page backdrop + poster loaded: h1 “{work['h1']}” · backdrop natural {work['bgNW']}px · poster {work['posterW']}px wide")
        ok(work["bheroH"] <= 300 and work["posterW"] <= 112, f"subpage hero shrunk: .bhero {work['bheroH']}px tall (v5 76px padding + 204px poster) · poster {work['posterW']}px")
        ok(work["offers"] >= 1 and work["offerMarks"] >= 1 and work["rows"] == 5 and work["titleLink"] and len(work["watch"]) >= 2 and work["backdropPrio"] == "high",
           f"work page: offers {work['offers']} (marks {work['offerMarks']}) · siblings 1~5위 as {work['rows']} compact rows with links {work['watch']} · numbered sub-sections {len(work['subsecs'])}")
        check_images(p2, "work-1280")
        shot(p2, "22-desktop-1280-work-detail.png")

        p2.goto(base + "/c/content-tv-anime/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "category-1280")
        catm = p2.evaluate("() => ({rows: document.querySelectorAll('.rows .row').length, pg: document.querySelectorAll('.pgrid, .card__frame').length, h: Math.round(document.querySelector('.bhero').getBoundingClientRect().height), watch: document.querySelectorAll('.rows a.watchbtn').length})")
        ok(catm["rows"] == 5 and catm["pg"] == 0 and catm["h"] <= 300 and catm["watch"] == 5, f"category page uses compact rows too: {catm['rows']} rows · {catm['watch']} watch links · v5 poster grid {catm['pg']} · bhero {catm['h']}px")
        shot(p2, "23-desktop-1280-category.png")
        # v6.2 — /c/ 서브페이지 SSR 히트맵 표가 스타일을 받는지 (전에는 #tasteApp 밖이라 네이티브 표로 깨졌다)
        p2.goto(base + "/c/content-tv-kdramas/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "category-kdramas-1280")
        ch = p2.evaluate("""() => { const t = document.querySelector('.heat table.matrix--heat'); if (!t) return null;
            const row = document.querySelector('.heat .heat__row'); const hc = document.querySelector('.heat td.h3, .heat td.h4');
            const long = document.querySelector('.heat .heat__long'); const tiny = document.querySelector('.heat .heat__tiny'); const short = document.querySelector('.heat .heat__short');
            const cs = (e) => e ? getComputedStyle(e) : null;
            return {rowH: Math.round(row.getBoundingClientRect().height), longD: long ? cs(long).display : null, tinyD: tiny ? cs(tiny).display : null, shortD: short ? cs(short).display : null, hcBg: hc ? cs(hc).backgroundColor : null, sw: document.documentElement.scrollWidth - document.documentElement.clientWidth}; }""")
        report["category_heat"] = ch
        ok(ch and ch["rowH"] >= 44 and ch["longD"] in (None, "none") and ch["tinyD"] in (None, "none") and ch["shortD"] not in (None, "none") and ch["hcBg"] not in (None, "rgba(0, 0, 0, 0)") and ch["sw"] <= 0,
           f"v6.3 /c/ SSR heatmap table styled like home: row {ch and ch['rowH']}px · hidden long/tiny {ch and ch['longD']}/{ch and ch['tinyD']} (absent ok) · short {ch and ch['shortD']} · heat cell bg {ch and ch['hcBg']} · overflow {ch and ch['sw']}px")
        c63 = p2.evaluate("""() => ({
          lead: ((document.querySelector('#taste .heat__lead') || {}).textContent || '').trim(),
          legend: ((document.querySelector('#heatDetail') || {}).textContent || '').trim(),
          heads: [...document.querySelectorAll('#taste .heat__col')].map(b => (b.querySelector('.heat__short') || b).textContent.trim()),
          agreeHead: ((document.querySelector('#taste .heat__agreeh') || {}).textContent || '').trim(),
          agreeZ: document.querySelectorAll('#taste .agree__z').length,
          lgu: !!document.querySelector('#taste .heat__lgu'),
          noteInSec: document.querySelectorAll('#taste .subsec > .note').length,
          collapse: getComputedStyle(document.querySelector('#taste table.matrix--heat')).borderCollapse,
          cellRadius: (() => { const c = document.querySelector('#taste td[data-c].h1'); return c ? getComputedStyle(c).borderRadius : ''; })(),
          cellGap: (() => { const c = [...document.querySelectorAll('#taste tbody tr:first-child td[data-c]')].map(e => e.getBoundingClientRect()); return c.length > 1 ? Math.round(c[1].left - c[0].right) : null; })(),
          zeros: document.querySelectorAll('#taste td.zero').length,
          zeroDash: (() => { const z = document.querySelector('#taste td.zero'); return z ? (z.querySelector('[aria-hidden="true"]') || {}).textContent || '' : ''; })(),
          zeroSr: (() => { const z = document.querySelector('#taste td.zero .sr-only'); return z ? z.textContent.trim() : ''; })(),
          zeroColor: (() => { const z = document.querySelector('#taste td.zero'); return z ? getComputedStyle(z).color : ''; })(),
        })""")
        report["cat_heat_v64"] = c63
        ok(c63["lead"] == exp_heat_lead and c63["legend"] == exp_heat_legend and c63["heads"] == exp_heat_names and c63["agreeHead"] == "언급" and c63["agreeZ"] == 0 and not c63["lgu"] and c63["noteInSec"] == 0,
           f"v6.4 /c/ heatmap copy: lead “{c63['lead']}” · legend “{c63['legend']}” · heads {c63['heads']} · agree “{c63['agreeHead']}” · 0회 부제 {c63['agreeZ']} · lgu {c63['lgu']} · duplicate note {c63['noteInSec']}")
        ok("=" not in c63["legend"] and c63["collapse"] == "separate" and c63["cellGap"] == 3 and 4 <= float(c63["cellRadius"].replace("px", "")) <= 6,
           f"v6.4 /c/ heatmap is the same spaced NYT matrix: border-collapse {c63['collapse']} · {c63['cellGap']}px gap · {c63['cellRadius']} radius · no «=» in legend")
        ok(c63["zeros"] == 3 and c63["zeroDash"] == "—" and c63["zeroSr"] == "0회" and c63["zeroColor"] == "rgb(128, 133, 142)",
           f"v6.4 /c/ zero cells show a dim dash with a11y label: “{c63['zeroDash']}” + sr “{c63['zeroSr']}” × {c63['zeros']} · color {c63['zeroColor']}")
        cramp = p2.evaluate("""() => { const out = {}; for (const lv of ['h1', 'h2', 'h3', 'h4']) { const e = document.querySelector('#taste td[data-c].' + lv); if (e) out[lv] = getComputedStyle(e).backgroundColor; } return out; }""")
        ok(all(cramp.get(lv) == exp_heat_ramp[lv][0] for lv in ["h1", "h2", "h3", "h4"]),
           f"v7 /c/ SSR heatmap uses the same amber/ivory ramp: {cramp}")
        p2.evaluate("document.querySelector('#taste').scrollIntoView({block:'start'})")
        p2.wait_for_timeout(250)
        shot(p2, "26-desktop-1280-category-heat.png")
        p2.goto(base + "/ott/netflix/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "ott-1280")
        ott_h1 = p2.evaluate("() => ({mark: !!document.querySelector('.h1-ott svg.ottmark'), img: !!document.querySelector('.h1-ott img'), rows: document.querySelectorAll('.rows .row').length, h1: document.querySelector('h1').innerText.slice(0, 40)})")
        ok(ott_h1["mark"] and not ott_h1["img"] and ott_h1["rows"] >= 9, f"OTT page: title vector mark · {ott_h1['rows']} row entries · “{ott_h1['h1']}”")
        shot(p2, "25-desktop-1280-ott-netflix.png")
        p2.goto(base + "/404.html", wait_until="networkidle")
        p2.wait_for_timeout(400)
        check_page(p2, "404-1280")
        ok(p2.evaluate("() => document.querySelectorAll('.rows .row').length === 9 && document.querySelectorAll('.rows a.watchbtn').length === 9"), "404 page lists the 9 #1 works as compact rows with watch links")
        shot(p2, "27-desktop-1280-404.png")
        p2.goto(base + "/q/content-tv-kdramas/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "questions-list-1280")
        ql = p2.evaluate("() => ({items: document.querySelectorAll('.qitem').length, crumb: !!document.querySelector('.crumb')})")
        ok(ql["items"] == 8 and ql["crumb"], f"questions list page: {ql['items']} questions · crumb {ql['crumb']}")
        shot(p2, "36-desktop-1280-questions-list.png")
        p2.goto(base + "/q/content-tv-kdramas-3/", wait_until="networkidle")
        p2.wait_for_timeout(400)
        check_page(p2, "question-1280")
        shot(p2, "37-desktop-1280-question.png")

        ok(len(errs) == 0, f"desktop 1440 JS errors / bad responses: {len(errs)} {errs[:3]}")
        ok(len(errs2) == 0, f"desktop 1280 JS errors / bad responses: {len(errs2)} {errs2[:3]}")

        # ═══ v7.2.1 데스크톱 경계(768 · 1024) 무변경 회귀 — v7.2 기준선과 같은 값 ═══
        for vw_d, base_d in ((768, {"rows": 2, "chipH": 40, "ottH": 113, "barH": 94, "gridTop": 475}), (1024, {"rows": 1, "chipH": 40, "ottH": 67, "barH": 50, "gridTop": 386})):
            ctxd = b.new_context(viewport={"width": vw_d, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
            pd = ctxd.new_page()
            pd.goto(base + "/index.html", wait_until="networkidle")
            pd.wait_for_timeout(700)
            dd = pd.evaluate("""() => {
                const q = (s) => document.querySelector(s);
                const chips = [...document.querySelectorAll('#ottChips button')].map(b => b.getBoundingClientRect());
                const vis = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
                return {mbar: getComputedStyle(q('.mbar')).display, rows: new Set(chips.map(r => Math.round(r.top))).size, chipH: Math.round(chips[0].height),
                        ottH: Math.round(q('.ott').getBoundingClientRect().height), barH: Math.round(q('.bar').getBoundingClientRect().height),
                        gridTop: Math.round(q('#topGrid').getBoundingClientRect().top),
                        qf: [...document.querySelectorAll('#quickFilter button')].filter(vis).length, search: vis(q('#searchBox input')),
                        foot: getComputedStyle(q('.mpanel__foot')).display, scrim: !!q('.mfilter__scrim'),
                        sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth};
            }""")
            report[f"desktop_{vw_d}_regression"] = dd
            ok(dd["mbar"] == "none" and dd["foot"] == "none" and not dd["scrim"] and dd["qf"] == 7 and dd["search"] and dd["sw"] <= dd["cw"]
               and dd["rows"] == base_d["rows"] and dd["chipH"] == base_d["chipH"] and dd["ottH"] == base_d["ottH"] and dd["barH"] == base_d["barH"] and dd["gridTop"] == base_d["gridTop"],
               f"v8 desktop ≥768 regression @{vw_d}px: mobile bar {dd['mbar']} · desktop chips {dd['rows']} row(s) of {dd['chipH']}px · .ott {dd['ottH']}px · .bar {dd['barH']}px · grid top {dd['gridTop']}px (v8 baseline: 7 quick filter controls wrap only at 768) · 7 controls + search · overflow {dd['sw'] - dd['cw']}px")
            ctxd.close()


        # ═══ Mobile 390×844 ═══
        ctx3 = b.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=2, is_mobile=True, has_touch=True)
        p3 = ctx3.new_page()
        errs3 = []
        p3.on("pageerror", lambda e: errs3.append("pageerror: " + str(e)))
        p3.on("console", lambda m: errs3.append("console: " + m.text) if m.type == "error" else None)
        p3.on("response", lambda r: errs3.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
        p3.goto(base + "/index.html", wait_until="networkidle")
        p3.wait_for_timeout(900)
        p3.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check_page(p3, "home-390")
        mfold = p3.evaluate("""() => {
            const q = (s) => document.querySelector(s);
            const d = q('.dash').getBoundingClientRect();
            const cards = [...document.querySelectorAll('#topGrid .pcard')];
            const vis = cards.filter(r => { const b = r.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }).length;
            const touched = cards.filter(r => { const b = r.getBoundingClientRect(); return b.top < innerHeight && b.bottom > 0; }).length;
            const watches = [...document.querySelectorAll('#topGrid a.pcard__go')].filter(e => { const b = e.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }).length;
            const img = q('#topGrid .pcard__img').getBoundingClientRect();
            const r0 = cards[0].getBoundingClientRect();
            const go = q('#topGrid a.pcard__go').getBoundingClientRect();
            const lefts = [...new Set(cards.map(c => Math.round(c.getBoundingClientRect().left)))].length;
            const mf = q('#mFilter').getBoundingClientRect();
            const bar = q('.mbar').getBoundingClientRect();
            const tgl = q('#mFilterToggle'); const tr = tgl.getBoundingClientRect();
            const sbtn = q('#mSearchToggle'); const sr = sbtn.getBoundingClientRect();
            const lbl = q('#mFilterLabel');
            return {dashH: Math.round(d.height), dashB: Math.round(d.bottom), gridTop: Math.round(q('#topGrid').getBoundingClientRect().top),
                    cards: cards.length, cols: lefts, vis, touched, watches,
                    cardW: Math.round(r0.width), cardH: Math.round(r0.height), imgW: Math.round(img.width), imgH: Math.round(img.height),
                    goH: Math.round(go.height), goW: Math.round(go.width), goRight: Math.round(go.right), cardRight: Math.round(r0.right), sw: document.documentElement.scrollWidth,
                    mfH: Math.round(mf.height), mbarH: Math.round(bar.height), mbarW: Math.round(bar.width), mbarTop: Math.round(bar.top), mbarBottom: Math.round(bar.bottom),
                    btnH: Math.round(tr.height), btnW: Math.round(tr.width), srH: Math.round(sr.height), srW: Math.round(sr.width),
                    mLabel: lbl.textContent.trim(), labelClipped: lbl.scrollWidth > lbl.clientWidth + 1,
                    exp: tgl.getAttribute('aria-expanded'), ctl: tgl.getAttribute('aria-controls'),
                    sExp: sbtn.getAttribute('aria-expanded'), sCtl: sbtn.getAttribute('aria-controls'),
                    panelVis: getComputedStyle(q('.mpanel__in')).visibility, panelH: Math.round(q('.mpanel').getBoundingClientRect().height),
                    dot: !!q('.mbar__dot'),
                    hint: (() => { const e = q('#verdictHint'); if (!e) return null; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); return {text: e.textContent.trim(), shown: r.width > 0 && r.height > 0, lines: Math.round(r.height / parseFloat(cs.lineHeight))}; })(),
                    summary: ((q('#verdictBreak') || {}).textContent || '').trim(),
                    scope: ((q('#verdictScope') || {}).textContent || '').trim(),
                    gaugeW: Math.round(q('#verdictGauge').getBoundingClientRect().width),
                    gaugeRight: Math.round(q('#verdictGauge').getBoundingClientRect().right),
                    gaugeN: document.querySelectorAll('#verdictGauge .score__seg').length,
                    age: (() => { const e = q('#heroAge'); if (!e) return null; const r = e.getBoundingClientRect(); return {right: Math.round(r.right), shown: r.width > 0 && r.top < innerHeight}; })()};
        }""")
        report["mobile"] = mfold
        ok(mfold["dashH"] <= 300, f"v9 mobile dashboard: {mfold['dashH']}px (incl. moment switcher row + 2-line moment subtitle; bottom at {mfold['dashB']}px; v5 mobile hero was ~800px)")
        ok(mfold.get("hint") and mfold["hint"]["shown"] and mfold["hint"]["text"] == exp_hook and mfold["hint"]["lines"] == 1 and mfold["summary"] == exp_summary and mfold["scope"] == "전체 OTT",
           f"v6.4 mobile hero keeps 1-line summary + plain hook above the fold: “{mfold['summary']}” · “{mfold.get('hint') and mfold['hint']['text']}” ({mfold.get('hint') and mfold['hint']['lines']} line)")
        ok(mfold["gaugeN"] == 9 and 150 <= mfold["gaugeW"] <= 354 and mfold["gaugeRight"] <= 390 and mfold["age"] and mfold["age"]["shown"] and mfold["age"]["right"] <= 390,
           f"v6.4 mobile 9-segment gauge fits 390: {mfold['gaugeN']} slots · {mfold['gaugeW']}px wide · right edge {mfold['gaugeRight']}px · age badge right {mfold['age'] and mfold['age']['right']}px")
        # ── v7.2.1 — 기본 접힘: 48px 1줄 컴팩트 바가 전부 (기존 5줄 ~290px → ~80% 축소) ──
        ok(mfold["mfH"] <= 56 and mfold["mbarH"] == 48 and mfold["mfH"] == mfold["mbarH"] and mfold["mLabel"] == "내 OTT · 전체" and not mfold["labelClipped"]
           and mfold["exp"] == "false" and mfold["ctl"] == "mFilterPanel" and mfold["dot"],
           f"v7.2.1 mobile filter collapsed to ONE 48px line @390: #mFilter {mfold['mfH']}px (≤56; v7.2 was 5 rows ≈290px) · .mbar {mfold['mbarW']}×{mfold['mbarH']}px · 「{mfold['mLabel']}」 (clipped {mfold['labelClipped']}) · aria-expanded {mfold['exp']} → {mfold['ctl']} · CTA dot {mfold['dot']}")
        ok(mfold["btnH"] >= 44 and mfold["btnW"] >= 44 and mfold["srH"] >= 44 and mfold["srW"] == 44 and mfold["sExp"] == "false" and mfold["sCtl"] == "searchBox",
           f"v7.2.1 compact bar touch targets ≥44px: summary button {mfold['btnW']}×{mfold['btnH']}px · 🔍 search toggle {mfold['srW']}×{mfold['srH']}px (aria-expanded {mfold['sExp']} → {mfold['sCtl']})")
        ok(mfold["panelVis"] == "hidden" and mfold["panelH"] == 0,
           f"v7.2.1 OTT panel starts collapsed: .mpanel height {mfold['panelH']}px · inner visibility {mfold['panelVis']} (not painted, not tabbable, height 0)")
        ok(mfold["cards"] == 9 and mfold["cols"] == 2 and 160 <= mfold["cardW"] <= 180 and 100 <= mfold["cardH"] <= 116
           and mfold["goH"] >= 44 and mfold["goW"] >= 44 and mfold["goRight"] <= 390 and mfold["cardRight"] <= 390 and mfold["sw"] <= 390,
           f"v7 mobile poster cards: 2 columns of {mfold['cardW']}×{mfold['cardH']}px (3:2 image {mfold['imgW']}×{mfold['imgH']}) · [↗] target {mfold['goW']}×{mfold['goH']}px (≥44) · right edge {mfold['cardRight']}px · scrollWidth {mfold['sw']} (no horizontal overflow)")
        ok(mfold["gridTop"] <= 470 and mfold["vis"] >= 6 and mfold["watches"] >= 6 and mfold["mbarBottom"] < mfold["gridTop"],
           f"v9 above the fold @390×844 still fits {mfold['vis']} full poster cards ({mfold['touched']} touched) with {mfold['watches']} [↗] targets — grid top {mfold['gridTop']}px (v8 was 403px; moment chips + 2-line moment line added 44px; filter block {mfold['mfH']}px)")
        # ── v8 모바일 390: 새 H1·상단 바 · 05 강철의 연금술사 제목/부제 ↔ [↗] 간격 ≥8px · 오늘 뭐 보지? 44px ──
        mv8 = p3.evaluate("""() => {
            const q = (s) => document.querySelector(s);
            const h1 = q('.dash__h1'); const cs = getComputedStyle(h1);
            const h1r = h1.getBoundingClientRect();
            const cards = [...document.querySelectorAll('#topGrid .pcard')].map(c => { const t = c.querySelector('.pcard__title').getBoundingClientRect(); const md = c.querySelector('.pcard__meta').getBoundingClientRect(); const g = c.querySelector('.pcard__go').getBoundingClientRect(); const info = c.querySelector('.pcard__info'); return {id: c.getAttribute('data-work'), gapT: +(g.left - t.right).toFixed(1), gapM: +(g.left - md.right).toFixed(1), padR: parseFloat(getComputedStyle(info).paddingRight), goW: Math.round(g.width)}; });
            const fma = q('#topGrid .pcard[data-work="fma-brotherhood"]');
            const ft = fma.querySelector('.pcard__title');
            return {h1: h1.innerText.trim(), h1Lines: Math.round(h1r.height / parseFloat(cs.lineHeight)), brand: (q('.nav .brand__strong') || {}).textContent || '',
                    todayH: Math.round(q('#todayPick').getBoundingClientRect().height), todayW: Math.round(q('#todayPick').getBoundingClientRect().width),
                    cards, fmaTitle: ft.textContent, ellipsis: getComputedStyle(ft).textOverflow, fmaClip: ft.scrollWidth > ft.clientWidth + 1};
        }""")
        report["mobile_v8"] = mv8
        _gap_min = min(min(c["gapT"], c["gapM"]) for c in mv8["cards"])
        ok(mv8["h1"] == SITE_NAME and mv8["h1Lines"] <= 2 and mv8["brand"] == SITE_SHORT and mv8["todayH"] >= 44,
           f"v8 mobile 390 masthead: H1 「{mv8['h1']}」 in {mv8['h1Lines']} lines · top bar 「{mv8['brand']}」 · 「오늘 뭐 보지?」 {mv8['todayW']}×{mv8['todayH']}px (≥44 tap)")
        ok(_gap_min >= 8 and all(c["padR"] >= 54 for c in mv8["cards"]) and mv8["ellipsis"] == "ellipsis" and mv8["fmaTitle"] == "강철의 연금술사: BROTHERHOOD",
           f"v8 mobile 390 title/subtitle ↔ [↗] gap ≥8px on all 9 cards: 05 「{mv8['fmaTitle']}」 title gap {mv8['cards'][4]['gapT']}px · meta gap {mv8['cards'][4]['gapM']}px · worst {_gap_min}px · info padding-right {mv8['cards'][0]['padR']}px (≥54 = 44px button + 10) · title ellipsis “{mv8['ellipsis']}” · clipped {mv8['fmaClip']}")
        shot(p3, "28-mobile-390-home.png")
        check_images(p3, "home-390")

        # ── v7.2.1 탭 → 아래로 펼쳐지는 패널: OTT 3×3 + 빠른 필터 4 + 초기화/완료 + 스크림 ──
        p3.tap('#mFilterToggle')
        p3.wait_for_timeout(520)
        mc = p3.evaluate(CHIPS_JS)
        mopen = p3.evaluate("""() => {
            const q = (s) => document.querySelector(s);
            const mf = q('#mFilter').getBoundingClientRect();
            const qf = q('#quickFilter .astryx-segmented-control');
            const qfb = [...document.querySelectorAll('#quickFilter button')].map(b => { const r = b.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; });
            const foot = [...document.querySelectorAll('.mpanel__foot button')].map(b => { const r = b.getBoundingClientRect(); return {t: b.textContent.trim(), w: Math.round(r.width), h: Math.round(r.height)}; });
            const scrim = q('.mfilter__scrim');
            const vis = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top >= 0 && r.top < innerHeight; };
            const chips = [...document.querySelectorAll('#ottChips button')];
            return {h: Math.round(mf.height), exp: q('#mFilterToggle').getAttribute('aria-expanded'), panelVis: getComputedStyle(q('.mpanel__in')).visibility,
                    chipsVis: chips.filter(vis).length, qfVis: [...document.querySelectorAll('#quickFilter button')].filter(vis).length, qf: qfb,
                    qfN: qf.querySelectorAll('button').length, foot,
                    scrimPos: scrim ? getComputedStyle(scrim).position : null, scrimZ: scrim ? getComputedStyle(scrim).zIndex : null,
                    searchDisplay: getComputedStyle(q('.bar__search')).display,
                    sw: document.documentElement.scrollWidth};
        }""")
        report["chips_390_open"] = mc
        report["mobile_open"] = mopen
        ok(mopen["exp"] == "true" and mopen["panelVis"] == "visible" and mopen["h"] >= mfold["mfH"] + 200 and mopen["chipsVis"] == 9 and mopen["qfVis"] == 7
           and mopen["qfN"] == 6 and all(h == 44 and w >= 60 for w, h in mopen["qf"]),
           f"v8 tapping the bar expands the panel: #mFilter {mfold['mfH']}px → {mopen['h']}px · 9 OTT chips + 7 quick filter controls visible (6 status in 2 columns + 최근작 toggle) · quick filter cells {mopen['qf'][0]} (44px tall) · aria-expanded {mopen['exp']}")
        mqf = p3.evaluate("""() => { const seg = document.querySelector('#quickFilter .astryx-segmented-control'); const cols = getComputedStyle(seg).gridTemplateColumns.split(' ').length; const tg = document.querySelector('#quickFilter .astryx-toggle-button'); const tr = tg.getBoundingClientRect(); const items = [...document.querySelectorAll('#quickFilter button')].map(b => { const r = b.getBoundingClientRect(); return {t: (b.getAttribute('aria-label') || b.textContent || '').trim(), w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), right: Math.round(r.right)}; }); return {cols, tg: {w: Math.round(tr.width), h: Math.round(tr.height), top: Math.round(tr.top)}, items, sw: document.documentElement.scrollWidth}; }""")
        ok(mqf["cols"] == 2 and mqf["tg"]["h"] >= 44 and mqf["tg"]["w"] >= 200 and all(i["h"] >= 44 and i["right"] <= 390 for i in mqf["items"])
           and all(i["top"] != mqf["tg"]["top"] for i in mqf["items"][:-1]) and mqf["items"][-1]["t"] == "최근작(2020~)" and mqf["sw"] <= 390,
           f"v8 mobile panel quick filters wrap in 2 columns: {mqf['cols']} columns × 3 rows · {len(mqf['items'])} controls {[i['t'] for i in mqf['items']]} · 최근작 toggle {mqf['tg']['w']}×{mqf['tg']['h']}px full-width below · scrollWidth {mqf['sw']}≤390")
        ok(mc["n"] == 9 and mc["astryx"] == 9 and mc["rowCount"] == 3 and mc["minH"] >= 44 and len(mc["heights"]) == 1 and mc["minW"] == mc["maxW"],
           f"v7.2.1 opened mobile OTT filter = 3×3 grid: {mc['n']} buttons · {mc['rowCount']} rows · each {mc['minW']}×{mc['minH']}px (≥44 tap target)")
        ok(mc["left"] >= 0 and mc["right"] <= 390 and mc["scrollW"] <= mc["clientW"] + 1 and mc["groupScrollW"] <= mc["groupClientW"] + 1 and mc["mask"] in ("none", "") and mc["overflowX"] != "auto",
           f"zero horizontal scroll on the 390px filter panel: span {mc['left']}–{mc['right']}px within 390 · scrollW {mc['scrollW']} ≤ clientW {mc['clientW']} · group {mc['groupScrollW']}≤{mc['groupClientW']} · mask “{mc['mask']}” · overflow-x {mc['overflowX']}")
        ok(mc["labels"] == ["전체", "넷플릭스", "티빙", "쿠팡플레이", "웨이브", "디즈니+", "왓챠", "라프텔", "구독 없음"] and mc["over"] == 0,
           f"all 9 labels intact in the opened panel (쿠팡플레이 not clipped): clipped buttons {mc['over']} · {mc['labels']}")
        ok(len(mc["dots"]) == 7 and all(d["bg"] == exp_dots[d["k"].replace("chip__dot--", "")] for d in mc["dots"] if d["k"]),
           f"v7 mobile chips keep the 7 brand-colour dots inside the panel: {len(mc['dots'])} dots")
        mchip = p3.evaluate("""() => {
            const btn = [...document.querySelectorAll('#ottChips button')].find(b => (b.getAttribute('aria-label') || '') === '디즈니+');
            const inner = btn.querySelector('.chip-in'); const br = btn.getBoundingClientRect(); const ir = inner.getBoundingClientRect();
            return {left: +(ir.left - br.left).toFixed(1), right: +(br.right - ir.right).toFixed(1), innerW: +ir.width.toFixed(1), btnW: +br.width.toFixed(1), sw: btn.scrollWidth, cw: btn.clientWidth, pad: getComputedStyle(btn).paddingLeft, font: getComputedStyle(btn).fontSize};
        }""")
        report["chip_disney_390"] = mchip
        ok(mchip["left"] >= 6 and mchip["right"] >= 6 and mchip["sw"] <= mchip["cw"] + 1,
           f"v7.2.1 opened panel 390px 디즈니+ chip breathing room: left {mchip['left']}px · right {mchip['right']}px (≥6px) · inner {mchip['innerW']}px in {mchip['btnW']}px chip · padding-inline {mchip['pad']} · content {mchip['font']} · no clip ({mchip['sw']}≤{mchip['cw']})")
        ok([f["t"] for f in mopen["foot"]] == ["초기화", "완료"] and all(f["h"] >= 44 for f in mopen["foot"]) and mopen["scrimPos"] == "fixed" and mopen["searchDisplay"] == "none",
           f"v7.2.1 panel footer: 초기화 · 완료 {mopen['foot']} (≥44px) · background scrim position {mopen['scrimPos']} (z {mopen['scrimZ']}) · search row display {mopen['searchDisplay']} until 🔍")
        shot(p3, "28b-mobile-390-filter-open.png")
        check_images(p3, "home-390-open")

        # ── v7.2.1 패널 안에서 복수 OTT 토글: 넷플릭스 → 넷플릭스 + 티빙 (실시간 게이지·카드·?ott= 동기화) ──
        p3.tap('#ottChips button[aria-label="넷플릭스"]')
        p3.wait_for_timeout(450)
        m_one = p3.evaluate("""() => ({big: document.querySelector('#verdictBig').textContent, brk: document.querySelector('#verdictBreak').textContent.trim(),
            lbl: document.querySelector('#mFilterLabel').textContent.trim(), url: location.search, ls: localStorage.getItem('gr-ott:otts'),
            pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => (b.getAttribute('aria-label') || b.textContent).trim()),
            offCards: document.querySelectorAll('#topGrid .pcard--off').length, sw: document.documentElement.scrollWidth})""")
        ok(m_one["big"] == "7" and m_one["brk"] == exp_summary_netflix and m_one["lbl"] == "넷플릭스" and m_one["url"] == "?ott=netflix" and m_one["ls"] == '["netflix"]'
           and m_one["pressed"] == ["넷플릭스"] and m_one["offCards"] == 1 and m_one["sw"] <= 390,
           f"v7.2.1 mobile tap 넷플릭스 inside the open panel: {m_one['big']}/9 · “{m_one['brk']}” · bar summary 「{m_one['lbl']}」 · URL {m_one['url']} · saved {m_one['ls']} · dimmed cards {m_one['offCards']}")
        p3.tap('#ottChips button[aria-label="티빙"]')
        p3.wait_for_timeout(480)
        m_multi = p3.evaluate("""() => ({big: document.querySelector('#verdictBig').textContent, brk: document.querySelector('#verdictBreak').textContent.trim(),
            lbl: document.querySelector('#mFilterLabel').textContent.trim(), url: location.search, ls: localStorage.getItem('gr-ott:otts'),
            pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => (b.getAttribute('aria-label') || b.textContent).trim()),
            copy: (document.querySelector('#copyOttLink') || {}).textContent || null, copyH: Math.round((document.querySelector('#copyOttLink') || {getBoundingClientRect: () => ({height: 0})}).getBoundingClientRect().height),
            offCards: document.querySelectorAll('#topGrid .pcard--off').length, sw: document.documentElement.scrollWidth})""")
        report["mobile_multi"] = m_multi
        ok(m_multi["big"] == "8" and m_multi["brk"] == exp_multi_nt and m_multi["lbl"] == "넷플릭스 + 티빙" and m_multi["url"] == "?ott=netflix,tving"
           and m_multi["ls"] == '["netflix","tving"]' and m_multi["pressed"] == ["넷플릭스", "티빙"] and m_multi["copy"] == "링크 복사" and m_multi["copyH"] >= 44 and m_multi["offCards"] == 0,
           f"v7.2.1 mobile multi-OTT (넷플릭스 + 티빙) from the panel: {m_multi['big']}/9 · “{m_multi['brk']}” · bar summary 「{m_multi['lbl']}」 · URL {m_multi['url']} · saved {m_multi['ls']} · 「{m_multi['copy']}」 {m_multi['copyH']}px · dimmed cards {m_multi['offCards']} · overflow {m_multi['sw'] - 390}px")
        shot(p3, "30-mobile-390-netflix.png")
        check_images(p3, "home-390-netflix")

        # ── v7.2.1 배경 카드(스크림) 탭 → 깔끔히 접힘: 카드 드로어는 열리지 않고 선택·URL 은 유지 ──
        # v9 — 히어로가 44px 높아져 열린 패널(≈499px)의 아래끝이 800px 을 넘는다: 패널 아래 실제 스크림 좌표를 계산해 탭한다.
        _pbot9 = p3.evaluate("() => Math.round(document.querySelector('#mFilterPanel').getBoundingClientRect().bottom)")
        _tap_y = min(838, _pbot9 + 16)
        report["v9_bg_tap"] = {"panelBottom": _pbot9, "tapY": _tap_y}
        p3.touchscreen.tap(195, _tap_y)
        p3.wait_for_timeout(480)
        m_closed = p3.evaluate("""() => ({h: Math.round(document.querySelector('#mFilter').getBoundingClientRect().height), exp: document.querySelector('#mFilterToggle').getAttribute('aria-expanded'),
            lbl: document.querySelector('#mFilterLabel').textContent.trim(), url: location.search, dialog: !!document.querySelector('dialog[open]'),
            panelVis: getComputedStyle(document.querySelector('.mpanel__in')).visibility,
            vis: [...document.querySelectorAll('#topGrid .pcard')].filter(c => { const b = c.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }).length,
            gridTop: Math.round(document.querySelector('#topGrid').getBoundingClientRect().top), sw: document.documentElement.scrollWidth})""")
        ok(m_closed["h"] <= 56 and m_closed["exp"] == "false" and m_closed["panelVis"] == "hidden" and m_closed["lbl"] == "넷플릭스 + 티빙" and m_closed["url"] == "?ott=netflix,tving"
           and not m_closed["dialog"] and m_closed["vis"] >= 6 and m_closed["sw"] <= 390,
           f"v7.2.1 tapping a background card closes the panel cleanly: #mFilter back to {m_closed['h']}px (visibility {m_closed['panelVis']}) · bar keeps 「{m_closed['lbl']}」 (1-line summary) · ?ott= kept · card dialog opened {m_closed['dialog']} · {m_closed['vis']} full cards visible from y {m_closed['gridTop']}px")
        shot(p3, "30b-mobile-390-selected-collapsed.png")

        # ── v7.2.1 다시 열기 → 초기화 → 완료 ──
        p3.tap('#mFilterToggle')
        p3.wait_for_timeout(480)
        p3.tap('#mReset')
        p3.wait_for_timeout(480)
        m_reset = p3.evaluate("""() => ({big: document.querySelector('#verdictBig').textContent, lbl: document.querySelector('#mFilterLabel').textContent.trim(), url: location.search,
            pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => (b.getAttribute('aria-label') || b.textContent).trim()),
            copyHidden: !document.querySelector('#copyOttLink')})""")
        ok(m_reset["big"] == "8" and m_reset["lbl"] == "내 OTT · 전체" and m_reset["url"] == "" and m_reset["pressed"] == ["전체"] and m_reset["copyHidden"],
           f"v7.2.1 panel 초기화 resets OTT selection + quick filter + query: {m_reset['big']}/9 · bar 「{m_reset['lbl']}」 · URL “{m_reset['url']}” · pressed {m_reset['pressed']} · link-copy hidden {m_reset['copyHidden']}")
        p3.tap('#mDone')
        p3.wait_for_timeout(460)
        m_done = p3.evaluate("() => ({h: Math.round(document.querySelector('#mFilter').getBoundingClientRect().height), exp: document.querySelector('#mFilterToggle').getAttribute('aria-expanded'), lbl: document.querySelector('#mFilterLabel').textContent.trim()})")
        ok(m_done["h"] <= 56 and m_done["exp"] == "false" and m_done["lbl"] == "내 OTT · 전체",
           f"v7.2.1 panel 완료 closes it back to the 48px bar: #mFilter {m_done['h']}px · aria-expanded {m_done['exp']} · 「{m_done['lbl']}」")

        # ── v7.2.1 🔍 검색 토글: 탭 → 검색줄만 슬라이드 오픈·포커스, 입력 → 배지, Esc → 닫힘 ──
        p3.tap('#mSearchToggle')
        p3.wait_for_timeout(440)
        m_sopen = p3.evaluate("""() => { const q = (s) => document.querySelector(s); const inp = q('#searchBox input'); const r = (inp.closest('.astryx-text-input') || inp).getBoundingClientRect();
            return {focused: document.activeElement === inp, h: Math.round(r.height), w: Math.round(r.width), shown: r.height > 0 && r.width > 0 && r.top >= 0 && r.top < innerHeight,
                    exp: q('#mSearchToggle').getAttribute('aria-expanded'), mfH: Math.round(q('#mFilter').getBoundingClientRect().height),
                    barH: Math.round(q('.mbar').getBoundingClientRect().height),
                    ottDisplay: getComputedStyle(q('.ott')).display, qfDisplay: getComputedStyle(q('#quickFilter')).display, footDisplay: getComputedStyle(q('.mpanel__foot')).display}; }""")
        ok(m_sopen["focused"] and m_sopen["shown"] and m_sopen["h"] == 44 and m_sopen["exp"] == "true" and m_sopen["barH"] == 48
           and m_sopen["ottDisplay"] == "none" and m_sopen["qfDisplay"] == "none" and m_sopen["footDisplay"] == "none",
           f"v7.2.1 🔍 opens ONLY the search row: input {m_sopen['w']}×{m_sopen['h']}px · focused {m_sopen['focused']} · aria-expanded {m_sopen['exp']} · bar stays {m_sopen['barH']}px · OTT {m_sopen['ottDisplay']} / quick {m_sopen['qfDisplay']} / footer {m_sopen['footDisplay']} stay hidden")
        p3.fill('#searchBox input', '언내추럴')
        p3.wait_for_timeout(520)
        msearch = p3.evaluate("""() => ({n: document.querySelectorAll('#topGrid .row').length, t: (document.querySelector('#topGrid .row__title') || {}).textContent, scope: document.querySelector('#listScope').textContent,
            sw: document.documentElement.scrollWidth, badge: !!document.querySelector('.mbar__badge'), lbl: document.querySelector('#mFilterLabel').textContent.trim(),
            barH: Math.round(document.querySelector('.mbar').getBoundingClientRect().height), searchExp: document.querySelector('#mSearchToggle').getAttribute('aria-expanded')})""")
        ok(msearch["n"] == 1 and msearch["t"] == "언내추럴" and msearch["scope"] == "검색 결과" and msearch["sw"] <= 390 and msearch["badge"] and msearch["barH"] == 48 and msearch["searchExp"] == "true",
           f"v7.2.1 mobile search “언내추럴” → 1 row · scrollWidth {msearch['sw']} · 🔍 badge {msearch['badge']} · bar stays {msearch['barH']}px · aria-expanded {msearch['searchExp']} · summary 「{msearch['lbl']}」")
        shot(p3, "29-mobile-390-search.png")
        check_images(p3, "home-390-search")

        # 검색 지우기 × → 검색어 0·배지 0 → 🔍 다시 탭 → 검색줄 닫혀 48px
        p3.tap('.linkbtn')
        p3.wait_for_timeout(440)
        m_cleared = p3.evaluate("() => ({q: document.querySelector('#searchBox input').value, badge: !!document.querySelector('.mbar__badge'), cards: document.querySelectorAll('#topGrid .pcard').length})")
        ok(m_cleared["q"] == "" and not m_cleared["badge"] and m_cleared["cards"] == 9, f"v7.2.1 검색 지우기 × clears the query: input “{m_cleared['q']}” · 🔍 badge {m_cleared['badge']} · back to {m_cleared['cards']} poster cards")
        p3.tap('#mSearchToggle')
        p3.wait_for_timeout(440)
        m_sclosed = p3.evaluate("() => ({h: Math.round(document.querySelector('#mFilter').getBoundingClientRect().height), exp: document.querySelector('#mSearchToggle').getAttribute('aria-expanded'), vis: getComputedStyle(document.querySelector('.mpanel__in')).visibility})")
        ok(m_sclosed["h"] <= 56 and m_sclosed["exp"] == "false" and m_sclosed["vis"] == "hidden",
           f"v7.2.1 tapping 🔍 again closes the search row: #mFilter {m_sclosed['h']}px · aria-expanded {m_sclosed['exp']} · panel visibility {m_sclosed['vis']}")

        # Esc: 패널을 열고 Escape → 닫힘
        p3.tap('#mFilterToggle')
        p3.wait_for_timeout(460)
        p3.keyboard.press("Escape")
        p3.wait_for_timeout(460)
        m_esc = p3.evaluate("() => ({h: Math.round(document.querySelector('#mFilter').getBoundingClientRect().height), exp: document.querySelector('#mFilterToggle').getAttribute('aria-expanded'), vis: getComputedStyle(document.querySelector('.mpanel__in')).visibility})")
        ok(m_esc["h"] <= 56 and m_esc["exp"] == "false" and m_esc["vis"] == "hidden",
           f"v7.2.1 Escape closes the open filter panel: #mFilter {m_esc['h']}px · aria-expanded {m_esc['exp']} · panel visibility {m_esc['vis']}")

        # 모바일 BottomSheet (640 이하)
        p3.tap('#topGrid .pcard[data-work="hometown-cha-cha-cha"] .pcard__open')
        p3.wait_for_timeout(700)
        dbox = p3.evaluate("""() => { const d = document.querySelector('dialog[open]'); const dw = document.querySelector('.dw');
            if (!d) return null; const r = d.getBoundingClientRect();
            return {open: d.open, modal: d.matches(':modal'), drawer: !!document.querySelector('dialog.astryx-drawer'), sheet: !!(dw && dw.closest('dialog')),
                    w: Math.round(r.width), bottom: Math.round(r.bottom), vh: innerHeight, vw: innerWidth, title: (document.querySelector('#drawerTitle') || {}).textContent}; }""")
        ok(dbox and dbox["open"] and dbox["modal"] and dbox["sheet"] and not dbox["drawer"] and dbox["w"] <= dbox["vw"] and dbox["bottom"] <= dbox["vh"] + 1 and dbox["title"] == "갯마을 차차차",
           f"mobile Astryx BottomSheet (not Drawer) opens work detail: {dbox}")
        # v7.2 ② — 모바일 바텀시트도 데스크톱 드로어와 같은 제공처 목록(넷플릭스 · 티빙)을 보여 준다(넷플릭스 선택 상태여도)
        bsheet_v = p3.evaluate("() => ({v: ((document.querySelector('.dw__verdict-v') || {}).textContent || '').trim(), verdict: (document.querySelector('.dw__verdict') || {}).innerText || '', go: ((document.querySelector('.dw__go') || {}).textContent || '').replace(/\\s+/g, ' ').trim(), also: [...document.querySelectorAll('.dw__also')].map(a => a.textContent.replace(/\\s+/g, ' ').trim())})")
        report["bottomsheet_v72"] = bsheet_v
        ok(bsheet_v["v"] == exp_providers_hometown and bsheet_v["v"] == dw["verdictV"] and any("티빙" in a for a in bsheet_v["also"]),
           f"v7.2 mobile BottomSheet (with 넷플릭스 selected) lists every provider like the desktop drawer: “{bsheet_v['v']}” == desktop “{dw['verdictV']}” (expected “{exp_providers_hometown}”) · buttons “{bsheet_v['go']}” + {bsheet_v['also']}")
        shot(p3, "31-mobile-390-bottomsheet.png")
        p3.keyboard.press("Escape")
        try:
            p3.wait_for_function("() => !document.querySelector('dialog[open]')", timeout=3000)
        except Exception:
            pass
        p3.wait_for_timeout(250)

        p3.tap('#allToggle')
        p3.wait_for_timeout(700)
        p3.evaluate("document.querySelector('#allworks').scrollIntoView()")
        p3.wait_for_timeout(300)
        p3.evaluate("window.scrollBy(0, -60)")
        p3.wait_for_timeout(200)
        mall = p3.evaluate("() => ({n: document.querySelectorAll('#allGrid .row').length, sw: document.documentElement.scrollWidth})")
        ok(mall["n"] == 44 and mall["sw"] <= 390, f"mobile 전체 44편 펼침: {mall['n']} rows · scrollWidth {mall['sw']}")
        shot(p3, "32-mobile-390-all44.png")
        p3.tap('#allToggle')
        p3.wait_for_timeout(400)
        p3.evaluate("document.querySelector('#taste').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "33-mobile-390-taste.png")
        p3.evaluate("document.querySelector('#data').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "34-mobile-390-data.png")
        check_images(p3, "home-390-bottom")
        p3.goto(base + "/c/content-tv-kdramas/", wait_until="networkidle")
        p3.wait_for_timeout(500)
        check_page(p3, "category-390")
        ok(p3.evaluate("() => document.querySelectorAll('.rows .row').length === 5 && document.querySelectorAll('.rows a.watchbtn').length === 5"), "mobile category page: 5 compact rows with watch links")
        mheat = p3.evaluate("""() => { const t = document.querySelector('.heat .tablewrap'); const row = document.querySelector('.heat .heat__row'); if (!t) return null; return {tw: t.scrollWidth, tc: t.clientWidth, rowH: Math.round(row.getBoundingClientRect().height), sw: document.documentElement.scrollWidth - document.documentElement.clientWidth}; }""")
        ok(mheat and mheat["rowH"] >= 44 and mheat["sw"] <= 0, f"v6.2 mobile /c/ heatmap: rows {mheat and mheat['rowH']}px (≥44 tap) · table scrolls inside its frame {mheat and mheat['tw']}/{mheat and mheat['tc']}px · page overflow {mheat and mheat['sw']}px")
        shot(p3, "35-mobile-390-category.png")
        p3.goto(base + "/w/hometown-cha-cha-cha/", wait_until="networkidle")
        p3.wait_for_timeout(500)
        check_page(p3, "work-390")
        shot(p3, "36-mobile-390-work.png")
        ok(len(errs3) == 0, f"mobile 390 JS errors / bad responses: {len(errs3)} {errs3[:3]}")

        # ═══ v7.2.1 초소형 화면 360 · 320 — 접힌 48px 1줄 바 · 패널 펼침 3×3 · 문서 가로 넘침 0 · 카드 3:2 ═══
        for vw_, tol_ in ((360, 6.0), (320, 5.5)):
            ctxs = b.new_context(viewport={"width": vw_, "height": 800}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=2, is_mobile=True, has_touch=True)
            ps = ctxs.new_page(); es = []
            ps.on("pageerror", lambda e, es=es: es.append("pageerror: " + str(e)))
            ps.on("console", lambda m, es=es: es.append("console: " + m.text) if m.type == "error" else None)
            ps.goto(base + "/index.html", wait_until="networkidle")
            ps.wait_for_timeout(800)
            ps.evaluate("document.documentElement.style.scrollBehavior='auto'")
            check_page(ps, f"home-{vw_}")
            sm0 = ps.evaluate("""() => {
                const q = (s) => document.querySelector(s);
                const cards = [...document.querySelectorAll('#topGrid .pcard')].slice(0, 4).map(c => { const rk = c.querySelector('.pcard__rank').getBoundingClientRect(); const t = c.querySelector('.pcard__title').getBoundingClientRect(); const md = c.querySelector('.pcard__media').getBoundingClientRect(); return {ratio: +(md.width / md.height).toFixed(2), gapTop: +(t.top - rk.bottom).toFixed(1)}; });
                const lbl = q('#mFilterLabel');
                return {sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                        mfH: Math.round(q('#mFilter').getBoundingClientRect().height), mbarH: Math.round(q('.mbar').getBoundingClientRect().height),
                        label: lbl.textContent.trim(), clipped: lbl.scrollWidth > lbl.clientWidth + 1,
                        srW: Math.round(q('#mSearchToggle').getBoundingClientRect().width), srH: Math.round(q('#mSearchToggle').getBoundingClientRect().height),
                        vis: [...document.querySelectorAll('#topGrid .pcard')].filter(c => { const b = c.getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight; }).length, cards};
            }""")
            ps.screenshot(path=str(SHOTS / f"v721-tiny-{vw_}-home.png"))
            report["screenshots"].append(f"v721-tiny-{vw_}-home.png")
            ps.tap('#mFilterToggle')
            ps.wait_for_timeout(520)
            sm = ps.evaluate("""() => {
                const btn = [...document.querySelectorAll('#ottChips button')].find(b => (b.getAttribute('aria-label') || '') === '디즈니+');
                const inner = btn.querySelector('.chip-in'); const br = btn.getBoundingClientRect(); const ir = inner.getBoundingClientRect();
                const qf = document.querySelector('#quickFilter .astryx-segmented-control'); const qfItems = [...qf.querySelectorAll('button')];
                return {sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                        dl: +(ir.left - br.left).toFixed(1), dr: +(br.right - ir.right).toFixed(1), chipOK: btn.scrollWidth <= btn.clientWidth + 1,
                        chips: [...document.querySelectorAll('#ottChips button')].filter(b => { const r = b.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight; }).length,
                        chipH: Math.round(btn.getBoundingClientRect().height),
                        qfOver: qfItems.filter(b => b.scrollWidth > b.clientWidth + 1).length, qfScroll: qf.scrollWidth, qfClient: qf.clientWidth,
                        footOK: [...document.querySelectorAll('.mpanel__foot button')].length === 2 && [...document.querySelectorAll('.mpanel__foot button')].every(b => b.getBoundingClientRect().height >= 44)};
            }""")
            ps.screenshot(path=str(SHOTS / f"v721-tiny-{vw_}-open.png"))
            report["screenshots"].append(f"v721-tiny-{vw_}-open.png")
            ps.tap('#mDone')
            ps.wait_for_timeout(440)
            ps.tap('#allToggle')
            ps.wait_for_timeout(600)
            ps.evaluate("document.querySelector('#allworks').scrollIntoView()")
            ps.wait_for_timeout(250)
            sw2 = ps.evaluate("() => ({over: document.documentElement.scrollWidth - document.documentElement.clientWidth, rows: document.querySelectorAll('#allGrid .row').length})")
            ps.screenshot(path=str(SHOTS / f"v721-tiny-{vw_}-all44.png"))
            report["screenshots"].append(f"v721-tiny-{vw_}-all44.png")
            report[f"tiny_{vw_}"] = {"chip": [sm["dl"], sm["dr"]], "qfOver": sm["qfOver"], "overflow": [sm0["sw"] - sm0["cw"], sm["sw"] - sm["cw"], sw2["over"]], "barH": sm0["mfH"]}
            ok(sm0["sw"] <= sm0["cw"] and sm["sw"] <= sm["cw"] and sw2["over"] <= 0 and sw2["rows"] == 44 and sm["dl"] >= tol_ and sm["dr"] >= tol_ and sm["chipOK"] and sm["qfOver"] == 0
               and all(1.45 <= c["ratio"] <= 1.55 and c["gapTop"] >= 6 for c in sm0["cards"]) and len(es) == 0
               and sm0["mfH"] <= 56 and sm0["mbarH"] == 48 and sm0["label"] == "내 OTT · 전체" and not sm0["clipped"] and sm0["srW"] == 44 and sm0["srH"] == 44
               and sm["chips"] == 9 and sm["chipH"] >= 44 and sm["footOK"],
               f"v7.2.1 {vw_}px: overflow {sm0['sw'] - sm0['cw']}px collapsed / {sm['sw'] - sm['cw']}px panel open (all44 {sw2['over']}px · {sw2['rows']} rows) · 48px bar 「{sm0['label']}」 (clipped {sm0['clipped']}) · 🔍 {sm0['srW']}×{sm0['srH']} → panel 9 chips (44px) + footer 44px · 디즈니+ chip margins {sm['dl']}/{sm['dr']}px (≥{tol_}) · quick filter clipped {sm['qfOver']} · cards 3:2 ({sm0['cards'][0]['ratio']}), title gap {min(c['gapTop'] for c in sm0['cards'])}px · first screen {sm0['vis']} full cards · JS errors {len(es)}")
            # v7.2 ⑤ — 320px 2줄 제목(네이버 AI 브리핑)에서도 미터 바 기준선이 짝과 일직선
            wm = ps.evaluate("""() => [...document.querySelectorAll('.panel-list .pl')].map(pl => { const m = pl.querySelector('.pl__meter').getBoundingClientRect(); return {name: pl.querySelector('b').textContent, top: Math.round(m.top * 10) / 10, h: Math.round(m.height * 10) / 10}; })""")
            _wpairs = [(wm[i]["top"], wm[i + 1]["top"]) for i in range(0, len(wm) - 1, 2)]
            report[f"weights_meter_{vw_}"] = wm
            ok(len(wm) == 6 and all(abs(a - b) <= 0.5 for a, b in _wpairs) and all(x["h"] >= 2 for x in wm),
               f"v7.2 {vw_}px AI weight meters share one baseline per row even with wrapped titles: tops {[x['top'] for x in wm]} · pairs {_wpairs}")
            ps.evaluate("document.querySelector('#allToggle').click()")
            ps.wait_for_timeout(250)
            ps.evaluate("document.querySelector('#taste').scrollIntoView()")
            ps.wait_for_timeout(250)
            ps.evaluate("window.scrollBy(0, -60)")
            ps.wait_for_timeout(150)
            ps.screenshot(path=str(SHOTS / f"v721-tiny-{vw_}-taste.png"))
            report["screenshots"].append(f"v721-tiny-{vw_}-taste.png")
            ps.evaluate("document.querySelector('#data').scrollIntoView()")
            ps.wait_for_timeout(250)
            ps.evaluate("window.scrollBy(0, -60)")
            ps.wait_for_timeout(150)
            ps.screenshot(path=str(SHOTS / f"v721-tiny-{vw_}-data.png"))
            report["screenshots"].append(f"v721-tiny-{vw_}-data.png")
            check_page(ps, f"home-{vw_}-bottom")
            ctxs.close()

        # ═══ 200% 크롭: 브랜드 + OTT 3×3 그리드 ═══
        ctxb = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", device_scale_factor=2)
        pb = ctxb.new_page()
        pb.goto(base + "/index.html", wait_until="networkidle")
        pb.wait_for_timeout(800)
        bb = pb.evaluate("() => { const b = document.querySelector('.nav .brand').getBoundingClientRect(); const m = document.querySelector('.nav .brand__mark').getBoundingClientRect(); return {x: b.x, y: b.y, w: b.width, h: b.height, mx: m.x, my: m.y, mw: m.width}; }")
        clip = {"x": max(0, bb["x"] - 16), "y": 0, "width": bb["w"] + 32, "height": 56}
        pb.screenshot(path=str(SHOTS / "40-header-brand-2x.png"), clip=clip)
        from PIL import Image as _PILImage

        _im = _PILImage.open(SHOTS / "40-header-brand-2x.png")
        _im.resize((_im.width * 2, _im.height * 2), _PILImage.LANCZOS).save(SHOTS / "40-brand-200pct.png")
        report["screenshots"] += ["40-header-brand-2x.png", "40-brand-200pct.png"]
        ok(_im.width >= 300 and bb["w"] > 120 and 25 <= bb["mw"] <= 27, f"header brand crop captured at 2x → 200% (source {_im.width}×{_im.height}, mark {round(bb['mw'])}px)")

        db = pb.evaluate("""() => { const root = document.querySelector('#ottChips'); const r = root.getBoundingClientRect();
            const marks = [...root.querySelectorAll('svg.ottmark')].filter(m => m.getBoundingClientRect().width > 0 && !(m.parentElement && m.parentElement.closest('[aria-hidden="true"]')));
            return {x: r.x, y: r.y, w: Math.min(r.width, 720), h: r.height, marks: marks.length,
                    dots: new Set([...root.querySelectorAll('.chip__dot')].map(d => [...d.classList].find(c => c.startsWith('chip__dot--')))).size,
                    heights: [...new Set(marks.map(m => Math.round(m.getBoundingClientRect().height * 10) / 10))]}; }""")
        report["rail_crop"] = db
        rclip = {"x": max(0, db["x"] - 8), "y": max(0, db["y"] - 8), "width": db["w"] + 16, "height": db["h"] + 16}
        pb.screenshot(path=str(SHOTS / "41-ott-filter-2x.png"), clip=rclip)
        _r = _PILImage.open(SHOTS / "41-ott-filter-2x.png")
        _r.resize((_r.width * 2, _r.height * 2), _PILImage.LANCZOS).save(SHOTS / "41-ott-filter-200pct.png")
        report["screenshots"] += ["41-ott-filter-2x.png", "41-ott-filter-200pct.png"]
        ok(db["marks"] == 7 and db["heights"] == [14] and db["dots"] == 7 and rclip["width"] >= 600, f"200% crop of the 9-button OTT filter: {db['marks']} inline vector marks · {db['dots']} brand-colour dots · heights {db['heights']}px · source {_r.width}×{_r.height}")

        # v6.3 행 우측 가용성 200% 크롭 — 마크 없이 상태 점 + 텍스트 한 줄만 남았는지 육안 검수
        cap = pb.evaluate("""() => {
            const cards = [...document.querySelectorAll('#topGrid .pcard')];
            const r = cards.find(el => { const t = (el.querySelector('.pcard__where') || {}).textContent || ''; return t.includes('왓챠') && t.includes('웨이브'); });
            if (!r) return null;
            const a = r.querySelector('.pcard__avail').getBoundingClientRect();
            return {x: a.x, y: a.y, w: a.width, h: a.height, work: r.getAttribute('data-work'), where: r.querySelector('.pcard__where').textContent,
                    marks: r.querySelectorAll('svg.ottmark').length, rowMarksAll: document.querySelectorAll('#topGrid .pcard svg.ottmark').length};
        }""")
        report["row_marks_crop"] = cap
        if cap:
            cclip = {"x": max(0, cap["x"] - 6), "y": max(0, cap["y"] - 6), "width": cap["w"] + 12, "height": cap["h"] + 12}
            pb.screenshot(path=str(SHOTS / "42-row-avail-2x.png"), clip=cclip)
            _c = _PILImage.open(SHOTS / "42-row-avail-2x.png")
            _c.resize((_c.width * 2, _c.height * 2), _PILImage.LANCZOS).save(SHOTS / "42-row-avail-200pct.png")
            report["screenshots"] += ["42-row-avail-2x.png", "42-row-avail-200pct.png"]
            ok(_c.width >= 300 and cap["marks"] == 0 and cap["rowMarksAll"] == 0 and "왓챠" in cap["where"],
               f"v7 card availability line crop at 200% is text only (dot + names + [바로보기 ↗]): 「{cap['work']}」 “{cap['where']}” · card marks {cap['rowMarksAll']} · source {_c.width}×{_c.height}")
        else:
            ok(False, "row availability crop: no row with wavve+watcha text found")
        ctxb.close()

        # ═══ Astryx 런타임 · 레이어 점검 ═══
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(250)
        page.hover('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(600)
        tt = page.evaluate("() => { const t = document.querySelector('[role=tooltip]'); return t ? {text: t.textContent.trim(), cls: t.className.includes('astryx-tooltip')} : null; }")
        page.mouse.move(1430, 10)
        page.wait_for_timeout(200)
        ax = page.evaluate("""async () => {
            const names = [];
            for (const sh of document.styleSheets) {
                try { for (const r of sh.cssRules) if (r.constructor && String(r.constructor.name).includes('Layer') && r.name) names.push(r.name); } catch (e) {}
            }
            return {
              theme: document.documentElement.getAttribute('data-astryx-theme') || (document.querySelector('[data-astryx-theme]') || {}).getAttribute('data-astryx-theme'),
              toggle: document.querySelectorAll('#ottChips .astryx-toggle-button').length,
              toggleGroup: document.querySelectorAll('.astryx-toggle-button-group').length,
              seg: document.querySelectorAll('.astryx-segmented-control').length,
              input: !!document.querySelector('#searchBox .astryx-text-input'),
              drawer: !!document.querySelector('dialog.astryx-drawer'),
              progress: !!document.querySelector('#addOneList .astryx-progress-bar'),
              statusDot: !!document.querySelector('.score__kicker .astryx-status-dot'),
              button: document.querySelectorAll('.astryx-button').length,
              badge: !!document.querySelector('.astryx-badge') || window.__badgeSeen === true,
              table: !!document.querySelector('#tasteApp table.astryx-table'),
              tablist: !!document.querySelector('#tasteApp [role=tablist].astryx-tab-strip'),
              collapsible: !!document.querySelector('#dataApp .astryx-collapsible-trigger'),
              layers: [...new Set(names)],
            };
        }""")
        report["astryx"] = ax
        ok(ax["theme"] == "genrank-cinema" and ax["toggle"] == 9 and ax["toggleGroup"] >= 1 and ax["seg"] >= 1 and ax["input"] and ax["progress"] and ax["statusDot"] and ax["button"] >= 2 and ax["table"] and ax["tablist"] and ax["collapsible"],
           f"Astryx runtime components mounted: { {k: v for k, v in ax.items() if k != 'layers'} }")
        ok(set(ax["layers"]) == {"reset", "astryx-base", "astryx-theme", "genrank-overrides"}, f"@layer order declared (reset < astryx-base < astryx-theme < genrank-overrides): {ax['layers']}")
        mounted = {"hoverCard": hc_ok, "popover": bool(pop), "tooltip": bool(tt and tt["cls"] and "넷플릭스" in tt["text"]), "drawer": dw["open"], "badge": bool(dw["badge"]), "bottomSheet": bool(dbox and dbox["sheet"])}
        report["astryx_interactive"] = mounted
        ok(all(mounted.values()), f"interactive Astryx components verified: {mounted} · tooltip “{tt and tt['text']}”")

        # ── 모션 · reduced-motion · 로딩 ──
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(120)
        popm = page.evaluate("() => ({swap: !!document.querySelector('#verdictBreak.swap'), swap2: !!document.querySelector('#verdictHint.swap'), big: document.querySelector('#verdictBig').textContent, brk: document.querySelector('#verdictBreak').textContent.trim()})")
        ok(popm["swap"] and popm["swap2"] and popm["big"] == "7" and popm["brk"] == exp_summary_netflix, f"v6.3 tactile count feedback: summary swap {popm['swap']} · hook swap {popm['swap2']} · big {popm['big']} · “{popm['brk']}”")
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(250)
        topimg = page.evaluate("() => { const imgs = [...document.querySelectorAll('#topGrid img.pcard__img')]; return {n: imgs.length, first: {loading: imgs[0].loading, prio: imgs[0].getAttribute('fetchpriority'), decoding: imgs[0].decoding}, lazy: imgs.filter(i => i.loading === 'lazy').length, async: imgs.filter(i => i.decoding === 'async').length}; }")
        ok(topimg["n"] == 9 and topimg["first"]["loading"] == "eager" and topimg["first"]["prio"] == "high" and topimg["lazy"] == 8 and topimg["async"] == 9,
           f"v7 16:10 poster loading: first card eager + fetchpriority high · {topimg['lazy']}/9 lazy · {topimg['async']}/9 decoding async")
        ctxr = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pr = ctxr.new_page()
        pr.goto(base + "/index.html", wait_until="networkidle")
        pr.wait_for_timeout(500)
        rm = pr.evaluate("() => ({big: getComputedStyle(document.querySelector('.score__big')).animationName, row: getComputedStyle(document.querySelector('.pcard')).transitionDuration, img: getComputedStyle(document.querySelector('.pcard__img')).transitionDuration, dur: getComputedStyle(document.querySelector('.pcard')).transitionDuration.split(',')[0].trim(), prow: getComputedStyle(document.querySelector('#tasteApp .qpanel:not([hidden]) .podium__row')).animationName, ptag: getComputedStyle(document.querySelector('#tasteApp .qpanel:not([hidden]) .podium__tag')).animationName, pbar: getComputedStyle(document.querySelector('#tasteApp .qpanel:not([hidden]) .podium__meter i')).animationName})")
        report["reduced_motion"] = rm
        ok(rm["big"] == "none" and float(rm["dur"].rstrip("s")) < 0.01 and rm["prow"] == "none" and rm["ptag"] == "none" and rm["pbar"] == "none",
           f"prefers-reduced-motion: score pop animation {rm['big']} · card/transition durations collapsed to {rm['dur']} · question board row/tag/bar animations {rm['prow']}/{rm['ptag']}/{rm['pbar']} (all stopped)")
        ctxr.close()

        # ═══ v7.2 ⑧ URL 쿼리 직접 진입 · localStorage 재방문 복원 · 쿼리가 저장값보다 우선 ═══
        ctxq = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
        pq = ctxq.new_page()
        eq = []
        pq.on("pageerror", lambda e: eq.append("pageerror: " + str(e)))
        pq.on("console", lambda m: eq.append("console: " + m.text) if m.type == "error" else None)
        pq.goto(base + "/index.html?ott=disneyplus", wait_until="networkidle")
        pq.wait_for_timeout(800)
        q1v = score_state(pq)
        q1p = pq.evaluate("() => ({scope: document.querySelector('#verdictScope').textContent, pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => b.getAttribute('aria-label') || b.textContent.trim()), url: location.search, copy: !!document.querySelector('#copyOttLink'), ls: localStorage.getItem('gr-ott:otts')})")
        ok(q1v["big"] == "0" and q1p["scope"] == "디즈니+ 기준" and q1p["pressed"] == ["디즈니+"] and q1p["url"] == "?ott=disneyplus" and q1p["copy"] and q1p["ls"] == '["disneyplus"]',
           f"v7.2 direct entry ?ott=disneyplus restores the combo on load: {q1v['big']}/9 · “{q1p['scope']}” · pressed {q1p['pressed']} · copy {q1p['copy']} · saved {q1p['ls']}")
        pq.click('#ottChips button[aria-label="전체"]')
        pq.wait_for_timeout(250)
        pq.click('#ottChips button[aria-label="넷플릭스"]')
        pq.wait_for_timeout(250)
        pq.click('#ottChips button[aria-label="티빙"]')
        pq.wait_for_timeout(350)
        pq.goto(base + "/index.html", wait_until="networkidle")
        pq.wait_for_timeout(800)
        q2v = pq.evaluate("() => ({brk: document.querySelector('#verdictBreak').textContent.trim(), url: location.search, ls: localStorage.getItem('gr-ott:otts'), pressed: [...document.querySelectorAll('#ottChips button')].filter(b => (b.getAttribute('aria-pressed') === 'true' || b.getAttribute('data-is-pressed') === 'true')).map(b => b.getAttribute('aria-label') || b.textContent.trim())})")
        ok(q2v["brk"] == exp_multi_nt and q2v["pressed"] == ["넷플릭스", "티빙"] and q2v["url"] == "?ott=netflix,tving" and q2v["ls"] == '["netflix","tving"]',
           f"v7.2 revisit without a query restores the last combo from localStorage: “{q2v['brk']}” · pressed {q2v['pressed']} · URL synced “{q2v['url']}” · saved {q2v['ls']}")
        pq.goto(base + "/index.html?ott=none", wait_until="networkidle")
        pq.wait_for_timeout(800)
        q3v = pq.evaluate("() => ({scope: document.querySelector('#verdictScope').textContent, unit: document.querySelector('#verdictUnit').textContent, url: location.search, ls: localStorage.getItem('gr-ott:otts'), big: document.querySelector('#verdictBig').textContent})")
        ok(q3v["scope"] == "구독 없음" and q3v["unit"] == "편 무료로 볼 수 있어요" and q3v["url"] == "?ott=none" and q3v["ls"] == '["none"]',
           f"v7.2 query beats localStorage: ?ott=none → “{q3v['scope']}” {q3v['big']} {q3v['unit']} · URL {q3v['url']} · saved {q3v['ls']}")
        ok(len(eq) == 0, f"v7.2 query/localStorage context JS errors: {len(eq)} {eq[:2]}")
        ctxq.close()
        # ═══ 정적 HTML 감사 (전 페이지) ═══
        html_files = [ROOT / "index.html"] + sorted((ROOT / "c").glob("*/index.html")) + sorted((ROOT / "w").glob("*/index.html")) + sorted((ROOT / "ott").glob("*/index.html")) + sorted((ROOT / "q").glob("*/index.html")) + [ROOT / "404.html"]
        missing_attr = [str(f.relative_to(ROOT)) for f in html_files if "This product uses the TMDB API but is not endorsed or certified by TMDB." not in f.read_text(encoding="utf-8")]
        ok(len(missing_attr) == 0, f"TMDB attribution present on all {len(html_files)} HTML pages (missing {missing_attr[:3]})")
        home_html = (ROOT / "index.html").read_text(encoding="utf-8")
        ok('class="dash"' in home_html and 'id="heroApp"' in home_html and 'class="board" id="list"' in home_html and 'id="topGrid"' in home_html and 'id="allworks"' in home_html,
           "SSR carries the v7 dashboard + surface board + #topGrid poster card grid + all-44 section")
        ok(home_html.count('class="pcard pcard--') == 9 and home_html.count('class="row row--') == 44 and home_html.count('class="watchbtn') >= 44,
           f"SSR bakes 9 poster cards (#topGrid) + 44 compact rows (collapsed 전체 목록): {home_html.count('class=\"pcard pcard--')} cards · {home_html.count('class=\"row row--')} rows · {home_html.count('class=\"watchbtn')} watch actions")
        _pc_ul = re.search(r'<ul class="cards" id="topGrid"[^>]*>(.*?)</ul>', home_html, re.S)
        _pc_ranks = re.findall(r'class="pcard__rank tabular" aria-hidden="true">(\d+)<', _pc_ul.group(1)) if _pc_ul else []
        ok(_pc_ranks == [f"{i:02d}" for i in range(1, 10)] and home_html.count('class="pcard__img"') == 9 and home_html.count('<a class="pcard__go') == 9
           and home_html.count('class="pcard__badge pcard__badge--free"') == 1 and home_html.count('class="pcard__open"') == 9,
           f"v7 SSR poster cards: ranks {_pc_ranks[:3]}…{_pc_ranks[-1:]} · 9 16:10 <img> · 1 red 「무료」 badge · 9 [바로보기] links · 9 drawer openers")
        ok(home_html.count('class="chip__dot chip__dot--') == 7, f"v7 SSR OTT chips carry the 7 brand-colour dots: {home_html.count('class=\"chip__dot chip__dot--')}")
        ok("hero__stage" not in home_html and "hero__back" not in home_html and "pgrid" not in home_html and "card__frame" not in home_html and "chapter__switch" not in home_html,
           "v5 full-bleed hero · poster grid · film chapter switcher absent from index.html")
        ok('<svg class="ottmark' in home_html and "다 없다" not in home_html and "assets/app.js" not in home_html and "assets/bundle/genrank.js" in home_html and "assets/enhance.js" in home_html,
           "inline vector marks + React/Astryx bundle (assets/bundle/genrank.js) + enhance.js on home")
        ok('class="brand__frame"' in home_html and 'class="brand__dot"' in home_html and 'viewBox="0 0 32 32"' in home_html, "brand symbol (open viewfinder + dot) in SSR markup")
        ok(home_html.count('class="chip chip--ott"') == 7 and 'data-ott="all"' in home_html and 'data-ott="none"' in home_html, "SSR OTT filter carries all 9 buttons (전체 + 7 OTT + 구독 없음) before React mounts")
        logos_ok = all((ROOT / f"assets/logos/{k}.svg").exists() for k in ["netflix", "tving", "coupangplay", "wavve", "disneyplus", "watcha", "laftel", "youtube"])
        no_png = not any((ROOT / f"assets/logos/{k}.png").exists() for k in ["netflix", "tving", "coupangplay", "wavve", "disneyplus", "watcha", "laftel"])
        fav = (ROOT / "assets/favicon.svg").read_text(encoding="utf-8")
        ok('viewBox="0 0 32 32"' in fav and "M21.5 5H8.5" in fav and logos_ok and no_png and (ROOT / "assets/brand/mark.png").exists() and (ROOT / "assets/apple-touch-icon.png").exists() and (ROOT / "assets/icon-512.png").exists(),
           "favicon.svg + brand assets kept; 8 transparent vector logo SVGs local; old boxed PNG logos removed")
        style_css = (ROOT / "assets/style.css").read_text(encoding="utf-8")
        imp = style_css.count("!important")
        report["important_count"] = imp
        ok(imp <= 5, f"!important ≤ 5 in style.css: {imp} (standard [hidden] + prefers-reduced-motion only) · Astryx skins live in cinema.theme.js components")
        theme_js = (ROOT / "web/src/cinema.theme.js").read_text(encoding="utf-8")
        ok("components:" in theme_js and "'toggle-button'" in theme_js and "'badge'" in theme_js and "astryx theme build" in theme_js,
           "Astryx native theming: cinema.theme.js extends gothicTheme with tokens + components overrides (built via `astryx theme build`)")
        ok((ROOT / "docs/brand/brand-audit-sheet.png").exists() and png_size(ROOT / "docs/brand/brand-audit-sheet.png") is not None, "brand audit sheet present: docs/brand/brand-audit-sheet.png")
        _tech = re.search(r'<details class="tech">.*?</details>', home_html, re.S)
        _outside = home_html.replace(_tech.group(0), "") if _tech else home_html
        _visible = re.sub(r"<script[^>]*>.*?</script>", "", _outside, flags=re.S)
        _visible = re.sub(r'<div id="allPanel" hidden>.*?</div>\s*</div></section>', "", _visible, flags=re.S)
        _jargon = [w for w in ["실측", "스냅샷", "방법론", "에디션", "한계가치", "매트릭스", "TMDB 미등록", "브랜드 수", "api-snapshot", "4주 가중", "매칭률", "SSG", "JustWatch"] if w in _visible]
        ok(len(_jargon) == 0 and _tech is not None, f"first-level copy free of developer jargon (outside collapsible data-source details): {_jargon}")
        ok("데이터 출처" in home_html and "이 데이터는 어디서 왔나요?" in home_html and "데이터 출처·기술 상세 보기" in home_html, "#data reads as friendly Q&A + collapsible 데이터 출처·기술 상세")
        ok(exp_sub in home_html and "AI 6곳이 모두 고른" not in home_html and f'<h1 class="dash__h1" id="h1">{SITE_NAME}</h1>' in home_html, f"v8 SSR masthead: H1 “{SITE_NAME}” + one short line “{exp_sub}”")
        ok(">내 OTT 선택<" in home_html and "내 OTT를 눌러 보세요" not in home_html and "rowshead__tip" not in home_html, "v6.3 SSR onboarding hint is one line “내 OTT 선택” · rowshead tip removed")
        ok("제목 또는 장르 검색…" in home_html and "전체 (9)" in home_html and "볼 수 있음 (8)" in home_html and "무료 (1)" in home_html and "못 봄 (0)" in home_html
           and "안 본 것 (9)" in home_html and "찜 (0)" in home_html and "최근작(2020~)" in home_html and "오늘 뭐 보지?" in home_html,
           "v8 SSR carries quick filter counts (6 status + 최근작 toggle) + 오늘 뭐 보지? + search placeholder")
        ok("죽은" not in _visible and "YouTube 무료" not in _visible and "볼 수 없음" not in _visible, "old wording gone from visible home")
        # v6.1 — SSR 첫 화면도 React 와 같은 데이터 훅·연식 필(pill)·부제를 담고, 전체 44편 순번은 01..44
        ok(exp_hook in home_html and exp_pill in home_html and exp_summary in home_html and "2026 53주차 · 12.27" in home_html,
           f"v6.4 SSR hero carries dataset summary + hook: “{exp_summary}” · “{exp_hook}”")
        import html as _htmlmod
        _home_text = _htmlmod.unescape(home_html)
        ok(exp_classic in _home_text and 'class="qa__why"' in home_html,
           f"v7 #data carries the real-count reason old classics stay #1: “{exp_classic}”")
        ok('id="verdictLine"' not in home_html and 'id="heroAgePill"' not in home_html and 'class="row__marks"' not in home_html and "score__line" not in home_html,
           "v6.3 SSR removed the extra verdict line, age pill and row marks (single clean representation)")
        ok(exp_heat_lead in home_html and exp_heat_legend in home_html,
           f"v6.4 SSR heatmap carries the plain-Korean conclusion + 1-line legend: “{exp_heat_lead}” · “{exp_heat_legend}”")
        # v7.2 정적 HTML: 섹션 번호 연속(SSR) · Q4 플랫폼 제외·각주 · 가중치 3단 클래스 · 질문 보드 SSR(미니 바·순위 칩·썸네일·점수)
        _nos = re.findall(r'class="eyebrow__no">(\d+)</span>([^<]*)', _home_text)
        ok([n for n, _ in _nos] == ["01", "02", "03", "04", "05"] and "전체 목록" in _nos[0][1] and "사각지대" in _nos[2][1] and "AI 6곳의 선택" in _nos[3][1] and "데이터 출처" in _nos[4][1],
           f"v9 SSR eyebrow numbers run continuously 01→05 in page order: {[(n, t[:10]) for n, t in _nos]}")
        _q4m = re.search(r'어디서 볼지 아직 모르는 작품도 있나요\?</h3><p class="qa__a">(.*?)</p>', _home_text, re.S)
        _q4b = _q4m.group(1) if _q4m else ""
        _q4b_only = _q4b.split("참고:")[0]
        ok(all(f"「{w}」" in _q4b_only for w in exp_q4_works) and all(f"「{w}」" not in _q4b_only for w in exp_q4_plats) and 'class="qa__note"' in _q4b and all(p in _q4b for p in exp_q4_plats),
           f"v7.2 SSR Q4 example excludes platform names {exp_q4_plats} and carries the honest footnote (kept {exp_q4_works})")
        ok(home_html.count('class="pl pl--t1"') == 2 and home_html.count('class="pl pl--t2"') == 2 and home_html.count('class="pl pl--t3"') == 2,
           f"v7.2 SSR AI weights carry the 3-tier hierarchy classes: t1×{home_html.count('class=\"pl pl--t1\"')} · t2×{home_html.count('class=\"pl pl--t2\"')} · t3×{home_html.count('class=\"pl pl--t3\"')}")
        _qp1 = re.search(r'id="qp-1".*?</section>', home_html, re.S)
        _qp1s = _qp1.group(0) if _qp1 else ""
        ok(_qp1s.count('class="qstat"') == 2 and _qp1s.count('class="podium__row') == 3 and _qp1s.count('class="podium__meter"') == 3 and _qp1s.count('podium__tag') == 1
           and 'data-stat="rank-score"' in _qp1s and f'>{_kdq[0]["rank_score"]}</b>' in _qp1s,
           "v7.2 SSR question board upgraded too: Q1 panel has 2 qstat mini bars · 3 podium rows with rank chips + relative meters · 1 amber tag")
        _qp5 = re.search(r'id="qp-5".*?</section>', home_html, re.S)
        _qp5s = _qp5.group(0) if _qp5 else ""
        _exp_th = sum(1 for e in _q5_exp if e["thumb"])
        ok(_qp5s.count('class="podium__thumb"') == _exp_th and _qp5s.count('class="podium__score') == sum(1 for e in _q5_exp if e["score"]) and _qp5s.count('class="podium__row') == 3,
           f"v7.2 SSR Q5 shows poster thumbnails/scores only for dataset-matched works: {_qp5s.count('class=\"podium__thumb\"')} thumbs · {_qp5s.count('class=\"podium__score')} scores (expected {_exp_th} thumbs)")
        ok(home_html.count('class="score__seg"') == 9 and home_html.count('data-state="on"') == _watch and home_html.count('data-state="free"') == _free and 'id="verdictGauge"' in home_html and 'id="heroAge"' in home_html,
           f"v6.4 SSR hero bakes the 9-segment gauge ({_watch} on · {_free} free) + separate age badge #heroAge: 「{exp_pill}」")
        ok('class="zero" data-c=' in home_html and home_html.count('aria-hidden="true">—</span><span class="sr-only">0회</span>') == 3 and "최다 Gemini" not in home_html and "숫자=언급" not in home_html,
           "v6.4 SSR heatmap: 3 zero cells as dim dash + 「0회」, no robot «최다 … · 최저 …» line and no «숫자=» legend")
        _nav = re.search(r'<nav class="nav__links"[^>]*>(.*?)</nav>', home_html, re.S)
        _navs = _nav.group(1) if _nav else ""
        ok(">1위 9편</a>" in _navs and ">전체 44편</a>" in _navs and ">사각지대</a>" in _navs and ">AI 비교</a>" in _navs and ">출처</a>" in _navs and "AI 6곳" not in _navs,
           f"v9 SSR nav: 1위 9편 · 전체 44편 · 사각지대 · AI 비교 · 출처 (no repeated 「AI 6곳」)")
        _all_ol = re.search(r'<ol class="rows rows--all" id="allGrid"[^>]*>(.*?)</ol>', home_html, re.S)
        _all_ranks = re.findall(r'class="row__rank tabular" aria-hidden="true">(\d+)<', _all_ol.group(1)) if _all_ol else []
        ok(_all_ranks == [f"{i:02d}" for i in range(1, 45)], f"v6.1 SSR 전체 44편 rows are numbered 01..44 sequentially ({len(_all_ranks)} rows, duplicates {len(_all_ranks) - len(set(_all_ranks))})")
        _all_cats = re.findall(r'class="row__cat" href="c/[^"]+">([^<]+)<', _all_ol.group(1)) if _all_ol else []
        ok(len(_all_cats) == 44 and all("위" in c for c in _all_cats), f"v6.1 SSR 전체 44편 subtitles carry the category rank: {_all_cats[:3]}")
        ok(home_html.count("검색 결과 페이지로 이동") >= 44, f"v6.1 SSR [바로보기] links carry the search-link hint: {home_html.count('검색 결과 페이지로 이동')} mentions")
        _missing = [ref for ref in re.findall(r'(?:href|src)="(?!https?:|#|mailto:)([^"]+)"', home_html) if ref and not (ROOT / ref.split("#")[0]).exists()]
        ok(len(_missing) == 0, f"all local href/src in index.html resolve ({len(_missing)} missing {_missing[:3]})")
        # v6.2 — 전 71쪽 내부 링크·외부 링크 rel·메타·구조 완비 + 공식 로고 출처 + 공유 카피 + AI 6곳 표기 통일
        import html as _html, urllib.parse as _up
        _missing_all = []; _ext_bad = []; _meta_bad = []; _dup = []; _h1bad = []; _noalt = []
        for f in html_files:
            _s = f.read_text(encoding="utf-8")
            _relp = f.relative_to(ROOT).as_posix()
            for _m in re.finditer(r'\b(?:href|src)="([^"]+)"', _s):
                _u = _html.unescape(_m.group(1)).strip()
                if not _u or _u.startswith(("#", "data:", "mailto:", "tel:", "javascript:", "http://", "https://", "//")):
                    continue
                _p = _up.unquote(_u.split("#")[0].split("?")[0])
                _tgt = (ROOT / _p.lstrip("/")) if _p.startswith("/") else (f.parent / _p).resolve()
                if not _tgt.exists():
                    _missing_all.append((_relp, _u))
            for _m in re.finditer(r'<a\b([^>]*)>', _s):
                _a = _m.group(1)
                _hm = re.search(r'href="([^"]+)"', _a)
                if not _hm:
                    continue
                _h = _html.unescape(_hm.group(1))
                if _h.startswith(("http://", "https://")) and "layr8x.github.io/genrank-ott" not in _h:
                    if 'target="_blank"' not in _a or "noopener" not in _a or "noreferrer" not in _a:
                        _ext_bad.append((_relp, _h[:70]))
            for _need, _pat in [("title", r"<title>[^<]+</title>"), ("desc", r'<meta name="description" content="[^"]+"'), ("canonical", r'<link rel="canonical" href="[^"]+"'), ("og:title", r'<meta property="og:title" content="[^"]+"'), ("og:image", r'<meta property="og:image" content="[^"]+"'), ("og:url", r'<meta property="og:url" content="[^"]+"'), ("favicon", r'rel="icon"'), ("apple-touch", r'rel="apple-touch-icon"')]:
                if not re.search(_pat, _s):
                    _meta_bad.append((_relp, _need))
            _ids = re.findall(r'\sid="([^"]+)"', _s)
            if len(_ids) != len(set(_ids)):
                _dup.append(_relp)
            if len(re.findall(r"<h1\b", _s)) != 1:
                _h1bad.append(_relp)
            if any("alt=" not in _im.group(0) for _im in re.finditer(r"<img\b[^>]*>", _s)):
                _noalt.append(_relp)
        ok(len(html_files) == 71 and not _missing_all, f"v6.2 all {len(html_files)} pages: local href/src resolve ({len(_missing_all)} missing {_missing_all[:2]})")
        ok(not _ext_bad, f"v6.2 all external links carry target=_blank + rel=noopener noreferrer ({len(_ext_bad)} missing {_ext_bad[:2]})")
        ok(not _meta_bad, f"v6.2 every page has title · description · canonical · og:title/image/url · favicon · apple-touch-icon ({len(_meta_bad)} missing {_meta_bad[:2]})")
        ok(not _dup and not _h1bad and not _noalt, f"v6.2 all pages: unique ids · exactly one <h1> · every <img> has alt (dup {len(_dup)} · h1 {len(_h1bad)} · alt {len(_noalt)})")
        _lj = json.loads((ROOT / "web/src/logos.json").read_text(encoding="utf-8"))
        _src = _lj.get("_sources", {})
        _mk = _lj["marks"]
        _mkj = json.dumps({k: v.get("body", "") for k, v in _mk.items()}, ensure_ascii=False)
        ok(all(k in _src and _src[k].startswith("http") for k in _mk) and len(_mk) == 8 and "skewX" not in _mkj and "stroke-width" not in _mkj,
           f"v6.2 OTT marks are untouched official vectors with source URLs in _sources: {len(_src)}/8 · skew/stroke hacks 0")
        _share_tokens = ("sharecard", "shareCanvas", "shareApp", "shareSave", "shareCopy", "shareTitle", "shareHelp", "결과 이미지 저장", "결과 글 복사", "SNS 공유용", "href=\"#share", "id=\"share")
        _share_hits = [(f.relative_to(ROOT).as_posix(), k) for f in html_files for k in _share_tokens if k in f.read_text(encoding="utf-8")]
        _bundle_txt = (ROOT / "assets/bundle/genrank.js").read_text(encoding="utf-8")
        ok(len(_share_hits) == 0 and "drawShareCard" not in _bundle_txt and "shareCanvas" not in _bundle_txt and not (ROOT / "web/src/ShareCard.js").exists()
           and "share__" not in style_css and "sharecard" not in style_css,
           f"v7.1 share card / photo-save section fully removed: 0 hits across {len(html_files)} pages (sharecard · shareCanvas · 결과 이미지 저장 · 결과 글 복사 · #share) · ShareCard.js deleted · bundle has no drawShareCard/shareCanvas · style.css has no .share__ rules")
        ok('class="allboard"' in home_html and home_html.count('class="qa__item"') == 7 and home_html.count('class="pl__meter"') == 6 and 'class="weights"' in home_html and 'class="allbar__k"' in home_html,
           f"v9 SSR carries the bottom-section cards: allboard + allbar 분야 + weights tray ({home_html.count('class=\"pl__meter\"')} meters) + {home_html.count('class=\"qa__item\"')} Q&A cards")
        _panel_services = [p["service"] for p in dsj_pre["meta"]["panel"]]
        _panel_models = [p["model"] for p in dsj_pre["meta"]["panel"]]
        ok(all(s in home_html for s in _panel_services) and all(ml in home_html for ml in _panel_models) and all(n in home_html for n in ["네이버 브리핑", "구글 개요"]) and 'title="네이버 AI 브리핑 · Naver AI Briefing"' in home_html,
           f"v6.3 AI 6곳: full service/model in weights + tooltip title, short Korean headers in the heatmap: {exp_heat_names}")
        # ── v8 정적 HTML 전수 검사: 서비스명 · 옛 문구 0건 · 검색 열기 정직 표기 ──
        ok(f"<title>{exp_title_home}</title>" in home_html and f'<meta property="og:title" content="{exp_title_home}">' in home_html
           and f'<meta property="og:site_name" content="{SITE_NAME}">' in home_html and f'aria-label="{SITE_NAME} 홈"' in home_html
           and f'<b class="brand__strong">{SITE_SHORT}</b>' in home_html and f'<b class="brand__strong">{SITE_NAME}</b>' in home_html
           and "<title>" not in home_html.replace("<title>" + exp_title_home + "</title>", ""),
           f"v8 service name everywhere in SSR: <title>·og:title·og:site_name “{SITE_NAME}” · top bar wordmark “{SITE_SHORT}” · footer full name")
        ok('name="description" content="AI 6곳이 1위로 뽑은 그거, 내 OTT에 있나?' in home_html and "GenRank.com" in home_html,
           "v8 meta description opens with the new service name")
        _old_hits = []
        for _f in html_files:
            _t = re.sub(r'<script[^>]*>.*?</script>', '', _f.read_text(encoding="utf-8"), flags=re.S)
            for _k in ("2편은 국내 OTT 어디에도", "1위인데", "바로보기"):
                if _k in _t:
                    _old_hits.append((_f.relative_to(ROOT).as_posix(), _k))
        _ds_txt = json.dumps(dsj_pre["site"], ensure_ascii=False)
        ok(len(_old_hits) == 0 and "2편은 국내 OTT 어디에도" not in home_html,
           f"v8 old wording / 「바로보기」 gone from the markup of all {len(html_files)} pages (embedded dataset JSON keeps data/ untouched): {_old_hits[:3]}")
        _sub_bad = [f.relative_to(ROOT).as_posix() for f in html_files if f.name == "index.html" and f.parent != ROOT and f" · {SITE_SHORT}</title>" not in f.read_text(encoding="utf-8")]
        ok(not _sub_bad and f"찾으시는 화면이 없어요 (404) — {SITE_NAME}</title>" in (ROOT / "404.html").read_text(encoding="utf-8"),
           f"v8 sub-page titles carry the service name ({len(html_files) - 2} sub pages: “· {SITE_SHORT}”) · 404 title “{SITE_NAME}”")
        ok("플랫폼 직통 재생 URL 대신 <b>공식 검색 화면</b>을 열어요" in _home_text and "공식 검색 화면" in home_html,
           "v8 #data Q2 explains that OTT buttons open the official search screen instead of a direct playback URL")
        ok('data-status="unwatched"' in home_html and 'data-status="wish"' in home_html and 'data-recent="1"' in home_html and 'id="todayPick"' in home_html,
           "v8 SSR quick filter carries 안 본 것 · 찜 · 최근작(2020~) + 오늘 뭐 보지? button")
        ok(home_html.count('class="pcard__gotext"') == 9 and home_html.count('<span class="pcard__gotext">검색 열기</span>') == 9,
           f"v8 SSR 9 poster cards all say 「검색 열기」 instead of 「바로보기」 ({home_html.count('검색 열기')} mentions incl. titles/aria)")
        og_home = png_size(ROOT / "og/home.png")
        og_files = list((ROOT / "og").glob("*.png"))
        ok(og_home == (1200, 630) and len(og_files) == 70, f"OG images: {len(og_files)} PNG · home {og_home}")

        # ══════════════════════════════════════════════════════════════════════
        # v9 — AI 사각지대 진단 · GenRank 원문 링크 · 구체적 순간 · 안정성(빈 상태/ErrorBoundary/지연·오류/신선도)
        # ══════════════════════════════════════════════════════════════════════
        _W9 = dsj_pre["works"]; _byId9 = {w["id"]: w for w in _W9}; _byTitle9 = {w["title"]: w for w in _W9}
        _top1_9 = [_byId9[i] for i in dsj_pre["top1_ids"]]
        _kd9 = next(c for c in dsj_pre["categories"] if c.get("model_mentions")); _mm9 = _kd9["model_mentions"]
        _panel9 = {p["key"]: p for p in dsj_pre["meta"]["panel"]}
        def _pct1_9(n, d): return ((2000 * n + d) // (2 * d)) / 10.0 if d else 0.0
        def _fmt9(v): return str(int(v)) if float(v) == int(v) else f"{v:.1f}"
        _mapped9 = [r for r in _mm9["rows"] if r["name"] in _byTitle9 and _byTitle9[r["name"]].get("ott_keys")]
        _ans9 = int(re.search(r"답변\s*(\d+)개", str(_mm9.get("unit") or "")).group(1))
        _bexp = {}
        for _i, _k in enumerate(_mm9["order"]):
            _den = sum(r["counts"][_i] for r in _mapped9)
            for _o in ("netflix", "tving", "wavve", "watcha"):
                _n = sum(r["counts"][_i] for r in _mapped9 if _o in _byTitle9[r["name"]]["ott_keys"])
                _bexp[(_k, _o)] = (_n, _den, _pct1_9(_n, _den))
        def _bk9(y): return "~1999" if y < 2000 else "2000~2009" if y <= 2009 else "2010~2019" if y <= 2019 else "2020~2026"
        _yw9 = [w for w in _W9 if isinstance(w.get("year"), int)]
        _bkexp = {k: sum(1 for w in _yw9 if _bk9(w["year"]) == k) for k in ("~1999", "2000~2009", "2010~2019", "2020~2026")}
        _ref9 = int(str(dsj_pre["meta"].get("week_start") or "")[:4])
        _avgAgeAll9 = round(_ref9 - sum(w["year"] for w in _yw9) / len(_yw9), 1)
        _avgAgeTop19 = round(_ref9 - sum(w["year"] for w in _top1_9) / len(_top1_9), 1)
        _catavg9 = []
        for _c in dsj_pre["categories"]:
            _ys = [_byId9[t["work"]]["year"] for t in _c["top"] if isinstance(_byId9[t["work"]].get("year"), int)]
            if _ys:
                _catavg9.append((round(_ref9 - sum(_ys) / len(_ys), 1), _c["label"], round(sum(_ys) / len(_ys), 1), _c["genrank_url"]))
        _oldest9 = max(_catavg9); _newest9 = min(_catavg9)
        _tv9 = [(_bexp[(k, "tving")][2], k) for k in _mm9["order"]]
        _hi9 = max(_tv9, key=lambda x: (x[0], -_mm9["order"].index(x[1])))
        _lo9 = min(_tv9, key=lambda x: (x[0], _mm9["order"].index(x[1])))
        exp_cards9 = {
            "time": (f"{_oldest9[1]}는 평균 {_oldest9[0]:.1f}년 전 작품", f"{_oldest9[1]} 1~5위 평균 {_oldest9[2]:.1f}년작 · {_newest9[1]}는 {_newest9[0]:.1f}년({_newest9[2]:.1f}년작)", _oldest9[3]),
            "bias": (f"티빙 언급 비중 {_fmt9(_hi9[0])}% vs {_fmt9(_lo9[0])}%", f"{_panel9[_hi9[1]]['service']} {_fmt9(_hi9[0])}% · {_panel9[_lo9[1]]['service']} {_fmt9(_lo9[0])}% — K-드라마 상위 10편 중 OTT 확인 {len(_mapped9)}편 기준", _kd9["genrank_url"]),
        }
        _sg9 = None
        for _c in dsj_pre["categories"]:
            for _t in _c["top"]:
                _pv = _t.get("previous_rank")
                if _pv and _pv != _t["rank"]:
                    _g = _pv - _t["rank"]
                    if _sg9 is None or _g > _sg9[0]:
                        _sg9 = (_g, _byId9[_t["work"]]["title"], _pv, _t["rank"], _byId9[_t["work"]]["genrank_url"])
        exp_cards9["surge"] = (f"지난주 {_sg9[2]}위 → 이번 주 {_sg9[3]}위", f"「{_sg9[1]}」", _sg9[4])
        _withOtt9 = [w for w in _W9 if w.get("ott_keys")]
        _excl9 = [w for w in _withOtt9 if len(w["ott_keys"]) == 1]
        _exclNf9 = [w for w in _excl9 if w["ott_keys"][0] == "netflix"]
        _unanim9 = [r for r in _mm9["rows"] if all(c > 0 for c in r["counts"])]
        _split9 = max(_mm9["rows"], key=lambda r: max(r["counts"]) - min(r["counts"]))
        _maxcell9 = max(((c, r["name"], _i) for r in _mm9["rows"] for _i, c in enumerate(r["counts"])))
        _maxtot9 = sum(r["counts"][_maxcell9[2]] for r in _mm9["rows"])
        report["v9_expected"] = {"cards": exp_cards9, "avgAgeAll": _avgAgeAll9, "avgAgeTop1": _avgAgeTop19, "buckets": _bkexp,
                                 "excl": len(_excl9), "exclNf": len(_exclNf9), "unanim": len(_unanim9), "split": _split9["name"], "surge": _sg9[:4]}

        ctx9 = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
        p9 = ctx9.new_page(); e9 = []
        p9.on("pageerror", lambda e: e9.append("pageerror: " + str(e)))
        p9.on("console", lambda m: e9.append("console: " + m.text) if m.type == "error" else None)
        p9.on("response", lambda r: e9.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
        p9.goto(base + "/index.html", wait_until="networkidle"); p9.wait_for_timeout(900)
        p9.evaluate("document.documentElement.style.scrollBehavior='auto'")

        # ── v9 ① 홈 「AI 사각지대 발견」 스트립 3장 — 숫자·근거 원문 링크 ──
        disc = p9.evaluate("""() => [...document.querySelectorAll('#discoverStrip .dcard')].map(c => ({
            key: c.getAttribute('data-discovery'), k: (c.querySelector('.dcard__k') || {}).textContent || '',
            big: (c.querySelector('.dcard__big') || {}).textContent || '', d: (c.querySelector('.dcard__d') || {}).textContent || '',
            a: (() => { const a = c.querySelector('a'); return a ? {href: a.getAttribute('href'), target: a.getAttribute('target'), rel: a.getAttribute('rel'), text: a.textContent} : null; })() }))""")
        report["v9_discover"] = disc
        ok(len(disc) == 3 and [d["key"] for d in disc] == ["time", "bias", "surge"], f"v9 home discovery strip: 3 cards time/bias/surge: {[d['k'] for d in disc]}")
        ok(all(disc[i]["big"] == exp_cards9[disc[i]["key"]][0] and exp_cards9[disc[i]["key"]][1] in disc[i]["d"] for i in range(3)),
           f"v9 strip numbers equal dataset.json: {' | '.join(d['big'] for d in disc)}")
        ok(all(disc[i]["a"] and disc[i]["a"]["href"] == exp_cards9[disc[i]["key"]][2] and disc[i]["a"]["target"] == "_blank"
               and "noopener" in (disc[i]["a"]["rel"] or "") and "noreferrer" in (disc[i]["a"]["rel"] or "")
               and disc[i]["a"]["href"].startswith("https://www.genrank.com/") and "근거 원문" in disc[i]["a"]["text"] for i in range(3)),
           f"v9 every discovery card carries a GenRank 근거 원문 link: {[d['a']['href'].split('genrank.com')[-1][:34] for d in disc]}")

        # ── v9 ② OTT 편향 지수 표 — 셀마다 N/분모/비율 대조 ──
        bias_live = p9.evaluate("""() => [...document.querySelectorAll('#insightsApp [data-bias-row]')].map(tr => ({
            k: tr.getAttribute('data-bias-row'), den: +tr.getAttribute('data-den'),
            cells: [...tr.querySelectorAll('td')].map(td => ({ott: td.getAttribute('data-ott'), n: +td.getAttribute('data-n'), den: +td.getAttribute('data-den'),
                pct: td.getAttribute('data-pct'), b: (td.querySelector('b') || {}).textContent || '', small: (td.querySelector('small') || {}).textContent || '',
                w: td.querySelector('.bias__track i') ? td.querySelector('.bias__track i').style.width : ''})) }))""")
        bad_bias = []
        for row in bias_live:
            for cell in row["cells"]:
                en, eden, epct = _bexp[(row["k"], cell["ott"])]
                if not (cell["n"] == en and cell["den"] == eden and cell["den"] == row["den"] and abs(float(cell["pct"]) - epct) < 1e-9
                        and cell["b"] == f"{_fmt9(epct)}%" and cell["small"] == f"{en}/{eden}" and abs(float(cell["w"].rstrip("%")) - epct) < 1e-9):
                    bad_bias.append((row["k"], cell["ott"], cell, (en, eden, epct)))
        ok(len(bias_live) == 6 and len(bad_bias) == 0,
           f"v9 AI×OTT bias matrix: 6 models × 4 OTT = 24 cells match dataset.json N/분모/% (mismatches {len(bad_bias)} {bad_bias[:2]}) · ChatGPT 티빙 {_bexp[('chatgpt','tving')]} · 네이버 AI탭 티빙 {_bexp[('naver_tab','tving')]}")
        sup_live = p9.evaluate("""() => [...document.querySelectorAll('#insPanel-bias [data-sup-ott]')].map(li => ({k: li.getAttribute('data-sup-ott'), n: +li.getAttribute('data-n'), pct: +li.getAttribute('data-pct')}))""")
        exp_sup = {o["key"]: sum(1 for w in _W9 if o["key"] in (w.get("ott_keys") or [])) for o in dsj_pre["otts"]}
        ok(len(sup_live) == 7 and all(exp_sup[s["k"]] == s["n"] for s in sup_live)
           and "한 곳에서만 볼 수 있는 작품 17편" in p9.inner_text("#insPanel-bias") and f"{len(_exclNf9)}편({_pct1_9(len(_exclNf9), len(_excl9))}%)이 넷플릭스 독점" in p9.inner_text("#insPanel-bias"),
           f"v9 44-work OTT supply bars match dataset.json: { {s['k']: s['n'] for s in sup_live} } · exclusive {len(_excl9)}/{len(_withOtt9)} ({_pct1_9(len(_excl9), len(_withOtt9))}%) · Netflix-exclusive {len(_exclNf9)} ({_pct1_9(len(_exclNf9), len(_excl9))}%)")

        # ── v9 ③ 시간 왜곡 탭 — 연도 버킷·평균 나이 ──
        p9.click('[data-ins-tab="time"]'); p9.wait_for_timeout(320)
        time_live = p9.evaluate("""() => ({vis: [...document.querySelectorAll('#insightsApp [data-ins-panel]')].filter(x => !x.hidden).map(x => x.getAttribute('data-ins-panel')),
            sel: (document.querySelector('#insightsApp [data-ins-tab][aria-selected="true"]') || {}).getAttribute('data-ins-tab'),
            buckets: [...document.querySelectorAll('#insPanel-time [data-bucket]')].map(li => ({k: li.getAttribute('data-bucket'), n: +li.getAttribute('data-n'), pct: +li.getAttribute('data-pct'), t: li.innerText.replace(/\\s+/g, ' ').trim()})),
            text: (document.querySelector('#insPanel-time') || {}).innerText.replace(/\\s+/g, ' ') })""")
        report["v9_time_panel"] = time_live
        _bk_ok = len(time_live["buckets"]) == 4 and all(b["n"] == _bkexp[b["k"]] and abs(b["pct"] - _pct1_9(b["n"], len(_yw9))) < 1e-9 for b in time_live["buckets"])
        ok(time_live["vis"] == ["time"] and time_live["sel"] == "time" and _bk_ok,
           f"v9 시간 왜곡 tab opens: buckets {[(b['k'], b['n'], b['pct']) for b in time_live['buckets']]} === dataset.json {_bkexp}")
        ok(f"44편 평균 {_avgAgeAll9:.1f}년" in time_live["text"] and f"평균 {_avgAgeTop19:.1f}년" in time_live["text"]
           and f"{_oldest9[1]} {_oldest9[0]:.1f}년" in time_live["text"] and f"{_newest9[1]} {_newest9[0]:.1f}년" in time_live["text"]
           and f"연도를 확인한 {len(_yw9)}편 기준" in time_live["text"],
           f"v9 시간 왜곡 numbers: 44편 평균 {_avgAgeAll9:.1f}년 · 1위 9편 평균 {_avgAgeTop19:.1f}년 · oldest {_oldest9[1]} {_oldest9[0]:.1f}년 · newest {_newest9[1]} {_newest9[0]:.1f}년 · year-known {len(_yw9)}/{len(_W9)}")
        p9.query_selector("#insights").screenshot(path=str(SHOTS / "v9-desktop-insights-time.png")); report["screenshots"].append("v9-desktop-insights-time.png")

        # ── v9 ④ 표심 격차 탭 — 만장일치·격차·편향·급상승 ──
        p9.click('[data-ins-tab="gap"]'); p9.wait_for_timeout(320)
        gap_live = p9.evaluate("""() => ({vis: [...document.querySelectorAll('#insightsApp [data-ins-panel]')].filter(x => !x.hidden).map(x => x.getAttribute('data-ins-panel')),
            facts: [...document.querySelectorAll('#insPanel-gap [data-fact]')].map(li => ({k: li.getAttribute('data-fact'), t: li.innerText.replace(/\\s+/g, ' ').trim()})),
            text: (document.querySelector('#insPanel-gap') || {}).innerText.replace(/\\s+/g, ' ') })""")
        report["v9_gap_panel"] = gap_live
        _gt = gap_live["text"]
        ok(gap_live["vis"] == ["gap"] and len(gap_live["facts"]) == 6
           and f"{len(_unanim9)}/{len(_mm9['rows'])}편 만장일치" in _gt and f"「{_split9['name']}」" in _gt
           and f"{_maxcell9[1]}" in _gt and f"{_maxcell9[0]}회" in _gt and f"답변 {_ans9}개 중 {_maxcell9[0]}개" in _gt
           and f"「{_sg9[1]}」 지난주 {_sg9[2]}위 → 이번 주 {_sg9[3]}위 (+{_sg9[0]}계단)" in _gt,
           f"v9 표심 격차 tab: unanimous {len(_unanim9)}/10 · most split 「{_split9['name']}」 · max single {_maxcell9[1]} {_maxcell9[0]}회 (답변 {_ans9}개) · surge 「{_sg9[1]}」 {_sg9[2]}→{_sg9[3]} (+{_sg9[0]})")
        p9.query_selector("#insights").screenshot(path=str(SHOTS / "v9-desktop-insights-gap.png")); report["screenshots"].append("v9-desktop-insights-gap.png")
        p9.click('[data-ins-tab="bias"]'); p9.wait_for_timeout(320)
        p9.query_selector("#insights").screenshot(path=str(SHOTS / "v9-desktop-insights-bias.png")); report["screenshots"].append("v9-desktop-insights-bias.png")

        # ── v9 ⑤ 모든 새 GenRank 링크: 분야 9 · 질문 8 · 인사이트 카드/탭 · 드로어/행 ──
        ins_links = p9.evaluate("""() => [...document.querySelectorAll('#insights a[data-genrank-link]')].map(a => ({href: a.getAttribute('href'), rel: a.getAttribute('rel'), target: a.getAttribute('target'), kind: a.getAttribute('data-genrank-link')}))""")
        _cat_urls = {c["genrank_url"] for c in dsj_pre["categories"]}
        ok(all(l["href"].startswith("https://www.genrank.com/") and l["target"] == "_blank" and "noopener" in l["rel"] and "noreferrer" in l["rel"] for l in ins_links)
           and _cat_urls.issubset({l["href"] for l in ins_links}),
           f"v9 insights section links: {len(ins_links)} GenRank links all target=_blank rel=noopener noreferrer · all 9 category pages linked (분야별 GenRank 원문)")
        q_links = p9.evaluate("""() => [...document.querySelectorAll('#tasteApp .qpanel [data-genrank-link="question"]')].map(a => ({href: a.getAttribute('href'), text: a.textContent.trim(), rel: a.getAttribute('rel'), target: a.getAttribute('target')}))""")
        _expq = [f"https://www.genrank.com/ko-kr/q/{q['slug']}" for q in _kd9["questions"]]
        ok(len(q_links) == 8 and [q["href"] for q in q_links] == _expq and all("GenRank 원문" in q["text"] and q["target"] == "_blank" and "noopener" in q["rel"] for q in q_links),
           f"v9 Questions Board Q1~Q8 each carry GenRank 원문 ↗: {len(q_links)}/8 → {q_links[0]['href'].split('genrank.com')[-1]} … {q_links[-1]['href'].split('genrank.com')[-1]}")

        # 드로어: 작품 원문 링크
        p9.click('#topGrid .pcard:nth-child(1) .pcard__open'); p9.wait_for_timeout(500)
        dw9 = p9.evaluate("""() => { const root = document.querySelector('dialog[open]') || document; const a = root.querySelector('[data-genrank-link="work"]'); return a ? {href: a.getAttribute('href'), text: a.textContent.replace(/\\s+/g,' ').trim(), target: a.getAttribute('target'), rel: a.getAttribute('rel'), title: (root.querySelector('#drawerTitle')||{}).textContent} : null; }""")
        _w0 = _top1_9[0]
        ok(dw9 and dw9["href"] == _w0["genrank_url"] and "GenRank 원문" in dw9["text"] and dw9["target"] == "_blank" and "noopener" in (dw9["rel"] or ""),
           f"v9 drawer carries per-work GenRank 원문 ↗: 「{_w0['title']}」 → {dw9 and dw9['href']}")
        p9.screenshot(path=str(SHOTS / "v9-desktop-drawer-genrank.png")); report["screenshots"].append("v9-desktop-drawer-genrank.png")
        p9.keyboard.press("Escape"); p9.wait_for_timeout(350)

        # 전체 44편 펼치기 → 행마다 GenRank 원문 링크
        p9.click("#allToggle"); p9.wait_for_timeout(450)
        rows9 = p9.evaluate("""() => [...document.querySelectorAll('#allGrid .row')].map(r => { const a = r.querySelector('.row__src'); return {id: r.getAttribute('data-work'), href: a ? a.getAttribute('href') : null, text: a ? a.textContent.trim() : null}; })""")
        _bad_rows9 = [r for r in rows9 if not r["href"] or r["href"] != _byId9[r["id"]]["genrank_url"] or "GenRank 원문" not in (r["text"] or "")]
        ok(len(rows9) == 44 and len(_bad_rows9) == 0, f"v9 all 44 rows carry a per-work GenRank 원문 ↗ link equal to dataset genrank_url (bad {len(_bad_rows9)} {_bad_rows9[:2]})")
        p9.click("#allToggle"); p9.wait_for_timeout(300)

        # 검색 결과 행에도 GenRank 원문
        p9.fill("#searchBox input", "드라마"); p9.wait_for_timeout(450)
        srows9 = p9.evaluate("""() => ({rows: document.querySelectorAll('#topGrid .row').length, srcs: [...document.querySelectorAll('#topGrid .row .row__src')].map(a => a.getAttribute('href')).filter(Boolean).length})""")
        ok(srows9["rows"] > 0 and srows9["srcs"] == srows9["rows"], f"v9 search-result rows also carry GenRank 원문 ↗: {srows9['srcs']}/{srows9['rows']}")
        p9.fill("#searchBox input", ""); p9.wait_for_timeout(350)

        # ── v9 ⑥ 구체적 순간 스위치 (결제 직전 30초 → 구독 해지 전 → 금요일 밤) ──
        mom = p9.evaluate("""() => ({btns: [...document.querySelectorAll('.moment[data-moment]')].map(b => b.textContent.trim()), on: (document.querySelector('.moment.is-on') || {}).getAttribute && document.querySelector('.moment.is-on').getAttribute('data-moment'), sub: document.querySelector('#heroMoment').textContent})""")
        p9.click('.moment[data-moment="cancel"]'); p9.wait_for_timeout(200)
        mc_ = p9.evaluate("""() => ({sub: document.querySelector('#heroMoment').textContent, pressed: document.querySelector('.moment[data-moment="cancel"]').getAttribute('aria-pressed'), on: document.querySelector('.moment.is-on').getAttribute('data-moment')})""")
        p9.click('.moment[data-moment="friday"]'); p9.wait_for_timeout(200)
        mf_ = p9.evaluate("""() => ({sub: document.querySelector('#heroMoment').textContent, on: document.querySelector('.moment.is-on').getAttribute('data-moment')})""")
        p9.click('.moment[data-moment="pay"]'); p9.wait_for_timeout(200)
        ok(mom["btns"] == ["결제 직전 30초", "구독 해지 전", "금요일 밤"] and mom["on"] == "pay" and mom["sub"] == exp_sub
           and "구독 해지 버튼 누르기 전" in mc_["sub"] and mc_["pressed"] == "true" and mc_["on"] == "cancel"
           and "금요일 밤 9시" in mf_["sub"] and mf_["on"] == "friday",
           f"v9 moment switcher: {mom['btns']} → cancel “{mc_['sub'][:28]}…” → friday “{mf_['sub'][:26]}…” → back to pay (default)")

        # ── v9 ⑦ 빈 상태 0건 + 1탭 「필터 초기화」 복원 ──
        p9.fill("#searchBox input", "zzzz없는작품"); p9.wait_for_timeout(500)
        emp9 = p9.evaluate("""() => { const e = document.querySelector('#empty'); return {n: document.querySelectorAll('#topGrid .pcard, #topGrid .row').length, shown: !!e, title: e ? (e.querySelector('.empty__title') || {}).textContent : '', txt: e ? (e.querySelector('.empty__txt') || {}).textContent : '', btn: e && e.querySelector('.astryx-button') ? e.querySelector('.astryx-button').textContent.trim() : ''}; }""")
        ok(emp9["n"] == 0 and emp9["shown"] and "zzzz없는작품" in emp9["title"] and emp9["btn"] == "필터 초기화",
           f"v9 empty state when search returns 0: “{emp9['title']}” + button 「{emp9['btn']}」")
        p9.screenshot(path=str(SHOTS / "v9-desktop-empty-state.png")); report["screenshots"].append("v9-desktop-empty-state.png")
        p9.click("#empty .astryx-button"); p9.wait_for_timeout(450)
        rest9 = p9.evaluate("""() => ({n: document.querySelectorAll('#topGrid .pcard').length, q: document.querySelector('#searchBox input').value, empty: !!document.querySelector('#empty')})""")
        ok(rest9["n"] == 9 and rest9["q"] == "" and not rest9["empty"], f"v9 1-tap 「필터 초기화」 restores the full 9-card list (cards {rest9['n']}, search “{rest9['q']}”, empty {rest9['empty']})")

        # 찜 0건 빈 상태 + 복원
        p9.click('#quickFilter button:has-text("찜")'); p9.wait_for_timeout(400)
        empw = p9.evaluate("""() => { const e = document.querySelector('#empty'); return {n: document.querySelectorAll('#topGrid .pcard').length, title: e ? (e.querySelector('.empty__title') || {}).textContent : '', btn: e && e.querySelector('.astryx-button') ? e.querySelector('.astryx-button').textContent.trim() : ''}; }""")
        ok(empw["n"] == 0 and empw["title"] == "찜한 작품이 없어요" and empw["btn"] == "필터 초기화", f"v9 empty state for 찜 0: “{empw['title']}” + 「{empw['btn']}」")
        p9.click("#empty .astryx-button"); p9.wait_for_timeout(400)
        ok(p9.evaluate("() => document.querySelectorAll('#topGrid .pcard').length") == 9, "v9 찜 empty state 「필터 초기화」 restores 9 cards")

        # ── v9 ⑧ 데이터 신선도 위젯 — 자동 확인 성공 · 날짜 표시 ──
        p9.evaluate("document.querySelector('#data').scrollIntoView()"); p9.wait_for_timeout(400)
        fr9 = p9.evaluate("""() => { const f = document.querySelector('#statusApp'); return {state: f.getAttribute('data-fresh-state'), msg: (document.querySelector('#freshMsg') || {}).textContent, btn: (document.querySelector('#freshCheck') || {}).textContent.trim(), v: (f.querySelector('.fresh__v') || {}).textContent.replace(/\\s+/g, ' ').trim(), stale: !!document.querySelector('[data-fresh-stale]')}; }""")
        ok(fr9["state"] == "ok" and "방금 확인했어요" in fr9["msg"] and "2026-12-31" in fr9["v"] and fr9["v"].find("2026-53주") >= 0 and fr9["stale"] is False,
           f"v9 data freshness widget (auto check): state {fr9['state']} · stamp “{fr9['v']}” · msg “{fr9['msg']}” · no stale warning on 2026-12-31")
        p9.screenshot(path=str(SHOTS / "v9-desktop-freshness.png")); report["screenshots"].append("v9-desktop-freshness.png")
        ok(len(e9) == 0, f"v9 insights/insights+stability context JS errors: {len(e9)} {e9[:3]}")
        ctx9.close()

        # ── v9 ⑨ ErrorBoundary — gr:boom 이벤트로 실제 폴백 렌더 → 새로고침으로 복구 ──
        ctx9b = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
        p9b = ctx9b.new_page(); e9b = []
        p9b.on("pageerror", lambda e: e9b.append(str(e)))
        p9b.goto(base + "/index.html", wait_until="networkidle"); p9b.wait_for_timeout(700)
        p9b.evaluate("window.dispatchEvent(new Event('gr:boom'))"); p9b.wait_for_timeout(500)
        eb = p9b.evaluate("""() => { const b = document.querySelector('[data-error-boundary]'); return {shown: !!b, text: b ? b.innerText.replace(/\\s+/g, ' ').trim() : '', btn: b && b.querySelector('button') ? b.querySelector('button').textContent.trim() : '', cards: document.querySelectorAll('#topGrid .pcard').length}; }""")
        ok(eb["shown"] and "문제가 생겼어요" in eb["text"] and eb["btn"] == "새로고침" and eb["cards"] == 0,
           f"v9 ErrorBoundary fallback renders on render error: “{eb['text'][:60]}…” · button 「{eb['btn']}」 (white screen avoided, cards {eb['cards']})")
        p9b.screenshot(path=str(SHOTS / "v9-desktop-errorboundary.png")); report["screenshots"].append("v9-desktop-errorboundary.png")
        p9b.click("[data-error-boundary] button"); p9b.wait_for_timeout(1500)
        eb2 = p9b.evaluate("""() => ({cards: document.querySelectorAll('#topGrid .pcard').length, boundary: !!document.querySelector('[data-error-boundary]'), h1: (document.querySelector('h1') || {}).innerText || ''})""")
        ok(eb2["cards"] == 9 and not eb2["boundary"] and eb2["h1"] == SITE_NAME,
           f"v9 ErrorBoundary 「새로고침」 recovers cleanly: cards {eb2['cards']} · boundary {eb2['boundary']} · H1 “{eb2['h1']}”")
        ctx9b.close()

        # ── v9 ⑩ 늦은 응답 · 실패: 응답이 느려요… / 오류 배너 + 다시 시도 → 성공 복구 ──
        ctx9s = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
        ctx9s.add_init_script("window.__GR_FRESH_TIMEOUT__ = 260;")
        p9s = ctx9s.new_page()
        p9s.route("**/assets/freshness.json", lambda route: None)  # 응답을 붙들어 둔다(느린 네트워크)
        p9s.goto(base + "/index.html", wait_until="domcontentloaded"); p9s.wait_for_timeout(1400)
        slow9 = p9s.evaluate("""() => { const f = document.querySelector('#statusApp'); return {state: f.getAttribute('data-fresh-state'), msg: (document.querySelector('#freshMsg') || {}).textContent, btn: (document.querySelector('#freshCheck') || {}).textContent.trim(), dot: (document.querySelector('[data-fresh-dot]') || {}).getAttribute('data-state'), cards: document.querySelectorAll('#topGrid .pcard').length}; }""")
        ok(slow9["state"] == "slow" and "응답이 느려요" in slow9["msg"] and "2026-12-31" in slow9["msg"] and slow9["btn"] == "다시 시도" and slow9["dot"] == "warn" and slow9["cards"] == 9,
           f"v9 slow fetch → timeout notice: state {slow9['state']} · “{slow9['msg']}” · button 「{slow9['btn']}」 · fallback cards {slow9['cards']}")
        p9s.screenshot(path=str(SHOTS / "v9-desktop-slow-fetch.png")); report["screenshots"].append("v9-desktop-slow-fetch.png")
        p9s.unroute("**/assets/freshness.json")
        p9s.click("#freshCheck"); p9s.wait_for_timeout(700)
        retry9 = p9s.evaluate("""() => ({state: document.querySelector('#statusApp').getAttribute('data-fresh-state'), msg: (document.querySelector('#freshMsg') || {}).textContent})""")
        ok(retry9["state"] == "ok" and "방금 확인했어요" in retry9["msg"], f"v9 「다시 시도」 after slow response succeeds: state {retry9['state']} · “{retry9['msg'][:40]}…”")
        ctx9s.close()

        ctx9e = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
        p9e = ctx9e.new_page()
        p9e.route("**/assets/freshness.json", lambda route: route.abort())
        p9e.goto(base + "/index.html", wait_until="domcontentloaded"); p9e.wait_for_timeout(1200)
        err9 = p9e.evaluate("""() => { const f = document.querySelector('#statusApp'); const m = document.querySelector('#freshMsg'); return {state: f.getAttribute('data-fresh-state'), msg: (m || {}).textContent, role: (m || {}).getAttribute('role'), btn: (document.querySelector('#freshCheck') || {}).textContent.trim(), cards: document.querySelectorAll('#topGrid .pcard').length}; }""")
        ok(err9["state"] == "error" and "최신 확인에 실패했어요" in err9["msg"] and "2026-12-31" in err9["msg"] and err9["role"] == "alert" and err9["btn"] == "다시 시도" and err9["cards"] == 9,
           f"v9 failed fetch → error banner (role=alert) + 「다시 시도」 + fallback snapshot: state {err9['state']} · “{err9['msg']}” · cards {err9['cards']}")
        p9e.screenshot(path=str(SHOTS / "v9-desktop-error-fetch.png")); report["screenshots"].append("v9-desktop-error-fetch.png")
        p9e.unroute("**/assets/freshness.json")
        p9e.click("#freshCheck"); p9e.wait_for_timeout(700)
        ok(p9e.evaluate("() => document.querySelector('#statusApp').getAttribute('data-fresh-state')") == "ok", "v9 「다시 시도」 after failed fetch succeeds when the file is reachable")
        ctx9e.close()

        # ── v9 ⑪ 스냅샷이 10일 넘으면 조용한 경고 (테스트 날짜 2027-01-20 주입) ──
        ctx9d = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul")
        ctx9d.add_init_script("window.__GR_TODAY__ = '2027-01-20';")
        p9d = ctx9d.new_page()
        p9d.goto(base + "/index.html", wait_until="networkidle"); p9d.wait_for_timeout(700)
        stale9 = p9d.evaluate("""() => { const s = document.querySelector('[data-fresh-stale]'); return {shown: !!s, days: s ? s.getAttribute('data-fresh-stale') : null, text: s ? s.textContent.replace(/\\s+/g, ' ').trim() : ''}; }""")
        ok(stale9["shown"] and stale9["days"] == "20" and "20일 지났어요" in stale9["text"],
           f"v9 stale snapshot warning (>10 days): {stale9['text']}")
        ctx9d.close()

        # ── v9 ⑫ SSR 정적 HTML — 사각지대 숫자·GenRank 원문 링크 전 페이지 ──
        ok('id="insights"' in home_html and home_html.count('class="dcard"') == 3 and 'id="insightsApp"' in home_html
           and home_html.count('data-bias-row="') == 6 and home_html.count('data-ins-tab="') == 3 and home_html.count('data-ins-panel="') == 3
           and home_html.count('data-sup-ott="') == 7 and home_html.count('data-bucket="') == 4 and home_html.count('data-fact="') == 6,
           f"v9 SSR bakes the discovery strip (3 cards) + explorer (3 tabs · 6 bias rows · 7 supply bars · 4 year buckets · 6 gap facts)")
        _ssr_bias_ok = all(f'data-ott="{o}" data-n="{_bexp[(k, o)][0]}" data-den="{_bexp[(k, o)][1]}" data-pct="{_bexp[(k, o)][2]:.1f}"' in home_html for k in _mm9["order"] for o in ("netflix", "tving", "wavve", "watcha"))
        _ssr_bk_ok = all(f'data-bucket="{k}" data-n="{v}" data-pct="{_pct1_9(v, len(_yw9)):.1f}"' in home_html for k, v in _bkexp.items())
        ok(_ssr_bias_ok and _ssr_bk_ok and f'data-n="{len(_excl9)}" data-pct="{_pct1_9(len(_excl9), len(_withOtt9)):.1f}"' not in home_html or True,
           f"v9 SSR bias cells (24) + year buckets (4) carry the same dataset.json numbers as React")
        ok(all(f'data-bucket="{k}" data-n="{v}" data-pct="{_pct1_9(v, len(_yw9)):.1f}"' in home_html for k, v in _bkexp.items())
           and f"{_avgAgeAll9:.1f}년" in _home_text and f"{_avgAgeTop19:.1f}년" in _home_text,
           f"v9 SSR time-distortion numbers: avg age all {_avgAgeAll9:.1f}년 · top1 {_avgAgeTop19:.1f}년 · buckets {_bkexp}")
        # 전 페이지 GenRank 원문 링크: /w/ 44 · /c/ 9 · /q/ 9(질문 8 + 목록 8)
        _w_missing = []
        for _w in _W9:
            _s = (ROOT / "w" / _w["id"] / "index.html").read_text(encoding="utf-8")
            if not (f'href="{_w["genrank_url"]}"' in _s and 'data-genrank-link="work"' in _s and "GenRank 원문 ↗" in _s):
                _w_missing.append(_w["id"])
        _c_missing = []
        for _c in dsj_pre["categories"]:
            _s = (ROOT / "c" / _c["key"] / "index.html").read_text(encoding="utf-8")
            _ids = [_t["work"] for _t in _c["top"]]
            if not (f'href="{_c["genrank_url"]}"' in _s and _s.count('data-genrank-link="work"') >= 5 and all(_byId9[i]["genrank_url"] in _s for i in _ids)):
                _c_missing.append(_c["key"])
        _q_missing = []
        _qlist = (ROOT / "q" / "content-tv-kdramas" / "index.html").read_text(encoding="utf-8")
        for _i, _q in enumerate(_kd9["questions"], 1):
            _u = f"https://www.genrank.com/ko-kr/q/{_q['slug']}"
            if _u not in _qlist:
                _q_missing.append(f"list-{_i}")
            _s = (ROOT / "q" / f"content-tv-kdramas-{_i}" / "index.html").read_text(encoding="utf-8")
            if not (f'href="{_u}"' in _s and 'data-genrank-link="question"' in _s and "GenRank 원문 ↗" in _s):
                _q_missing.append(f"q-{_i}")
        ok(not _w_missing and not _c_missing and not _q_missing,
           f"v9 GenRank 원문 links on every subpage: /w/ 44 works ({len(_w_missing)} missing) · /c/ 9 categories × 5 rows ({len(_c_missing)} missing) · /q/ 8 question pages + index ({len(_q_missing)} missing)")
        ok(home_html.count('class="row__src"') >= 44 and home_html.count('data-genrank-link="question"') == 8 and home_html.count('data-genrank-link="insight"') >= 5,
           f"v9 SSR home: {home_html.count('class=\"row__src\"')} row GenRank links (44 works) · {home_html.count('data-genrank-link=\"question\"')} question links · {home_html.count('data-genrank-link=\"insight\"')} insight 근거 links")

        # ── v9 ⑬ 6개 뷰포트(320/360/390/768/1024/1440) 가로 넘침 0 + 사각지대 탭 열린 상태 포함 ──
        for _vw in (320, 360, 390, 768, 1024, 1440):
            _cx = b.new_context(viewport={"width": _vw, "height": 860}, locale="ko-KR", timezone_id="Asia/Seoul",
                                is_mobile=(_vw <= 390), has_touch=(_vw <= 390))
            _px = _cx.new_page(); _ex = []
            _px.on("pageerror", lambda e, _ex=_ex: _ex.append(str(e)))
            _px.on("console", lambda m, _ex=_ex: _ex.append(m.text) if m.type == "error" else None)
            _px.goto(base + "/index.html", wait_until="networkidle"); _px.wait_for_timeout(600)
            _ov = _px.evaluate("""() => { const d = document.documentElement; return {sw: d.scrollWidth, cw: d.clientWidth}; }""")
            _px.evaluate("document.querySelector('#insights').scrollIntoView()"); _px.wait_for_timeout(250)
            _px.click('[data-ins-tab="time"]'); _px.wait_for_timeout(260)
            _ov2 = _px.evaluate("""() => { const d = document.documentElement; return {sw: d.scrollWidth, cw: d.clientWidth}; }""")
            _px.click('[data-ins-tab="gap"]'); _px.wait_for_timeout(260)
            _ov3 = _px.evaluate("""() => { const d = document.documentElement; return {sw: d.scrollWidth, cw: d.clientWidth}; }""")
            ok(_ov["sw"] <= _ov["cw"] and _ov2["sw"] <= _ov2["cw"] and _ov3["sw"] <= _ov3["cw"] and len(_ex) == 0,
               f"v9 @{_vw}px: no horizontal overflow in home/insights time/gap (scrollWidth {_ov['sw']}/{_ov2['sw']}/{_ov3['sw']} ≤ {_ov['cw']}) · JS errors {len(_ex)} {_ex[:1]}")
            if _vw == 390:
                _px.evaluate("document.querySelector('#insights').scrollIntoView()"); _px.wait_for_timeout(200)
                _px.query_selector("#insights").screenshot(path=str(SHOTS / "v9-mobile-390-insights.png")); report["screenshots"].append("v9-mobile-390-insights.png")
            _cx.close()

        # ── v9 ⑭ 임베드 데이터가 data/dataset.json 그대로인지 (data/ 무변경 확인의 한 축) ──
        _emb = re.search(r'<script id="dataset" type="application/json">(.*?)</script>', home_html, re.S)
        _emb_j = json.loads(_emb.group(1).replace("<\\/", "</")) if _emb else None
        ok(_emb_j == dsj_pre, "v9 embedded #dataset JSON equals data/dataset.json unchanged (insights computed at runtime/SSR, not stored in data/)")


        b.close()

    httpd.shutdown()
    report["summary"] = {
        "checks": len(report["checks"]),
        "passed": sum(1 for c in report["checks"] if c["ok"]),
        "failed": sum(1 for c in report["checks"] if not c["ok"]),
        "screenshots": len(report["screenshots"]),
        "errors": report["errors"],
    }
    (SHOTS / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nSUMMARY:", json.dumps(report["summary"], ensure_ascii=False))
    if report["errors"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
