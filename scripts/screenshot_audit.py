#!/usr/bin/env python3
"""Responsive + JS error audit & screenshots — 《1위인데, 못 봅니다》 Art Direction v4 (시네마 매거진).

Runs a local HTTP server on contests/genrank-ott, opens the site in Playwright Chromium
(1440×900 · 1280×800 · 390×844), checks:
  · JS console / page errors 0, HTTP >= 400 responses 0, horizontal overflow 0 px
  · single container --wrap: 1180px — every section's content edges within 1px
  · full-bleed cinema hero: 9 TMDB backdrop stills stacked, hover/click film chapter indicator 01–09
    crossfades the still + caption (title · OTT verdict Badge), 72vh stage, first poster peeks in fold
  · transparent vector OTT marks (inline SVG, zero boxed icon PNGs) in the glass filter rail + captions
  · poster artwork protection: 0 logos/badges/ranks on the poster frame; 2-line caption (title first,
    meta + vector marks below); HoverCard on the free tag
  · live verdict number 8 / 9 → 넷플릭스 7 / 9 → 디즈니+ 0 / 9 → 구독 없음 1 / 9, legend Tooltip, Popover
  · Astryx components really mounted (Theme, ToggleButtonGroup/ToggleButton ×2 — OTT rail + film chapters,
    SegmentedControl, TextInput, Button, Badge, Drawer, BottomSheet, Toast, StatusDot, ProgressBar, Tooltip,
    HoverCard, Popover, Table, TabList/Tab, Collapsible) — all skinned through cinema.theme.js components
  · WCAG AA contrast (>= 4.5) for muted text roles on the #08090B canvas
  · heatmap sort/column/row interactions, question tabs, drawer/bottomsheet open/close, share PNG + toast
  · work detail page with full-bleed backdrop, category / ott / 404 pages
  · friendly UX copy (no developer jargon outside the collapsible data-source details), TMDB attribution on all pages
Saves screenshots into docs/screenshots/ + docs/screenshots/audit-report.json.
"""
import functools
import http.server
import json
import os
import pathlib
import re
import socketserver
import struct
import sys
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
    ['.nav .wrap'], ['.hero .wrap'], ['#list .wrap'], ['#addone .wrap'], ['#sharecard .wrap'],
    ['#taste .wrap'], ['#data .wrap'], ['.foot .wrap'], ['#topGrid'], ['#allGrid'],
    ['.marginal__board'], ['.heat'], ['#sharecard .share__in'], ['.qa']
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
  const bad = imgs.filter(i => !(i.complete && i.naturalWidth > 0)).map(i => ({src: i.currentSrc || i.src, complete: i.complete, nw: i.naturalWidth, cls: i.className}));
  return {total: imgs.length, bad, lazyHidden: imgs.filter(i => i.loading === 'lazy').length};
}"""

CHIPS_JS = """() => {
  const chips = [...document.querySelectorAll('#ottChips button')];
  const tops = chips.map(c => Math.round(c.getBoundingClientRect().top));
  const hs = chips.map(c => Math.round(c.getBoundingClientRect().height));
  const dock = document.querySelector('.dock');
  const cs = getComputedStyle(dock);
  const marks = [...document.querySelectorAll('#ottChips svg.ottmark')].filter(s => !(s.parentElement && s.parentElement.closest('[aria-hidden="true"]'))).map(s => [...s.classList].find(c => c.startsWith('ottmark--')));
  return {n: chips.length, minTop: Math.min(...tops), maxTop: Math.max(...tops), oneLine: Math.max(...tops) - Math.min(...tops) <= 1,
          height: hs[0] || 0,
          labels: chips.map(c => (c.getAttribute('aria-label') || c.textContent).trim()),
          marks: [...new Set(marks)], markCount: marks.length,
          imgLogos: document.querySelectorAll('#ottChips img').length,
          astryx: chips.filter(c => c.classList.contains('astryx-toggle-button') && c.getAttribute('aria-pressed') !== null).length,
          glass: {bg: cs.backgroundColor, blur: cs.backdropFilter || cs.webkitBackdropFilter || '', radius: cs.borderRadius}};
}"""

CONTRAST_JS = """() => {
  const lum = (c) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); };
  const parse = (s) => { const m = s.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(',').map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const bg = [8, 9, 11];
  const ratio = (fg, b) => { const a = lum(fg), c = lum(b); const hi = Math.max(a, c), lo = Math.min(a, c); return (hi + 0.05) / (lo + 0.05); };
  const sels = ['.hero__eyebrow', '.hero__sub', '.verdict__kicker', '.verdict__hint', '.verdict__line', '.verdict__legend',
    '.chapter__kicker', '.chapter__verdict', '.dock__hint', '.card__tags', '.card__yr', '.card__where', '.note', '.sec__lede',
    '.foot__meta', '.foot__fine', '.foot__tmdb', '.heat__col small', '.heat__lgu', '.qa__a', '.share__line', '.card__alt-meta'];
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
            for (let y = 0; y <= h; y += Math.max(300, Math.floor(innerHeight * 0.8))) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); }
            window.scrollTo(0, 0);
        }""")
        try:
            page.wait_for_function("() => [...document.images].every(i => i.complete)", timeout=15000)
        except Exception:
            pass
        page.wait_for_timeout(300)
        r = page.evaluate(IMG_JS)
        report["images"][name] = r
        ok(len(r["bad"]) == 0, f"all <img> loaded @{name}: {r['total']} images, broken {len(r['bad'])} {r['bad'][:3]}")
        return r

    def check_wrap(page, name):
        a = page.evaluate(WRAP_JS)
        report["align"][name] = a
        ok(a["spreadL"] <= 1 and a["spreadR"] <= 1 and abs(a["wrapW"] - 1180) <= 1,
           f"--wrap 1180 alignment @{name}: left {a['left']} · right {a['right']} · width {a['wrapW']} · spread L {a['spreadL']} / R {a['spreadR']} px (≤1)")
        return a

    def verdict_state(page):
        return page.evaluate("""() => ({
            scope: (document.querySelector('#verdictScope') || {}).textContent || '',
            big: (document.querySelector('#verdictBig') || {}).textContent || '',
            total: (document.querySelector('#verdictTotal') || {}).textContent || '',
            unit: (document.querySelector('#verdictUnit') || {}).textContent || '',
            line: (document.querySelector('#verdictLine') || {}).textContent || '',
            hint: (document.querySelector('#verdictHint') || {}).textContent || '',
            dockHint: (document.querySelector('#dockHint') || {}).textContent.replace(/\\s+/g, ' ').trim(),
            dockCta: !!document.querySelector('#dockHint.dock__hint--cta'),
            legend: [...document.querySelectorAll('.verdict__legend .lg b')].map(b => b.textContent),
            onCards: document.querySelectorAll('#topGrid .card--on').length,
            freeCards: document.querySelectorAll('#topGrid .card--free').length,
            offCards: document.querySelectorAll('#topGrid .card--off').length,
            sr: (document.querySelector('#srStatus') || {}).textContent || '',
        })""")

    def chapter_state(page):
        return page.evaluate("""() => {
            const sw = document.querySelector('#chapterSwitch');
            const btns = sw ? [...sw.querySelectorAll('button')] : [];
            const act = btns.findIndex(b => b.getAttribute('data-is-pressed') === 'true' || b.getAttribute('aria-pressed') === 'true');
            return {n: btns.length, astryx: btns.filter(b => b.classList.contains('astryx-toggle-button')).length,
                pressed: btns.map(b => b.getAttribute('aria-pressed')),
                active: act,
                nos: btns.map(b => (b.querySelector('.chap__no') || {}).textContent),
                caption: (document.querySelector('.chapter__title') || {}).textContent || '',
                kicker: ((document.querySelector('.chapter__kicker') || {}).textContent || '').replace(/\\s+/g, ' ').trim(),
                verdict: ((document.querySelector('.chapter__verdict') || {}).textContent || '').replace(/\\s+/g, ' ').trim(),
                badge: (document.querySelector('.chapter__verdict .astryx-badge') || {}).textContent || '',
                btn: !!document.querySelector('.chapter__acts .astryx-button'),
            };
        }""")

    def backdrop_state(page):
        return page.evaluate("""() => {
            const backs = [...document.querySelectorAll('.hero__backs .hero__back')];
            const st = document.querySelector('.hero__stage').getBoundingClientRect();
            const veil = getComputedStyle(document.querySelector('.hero__veil'));
            const last = backs[backs.length - 1].querySelector('img');
            return {n: backs.length,
                ok: backs.every(b => { const i = b.querySelector('img'); return i && i.complete && i.naturalWidth > 0; }),
                natural: backs.map(b => { const i = b.querySelector('img'); return i ? i.naturalWidth : 0; }),
                on: backs.map(b => b.classList.contains('is-on')),
                onIdx: backs.findIndex(b => b.classList.contains('is-on')),
                op: backs.map(b => +(getComputedStyle(b).opacity)),
                stageW: Math.round(st.width), stageH: Math.round(st.height), vw: innerWidth, vh: innerHeight,
                veilBg: veil.backgroundImage.slice(0, 60)};
        }""")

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
        check_page(page, "home-1440")
        check_wrap(page, "home-1440")
        shot(page, "01-desktop-1440-home.png")

        fonts = page.evaluate("""() => ({
            b: document.fonts.check('700 24px Pretendard'), r: document.fonts.check('400 16px Pretendard'),
            faces: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, ''))
        })""")
        report["fonts"] = fonts
        ok(fonts["b"] and fonts["r"] and set(fonts["faces"]) == {"Pretendard"}, f"single typeface loaded: Pretendard only ({fonts})")
        ff = page.evaluate("""() => ['h1', '.card__title', '#ottChips .astryx-toggle-button', '.verdict__line', '.sec__title', '.chapter__title']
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
        ok(tok["bg"] == "#08090B" and tok["bodyBg"] == "rgb(8, 9, 11)" and tok["wrap"] == "1180px"
           and tok["spacing4"] == "1rem" and tok["radiusElement"] == "8px" and tok["radiusContainer"] == "12px" and tok["radiusDataKey"] == "2px"
           and tok["sizeElemMd"] == "32px" and tok["focusW"] == "2px" and tok["focusOff"] == "3px" and tok["navH"] == "56px"
           and "clamp" in tok["heroSize"],
           f"Astryx genrank-cinema v4 tokens applied: {tok}")

        # ── 헤더/브랜드 (B2 유지) ──
        brand = page.evaluate("""() => {
            const b = document.querySelector('.nav .brand');
            const nav = document.querySelector('.nav');
            const mark = b ? b.querySelector('.brand__mark') : null;
            const cs = nav ? getComputedStyle(nav) : null;
            return b ? {
              mark: !!mark, vb: mark ? mark.getAttribute('viewBox') : '', frame: !!(mark && mark.querySelector('.brand__frame')), dot: !!(mark && mark.querySelector('.brand__dot')),
              strong: (b.querySelector('.brand__strong') || {}).textContent || '', rest: (b.querySelector('.brand__rest') || {}).textContent || '',
              num: !!b.querySelector('.brand__num'), comma: !!b.querySelector('.brand__comma'),
              navH: Math.round(nav.getBoundingClientRect().height), blur: cs ? cs.backdropFilter || cs.webkitBackdropFilter : '',
              wordBreak: getComputedStyle(document.body).wordBreak,
              touchIcon: (document.querySelector('link[rel="apple-touch-icon"]') || {}).href || '',
              favicon: (document.querySelector('link[rel="icon"]') || {}).getAttribute('href') || '',
            } : null;
        }""")
        report["brand"] = brand
        ok(brand and brand["mark"] and brand["vb"] == "0 0 32 32" and brand["frame"] and brand["dot"],
           f"brand mark kept (open viewfinder + dot): viewBox {brand and brand['vb']}")
        ok(brand["strong"] == "1위인데," and brand["rest"] == "못 봅니다" and brand["num"] and brand["comma"],
           f"wordmark optical lockup: “{brand['strong']}” + “{brand['rest']}” (num span {brand['num']}, comma tuck {brand['comma']})")
        ok(brand["navH"] == 56 and "blur(16px)" in brand["blur"].replace(" ", ""), f"nav 56px frosted glass: height {brand['navH']} · backdrop {brand['blur']}")
        ok(brand["wordBreak"] == "keep-all", f"global word-break: keep-all (computed “{brand['wordBreak']}”)")
        ok(brand["touchIcon"].endswith("assets/apple-touch-icon.png") and brand["favicon"] == "assets/favicon.svg",
           f"favicon + apple-touch-icon wired: {brand['favicon']} · {brand['touchIcon'].rsplit('/', 1)[-1]}")

        # ── 풀블리드 시네마 히어로 — 백드롭 스택 · 스크림 ──
        bd = backdrop_state(page)
        report["backdrop"] = bd
        ok(bd["n"] == 9 and bd["ok"] and all(n > 0 for n in bd["natural"]),
           f"full-bleed cinema hero: {bd['n']} TMDB backdrop stills mounted (natural widths {bd['natural'][:3]}…)")
        ok(bd["stageW"] == 1440 and 0.68 <= bd["stageH"] / bd["vh"] <= 0.84,
           f"hero stage is full viewport width: {bd['stageW']}px × {bd['stageH']}px = {bd['stageH'] / bd['vh']:.0%} of {bd['vh']}px viewport (72vh target)")
        ok(bd["onIdx"] == 0 and bd["op"][0] == 1 and bd["on"].count(True) == 1 and "gradient" in bd["veilBg"],
           f"first still active + multi-layer gradient scrim: on #{bd['onIdx']} · opacity {bd['op'][:3]} · veil “{bd['veilBg'][:34]}…”")

        # ── 필름 챕터 인디케이터 01–09 ──
        ch0 = chapter_state(page)
        report["chapter_default"] = ch0
        ok(ch0["n"] == 9 and ch0["astryx"] == 9 and ch0["active"] == 0 and ch0["nos"] == [f"{i:02d}" for i in range(1, 10)],
           f"film chapter indicator: {ch0['astryx']}/9 Astryx ToggleButtons · numbers {ch0['nos']} · active #{ch0['active']}")
        ok(ch0["caption"] == "갯마을 차차차" and ch0["kicker"].startswith("01 / 09") and "K-드라마 1위" in ch0["kicker"]
           and ch0["badge"] == "지금 볼 수 있어요" and "넷플릭스 · 티빙에서 볼 수 있어요" in ch0["verdict"] and ch0["btn"],
           f"chapter 01 caption: “{ch0['kicker']}” · “{ch0['caption']}” · Badge “{ch0['badge']}” · “{ch0['verdict']}”")
        ok(page.inner_text(".hero__h1") == "AI 6곳이 1위로 꼽은 9편" and "2026년 53주차" in page.inner_text(".hero__eyebrow") and "AI 6곳의 1위" in page.inner_text(".hero__eyebrow"),
           f"masthead: “{page.inner_text('.hero__eyebrow')}” / “{page.inner_text('.hero__h1')}”")

        # ── OTT 필터 레일 (Astryx ToggleButtonGroup · 투명 벡터 마크 · 글래스) ──
        chips1440 = page.evaluate(CHIPS_JS)
        report["chips_1440"] = chips1440
        ok(chips1440["oneLine"] and chips1440["n"] == 9 and chips1440["labels"][0] == "전체" and chips1440["labels"][-1] == "구독 없음",
           f"OTT filter rail one line @1440: {chips1440['n']} chips, top {chips1440['minTop']}–{chips1440['maxTop']} → {chips1440['labels']}")
        ok(chips1440["astryx"] == 9 and chips1440["height"] == 36 and len(chips1440["marks"]) == 7 and chips1440["markCount"] == 7,
           f"Astryx ToggleButton rail: {chips1440['astryx']}/9 · chip height {chips1440['height']}px · 7 vector marks {chips1440['marks']}")
        ok(chips1440["imgLogos"] == 0, f"zero boxed logo <img> in the rail: {chips1440['imgLogos']} img elements")
        ok("blur" in chips1440["glass"]["blur"].replace(" ", "") and chips1440["glass"]["bg"].startswith("rgba(") and "0.66" in chips1440["glass"]["bg"],
           f"ultra-slim floating glass rail: bg {chips1440['glass']['bg']} · blur “{chips1440['glass']['blur'][:30]}…” · radius {chips1440['glass']['radius']}")

        # ── 히어로 지오메트리: 첫 포스터 행이 폴드 안에 살짝 비친다 ──
        geom = page.evaluate("""() => {
            const r = (s) => { const e = document.querySelector(s); return e ? e.getBoundingClientRect().toJSON() : null; };
            const stage = r('.hero__stage'), dock = r('.dock'), hint = r('#dockHint'), grid = document.querySelector('#topGrid');
            const cards = [...grid.querySelectorAll('.card')];
            const f0 = grid.querySelector('.card__frame').getBoundingClientRect();
            return {stageBottom: Math.round(stage.bottom), dockTop: Math.round(dock.top), dockBottom: Math.round(dock.bottom),
                    gridTop: Math.round(grid.getBoundingClientRect().top),
                    cols: getComputedStyle(grid).gridTemplateColumns.split(' ').length, n: cards.length,
                    frameW: Math.round(f0.width), frameH: Math.round(f0.height), ratio: +(f0.width / f0.height).toFixed(3),
                    frameBottom: Math.round(f0.bottom), fold: innerHeight};
        }""")
        report["geom"] = geom
        ok(geom["n"] == 9 and geom["cols"] == 5 and abs(geom["ratio"] - 2 / 3) < 0.02,
           f"hero poster wall: 9 posters in {geom['cols']} cols · frame {geom['frameW']}×{geom['frameH']} (ratio {geom['ratio']})")
        ok(geom["dockTop"] >= geom["stageBottom"] - 40 and geom["dockTop"] < geom["gridTop"],
           f"glass rail floats under the stage and above the posters: stage bottom {geom['stageBottom']} · rail {geom['dockTop']}–{geom['dockBottom']} · grid top {geom['gridTop']}")
        ok(0 < geom["fold"] - geom["gridTop"] <= 320 and geom["frameBottom"] > geom["fold"],
           f"first poster row peeks inside the fold: grid top {geom['gridTop']}px → {geom['fold'] - geom['gridTop']}px of poster visible at {geom['fold']}px · frame bottom {geom['frameBottom']}px")

        # ── 히어로 판정 (기본) ──
        v0 = verdict_state(page)
        report["verdict_default"] = v0
        ok(v0["big"] == "8" and v0["total"] == "9" and v0["unit"] == "편 볼 수 있어요" and v0["scope"] == "국내 OTT 전체 기준",
           f"default verdict: {v0['big']} / {v0['total']} · {v0['unit']} · “{v0['scope']}”")
        ok(v0["line"] == "1편은 유튜브에서 무료로 볼 수 있어요" and v0["hint"].startswith("OTT를 고르면"),
           f"default verdict line/hint: “{v0['line']}” / “{v0['hint']}”")
        ok(v0["legend"] == ["8", "1", "0"], f"verdict legend counts: {v0['legend']}")
        ok(v0["dockCta"] and "내 OTT를 눌러 보세요" in v0["dockHint"] and "여러 곳을 함께" in v0["dockHint"],
           f"0.5s onboarding hint: “{v0['dockHint']}” (CTA state {v0['dockCta']})")
        ok(v0["onCards"] == 8 and v0["freeCards"] == 1 and v0["offCards"] == 0, f"default hero cards: on {v0['onCards']} · free {v0['freeCards']} · off {v0['offCards']}")

        # ── v3 흉물 0건: 9칸 흰 스트립 · 네모 박스 로고 · 평범 배경 ──
        humps = page.evaluate("""() => ({
            strip: document.querySelectorAll('#heroStrip, .strip, .strip__cell, .hsplit').length,
            imgLogos: document.querySelectorAll('img.ott-logo, img.chip__logo, img.mark, img[src*="assets/logos/"]').length,
            rectSvgLogos: [...document.querySelectorAll('svg.ottmark')].filter(s => { const cs = getComputedStyle(s); return cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent'; }).length,
            boxShadows: [...document.querySelectorAll('svg.ottmark')].filter(s => getComputedStyle(s).boxShadow !== 'none').length,
            svgMarks: document.querySelectorAll('svg.ottmark').length,
        })""")
        report["humps"] = humps
        ok(humps["strip"] == 0, f"v3 9-cell white strip / verdict split removed: {humps['strip']} leftovers")
        ok(humps["svgMarks"] >= 20 and humps["imgLogos"] == 0 and humps["rectSvgLogos"] == 0 and humps["boxShadows"] == 0,
           f"all OTT marks are transparent vector SVGs: {humps['svgMarks']} svg.ottmark · boxed imgs {humps['imgLogos']} · tinted boxes {humps['rectSvgLogos']} · shadow boxes {humps['boxShadows']}")

        # ── 포스터 아트웍 보호 + 2줄 캡션 위계 ──
        art = page.evaluate("""() => {
            const frames = [...document.querySelectorAll('#topGrid .card__frame')];
            const onArt = document.querySelectorAll('#topGrid .card__frame img.ott-logo, #topGrid .card__frame .card__logos, #topGrid .card__frame .card__badge, #topGrid .card__frame .card__rank, #topGrid .card__frame .mark, #topGrid .card__frame svg.ottmark').length;
            const capMarks = document.querySelectorAll('#topGrid .card__marks svg.ottmark.mark').length;
            const rows = document.querySelectorAll('#topGrid .card__meta-row').length;
            const titleFirst = [...document.querySelectorAll('#topGrid .card__meta')].every(m => m.firstElementChild && m.firstElementChild.classList.contains('card__title'));
            const pg = [...document.querySelectorAll('#topGrid .card')].find(c => c.getAttribute('data-work') === 'pinggyego');
            const freeEl = pg ? pg.querySelector('.card__free') : null;
            const freeInFrame = pg ? !!pg.querySelector('.card__frame .card__free, .card__frame .card__badge') : null;
            const tags0 = (document.querySelector('#topGrid .card__tags') || {}).textContent || '';
            return {frames: frames.length, onArt, capMarks, rows, titleFirst, free: freeEl ? freeEl.textContent.trim() : null,
                    freeYt: !!(freeEl && freeEl.querySelector('svg.card__free-yt')), freeInFrame, tags0,
                    hint: (document.querySelector('#topGrid .card__hint') || {}).textContent.trim()};
        }""")
        report["art"] = art
        ok(art["onArt"] == 0 and art["frames"] == 9, f"poster artwork protected: {art['onArt']} logos/badges/ranks on the 9 poster frames (must be 0)")
        ok(art["capMarks"] >= 12 and art["rows"] == 9 and art["titleFirst"], f"caption 2-line hierarchy: title first on all 9 cards · {art['capMarks']} vector marks in the meta row · tags e.g. “{art['tags0']}”")
        ok(art["free"] == "무료" and art["freeYt"] and not art["freeInFrame"], f"핑계고 무료 mark sits in the caption (YouTube vector mark + “{art['free']}”), not on the poster")
        ok(art["hint"].startswith("어디서 볼까?"), f"poster hover hint copy: “{art['hint']}”")

        # hover → hint visible (폴드 안에 살짝 보이는 첫 포스터 위로 마우스를 올려 — 스크롤 없이)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(150)
        hb = page.evaluate("() => { const r = document.querySelector('#topGrid .card__frame').getBoundingClientRect(); return {x: r.x + r.width / 2, y: innerHeight - 40}; }")
        page.mouse.move(hb["x"], hb["y"])
        page.wait_for_timeout(450)
        hv = page.evaluate("() => { const h = document.querySelector('#topGrid .card__hint'); return {op: getComputedStyle(h).opacity, pill: getComputedStyle(h.firstElementChild).backgroundColor}; }")
        ok(float(hv["op"]) == 1, f"hovering a poster reveals the micro hint: opacity {hv['op']} · pill {hv['pill']}")
        shot(page, "02-desktop-1440-hover-hint.png")
        page.mouse.move(1400, 10)
        page.wait_for_timeout(200)

        # ── 무료 태그 HoverCard ──
        page.hover('#topGrid .card[data-work="pinggyego"] .card__free')
        page.wait_for_timeout(700)
        hc = page.evaluate("""() => { const d = [...document.querySelectorAll('[role=dialog]')].find(e => (e.getAttribute('aria-label') || '').includes('무료로 보기')); return d ? {label: d.getAttribute('aria-label'), text: d.innerText.replace(/\\s+/g, ' ').slice(0, 160), cls: d.className.includes('astryx-hover-card')} : null; }""")
        hc_ok = bool(hc and hc["cls"] and "유튜브에서 무료로 볼 수 있어요" in hc["text"])
        ok(hc_ok, f"free-tag HoverCard preview: {hc and hc['text'][:110]}")
        shot(page, "26-desktop-1440-hovercard.png")
        page.mouse.move(1400, 10)
        page.wait_for_timeout(300)

        # ── 챕터 호버 → 크로스페이드 + 캡션 · 툴팁 ──
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(250)
        page.hover('#chapterSwitch [data-chapter="1"]')
        page.wait_for_timeout(1200)
        bd1 = backdrop_state(page)
        ch1 = chapter_state(page)
        tt = page.evaluate("""() => { const t = document.querySelector('[role=tooltip]'); if (!t) return null; const r = t.getBoundingClientRect(); const btn = document.querySelector('.chapter__acts .astryx-button').getBoundingClientRect(); const sw = document.querySelector('#chapterSwitch').getBoundingClientRect(); return {text: t.textContent.trim(), cls: t.className.includes('astryx-tooltip'), top: Math.round(r.top), bottom: Math.round(r.bottom), swBottom: Math.round(sw.bottom), btnTop: Math.round(btn.top), btnBottom: Math.round(btn.bottom), coversBtn: r.top < btn.bottom && r.bottom > btn.top && r.left < btn.right && r.right > btn.left}; }""")
        report["chapter_hover"] = {"chapter": ch1, "backdrop": bd1, "tooltip": tt}
        ok(bd1["onIdx"] == 1 and bd1["op"][1] == 1 and bd1["op"][0] == 0,
           f"hovering chapter 02 crossfades the hero still: on #{bd1['onIdx']} · opacities {bd1['op']}")
        ok(ch1["caption"] == "Breaking Bad" and ch1["active"] == 1 and ch1["kicker"].startswith("02 / 09") and "드라마 1위" in ch1["kicker"]
           and ch1["badge"] == "지금 볼 수 있어요" and "넷플릭스에서 볼 수 있어요" in ch1["verdict"],
           f"chapter 02 caption updates: “{ch1['kicker']}” · “{ch1['caption']}” · “{ch1['verdict']}”")
        ok(tt and tt["cls"] and "Breaking Bad" in tt["text"], f"chapter ToggleButton Astryx Tooltip: “{tt and tt['text']}”")
        ok(tt and not tt["coversBtn"] and tt["top"] >= tt["swBottom"] - 2,
           f"chapter Tooltip opens below the film switcher and never covers 「포스터로 보기」: tooltip {tt and tt['top']}–{tt and tt['bottom']}px ≥ switch bottom {tt and tt['swBottom']}px · button {tt and tt['btnTop']}–{tt and tt['btnBottom']}px · covers button {tt and tt['coversBtn']}")
        shot(page, "06-desktop-1440-chapter-02.png")
        page.mouse.move(1400, 10)
        page.wait_for_timeout(300)

        # ── 챕터 클릭(07 핑계고 · 유튜브 무료) → 캡션 Badge → 포스터로 보기 → 플래시 ──
        page.click('#chapterSwitch [data-chapter="6"]')
        page.wait_for_timeout(300)
        ch6 = chapter_state(page)
        ok(ch6["caption"] == "핑계고" and ch6["active"] == 6 and ch6["badge"] == "유튜브에서 무료" and "유튜브에서 무료로 볼 수 있어요" in ch6["verdict"],
           f"click chapter 07 → “{ch6['kicker']}” · “{ch6['caption']}” · Badge “{ch6['badge']}”")
        page.click(".chapter__acts .astryx-button")
        page.wait_for_timeout(900)
        fl = page.evaluate("""() => { const el = document.querySelector('#topGrid .card--flash[data-work="pinggyego"]'); return {flash: !!el, y: el ? Math.round(el.getBoundingClientRect().top) : -1, vh: innerHeight}; }""")
        ok(fl["flash"] and 0 <= fl["y"] <= fl["vh"], f"“포스터로 보기” Astryx Button scrolls to and highlights the matching poster: flash {fl['flash']} · card top {fl['y']}px")
        shot(page, "03-desktop-1440-chapter-flash.png")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(2100)
        page.click('#chapterSwitch [data-chapter="0"]')
        page.wait_for_timeout(400)

        # ── 범례 Tooltip · 판정 Popover ──
        page.hover(".verdict__legend .lg--on")
        page.wait_for_timeout(600)
        tt2 = page.evaluate("() => { const t = document.querySelector('[role=tooltip]'); return t ? {text: t.textContent.trim(), cls: t.className.includes('astryx-tooltip')} : null; }")
        ok(tt2 and tt2["cls"] and "내 OTT" in tt2["text"], f"legend Tooltip explains the state: “{tt2 and tt2['text']}”")
        page.mouse.move(1400, 10)
        page.wait_for_timeout(200)

        page.click(".verdict__info")
        page.wait_for_timeout(400)
        pop = page.evaluate("""() => { const d = document.querySelector('.astryx-popover'); return d ? {label: d.getAttribute('aria-label'), text: d.innerText.replace(/\\s+/g, ' ')} : null; }""")
        ok(pop and pop["label"] == "편수 세는 방법" and "이 숫자는 이렇게 세요" in pop["text"], f"verdict Popover explains the count: “{pop and pop['text'][:90]}…”")
        shot(page, "04-desktop-1440-popover.png")
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)

        init = page.evaluate("""() => ({
            allCards: document.querySelectorAll('#allGrid .card').length,
            listScope: document.querySelector('#listScope').textContent, listCount: document.querySelector('#listCount').textContent,
            img: document.querySelectorAll('#topGrid img.card__img').length,
            typeText: [...document.querySelectorAll('#allGrid .card--type .card__alt-kicker')].map(e => e.textContent),
            allOnArt: document.querySelectorAll('#allGrid .card__frame img.ott-logo, #allGrid .card__frame .card__logos, #allGrid .card__frame .card__badge, #allGrid .card__frame .mark, #allGrid .card__frame svg.ottmark').length,
            allMarks: document.querySelectorAll('#allGrid .card__marks svg.ottmark.mark, #allGrid .card__marks .card__free svg').length,
            allImgLogos: document.querySelectorAll('#allGrid img.mark, #allGrid img.ott-logo').length,
        })""")
        report["initial"] = init
        ok(init["allCards"] == 44 and init["listCount"] == "44편", f"전체 목록 grid: {init['allCards']} cards · {init['listCount']}")
        ok(init["img"] == 9, f"hero posters are real <img>: {init['img']}/9 (typographic frames {len([t for t in init['typeText']])} in list)")
        ok(all(x == "어디서 볼지 확인 중" for x in init["typeText"]), f"no-poster works use typographic frame “어디서 볼지 확인 중”: {init['typeText']}")
        ok(init["allOnArt"] == 0 and init["allMarks"] >= 40 and init["allImgLogos"] == 0, f"44-card list: artwork clean ({init['allOnArt']} on frames) · caption vector marks {init['allMarks']} · boxed logo imgs {init['allImgLogos']}")
        check_images(page, "home-1440-default")

        # ── 넷플릭스 ──
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(550)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        check_page(page, "home-1440-netflix")
        vn = verdict_state(page)
        report["verdict_netflix"] = vn
        nx = page.evaluate("""() => {
            const off = document.querySelector('#topGrid .card--off');
            const img = off ? off.querySelector('.card__img') : null;
            const veil = off ? off.querySelector('.card__veil') : null;
            const pressed = document.querySelector('#ottChips button[aria-label="넷플릭스"]');
            const mark = pressed.querySelector('svg.ottmark');
            return {offTitle: off ? off.getAttribute('data-work') : null, filter: img ? getComputedStyle(img).filter : null,
                    veil: veil ? veil.innerText.trim() : null, veilOpacity: veil ? getComputedStyle(veil).opacity : null,
                    pressed: pressed.getAttribute('aria-pressed'), bg: getComputedStyle(pressed).backgroundColor,
                    markColor: mark ? getComputedStyle(mark).color : null};
        }""")
        report["netflix"] = nx
        ok(vn["big"] == "7" and vn["scope"] == "넷플릭스 기준", f"넷플릭스 selected → big number 7 / 9 · scope “{vn['scope']}”")
        ok(vn["line"] == "1편은 유튜브에서 무료, 1편은 볼 수 없어요", f"넷플릭스 verdict line: “{vn['line']}”")
        ok(vn["hint"] == "티빙을 더하면 1편이 더 열려요" and "넷플릭스 선택됨 · 다시 누르면 해제돼요" in vn["dockHint"] and not vn["dockCta"],
           f"넷플릭스 hint + rail state: “{vn['hint']}” / “{vn['dockHint']}”")
        ok(vn["legend"] == ["7", "1", "1"], f"legend live update: {vn['legend']}")
        ok(nx["pressed"] == "true" and nx["bg"] == "rgb(245, 245, 244)" and nx["markColor"] == "rgb(229, 9, 20)",
           f"selected chip = ivory pill + Netflix brand accent mark: bg {nx['bg']} · mark {nx['markColor']}")
        ok(nx["offTitle"] == "fma-brotherhood" and nx["filter"] and "grayscale(1)" in nx["filter"] and "brightness(0.28)" in nx["filter"],
           f"unavailable poster dimmed: {nx['offTitle']} filter {nx['filter']}")
        ok(nx["veil"] == "내 OTT엔 없어요" and float(nx["veilOpacity"]) == 1, f"single micro pill on unavailable poster: “{nx['veil']}” opacity {nx['veilOpacity']}")
        ok("넷플릭스" in vn["sr"] and "볼 수 있는 1위 7편" in vn["sr"], f"screen-reader announce: “{vn['sr']}”")
        shot(page, "05-desktop-1440-netflix.png")
        check_images(page, "home-1440-netflix")

        # ── 디즈니+ ──
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(250)
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(550)
        vd = verdict_state(page)
        report["verdict_disney"] = vd
        ok(vd["big"] == "0" and vd["line"] == "1편은 유튜브에서 무료, 8편은 볼 수 없어요" and vd["hint"] == "넷플릭스를 더하면 7편이 더 열려요",
           f"디즈니+ selected → 0 / 9 · “{vd['line']}” · hint “{vd['hint']}”")
        ok(vd["onCards"] == 0 and vd["freeCards"] == 1 and vd["offCards"] == 8, f"디즈니+ cards: on 0 · free 1 · off 8")
        shot(page, "07-desktop-1440-disney.png")

        # ── 구독 없음 ──
        page.click('#ottChips button[aria-label="디즈니+"]')
        page.wait_for_timeout(250)
        page.click('#ottChips button[aria-label="구독 없음"]')
        page.wait_for_timeout(550)
        vno = verdict_state(page)
        report["verdict_none"] = vno
        ok(vno["big"] == "1" and vno["unit"] == "편 무료로 볼 수 있어요" and vno["scope"] == "구독 없음 · 유튜브 무료만",
           f"구독 없음 → 1 / 9 · {vno['unit']} · “{vno['scope']}”")
        ok(vno["line"].startswith("유튜브에서 무료로 볼 수 있는 1편 말고는 8편 모두 구독이 필요해요") and vno["hint"] == "넷플릭스를 고르면 7편을 더 볼 수 있어요",
           f"구독 없음 line/hint: “{vno['line']}” / “{vno['hint']}”")
        noneVeil = page.evaluate("() => (document.querySelector('#topGrid .card--off .card__veilpill') || {}).textContent || ''")
        ok(noneVeil == "구독이 필요해요", f"구독 없음 unavailable pill: “{noneVeil}”")
        shot(page, "08-desktop-1440-none.png")
        page.click('#ottChips button[aria-label="구독 없음"]')
        page.wait_for_timeout(300)

        # ── 목록 필터 ──
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -76)")
        page.wait_for_timeout(200)
        shot(page, "09-desktop-1440-list.png")
        check_images(page, "home-1440-showtimes")
        page.click('#listFilters [role="radiogroup"][aria-label="상태"] button:has-text("볼 수 없어요")')
        page.wait_for_timeout(300)
        miss = page.evaluate("() => ({cards: document.querySelectorAll('#allGrid .card').length, allOff: [...document.querySelectorAll('#allGrid .card')].every(c => c.classList.contains('card--off')), count: document.querySelector('#listCount').textContent})")
        ok(miss["cards"] >= 1 and miss["allOff"] and miss["count"] == str(miss["cards"]) + "편", f"status filter 볼 수 없어요: {miss['cards']} cards all card--off ({miss['count']})")
        page.click('#listFilters [role="radiogroup"][aria-label="상태"] button:has-text("전체")')
        page.wait_for_timeout(200)

        # ── 중간 섹션: 02 하나 더 고르면 (1440×900) ──
        page.evaluate("document.querySelector('#addone').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -70)")
        page.wait_for_timeout(200)
        shot(page, "09b-desktop-1440-addone.png")
        sec_pad = page.evaluate("() => { const cs = getComputedStyle(document.querySelector('#taste')); return {pt: cs.paddingTop, bt: cs.borderTopWidth + ' ' + cs.borderTopColor}; }")
        ok(72 <= float(sec_pad["pt"].replace("px", "")) <= 120 and sec_pad["bt"].startswith("1px") and "0.08" in sec_pad["bt"], f"cinema magazine section rhythm: #taste padding-top {sec_pad['pt']} (clamp 72→120) · hairline {sec_pad['bt']}")

        # ── AI 6곳 표심 (Astryx Table) + 질문 보드 (Astryx TabList) ──
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -70)")
        page.wait_for_timeout(200)
        shot(page, "10-desktop-1440-taste.png")
        heat = page.evaluate("""() => ({
            table: !!document.querySelector('#tasteApp table.astryx-table'), rows: document.querySelectorAll('#tasteApp tbody tr').length,
            cols: document.querySelectorAll('#tasteApp .heat__col').length, cells: document.querySelectorAll('#tasteApp .heat__cell').length,
            shaded: document.querySelectorAll('#tasteApp .heat__cell.h1, #tasteApp .heat__cell.h2, #tasteApp .heat__cell.h3, #tasteApp .heat__cell.h4').length,
            detail0: document.querySelector('#heatDetail').innerText,
        })""")
        ok(heat["table"] and heat["rows"] == 10 and heat["cols"] == 6 and heat["cells"] == 60 and heat["shaded"] >= 50,
           f"Astryx Table mounts the K-drama heatmap: {heat['rows']} rows × {heat['cols']} AI cols · {heat['cells']} cells ({heat['shaded']} shaded)")
        page.click('#tasteApp .heat__col[data-heat-col="0"]')
        page.wait_for_timeout(250)
        heat1 = page.inner_text("#heatDetail")
        ok("합쳐" in heat1 and "ChatGPT" in heat1, f"column click → Table column highlight + detail: “{heat1[:70]}…”")
        colHi = page.evaluate("document.querySelectorAll('#tasteApp .heat__cell.col-hi').length")
        ok(colHi == 10, f"selected AI column highlights all 10 cells: {colHi}")
        page.click('#tasteApp .heat__col[data-heat-col="0"]')
        page.click('#tasteApp .heat__row')
        page.wait_for_timeout(250)
        heat2 = page.inner_text("#heatDetail")
        ok("곳 중" in heat2, f"row click → detail: “{heat2[:70]}…”")
        shot(page, "11-desktop-1440-taste-row.png")
        page.click('#tasteApp [role="radiogroup"][aria-label="정렬"] button:has-text("의견이 갈린 순")')
        page.wait_for_timeout(250)
        first_row = page.evaluate("() => document.querySelector('#tasteApp tbody tr .heat__row').textContent")
        ok(first_row == "비밀의 숲", f"sort 의견이 갈린 순 → first row “{first_row}”")
        page.click('#tasteApp [role="radiogroup"][aria-label="정렬"] button:has-text("순위대로")')

        tabs = page.evaluate("""() => ({ tablist: !!document.querySelector('#tasteApp [role=tablist].astryx-tab-strip'), n: document.querySelectorAll('#tasteApp [role=tab]').length,
            labels: [...document.querySelectorAll('#tasteApp [role=tab]')].map(t => t.textContent.trim()), sel: document.querySelector('#tasteApp [role=tab][aria-selected=true]').getAttribute('data-tab-value') })""")
        ok(tabs["tablist"] and tabs["n"] == 8 and tabs["sel"] == "1" and tabs["labels"][0].startswith("Q1"), f"Astryx TabList mounts 8 question tabs: {tabs['labels'][:3]}…")
        page.evaluate("document.querySelector('.taste-q').scrollIntoView()")
        page.wait_for_timeout(300)
        page.evaluate("window.scrollBy(0, -70)")
        page.wait_for_timeout(200)
        shot(page, "12-desktop-1440-questions.png")
        page.click('#tasteApp [role=tab][data-tab-value="3"]')
        page.wait_for_timeout(300)
        qp = page.evaluate("""() => ({ sel: document.querySelector('#tasteApp [role=tab][aria-selected=true]').getAttribute('data-tab-value'),
            vis: [...document.querySelectorAll('#tasteApp .qpanel')].filter(p => !p.hidden).map(p => p.id),
            q: (document.querySelector('#tasteApp .qpanel:not([hidden]) .qpanel__q') || {}).textContent || '' })""")
        ok(qp["sel"] == "3" and qp["vis"] == ["qp-3"] and "사극" in qp["q"], f"question tab 3 opens panel {qp['vis']}: “{qp['q']}”")
        shot(page, "13-desktop-1440-questions-tab3.png")

        # ── 데이터 출처 (Astryx Collapsible) ──
        page.evaluate("document.querySelector('#data').scrollIntoView()")
        page.wait_for_timeout(350)
        page.evaluate("window.scrollBy(0, -70)")
        page.wait_for_timeout(200)
        data_m = page.evaluate("""() => ({
            qa: document.querySelectorAll('#data .qa__item').length,
            trigger: !!document.querySelector('#dataApp .astryx-collapsible-trigger'),
            expanded: document.querySelector('#dataApp .astryx-collapsible-trigger') ? document.querySelector('#dataApp .astryx-collapsible-trigger').getAttribute('aria-expanded') : null,
            trigText: (document.querySelector('#dataApp .tech__sum') || {}).textContent || '',
            oldDetails: document.querySelectorAll('#data details.tech').length,
        })""")
        ok(data_m["qa"] == 6 and data_m["trigger"] and data_m["expanded"] == "false" and data_m["oldDetails"] == 0,
           f"#data: 6 friendly Q&A cards + Astryx Collapsible (collapsed) replacing <details>: {data_m}")
        shot(page, "14-desktop-1440-data.png")
        page.click("#dataApp .astryx-collapsible-trigger")
        page.wait_for_timeout(450)
        opened = page.evaluate("""() => ({exp: document.querySelector('#dataApp .astryx-collapsible-trigger').getAttribute('aria-expanded'),
            h: Math.round(document.querySelector('#dataApp .tech__body').getBoundingClientRect().height), facts: document.querySelectorAll('#dataApp .facts dt').length})""")
        ok(opened["exp"] == "true" and opened["h"] > 200 and opened["facts"] >= 6, f"Collapsible opens: aria-expanded {opened['exp']} · facts {opened['facts']} · body {opened['h']}px")
        shot(page, "15-desktop-1440-data-open.png")
        page.click("#dataApp .astryx-collapsible-trigger")
        page.wait_for_timeout(250)

        # ── 공유 카드 ──
        page.evaluate("document.querySelector('#sharecard').scrollIntoView()")
        page.wait_for_timeout(500)
        shot(page, "16-desktop-1440-share.png")
        try:
            with page.expect_download(timeout=20000) as dl:
                page.click("#shareSave")
            d = dl.value
            path = SHOTS / "24-share-card.png"
            d.save_as(str(path))
            size = png_size(path)
            report["share_png"] = {"name": d.suggested_filename, "size": size, "saved": "24-share-card.png"}
            report["screenshots"].append("24-share-card.png")
            ok(size == (1080, 1350) and d.suggested_filename.endswith(".png"), f"share PNG downloaded: {d.suggested_filename} {size} → 24-share-card.png")
        except Exception as e:
            ok(False, f"share PNG download failed: {e}")
        page.wait_for_timeout(300)
        toast_txt = page.evaluate("() => [...document.querySelectorAll('.astryx-toast')].map(t => t.textContent.trim()).join(' | ')")
        ok("저장했어요" in toast_txt, f"Astryx Toast confirms the save: “{toast_txt[:60]}”")
        shot(page, "17-desktop-1440-toast.png")
        page.click("#shareCopy")
        page.wait_for_timeout(400)
        toast_txt2 = page.evaluate("() => [...document.querySelectorAll('.astryx-toast')].map(t => t.textContent.trim()).join(' | ')")
        ok("복사" in toast_txt2, f"Astryx Toast confirms copy: “{toast_txt2[:60]}”")
        share_copy = page.evaluate("() => document.querySelector('#shareTitle').textContent + ' | ' + document.querySelector('#shareSave').textContent")
        ok("한 장으로" in share_copy and "카드 저장하기" in share_copy, f"share copy: {share_copy}")

        # ── 드로어 (Astryx Drawer) ──
        page.evaluate("document.querySelector('#topGrid').scrollIntoView()")
        page.wait_for_timeout(200)
        page.click('#topGrid .card__frame')
        page.wait_for_timeout(500)
        dw = page.evaluate("""() => {
            const d = document.querySelector('dialog.astryx-drawer');
            const badge = document.querySelector('.dw__verdict .astryx-badge');
            return {
              open: !!(d && d.open), astryx: !!(d && d.classList.contains('astryx-drawer')), modal: !!(d && d.matches(':modal')),
              title: (document.querySelector('#drawerTitle') || {}).textContent,
              hasBackdrop: !!document.querySelector('.dw__hero img'), hasPoster: !!document.querySelector('.dw__poster img'),
              offers: document.querySelectorAll('.dw__offer').length, offerMarks: document.querySelectorAll('.dw__offer svg.ottmark').length,
              offerImgs: document.querySelectorAll('.dw__offer img.ott-logo').length,
              badge: badge ? {cls: badge.className.includes('astryx-badge'), text: badge.textContent.trim(), variant: badge.getAttribute('data-variant')} : null,
              verdict: (document.querySelector('.dw__verdict') || {}).innerText || '',
              focus: document.activeElement.id, inert: document.querySelector('main').inert === true
            };
        }""")
        ok(dw["open"] and dw["astryx"] and dw["modal"] and dw["title"] == "갯마을 차차차" and dw["hasBackdrop"] and dw["hasPoster"] and dw["offers"] >= 1 and dw["offerMarks"] >= 1 and dw["offerImgs"] == 0 and dw["focus"] == "drawerClose" and dw["inert"],
           f"Astryx Drawer (modal dialog) opens from poster: open {dw['open']} · astryx {dw['astryx']} · modal {dw['modal']} · title “{dw['title']}” · offers {dw['offers']} · vector marks {dw['offerMarks']} · focus {dw['focus']}")
        ok(dw["badge"] and dw["badge"]["cls"] and dw["badge"]["text"] == "지금 볼 수 있어요" and "바로 볼 수 있어요" in dw["verdict"],
           f"Astryx Badge labels the verdict: {dw['badge']} · “{dw['verdict'].replace(chr(10), ' / ')[:60]}”")
        tov = page.evaluate("""() => { const d = document.querySelector('dialog.astryx-drawer'); const ts = [...document.querySelectorAll('.astryx-toast')];
            if (!d || !ts.length) return {n: 0};
            const dr = d.getBoundingClientRect();
            const hit = ts.some(t => { const r = t.getBoundingClientRect(); return r.left < dr.right && r.right > dr.left && r.top < dr.bottom && r.bottom > dr.top; });
            return {n: ts.length, overlap: hit, toastRight: Math.max(...ts.map(t => Math.round(t.getBoundingClientRect().right))), drawerLeft: Math.round(dr.left)}; }""")
        report["drawer_toast"] = tov
        ok(tov["n"] >= 1 and not tov.get("overlap") and tov["toastRight"] <= tov["drawerLeft"] + 1,
           f"toast viewport steps aside while the drawer is open: {tov['n']} toast(s) end at {tov.get('toastRight')}px ≤ drawer left {tov.get('drawerLeft')}px · overlap {tov.get('overlap')}")
        check_images(page, "home-1440-drawer")
        shot(page, "18-desktop-1440-drawer.png")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }", timeout=3000)
        except Exception:
            pass
        ok(page.evaluate("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }"), "Escape closes Astryx Drawer")

        # ── 대비 검사 ──
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        con = page.evaluate(CONTRAST_JS)
        report["contrast"] = con
        worst = min(con, key=lambda x: x["ratio"]) if con else None
        low = [c for c in con if c["ratio"] < 4.5]
        ok(len(low) == 0 and worst is not None and len(con) >= 20, f"WCAG AA contrast on muted text roles (bg #08090B): worst {worst and worst['sel']} {worst and worst['ratio']}:1 (≥4.5) · {len(con)} checked · below AA: {low}")

        # ═══ v4.1: 표심 히트맵·드로어 바 목록의 실색 대비 + OTT 마크 광학 높이 균일 ═══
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
                const base = [8, 9, 11];
                const mixed = bg.map((v, i) => Math.round(v * a + base[i] * (1 - a)));
                const l1 = lum(fg), l2 = lum(mixed);
                out.push({lv, bg: cs.backgroundColor, color: cs.color, ratio: Math.round(((Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05)) * 100) / 100});
            }
            return out;
        }""")
        report["heat_contrast"] = heat_con
        hlow = [h for h in heat_con if h["ratio"] < 4.5]
        ok(len(heat_con) == 4 and not hlow,
           "heatmap cell text stays WCAG AA on every ramp step: " + " · ".join(f"{h['lv']} {h['color']} on {h['bg']} = {h['ratio']}:1" for h in heat_con))

        dw_con = page.evaluate("""() => {
            const el = document.querySelector('.dw__vbar i');
            const nm = document.querySelector('.dw__vname');
            const num = document.querySelector('.dw__vnum');
            if (!el) return null;
            return {bar: getComputedStyle(el).backgroundColor, name: getComputedStyle(nm).color, num: getComputedStyle(num).color,
                    rows: document.querySelectorAll('.dw__vrow').length, zeros: document.querySelectorAll('.dw__vrow.is-zero').length};
        }""")
        report["drawer_bars"] = dw_con
        ok(dw_con and dw_con["rows"] == 6 and dw_con["bar"] != "rgba(0, 0, 0, 0)",
           f"drawer carries the 6-place mention bar list (6 rows, {dw_con and dw_con['zeros']} zero): bar {dw_con and dw_con['bar']}")

        # OTT 마크 광학 높이: 14px 레일에서 글리프 실제 높이가 모두 같아야 한다
        marks_glyph = page.evaluate("""() => [...document.querySelectorAll('#ottChips svg.ottmark')].filter(s => s.getBoundingClientRect().width > 0).map(s => {
            const vb = s.viewBox.baseVal; let bb = null;
            try { bb = s.getBBox ? s.getBBox() : null; } catch (e) { bb = null; }
            const h = s.getBoundingClientRect().height;
            // 스트로크 마크는 getBBox 가 획을 빼고 재므로 획 두께를 더해 잉크 높이를 낸다
            let ink = bb ? bb.height : 0;
            for (const el of s.querySelectorAll('path, rect, circle')) {
                const cs = getComputedStyle(el);
                const sw = cs.stroke && cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) : 0;
                if (sw) ink = Math.max(ink, (bb ? bb.height : 0) + sw);
            }
            return {k: [...s.classList].find(c => c.startsWith('ottmark--')), glyphPx: bb ? Math.round((ink / vb.height) * h * 10) / 10 : null};
        })""")
        report["mark_glyphs"] = marks_glyph
        # Astryx Button 은 라벨을 두 번(보이는 것 + 폭 예약용, aria-hidden) 그리므로 키로 중복을 없앤다
        uniq = {}
        for m in marks_glyph:
            if m["glyphPx"]:
                uniq[m["k"]] = m["glyphPx"]
        gy = list(uniq.values())
        ok(len(gy) == 7 and max(gy) - min(gy) <= 0.6 and 12.4 <= min(gy),
           f"all 7 vector marks share one optical height at 14px: {sorted(set(gy))}px (spread {round(max(gy) - min(gy), 2)}px) · {[m['k'] for m in marks_glyph]}")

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
        check_page(p2, "home-1280")
        check_wrap(p2, "home-1280")
        chips1280 = p2.evaluate(CHIPS_JS)
        ok(chips1280["oneLine"], f"OTT filter rail one line @1280: top {chips1280['minTop']}–{chips1280['maxTop']} px · chip height {chips1280['height']}px")
        fold1280 = p2.evaluate("() => { const g = document.querySelector('#topGrid').getBoundingClientRect(); const f = document.querySelector('#topGrid .card__frame').getBoundingClientRect(); return {gridTop: Math.round(g.top), frameBottom: Math.round(f.bottom), vh: innerHeight, frameW: Math.round(f.width), frameH: Math.round(f.height)}; }")
        ok(fold1280["gridTop"] < fold1280["vh"] and fold1280["frameBottom"] > fold1280["vh"] and fold1280["vh"] - fold1280["gridTop"] >= 30,
           f"first poster row peeks @1280×800: grid top {fold1280['gridTop']}px → {fold1280['vh'] - fold1280['gridTop']}px visible (frame {fold1280['frameW']}×{fold1280['frameH']})")
        shot(p2, "19-desktop-1280-home.png")
        check_images(p2, "home-1280")

        p2.evaluate("document.querySelector('#addone').scrollIntoView()")
        p2.wait_for_timeout(300)
        p2.evaluate("window.scrollBy(0, -70)")
        p2.wait_for_timeout(150)
        shot(p2, "20-desktop-1280-addone.png")
        before = p2.inner_text("#addOneCount")
        p2.click('#addOneList .mrow__btn[data-add-ott="netflix"]')
        p2.wait_for_timeout(300)
        after = p2.evaluate("() => ({count: document.querySelector('#addOneCount').textContent, chips: [...document.querySelectorAll('#addOneNow .mchip')].map(c => c.textContent.trim()), first: document.querySelector('#addOneList .mrow__name').textContent, cta: document.querySelector('#addOneList .mrow__cta').textContent})")
        ok(bool(after["chips"]) and "넷플릭스" in after["chips"][0] and after["first"] != "넷플릭스" and after["cta"] == "추가하고 비교",
           f"add-one calculator: 추가하고 비교 넷플릭스 → now {after['chips']} · next best {after['first']} · count “{after['count']}” (was “{before}”)")
        addone_m = p2.evaluate("() => ({marks: document.querySelectorAll('#addOneList .mrow__name svg.ottmark').length, thumbs: document.querySelectorAll('#addOneList .mrow__thumb').length, bars: document.querySelectorAll('#addOneList .astryx-progress-bar').length, imgs: document.querySelectorAll('#addOneList img.ott-logo').length})")
        ok(addone_m["marks"] >= 1 and addone_m["thumbs"] >= 3 and addone_m["bars"] >= 1 and addone_m["imgs"] == 0, f"add-one rows carry vector OTT marks, mini posters, Astryx ProgressBar: {addone_m}")
        shot(p2, "21-desktop-1280-addone-added.png")
        p2.click('#addOneNow .mchip[data-rm-ott="netflix"]')
        p2.wait_for_timeout(200)

        p2.goto(base + "/w/hometown-cha-cha-cha/", wait_until="networkidle")
        p2.wait_for_timeout(600)
        check_page(p2, "work-1280")
        work = p2.evaluate("""() => {
            const bg = document.querySelector('.bhero__bg img');
            const r = bg ? bg.getBoundingClientRect() : null;
            const poster = document.querySelector('.bhero__poster img');
            return {bg: !!bg, bgW: r ? Math.round(r.width) : 0, bgNW: bg ? bg.naturalWidth : 0, bgComplete: bg ? bg.complete : false,
                    poster: !!poster, posterNW: poster ? poster.naturalWidth : 0, h1: document.querySelector('h1').innerText,
                    offers: document.querySelectorAll('.offer').length, title: document.title,
                    offerMarks: document.querySelectorAll('.offer svg.ottmark').length,
                    onArt: document.querySelectorAll('.card__frame img.ott-logo, .card__frame .card__logos, .card__frame .card__badge, .card__frame svg.ottmark').length,
                    marks: document.querySelectorAll('.card__marks svg.ottmark.mark').length};
        }""")
        report["work_page"] = work
        ok(work["bg"] and work["bgComplete"] and work["bgNW"] > 0 and work["bgW"] >= 1280, f"work page full-bleed backdrop: {work['bgW']}px wide · natural {work['bgNW']}px · complete {work['bgComplete']}")
        ok(work["poster"] and work["posterNW"] > 0 and work["offers"] >= 1 and work["offerMarks"] >= 1 and work["h1"] == "갯마을 차차차", f"work page poster + offers with vector marks: poster {work['poster']} · offers {work['offers']} · marks {work['offerMarks']} · h1 “{work['h1']}”")
        ok(work["onArt"] == 0 and work["marks"] >= 4, f"sub-page cards keep poster artwork clean too: {work['onArt']} on frames · {work['marks']} caption marks")
        check_images(p2, "work-1280")
        shot(p2, "22-desktop-1280-work-detail.png")
        wk = p2.evaluate("""() => {
            const kick = document.querySelector('.bhero__kicker');
            const subs = [...document.querySelectorAll('.subsec__title')].map(h => getComputedStyle(h, '::before').content + '|' + getComputedStyle(h).counterIncrement);
            const bg = document.querySelector('.bhero__bg img');
            return {kicker: kick ? kick.textContent.replace(/\\s+/g, ' ').trim() : '', nos: subs,
                    bgPrio: bg ? bg.getAttribute('fetchpriority') : null};
        }""")
        report["work_v5"] = wk
        ok(bool(wk["kicker"]) and "K-드라마 1위" in wk["kicker"] and "GenRank.com 2026년 53주차" in wk["kicker"] and "갯마을 차차차" not in wk["kicker"]
           and all("counter(subsec" in n for n in wk["nos"]) and len(wk["nos"]) >= 4 and wk["bgPrio"] == "high",
           f"work page v5 editorial rhythm: kicker “{wk['kicker']}” · {len(wk['nos'])} numbered sub-sections · backdrop fetchpriority {wk['bgPrio']}")

        p2.goto(base + "/c/content-tv-anime/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "category-1280")
        shot(p2, "23-desktop-1280-category.png")
        p2.goto(base + "/ott/netflix/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "ott-1280")
        ott_h1 = p2.evaluate("() => ({mark: !!document.querySelector('.h1-ott svg.ottmark'), img: !!document.querySelector('.h1-ott img'), h1: document.querySelector('h1').innerText.slice(0, 40)})")
        ok(ott_h1["mark"] and not ott_h1["img"], f"OTT page title carries inline vector mark: {ott_h1}")
        shot(p2, "25-desktop-1280-ott-netflix.png")
        p2.goto(base + "/404.html", wait_until="networkidle")
        p2.wait_for_timeout(400)
        check_page(p2, "404-1280")
        shot(p2, "27-desktop-1280-404.png")

        # ── v5 서브페이지: 질문 목록 · 단일 질문 · 질문의 답까지 같은 리듬인지 ──
        p2.goto(base + "/q/content-tv-kdramas/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "questions-list-1280")
        ql = p2.evaluate("""() => ({h1: document.querySelector('h1').innerText.slice(0, 30), items: document.querySelectorAll('.qitem').length,
            crumb: !!document.querySelector('.crumb'), kicker: getComputedStyle(document.querySelector('.sub__h1')).fontSize})""")
        ok(ql["items"] == 8 and ql["crumb"], f"questions list page: {ql['items']} questions · h1 “{ql['h1']}…” · crumb {ql['crumb']}")
        shot(p2, "36-desktop-1280-questions-list.png")
        p2.goto(base + "/q/content-tv-kdramas-3/", wait_until="networkidle")
        p2.wait_for_timeout(400)
        check_page(p2, "question-1280")
        shot(p2, "37-desktop-1280-question.png")
        check_images(p2, "questions-1280")

        ok(len(errs) == 0, f"desktop 1440 JS errors / bad responses: {len(errs)} {errs[:3]}")
        ok(len(errs2) == 0, f"desktop 1280 JS errors / bad responses: {len(errs2)} {errs2[:3]}")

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
        mfold = p3.evaluate("""() => { const g = document.querySelector('#topGrid'); const c = g.querySelector('.card'); const f = g.querySelector('.card__frame').getBoundingClientRect();
            const chips = document.querySelector('#ottChips'); const chip = chips.querySelector('button').getBoundingClientRect(); const cs = getComputedStyle(chips);
            const sw = document.querySelector('#chapterSwitch'); const scs = getComputedStyle(sw);
            const stage = document.querySelector('.hero__stage').getBoundingClientRect();
            const toggles = [...sw.querySelectorAll('button')];
            return {cols: getComputedStyle(g).gridTemplateColumns.split(' ').length, frameW: Math.round(f.width), frameH: Math.round(f.height),
                    firstTop: Math.round(c.getBoundingClientRect().top), firstBottom: Math.round(c.getBoundingClientRect().bottom), vh: innerHeight, chipH: Math.round(chip.height),
                    scrollW: chips.scrollWidth, clientW: chips.clientWidth, mask: cs.maskImage || cs.webkitMaskImage || '',
                    chapters: toggles.length, chapScrollW: sw.scrollWidth, chapClientW: sw.clientWidth, chapMask: scs.maskImage || scs.webkitMaskImage || '',
                    chapSegs: toggles.map(b => Math.round(b.getBoundingClientRect().width)),
                    chapH: toggles.length ? Math.round(toggles[0].getBoundingClientRect().height) : 0,
                    chapRight: toggles.length ? Math.round(Math.max(...toggles.map(b => b.getBoundingClientRect().right))) : 0,
                    chapNoShown: [...sw.querySelectorAll('.chap__no')].filter(e => getComputedStyle(e).display !== 'none').length,
                    vw: innerWidth, stageH: Math.round(stage.height), stageW: Math.round(stage.width)}; }""")
        report["mobile"] = mfold
        ok(mfold["cols"] == 2 and abs(mfold["frameW"] / mfold["frameH"] - 2 / 3) < 0.02, f"mobile 390 hero grid: {mfold['cols']} cols · frame {mfold['frameW']}×{mfold['frameH']} · first row top {mfold['firstTop']} (fold {mfold['vh']})")
        ok(mfold["stageW"] == 390 and mfold["stageH"] >= 500, f"mobile full-bleed hero stage: {mfold['stageW']}×{mfold['stageH']}px")
        ok(mfold["chipH"] >= 44, f"mobile touch targets: chip height {mfold['chipH']}px (≥44)")
        ok(mfold["scrollW"] > mfold["clientW"] and "gradient" in mfold["mask"], f"mobile chip scroll fade hint: scrollW {mfold['scrollW']} > clientW {mfold['clientW']} · mask {mfold['mask'][:48]}…")
        ok(mfold["chapters"] == 9 and mfold["chapScrollW"] <= mfold["chapClientW"] + 1 and len(mfold["chapSegs"]) == 9 and min(mfold["chapSegs"]) >= 30
           and mfold["chapH"] >= 44 and mfold["chapRight"] <= mfold["vw"] and mfold["chapNoShown"] == 0,
           f"mobile film chapter switcher = 9-segment progress bar that fits 390 with no cut: {mfold['chapters']} toggles · segment widths {sorted(set(mfold['chapSegs']))} · height {mfold['chapH']}px · right {mfold['chapRight']} ≤ {mfold['vw']} · number labels hidden ({mfold['chapNoShown']} shown) · scrollW {mfold['chapScrollW']} ≤ clientW {mfold['chapClientW']}")
        shot(p3, "28-mobile-390-home.png")
        check_images(p3, "home-390")

        # ── 모바일 히어로 가독성 실측: 9개 스틸컷 각각, 텍스트를 숨긴 실제 스크림 합성 배경의 95th 백분위 밝기로 WCAG 대비 계산 ──
        import io as _io
        from PIL import Image as _PILImage2
        hero_sel = [".hero__eyebrow", ".hero__h1", ".hero__sub", ".verdict__kicker", ".verdict__num", ".verdict__line", ".verdict__hint", ".verdict__legend", ".chapter__kicker", ".chapter__title", ".chapter__verdict"]

        def _lin(v):
            v = v / 255.0
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

        def _lum(rgb):
            return 0.2126 * _lin(rgb[0]) + 0.7152 * _lin(rgb[1]) + 0.0722 * _lin(rgb[2])

        def _boxes():
            return p3.evaluate("""(sels) => { const out = {};
                for (const s of sels) { const el = document.querySelector(s); if (!el) continue; const r = el.getBoundingClientRect(); out[s] = {x: r.x, y: r.y, w: r.width, h: r.height, color: getComputedStyle(el).color}; }
                const st = document.querySelector('.hero__stage').getBoundingClientRect(); out.__stage = {x: st.x, y: st.y, w: st.width, h: st.height}; return out; }""", hero_sel)

        p3.evaluate("window.scrollTo(0, 0)")
        p3.wait_for_timeout(250)
        p3.evaluate("document.querySelector('.hero__in').style.visibility = 'hidden'")
        worst_hc, per_ch = None, []
        for ci in range(9):
            p3.evaluate(f"document.querySelector('#chapterSwitch [data-chapter=\"{ci}\"]').click()")
            p3.wait_for_timeout(1100)
            bx = _boxes()
            st = bx["__stage"]
            clip_hc = {"x": 0, "y": max(0, st["y"]), "width": 390, "height": min(844, st["h"] - max(0, st["y"]))}
            png = p3.screenshot(clip=clip_hc)
            im = _PILImage2.open(_io.BytesIO(png)).convert("RGB")
            sx = im.width / clip_hc["width"]
            cworst = None
            for s in hero_sel:
                rb = bx.get(s)
                if not rb or rb["h"] <= 0 or rb["w"] <= 0:
                    continue
                x0 = max(0, int((rb["x"] - clip_hc["x"] + 2) * sx)); x1 = min(im.width, int((rb["x"] - clip_hc["x"] + rb["w"] - 2) * sx))
                y0 = max(0, int((rb["y"] - clip_hc["y"] + 1) * sx)); y1 = min(im.height, int((rb["y"] - clip_hc["y"] + rb["h"] - 1) * sx))
                if x1 <= x0 or y1 <= y0:
                    continue
                crop = im.crop((x0, y0, x1, y1))
                lums = sorted(_lum(px) for px in crop.getdata())
                bg_l = lums[int(len(lums) * 0.95)]
                nums = [float(v) for v in re.findall(r"[0-9.]+", rb["color"])[:3]]
                tl = _lum(nums)
                ratio = (max(tl, bg_l) + 0.05) / (min(tl, bg_l) + 0.05)
                rec = {"ch": ci, "sel": s, "ratio": round(ratio, 2), "bgL": round(bg_l, 3), "color": rb["color"]}
                if cworst is None or ratio < cworst["ratio"]:
                    cworst = rec
                if worst_hc is None or ratio < worst_hc["ratio"]:
                    worst_hc = rec
            per_ch.append(cworst)
        p3.evaluate("document.querySelector('.hero__in').style.visibility = ''")
        p3.evaluate("document.querySelector('#chapterSwitch [data-chapter=\"0\"]').click()")
        p3.wait_for_timeout(700)
        report["mobile_hero_contrast"] = {"worst": worst_hc, "per_chapter": per_ch}
        ok(worst_hc is not None and worst_hc["ratio"] >= 4.5,
           f"mobile hero legibility on all 9 stills: worst {worst_hc and worst_hc['sel']} @ chapter {worst_hc and worst_hc['ch'] + 1:02d} → {worst_hc and worst_hc['ratio']}:1 (≥4.5 vs 95th-pct scrim-composited background under the text)")

        p3.tap('#ottChips button[aria-label="넷플릭스"]')
        p3.wait_for_timeout(550)
        p3.evaluate("window.scrollTo(0, 0)")
        p3.wait_for_timeout(200)
        check_page(p3, "home-390-netflix")
        mob = verdict_state(p3)
        ok(mob["big"] == "7" and mob["line"] == "1편은 유튜브에서 무료, 1편은 볼 수 없어요" and mob["offCards"] == 1,
           f"mobile 넷플릭스 verdict: {mob['big']} / 9 · “{mob['line']}” · off cards {mob['offCards']}")
        shot(p3, "29-mobile-390-netflix.png")
        check_images(p3, "home-390-netflix")

        # chapter tap → caption crossfade (mobile)
        p3.evaluate("window.scrollTo(0, 0)")
        p3.tap('#chapterSwitch [data-chapter="3"]')
        p3.wait_for_timeout(600)
        mchap = chapter_state(p3)
        ok(mchap["caption"] == "언내추럴" and mchap["active"] == 3, f"mobile: tapping chapter 04 → “{mchap['caption']}” · badge “{mchap['badge']}”")

        # v5 — 모바일 히어로 좌우 스와이프로 챕터 넘기기 (왼쪽으로 밀어 다음 챕터, 오른쪽으로 밀어 이전 챕터)
        SWIPE_JS = """(dir) => {
            const stage = document.querySelector('.hero__stage');
            const x0 = dir < 0 ? 330 : 80, x1 = dir < 0 ? 90 : 320;
            const mk = (x) => new Touch({identifier: 7, target: stage, clientX: x, clientY: 320, pageX: x, pageY: 320});
            const t0 = mk(x0), t1 = mk(x1);
            stage.dispatchEvent(new TouchEvent('touchstart', {bubbles: true, cancelable: true, touches: [t0], targetTouches: [t0], changedTouches: [t0]}));
            stage.dispatchEvent(new TouchEvent('touchend', {bubbles: true, cancelable: true, touches: [], targetTouches: [], changedTouches: [t1]}));
        }"""
        p3.evaluate(SWIPE_JS, -1)
        p3.wait_for_timeout(500)
        sw1 = chapter_state(p3)
        p3.evaluate(SWIPE_JS, 1)
        p3.wait_for_timeout(500)
        sw2 = chapter_state(p3)
        report["mobile_swipe"] = {"after_left": sw1["active"], "after_right": sw2["active"]}
        ok(sw1["active"] == 4 and sw2["active"] == 3, f"mobile hero swipe: swipe left → chapter {sw1['active'] + 1:02d} (“{sw1['caption']}”) · swipe right → chapter {sw2['active'] + 1:02d} (“{sw2['caption']}”)")
        shot(p3, "38-mobile-390-chapter-swipe.png")

        # BottomSheet (mobile < 640) instead of Drawer
        p3.evaluate("document.querySelector('#topGrid .card--on .card__frame').scrollIntoView({block:'center'})")
        p3.wait_for_timeout(200)
        p3.tap('#topGrid .card--on .card__frame')
        p3.wait_for_timeout(700)
        dbox = p3.evaluate("""() => { const d = document.querySelector('dialog[open]'); const dw = document.querySelector('.dw');
            if (!d) return null; const r = d.getBoundingClientRect();
            return {top: Math.round(r.top), bottom: Math.round(r.bottom), w: Math.round(r.width), vh: innerHeight, vw: innerWidth, open: d.open, modal: d.matches(':modal'),
                    drawer: !!document.querySelector('dialog.astryx-drawer'), sheet: !!(dw && dw.closest('dialog')), title: (document.querySelector('#drawerTitle') || {}).textContent,
                    hasClose: !!document.querySelector('#drawerClose')}; }""")
        ok(dbox and dbox["open"] and dbox["modal"] and dbox["sheet"] and not dbox["drawer"] and dbox["w"] <= dbox["vw"] and dbox["bottom"] <= dbox["vh"] + 1,
           f"mobile Astryx BottomSheet (not Drawer) opens the work detail: {dbox}")
        shot(p3, "30-mobile-390-bottomsheet.png")
        p3.keyboard.press("Escape")
        try:
            p3.wait_for_function("() => { const d = document.querySelector('dialog[open]'); return !d; }", timeout=3000)
        except Exception:
            pass
        p3.wait_for_timeout(250)
        p3.evaluate("document.querySelector('#list').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "31-mobile-390-list.png")
        p3.evaluate("document.querySelector('#taste').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "32-mobile-390-taste.png")
        p3.evaluate("document.querySelector('#data').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "33-mobile-390-data.png")
        check_images(p3, "home-390-bottom")
        p3.goto(base + "/c/content-tv-kdramas/", wait_until="networkidle")
        p3.wait_for_timeout(500)
        check_page(p3, "category-390")
        shot(p3, "39-mobile-390-category.png")
        check_images(p3, "category-390")
        ok(len(errs3) == 0, f"mobile 390 JS errors / bad responses: {len(errs3)} {errs3[:3]}")

        # ═══ 200% 크롭: 브랜드 + 투명 벡터 OTT 로고 바 ═══
        ctxb = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", device_scale_factor=2)
        pb = ctxb.new_page()
        pb.goto(base + "/index.html", wait_until="networkidle")
        pb.wait_for_timeout(800)
        pb.evaluate("document.documentElement.style.scrollBehavior='auto'; window.scrollTo(0,0)")
        pb.wait_for_timeout(200)
        bb = pb.evaluate("() => { const b = document.querySelector('.nav .brand').getBoundingClientRect(); const m = document.querySelector('.nav .brand__mark').getBoundingClientRect(); return {x: b.x, y: b.y, w: b.width, h: b.height, mx: m.x, my: m.y, mw: m.width}; }")
        clip = {"x": max(0, bb["x"] - 16), "y": 0, "width": bb["w"] + 32, "height": 56}
        pb.screenshot(path=str(SHOTS / "34-header-brand-2x.png"), clip=clip)
        from PIL import Image as _PILImage

        _im = _PILImage.open(SHOTS / "34-header-brand-2x.png")
        _im.resize((_im.width * 2, _im.height * 2), _PILImage.LANCZOS).save(SHOTS / "34-brand-200pct.png")
        report["screenshots"] += ["34-header-brand-2x.png", "34-brand-200pct.png"]
        ok(_im.width >= 300 and bb["w"] > 120 and 25 <= bb["mw"] <= 27, f"header brand crop captured at 2x → 200% (source {_im.width}×{_im.height}, brand {round(bb['w'])}px wide, mark {round(bb['mw'])}px)")

        # OTT 필터 레일 200% 크롭 (네모 박스 0건 육안 확인용)
        db = pb.evaluate("""() => { const d = document.querySelector('.dock').getBoundingClientRect();
            const marks = [...document.querySelectorAll('#ottChips svg.ottmark')].filter(m => m.getBoundingClientRect().width > 0 && !(m.parentElement && m.parentElement.closest('[aria-hidden="true"]')));
            const mh = marks.map(m => Math.round(m.getBoundingClientRect().height * 10) / 10);
            const keys = new Set(marks.map(m => [...m.classList].find(c => c.startsWith('ottmark--'))));
            return {x: d.x, y: d.y, w: d.width, h: d.height,
                    marks: marks.length, keys: [...keys], imgLogos: document.querySelectorAll('#ottChips img').length,
                    heights: [...new Set(mh)], bg: getComputedStyle(document.querySelector('.dock')).backgroundColor}; }""")
        report["rail_crop"] = db
        rclip = {"x": max(0, db["x"] - 8), "y": max(0, db["y"] - 8), "width": min(1440 - max(0, db["x"] - 8), db["w"] + 16), "height": db["h"] + 16}
        pb.screenshot(path=str(SHOTS / "35-ott-rail-2x.png"), clip=rclip)
        _r = _PILImage.open(SHOTS / "35-ott-rail-2x.png")
        _r.resize((_r.width * 2, _r.height * 2), _PILImage.LANCZOS).save(SHOTS / "35-ott-rail-200pct.png")
        report["screenshots"] += ["35-ott-rail-2x.png", "35-ott-rail-200pct.png"]
        ok(db["marks"] == 7 and len(db["keys"]) == 7 and db["imgLogos"] == 0 and db["heights"] == [14] and rclip["width"] >= 600,
           f"200% crop of the vector OTT rail: {db['marks']} visible inline svg marks · keys {db['keys']} · heights {db['heights']}px (optical 13–15) · boxed imgs {db['imgLogos']} · source {_r.width}×{_r.height}")

        # v5 — 13px 캡션 마크 400% 크롭: 웨이브(물결) 와 왓챠(기울어진 W) 가 13px 에서도 구분되는지 눈으로 검수한다
        cap = pb.evaluate("""() => {
            const cards = [...document.querySelectorAll('#topGrid .card')];
            const c = cards.find(el => el.querySelector('.card__marks svg.ottmark--wavve') && el.querySelector('.card__marks svg.ottmark--watcha')) || cards.find(el => el.querySelector('.card__marks svg.ottmark--watcha'));
            if (!c) return null;
            const m = c.querySelector('.card__marks');
            const r = m.getBoundingClientRect();
            return {x: r.x, y: r.y, w: r.width, h: r.height, work: c.getAttribute('data-work'), marks: [...m.querySelectorAll('svg.ottmark')].map(s => [...s.classList].find(c => c.startsWith('ottmark--')))};
        }""")
        report["caption_marks"] = cap
        if cap:
            pb.evaluate("document.querySelector('[data-work=\"%s\"]').scrollIntoView({block:'center'})" % cap["work"])
            pb.wait_for_timeout(350)
            cap = pb.evaluate("""(work) => { const m = document.querySelector('[data-work="' + work + '"] .card__marks'); const r = m.getBoundingClientRect();
                return {x: r.x, y: r.y, w: r.width, h: r.height, work, marks: [...m.querySelectorAll('svg.ottmark')].map(s => [...s.classList].find(c => c.startsWith('ottmark--')))}; }""", cap["work"])
            cclip = {"x": max(0, cap["x"] - 8), "y": max(0, cap["y"] - 8), "width": cap["w"] + 16, "height": cap["h"] + 16}
            pb.screenshot(path=str(SHOTS / "40-caption-marks-2x.png"), clip=cclip)
            _c = _PILImage.open(SHOTS / "40-caption-marks-2x.png")
            _c = _c.resize((_c.width * 2, _c.height * 2), _PILImage.LANCZOS)
            _c.save(SHOTS / "40-caption-marks-400pct.png")
            report["screenshots"] += ["40-caption-marks-2x.png", "40-caption-marks-400pct.png"]
            ok(_c.width >= 120 and "ottmark--watcha" in cap["marks"],
               f"caption marks crop at 400%: 「{cap['work']}」 marks {cap['marks']} · source {_c.width}×{_c.height}")
        else:
            ok(False, "caption marks crop: no card with watcha mark found")
        ctxb.close()

        # ═══ Astryx 런타임 · 레이어 점검 ═══
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(200)
        ax = page.evaluate("""async () => {
            const names = [];
            for (const sh of document.styleSheets) {
                try { for (const r of sh.cssRules) if (r.constructor && String(r.constructor.name).includes('Layer') && r.name) names.push(r.name); } catch (e) {}
            }
            const chapters = document.querySelectorAll('#chapterSwitch .astryx-toggle-button').length;
            const themeTokens = getComputedStyle(document.querySelector('.hero__stage')).getPropertyValue('--color-background-body').trim();
            return {
              theme: document.documentElement.getAttribute('data-astryx-theme') || (document.querySelector('[data-astryx-theme]') || {}).getAttribute('data-astryx-theme'),
              toggle: !!document.querySelector('#ottChips .astryx-toggle-button'),
              chapterToggle: chapters,
              toggleGroup: document.querySelectorAll('.astryx-toggle-button-group').length,
              seg: !!document.querySelector('#listFilters .astryx-segmented-control'),
              input: !!document.querySelector('#listFilters .astryx-text-input'),
              drawer: !!document.querySelector('dialog.astryx-drawer'),
              progress: !!document.querySelector('#addOneList .astryx-progress-bar'),
              statusDot: !!document.querySelector('.verdict__kicker .astryx-status-dot'),
              button: document.querySelectorAll('.astryx-button').length,
              chapterButton: !!document.querySelector('.chapter__acts .astryx-button'),
              badge: !!document.querySelector('.chapter__verdict .astryx-badge'),
              table: !!document.querySelector('#tasteApp table.astryx-table'),
              tablist: !!document.querySelector('#tasteApp [role=tablist].astryx-tab-strip'),
              collapsible: !!document.querySelector('#dataApp .astryx-collapsible-trigger'),
              layers: [...new Set(names)],
              themeBgToken: themeTokens,
            };
        }""")
        report["astryx"] = ax
        ok(ax["theme"] == "genrank-cinema" and ax["toggle"] and ax["chapterToggle"] == 9 and ax["toggleGroup"] >= 2 and ax["seg"] and ax["input"] and ax["progress"] and ax["statusDot"] and ax["button"] >= 3 and ax["chapterButton"] and ax["badge"] and ax["table"] and ax["tablist"] and ax["collapsible"],
           f"Astryx runtime components mounted: { {k: v for k, v in ax.items() if k != 'layers'} }")
        ok(ax["layers"] == ["reset", "astryx-base", "astryx-theme", "genrank-overrides"] or set(["reset", "astryx-base", "astryx-theme", "genrank-overrides"]).issubset(set(ax["layers"])),
           f"@layer order declared: {ax['layers']}")
        # 이번 하드런에서 실제로 확인한 열린 컴포넌트 (HoverCard · Popover · Tooltip · Toast · BottomSheet · Drawer)
        mounted = {"hoverCard": hc_ok, "popover": bool(pop), "tooltip": bool(tt and tt["cls"]), "toast": "저장했어요" in toast_txt, "drawer": dw["open"], "bottomSheet": bool(dbox and dbox["sheet"])}
        report["astryx_interactive"] = mounted
        ok(all(mounted.values()), f"interactive Astryx layers verified: {mounted}")

        # ═══ v5: 챕터 키보드 내비게이션 · Ken Burns/crossfade · 인접 백드롭 선로딩 · 카운트 팝 · reduced-motion ═══
        page.evaluate("window.scrollTo(0, 0); if (document.activeElement) document.activeElement.blur();")
        page.wait_for_timeout(350)
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(450)
        kb1 = chapter_state(page)
        page.keyboard.press("ArrowLeft")
        page.wait_for_timeout(450)
        kb2 = chapter_state(page)
        report["keyboard_nav"] = {"right": kb1["active"], "left": kb2["active"], "caption": kb1["caption"]}
        ok(kb1["active"] == 1 and kb1["caption"] == "Breaking Bad" and kb2["active"] == 0 and kb2["caption"] == "갯마을 차차차",
           f"hero keyboard navigation: ArrowRight → chapter {kb1['active'] + 1:02d} “{kb1['caption']}” · ArrowLeft → chapter {kb2['active'] + 1:02d} “{kb2['caption']}”")
        # 아직 입력창 안에서는 화살표가 챕터를 바꾸지 않는다
        page.focus('#listFilters input')
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(250)
        kb3 = chapter_state(page)
        ok(kb3["active"] == kb2["active"], f"typing in the search field does not hijack Arrow keys: active stays chapter {kb3['active'] + 1:02d}")
        page.evaluate("if (document.activeElement) document.activeElement.blur()")

        cine = page.evaluate("""() => {
            const on = document.querySelector('.hero__back.is-on img');
            const back = document.querySelector('.hero__back.is-on');
            const imgs = [...document.querySelectorAll('.hero__backs img')].map(i => ({loading: i.loading, prio: i.getAttribute('fetchpriority'), decoding: i.decoding}));
            const cs = getComputedStyle(on), cb = getComputedStyle(back);
            return {transform: cs.transform, imgDur: cs.transitionDuration, fadeDur: cb.transitionDuration, imgs,
                    activeNo: document.querySelector('.hero__back.is-on').getAttribute('data-chapter')};
        }""")
        report["cinema_motion"] = cine
        ok(cine["transform"] != "none" and "9s" in cine["imgDur"] and "0.95s" in cine["fadeDur"],
           f"hero cinema motion: Ken Burns transition {cine['imgDur']} · crossfade {cine['fadeDur']} · transform {cine['transform'][:28]}…")
        ok(cine["imgs"][0]["prio"] == "high" and cine["imgs"][0]["loading"] == "eager" and cine["imgs"][1]["loading"] == "eager" and cine["imgs"][0]["decoding"] == "async"
           and sum(1 for i in cine["imgs"] if i["loading"] == "lazy") >= 5,
           f"hero backdrop loading: chapter 01 fetchpriority {cine['imgs'][0]['prio']} eager · adjacent 02 {cine['imgs'][1]['loading']} · far chapters lazy {sum(1 for i in cine['imgs'] if i['loading'] == 'lazy')}/{len(cine['imgs'])}")
        # OTT 토글 → 바뀌진 숫자·문장이 npop/swap 애니메이션과 함께 갱신된다
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(120)
        pop = page.evaluate("""() => ({npop: document.querySelectorAll('.verdict__legend b.npop').length, swap: !!document.querySelector('#verdictLine.swap'),
            legend: [...document.querySelectorAll('.verdict__legend b')].map(b => b.textContent), big: document.querySelector('#verdictBig').textContent}) """)
        ok(pop["npop"] == 3 and pop["swap"] and pop["legend"] == ["7", "1", "1"] and pop["big"] == "7", f"tactile count feedback: legend {pop['legend']} · big {pop['big']} · npop {pop['npop']} · line swap {pop['swap']}")
        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(200)

        # below-the-fold 포스터는 lazy + async 로 내려받는다
        lazy = page.evaluate("""() => { const imgs = [...document.querySelectorAll('#allGrid img.card__img')]; return {n: imgs.length, lazy: imgs.filter(i => i.loading === 'lazy').length, async: imgs.filter(i => i.decoding === 'async').length, hi: imgs.filter(i => i.getAttribute('fetchpriority') === 'high').length}; }""")
        ok(lazy["n"] > 20 and lazy["lazy"] == lazy["n"] and lazy["async"] == lazy["n"] and lazy["hi"] == 0,
           f"below-the-fold poster loading: {lazy['lazy']}/{lazy['n']} loading=lazy · {lazy['async']}/{lazy['n']} decoding=async · high-priority below fold {lazy['hi']}")

        # reduced-motion 사용자에게는 Ken Burns·카드 페이드를 끈다
        ctxr = b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        pr = ctxr.new_page(); pr.goto(base + "/index.html", wait_until="networkidle"); pr.wait_for_timeout(500)
        rm = pr.evaluate("""() => { const on = document.querySelector('.hero__back.is-on img'); const cs = getComputedStyle(on); const card = document.querySelector('#topGrid .card'); return {transform: cs.transform, anim: getComputedStyle(card).animationName, back: getComputedStyle(document.querySelector('.hero__back.is-on')).transitionDuration}; }""")
        report["reduced_motion"] = rm
        ok(rm["transform"] == "none" and rm["anim"] == "none", f"prefers-reduced-motion: Ken Burns transform {rm['transform']} · card fade animation {rm['anim']} · crossfade {rm['back']}")
        ctxr.close()

        style_css_v5 = (ROOT / "assets/style.css").read_text(encoding="utf-8")
        ok(":focus-visible" in style_css_v5 and ".card__frame:focus-visible" in style_css_v5 and ".mrow__btn:focus-visible" in style_css_v5 and ".dw__src a:focus-visible" in style_css_v5,
           "v5 focus-visible rings wired on poster frames, add-one rows, drawer source rows and global controls")
        marks_js = json.loads((ROOT / "web/src/logos.json").read_text(encoding="utf-8"))["marks"]
        ok("skewX(-14)" in marks_js["watcha"]["body"] and "M1.8 12.4" in marks_js["wavve"]["body"] and "stroke-width=\"0.9\"" in marks_js["coupangplay"]["body"],
           f"v5 OTT marks: watcha = slanted W (skewX -14°, {marks_js['watcha']['vb']}) · wavve = wave stroke ({marks_js['wavve']['vb']}) · coupangplay wing stroked 0.9")

        # ═══ 정적 HTML 감사 (전 페이지) ═══
        html_files = [ROOT / "index.html"] + sorted((ROOT / "c").glob("*/index.html")) + sorted((ROOT / "w").glob("*/index.html")) + sorted((ROOT / "ott").glob("*/index.html")) + sorted((ROOT / "q").glob("*/index.html")) + [ROOT / "404.html"]
        missing_attr = [str(f.relative_to(ROOT)) for f in html_files if "This product uses the TMDB API but is not endorsed or certified by TMDB." not in f.read_text(encoding="utf-8")]
        ok(len(missing_attr) == 0, f"TMDB attribution present on all {len(html_files)} HTML pages (missing {missing_attr[:3]})")
        home_html = (ROOT / "index.html").read_text(encoding="utf-8")
        ok("SCREEN 01" not in home_html and "themeToggle" not in home_html and "notice__tag" not in home_html, "old multiplex banner / SCREEN 01 / theme toggle removed from index.html")
        ok("다 없다" not in home_html and "assets/app.js" not in home_html and "assets/bundle/genrank.js" in home_html and "assets/enhance.js" in home_html,
           "copy “다 없다” removed + home loads the React/Astryx bundle (assets/bundle/genrank.js) and enhance.js")
        ok('class="brand__frame"' in home_html and 'class="brand__dot"' in home_html and 'viewBox="0 0 32 32"' in home_html and "brand__slash" not in home_html,
           "brand symbol (open viewfinder + dot) in SSR markup")
        ok('class="hero__stage"' in home_html and 'class="hero__back is-on"' in home_html and 'id="chapterSwitch"' in home_html and '<svg class="ottmark' in home_html,
           "SSR carries the v4 cinema hero (stage + backdrop still + chapter switcher + inline vector marks)")
        ok("heroStrip" not in home_html and "strip__cell" not in home_html and "hsplit" not in home_html and "ott-logo" not in home_html and "assets/logos/netflix.png" not in home_html,
           "v3 leftovers (9-cell strip · hsplit · boxed ott-logo) absent from index.html")
        logos_ok = all((ROOT / f"assets/logos/{k}.svg").exists() for k in ["netflix", "tving", "coupangplay", "wavve", "disneyplus", "watcha", "laftel", "youtube"])
        no_png = not any((ROOT / f"assets/logos/{k}.png").exists() for k in ["netflix", "tving", "coupangplay", "wavve", "disneyplus", "watcha", "laftel"])
        fav = (ROOT / "assets/favicon.svg").read_text(encoding="utf-8")
        ok('viewBox="0 0 32 32"' in fav and "M21.5 5H8.5" in fav and logos_ok and no_png and (ROOT / "assets/brand/mark.png").exists() and (ROOT / "assets/apple-touch-icon.png").exists() and (ROOT / "assets/icon-512.png").exists(),
           "favicon.svg + brand assets kept; 8 transparent vector logo SVGs local; old boxed PNG logos removed")
        style_css = (ROOT / "assets/style.css").read_text(encoding="utf-8")
        imp = style_css.count("!important")
        report["important_count"] = imp
        ok(imp <= 6, f"!important suppressed in style.css: {imp} (standard [hidden] + prefers-reduced-motion only) · Astryx skins live in cinema.theme.js components")
        theme_js = (ROOT / "web/src/cinema.theme.js").read_text(encoding="utf-8")
        ok("components:" in theme_js and "'toggle-button'" in theme_js and "'badge'" in theme_js and "astryx theme build" in theme_js,
           "Astryx native theming: cinema.theme.js extends gothicTheme with tokens + components overrides (built via `astryx theme build`)")
        ok((ROOT / "docs/brand/brand-audit-sheet.png").exists() and png_size(ROOT / "docs/brand/brand-audit-sheet.png") is not None, "brand audit sheet (16 / 28 / 200% / app icon / tab) present: docs/brand/brand-audit-sheet.png")
        _tech = re.search(r'<details class="tech">.*?</details>', home_html, re.S)
        _outside = home_html.replace(_tech.group(0), "") if _tech else home_html
        _visible = re.sub(r'<script[^>]*>.*?</script>', '', _outside, flags=re.S)
        _jargon = [w for w in ["실측", "스냅샷", "방법론", "에디션", "한계가치", "매트릭스", "TMDB 미등록", "브랜드 수", "api-snapshot", "4주 가중", "매칭률", "SSG", "JustWatch"] if w in _visible]
        ok(len(_jargon) == 0 and _tech is not None, f"first-level copy free of developer jargon (outside collapsible data-source details): {_jargon}")
        ok("데이터 출처" in home_html and "이 데이터는 어디서 왔나요?" in home_html and "데이터 출처·기술 상세 보기" in home_html, "#data reads as friendly Q&A + collapsible 데이터 출처·기술 상세")
        ok("AI 6곳에 같은 질문을 던져 모은 이번 주 1위예요" in home_html and "AI 6곳이 모두 고른" not in home_html, "v5 hero sub copy is literal about how the ranking is made (same question to 6 AIs)")
        ok("YouTube 무료" not in _visible and "걸러" not in _visible and "시청 정보를 아직" not in _visible and "볼 수 없음" not in _visible,
           "old copy gone from visible home: no “YouTube 무료” / “걸러” / “시청 정보를…” / “볼 수 없음”")
        ok("내 OTT를 눌러 보세요" in home_html and "여러 곳을 함께 골라도 돼요" in home_html, "SSR carries the onboarding hint “내 OTT를 눌러 보세요”")
        _missing = [ref for ref in re.findall(r'(?:href|src)="(?!https?:|#|mailto:)([^"]+)"', home_html) if ref and not (ROOT / ref.split("#")[0]).exists()]
        ok(len(_missing) == 0, f"all local href/src in index.html resolve ({len(_missing)} missing {_missing[:3]})")
        og_home = png_size(ROOT / "og/home.png")
        og_files = list((ROOT / "og").glob("*.png"))
        ok(og_home == (1200, 630) and len(og_files) == 70, f"OG images: {len(og_files)} PNG · home {og_home}")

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
