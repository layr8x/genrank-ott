#!/usr/bin/env python3
"""Responsive + JS error audit & screenshots — 《1위인데, 못 봅니다》 MUBI·Letterboxd dark cinema.

Runs a local HTTP server on contests/genrank-ott, opens the site in Playwright Chromium
(1440×900 · 1280×800 · 390×844), checks:
  · JS console / page errors 0, HTTP >= 400 responses 0
  · horizontal overflow 0 px
  · single container --wrap: 1180px — every section's content edges within 1px
  · Astryx genrank-cinema tokens (bg #0D0E10 · --spacing-4 · --radius-element 8 · --radius-container 12 ·
    --radius-data-key 2 · --size-element-md 32 · focus ring 2px/3px)
  · OTT filter bar stays on ONE line on desktop (1440 / 1280)
  · every <img> complete && naturalWidth > 0 (broken images 0)
  · 2:3 poster grid, grayscale/veil for unavailable posters after selecting 넷플릭스, live count text
  · heatmap sort/column/row interactions, question board tabs, drawer (dialog) open/close, share PNG
  · work detail page with full-bleed backdrop, category / ott / 404 pages
  · friendly UX copy (no developer jargon outside the collapsible technical details), TMDB attribution on all pages
and saves screenshots into docs/screenshots/ + docs/screenshots/audit-report.json.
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
  return {n: chips.length, minTop: Math.min(...tops), maxTop: Math.max(...tops), oneLine: Math.max(...tops) - Math.min(...tops) <= 1,
          labels: chips.map(c => (c.getAttribute('aria-label') || c.textContent).trim()),
          logos: [...new Set([...document.querySelectorAll('#ottChips img.chip__logo')].map(i => i.getAttribute('src')))],
          astryx: chips.filter(c => c.classList.contains('astryx-toggle-button') && c.getAttribute('aria-pressed') !== null).length};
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
        # lazy 이미지를 모두 불러오도록 끝까지 훑은 뒤, 모든 <img> 가 complete 될 때까지 기다린다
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
        page.wait_for_timeout(900)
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
        ff = page.evaluate("""() => ['h1', '.card__title', '#ottChips .astryx-toggle-button', '.livecount', '.sec__title', '.card__where']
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
              h1: cs.getPropertyValue('--text-heading-1-size').trim(),
            };
        }""")
        report["tokens"] = tok
        ok(tok["bg"] == "#0D0E10" and tok["bodyBg"] == "rgb(13, 14, 16)" and tok["wrap"] == "1180px"
           and tok["spacing4"] == "1rem" and tok["radiusElement"] == "8px" and tok["radiusContainer"] == "12px" and tok["radiusDataKey"] == "2px"
           and tok["sizeElemMd"] == "32px" and tok["focusW"] == "2px" and tok["focusOff"] == "3px",
           f"Astryx genrank-cinema tokens applied: {tok}")

        chips1440 = page.evaluate(CHIPS_JS)
        ok(chips1440["oneLine"] and chips1440["n"] == 9 and chips1440["labels"][0] == "전체" and chips1440["labels"][-1] == "구독 없음",
           f"OTT filter bar one line @1440: {chips1440['n']} chips, top {chips1440['minTop']}–{chips1440['maxTop']} → {chips1440['labels']}")
        ok(chips1440["astryx"] == 9 and len(chips1440["logos"]) == 7,
           f"Astryx ToggleButton dock with 7 official OTT logos: astryx buttons {chips1440['astryx']}/9 · logos {chips1440['logos']}")

        fold = page.evaluate("""() => {
            const g = document.querySelector('#topGrid');
            const cards = [...g.querySelectorAll('.card')];
            const r0 = cards[0].getBoundingClientRect(), rf = document.querySelector('.card__frame').getBoundingClientRect();
            const last = cards[cards.length - 1].getBoundingClientRect();
            return {n: cards.length, frameW: Math.round(rf.width), frameH: Math.round(rf.height), ratio: +(rf.width / rf.height).toFixed(3),
                    firstRowBottom: Math.round(r0.bottom), fold: window.innerHeight, gridBottom: Math.round(last.bottom),
                    cols: getComputedStyle(g).gridTemplateColumns.split(' ').length};
        }""")
        report["fold"] = fold
        ok(fold["n"] == 9 and fold["cols"] == 5 and abs(fold["ratio"] - 2 / 3) < 0.02 and fold["firstRowBottom"] <= fold["fold"],
           f"hero poster grid @1440×900: {fold['n']} posters · {fold['cols']} cols · frame {fold['frameW']}×{fold['frameH']} (ratio {fold['ratio']}) · first row bottom {fold['firstRowBottom']}px ≤ fold {fold['fold']}px")

        init = page.evaluate("""() => ({
            live: document.querySelector('#liveCount').innerText.replace(/\\s+/g, ' ').trim(),
            topOn: document.querySelectorAll('#topGrid .card--on').length,
            topFree: document.querySelectorAll('#topGrid .card--free').length,
            topOff: document.querySelectorAll('#topGrid .card--off').length,
            topType: document.querySelectorAll('#topGrid .card--type').length,
            allCards: document.querySelectorAll('#allGrid .card').length,
            listScope: document.querySelector('#listScope').textContent, listCount: document.querySelector('#listCount').textContent,
            img: document.querySelectorAll('#topGrid img.card__img').length,
            ytBadge: (() => { const c = [...document.querySelectorAll('#topGrid .card')].find(x => x.getAttribute('data-work') === 'pinggyego'); return c ? (c.querySelector('.card__badge--free') || {}).innerText : null; })(),
            ytBadgeLogo: (() => { const c = [...document.querySelectorAll('#topGrid .card')].find(x => x.getAttribute('data-work') === 'pinggyego'); return c ? !!(c.querySelector('.card__badge--free img.card__badge-logo')) : false; })(),
            typeText: [...document.querySelectorAll('#allGrid .card--type .card__alt-kicker')].map(e => e.textContent),
            cardLogos: document.querySelectorAll('#topGrid .card__logos img.ott-logo').length,
            cardLogoRows: document.querySelectorAll('#topGrid .card__logos').length,
            brand: (() => { const b = document.querySelector('.nav .brand'); return b ? {mark: !!b.querySelector('.brand__mark'), strong: (b.querySelector('.brand__strong') || {}).textContent || '', rest: (b.querySelector('.brand__rest') || {}).textContent || '', label: b.getAttribute('aria-label') || ''} : null; })(),
            wordBreak: getComputedStyle(document.body).wordBreak,
            touchIcon: (document.querySelector('link[rel="apple-touch-icon"]') || {}).href || '',
            favicon: (document.querySelector('link[rel="icon"]') || {}).getAttribute('href') || '',
        })""")
        report["initial"] = init
        ok("9편 중 8편 볼 수 있어요" in init["live"] and "1편 YouTube 무료" in init["live"], f"default live count: “{init['live']}”")
        ok(init["topOn"] == 8 and init["topFree"] == 1 and init["topOff"] == 0, f"default hero states: on {init['topOn']} · free {init['topFree']} · off {init['topOff']}")
        ok(init["allCards"] == 44 and init["listCount"] == "44편", f"전체 목록 grid: {init['allCards']} cards · {init['listCount']}")
        ok(init["img"] == 9, f"hero posters are real <img>: {init['img']}/9 (typographic frames {init['topType']})")
        ok(init["ytBadge"] and "무료" in init["ytBadge"] and init["ytBadgeLogo"], f"핑계고 poster badge reads “{init['ytBadge']}” with the YouTube logo")
        ok(all(x == "시청 정보 없음" for x in init["typeText"]), f"no-poster works use typographic frame “시청 정보 없음”: {init['typeText']}")
        ok(init["cardLogos"] >= 10 and init["cardLogoRows"] == 9, f"hero poster cards show official OTT logo icons: {init['cardLogos']} logos on {init['cardLogoRows']}/9 cards")
        ok(init["brand"] and init["brand"]["mark"] and init["brand"]["strong"] == "1위인데," and init["brand"]["rest"] == "못 봅니다", f"new brand lockup: [1+slash tile] “1위인데,” + “못 봅니다” ({init['brand']})")
        ok(init["wordBreak"] == "keep-all", f"global word-break: keep-all (computed “{init['wordBreak']}”)")
        ok(init["touchIcon"].endswith("assets/apple-touch-icon.png") and init["favicon"] == "assets/favicon.svg", f"favicon + apple-touch-icon wired: {init['favicon']} · {init['touchIcon'].rsplit('/', 1)[-1]}")
        check_images(page, "home-1440-default")

        page.click('#ottChips button[aria-label="넷플릭스"]')
        page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        check_page(page, "home-1440-netflix")
        nx = page.evaluate("""() => {
            const off = document.querySelector('#topGrid .card--off');
            const img = off ? off.querySelector('.card__img') : null;
            const veil = off ? off.querySelector('.card__veil') : null;
            return {
              live: document.querySelector('#liveCount').innerText.replace(/\\s+/g, ' ').trim(),
              on: document.querySelectorAll('#topGrid .card--on').length,
              free: document.querySelectorAll('#topGrid .card--free').length,
              off: document.querySelectorAll('#topGrid .card--off').length,
              offTitle: off ? off.getAttribute('data-work') : null,
              filter: img ? getComputedStyle(img).filter : null,
              veil: veil ? veil.innerText : null,
              veilOpacity: veil ? getComputedStyle(veil).opacity : null,
              sr: (document.querySelector('#srStatus') || {}).textContent || '',
              pressed: document.querySelector('#ottChips button[aria-label="넷플릭스"]').getAttribute('aria-pressed'),
            };
        }""")
        report["netflix"] = nx
        ok(nx["on"] == 7 and nx["free"] == 1 and nx["off"] == 1, f"넷플릭스 선택 → hero 7 on · 1 free · 1 off ({nx['on']}/{nx['free']}/{nx['off']}, off={nx['offTitle']})")
        ok("9편 중 7편 볼 수 있어요" in nx["live"] and "1편은 볼 수 없어요" in nx["live"], f"live count after 넷플릭스: “{nx['live']}”")
        ok(nx["filter"] and "grayscale(1)" in nx["filter"] and "brightness(0.28)" in nx["filter"], f"unavailable poster dimmed: filter {nx['filter']}")
        ok(nx["veil"] == "볼 수 없음" and float(nx["veilOpacity"]) == 1, f"unavailable poster veil: “{nx['veil']}” opacity {nx['veilOpacity']}")
        ok("넷플릭스" in nx["sr"] and "볼 수 있음 7편" in nx["sr"], f"screen-reader announce: “{nx['sr']}”")
        shot(page, "02-desktop-1440-home-netflix.png")
        check_images(page, "home-1440-netflix")

        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.wait_for_timeout(400)
        page.evaluate("window.scrollBy(0, -80)")
        page.wait_for_timeout(200)
        shot(page, "03-desktop-1440-showtimes.png")
        check_images(page, "home-1440-showtimes")

        page.click('#listFilters [role="radiogroup"][aria-label="상태"] button:has-text("볼 수 없음")')
        page.wait_for_timeout(300)
        miss = page.evaluate("() => ({cards: document.querySelectorAll('#allGrid .card').length, allOff: [...document.querySelectorAll('#allGrid .card')].every(c => c.classList.contains('card--off')), count: document.querySelector('#listCount').textContent})")
        ok(miss["cards"] >= 1 and miss["allOff"] and miss["count"] == str(miss["cards"]) + "편", f"status tab 볼 수 없음 @넷플릭스: {miss['cards']} cards all card--off ({miss['count']})")
        page.click('#listFilters [role="radiogroup"][aria-label="상태"] button:has-text("전체")')
        page.wait_for_timeout(200)

        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(300)
        heat0 = page.inner_text("#heatDetail")
        page.click('.heat__col')
        page.wait_for_timeout(200)
        heat1 = page.inner_text("#heatDetail")
        ok(heat1 != heat0 and "합쳐" in heat1, f"heatmap column click updates detail: “{heat1[:64]}…”")
        page.click('.heat__col')
        page.click('.heat__row')
        page.wait_for_timeout(200)
        heat2 = page.inner_text("#heatDetail")
        ok("곳 중" in heat2, f"heatmap row click updates detail: “{heat2[:64]}…”")
        page.click('[data-heat-sort="split"]')
        first_tr = page.evaluate("() => document.querySelector('.heat tbody tr').getAttribute('data-zero')")
        ok(int(first_tr) >= 1, f"heatmap 의견이 갈린 순 sort: first row zero-count = {first_tr}")
        page.click('.qtile[data-qi="2"]')
        page.wait_for_timeout(200)
        qp = page.evaluate("() => ({vis: [...document.querySelectorAll('.qpanel')].filter(p => !p.hidden).map(p => p.id), sel: document.querySelector('.qtile[aria-selected=true]').getAttribute('data-qi')})")
        ok(qp["vis"] == ["qp-2"] and qp["sel"] == "2", f"question board tab 2 opens panel {qp['vis']} (selected {qp['sel']})")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(200)
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(300)
        shot(page, "05-desktop-1440-taste.png")

        # data section: friendly Q&A + collapsible tech details
        page.evaluate("document.querySelector('#data').scrollIntoView()")
        page.wait_for_timeout(300)
        data_m = page.evaluate("""() => ({
            qa: document.querySelectorAll('#data .qa__item').length,
            techOpen: document.querySelector('#data .tech').open,
            summ: document.querySelector('#data .tech summary').innerText.trim(),
            firstQ: document.querySelector('#data .qa__q').innerText
        })""")
        ok(data_m["qa"] == 6 and data_m["techOpen"] is False and "기술" in data_m["summ"] and data_m["firstQ"].endswith("?"), f"#data friendly Q&A cards + collapsed tech details: {data_m}")
        shot(page, "06-desktop-1440-data.png")
        page.click("#data .tech summary")
        page.wait_for_timeout(200)
        ok(page.evaluate("document.querySelector('#data .tech').open") is True, "#data tech details expands on click")
        shot(page, "07-desktop-1440-data-tech.png")
        page.click("#data .tech summary")
        page.wait_for_timeout(150)

        # share card
        page.evaluate("document.querySelector('#sharecard').scrollIntoView()")
        page.wait_for_timeout(500)
        shot(page, "04-desktop-1440-share.png")
        try:
            with page.expect_download(timeout=20000) as dl:
                page.click("#shareSave")
            d = dl.value
            path = SHOTS / "24-share-card-netflix.png"
            d.save_as(str(path))
            size = png_size(path)
            report["share_png"] = {"name": d.suggested_filename, "size": size, "saved": "24-share-card-netflix.png"}
            report["screenshots"].append("24-share-card-netflix.png")
            ok(size == (1080, 1350) and d.suggested_filename.endswith(".png"), f"share PNG downloaded: {d.suggested_filename} {size} → 24-share-card-netflix.png")
        except Exception as e:
            ok(False, f"share PNG download failed: {e}")
        page.wait_for_timeout(300)
        toast_txt = page.evaluate("() => [...document.querySelectorAll('.astryx-toast')].map(t => t.textContent.trim()).join(' | ')")
        ok("저장했어요" in toast_txt, f"Astryx Toast confirms the save: “{toast_txt[:60]}”")
        shot(page, "25-desktop-1440-toast.png")
        page.click("#shareCopy")
        page.wait_for_timeout(400)
        toast_txt2 = page.evaluate("() => [...document.querySelectorAll('.astryx-toast')].map(t => t.textContent.trim()).join(' | ')")
        ok("복사" in toast_txt2, f"Astryx Toast confirms copy: “{toast_txt2[:60]}”")

        # drawer (dialog) from poster
        page.evaluate("document.querySelector('#topGrid').scrollIntoView()")
        page.wait_for_timeout(200)
        page.click('#topGrid .card__frame')
        page.wait_for_timeout(500)
        dw = page.evaluate("""() => {
            const d = document.querySelector('dialog.astryx-drawer');
            return {
              open: !!(d && d.open), astryx: !!(d && d.classList.contains('astryx-drawer')), modal: !!(d && d.matches(':modal')),
              title: (document.querySelector('#drawerTitle') || {}).textContent,
              hasBackdrop: !!document.querySelector('.dw__hero img'), hasPoster: !!document.querySelector('.dw__poster img'),
              offers: document.querySelectorAll('.dw__offer').length, offerLogos: document.querySelectorAll('.dw__offer img.ott-logo').length,
              focus: document.activeElement.id, inert: document.querySelector('main').inert === true
            };
        }""")
        ok(dw["open"] and dw["astryx"] and dw["modal"] and dw["title"] == "갯마을 차차차" and dw["hasBackdrop"] and dw["hasPoster"] and dw["offers"] >= 1 and dw["offerLogos"] >= 1 and dw["focus"] == "drawerClose" and dw["inert"],
           f"Astryx Drawer (modal dialog) opens from poster: {dw}")
        check_images(page, "home-1440-drawer")
        shot(page, "08-desktop-1440-drawer.png")
        page.keyboard.press("Escape")
        try:
            page.wait_for_function("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }", timeout=3000)
        except Exception:
            pass
        ok(page.evaluate("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }"), "Escape closes Astryx Drawer")

        page.click('#ottChips button[aria-label="전체"]')
        page.wait_for_timeout(200)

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
        ok(chips1280["oneLine"], f"OTT filter bar one line @1280: top {chips1280['minTop']}–{chips1280['maxTop']} px")
        fold1280 = p2.evaluate("() => { const c = document.querySelector('#topGrid .card'); const f = document.querySelector('#topGrid .card__frame').getBoundingClientRect(); return {bottom: Math.round(c.getBoundingClientRect().bottom), vh: innerHeight, frameW: Math.round(f.width), frameH: Math.round(f.height)}; }")
        ok(fold1280["bottom"] <= fold1280["vh"], f"first poster row visible @1280×800: bottom {fold1280['bottom']}px ≤ {fold1280['vh']}px · frame {fold1280['frameW']}×{fold1280['frameH']}")
        shot(p2, "09-desktop-1280-home.png")
        check_images(p2, "home-1280")

        p2.evaluate("document.querySelector('#addone').scrollIntoView()")
        p2.wait_for_timeout(300)
        p2.evaluate("window.scrollBy(0, -70)")
        p2.wait_for_timeout(150)
        shot(p2, "10-desktop-1280-addone.png")
        before = p2.inner_text("#addOneCount")
        p2.click('#addOneList .mrow__btn[data-add-ott="netflix"]')
        p2.wait_for_timeout(300)
        after = p2.evaluate("() => ({count: document.querySelector('#addOneCount').textContent, chips: [...document.querySelectorAll('#addOneNow .mchip')].map(c => c.textContent.trim()), first: document.querySelector('#addOneList .mrow__name').textContent})")
        ok(bool(after["chips"]) and "넷플릭스" in after["chips"][0] and after["first"] != "넷플릭스", f"marginal calculator: 더하기 넷플릭스 → now {after['chips']} · next best {after['first']} · count “{after['count']}” (was “{before}”)")
        addone_m = p2.evaluate("() => ({logos: document.querySelectorAll('#addOneList .mrow__name img.ott-logo').length, thumbs: document.querySelectorAll('#addOneList .mrow__thumb').length, bars: document.querySelectorAll('#addOneList .astryx-progress-bar').length})")
        ok(addone_m["logos"] >= 1 and addone_m["thumbs"] >= 3 and addone_m["bars"] >= 1, f"add-one rows carry OTT logos, mini posters, Astryx ProgressBar: {addone_m}")
        shot(p2, "11-desktop-1280-addone-added.png")
        p2.click('#addOneNow .mchip[data-rm-ott="netflix"]')
        p2.wait_for_timeout(200)

        p2.evaluate("document.querySelector('#taste').scrollIntoView()")
        p2.wait_for_timeout(300)
        shot(p2, "12-desktop-1280-taste.png")

        p2.goto(base + "/w/hometown-cha-cha-cha/", wait_until="networkidle")
        p2.wait_for_timeout(600)
        check_page(p2, "work-1280")
        work = p2.evaluate("""() => {
            const bg = document.querySelector('.bhero__bg img');
            const r = bg ? bg.getBoundingClientRect() : null;
            const poster = document.querySelector('.bhero__poster img');
            return {bg: !!bg, bgW: r ? Math.round(r.width) : 0, bgNW: bg ? bg.naturalWidth : 0, bgComplete: bg ? bg.complete : false,
                    poster: !!poster, posterNW: poster ? poster.naturalWidth : 0, h1: document.querySelector('h1').innerText,
                    offers: document.querySelectorAll('.offer').length, title: document.title};
        }""")
        report["work_page"] = work
        ok(work["bg"] and work["bgComplete"] and work["bgNW"] > 0 and work["bgW"] >= 1280, f"work page full-bleed backdrop: {work['bgW']}px wide · natural {work['bgNW']}px · complete {work['bgComplete']}")
        ok(work["poster"] and work["posterNW"] > 0 and work["offers"] >= 1 and work["h1"] == "갯마을 차차차", f"work page poster + offers: poster {work['poster']} · offers {work['offers']} · h1 “{work['h1']}”")
        check_images(p2, "work-1280")
        shot(p2, "13-desktop-1280-work-detail.png")

        p2.goto(base + "/c/content-tv-anime/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "category-1280")
        shot(p2, "14-desktop-1280-category.png")
        p2.goto(base + "/ott/netflix/", wait_until="networkidle")
        p2.wait_for_timeout(500)
        check_page(p2, "ott-1280")
        shot(p2, "15-desktop-1280-ott-netflix.png")
        p2.goto(base + "/404.html", wait_until="networkidle")
        p2.wait_for_timeout(400)
        check_page(p2, "404-1280")
        shot(p2, "16-desktop-1280-404.png")

        ok(len(errs) == 0, f"desktop 1440 JS errors / bad responses: {len(errs)} {errs[:3]}")
        ok(len(errs2) == 0, f"desktop 1280 JS errors / bad responses: {len(errs2)} {errs2[:3]}")

        # ═══ Mobile 390×844 ═════════════════════════════
        ctx3 = b.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=2, is_mobile=True, has_touch=True)
        p3 = ctx3.new_page()
        errs3 = []
        p3.on("pageerror", lambda e: errs3.append("pageerror: " + str(e)))
        p3.on("console", lambda m: errs3.append("console: " + m.text) if m.type == "error" else None)
        p3.on("response", lambda r: errs3.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
        p3.goto(base + "/index.html", wait_until="networkidle")
        p3.wait_for_timeout(800)
        p3.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check_page(p3, "home-390")
        mfold = p3.evaluate("() => { const g = document.querySelector('#topGrid'); const c = g.querySelector('.card'); const f = g.querySelector('.card__frame').getBoundingClientRect(); return {cols: getComputedStyle(g).gridTemplateColumns.split(' ').length, frameW: Math.round(f.width), frameH: Math.round(f.height), firstBottom: Math.round(c.getBoundingClientRect().bottom), vh: innerHeight}; }")
        ok(mfold["cols"] == 2 and abs(mfold["frameW"] / mfold["frameH"] - 2 / 3) < 0.02, f"mobile 390 hero grid: {mfold['cols']} cols · frame {mfold['frameW']}×{mfold['frameH']} · first row bottom {mfold['firstBottom']} (fold {mfold['vh']})")
        shot(p3, "17-mobile-390-home.png")
        check_images(p3, "home-390")

        p3.click('#ottChips button[aria-label="넷플릭스"]')
        p3.wait_for_timeout(500)
        p3.evaluate("window.scrollTo(0, 0)")
        p3.wait_for_timeout(200)
        check_page(p3, "home-390-netflix")
        mob = p3.evaluate("() => ({live: document.querySelector('#liveCount').innerText.replace(/\\s+/g, ' ').trim(), on: document.querySelectorAll('#topGrid .card--on').length, off: document.querySelectorAll('#topGrid .card--off').length})")
        ok(mob["on"] == 7 and mob["off"] == 1 and "9편 중 7편 볼 수 있어요" in mob["live"], f"mobile 넷플릭스: {mob['on']} on · {mob['off']} off · “{mob['live']}”")
        shot(p3, "18-mobile-390-netflix.png")
        check_images(p3, "home-390-netflix")
        p3.evaluate("document.querySelector('#topGrid').scrollIntoView()")
        p3.wait_for_timeout(200)
        p3.click('#topGrid .card--on .card__frame')
        p3.wait_for_timeout(500)
        dbox = p3.evaluate("() => { const d = document.querySelector('dialog.astryx-drawer'); if (!d) return null; const r = d.getBoundingClientRect(); return {top: Math.round(r.top), bottom: Math.round(r.bottom), w: Math.round(r.width), vw: innerWidth, vh: innerHeight, open: d.open, modal: d.matches(':modal')}; }")
        ok(dbox and dbox["open"] and dbox["modal"] and dbox["w"] <= dbox["vw"] and dbox["bottom"] <= dbox["vh"] + 1, f"mobile Astryx Drawer: {dbox}")
        shot(p3, "19-mobile-390-drawer.png")
        p3.keyboard.press("Escape")
        try:
            p3.wait_for_function("() => { const d = document.querySelector('dialog.astryx-drawer'); return !d || !d.open; }", timeout=3000)
        except Exception:
            pass
        p3.wait_for_timeout(200)
        p3.evaluate("document.querySelector('#list').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "20-mobile-390-showtimes.png")
        p3.evaluate("document.querySelector('#addone').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "21-mobile-390-addone.png")
        p3.evaluate("document.querySelector('#taste').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "22-mobile-390-taste.png")
        p3.evaluate("document.querySelector('#data').scrollIntoView()")
        p3.wait_for_timeout(300)
        shot(p3, "23-mobile-390-data.png")
        check_images(p3, "home-390-bottom")
        ok(len(errs3) == 0, f"mobile 390 JS errors / bad responses: {len(errs3)} {errs3[:3]}")

        # ═══ 브랜드 로고 200% 확대 크롭 (헤더) ═══
        ctxb = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR", device_scale_factor=2)
        pb = ctxb.new_page()
        pb.goto(base + "/index.html", wait_until="networkidle")
        pb.wait_for_timeout(700)
        bb = pb.evaluate("() => { const b = document.querySelector('.nav .brand').getBoundingClientRect(); return {x: b.x, y: b.y, w: b.width, h: b.height}; }")
        clip = {"x": max(0, bb["x"] - 16), "y": 0, "width": bb["w"] + 32, "height": 60}
        pb.screenshot(path=str(SHOTS / "27-header-brand-2x.png"), clip=clip)
        from PIL import Image as _PILImage
        _im = _PILImage.open(SHOTS / "27-header-brand-2x.png")
        _im.resize((_im.width * 2, _im.height * 2), _PILImage.LANCZOS).save(SHOTS / "27-brand-200pct.png")
        report["screenshots"] += ["27-header-brand-2x.png", "27-brand-200pct.png"]
        ok(_im.width >= 300 and bb["w"] > 120, f"header brand crop captured at 2x → 200% (source {_im.width}×{_im.height}, brand {round(bb['w'])}px wide)")
        ctxb.close()

        # ═══ Astryx 런타임 · 레이어 점검 ═══
        ax = page.evaluate("""() => {
            const names = [];
            for (const sh of document.styleSheets) {
                try { for (const r of sh.cssRules) if (r.constructor && String(r.constructor.name).includes('Layer') && r.name) names.push(r.name); } catch (e) {}
            }
            return {
              theme: document.documentElement.getAttribute('data-astryx-theme'),
              toggle: !!document.querySelector('#ottChips .astryx-toggle-button'),
              seg: !!document.querySelector('#listFilters .astryx-segmented-control'),
              input: !!document.querySelector('#listFilters .astryx-text-input'),
              drawer: !!document.querySelector('dialog.astryx-drawer'),
              progress: !!document.querySelector('#addOneList .astryx-progress-bar'),
              toastSeen: window.__toastSeen || false,
              layers: [...new Set(names)],
            };
        }""")
        report["astryx"] = ax
        ok(ax["theme"] == "genrank-cinema" and ax["toggle"] and ax["seg"] and ax["input"] and ax["progress"] and ax["drawer"],
           f"Astryx runtime components mounted: {ax}")
        ok(ax["layers"] == ["reset", "astryx-base", "astryx-theme", "genrank-overrides"] or set(["reset", "astryx-base", "astryx-theme", "genrank-overrides"]).issubset(set(ax["layers"])),
           f"@layer order declared: {ax['layers']}")

        # ═══ 정적 HTML 감사 (전 페이지) ═════════════════════
        html_files = [ROOT / "index.html"] + sorted((ROOT / "c").glob("*/index.html")) + sorted((ROOT / "w").glob("*/index.html")) + sorted((ROOT / "ott").glob("*/index.html")) + sorted((ROOT / "q").glob("*/index.html")) + [ROOT / "404.html"]
        missing_attr = [str(f.relative_to(ROOT)) for f in html_files if "This product uses the TMDB API but is not endorsed or certified by TMDB." not in f.read_text(encoding="utf-8")]
        ok(len(missing_attr) == 0, f"TMDB attribution present on all {len(html_files)} HTML pages (missing {missing_attr[:3]})")
        home_html = (ROOT / "index.html").read_text(encoding="utf-8")
        ok("SCREEN 01" not in home_html and "themeToggle" not in home_html and "notice__tag" not in home_html, "old multiplex banner / SCREEN 01 / theme toggle removed from index.html")
        ok("다 없다" not in home_html and "assets/app.js" not in home_html and "assets/bundle/genrank.js" in home_html and "assets/enhance.js" in home_html,
           "copy “다 없다” removed + home loads the React/Astryx bundle (assets/bundle/genrank.js) and enhance.js")
        ok("4칸" not in home_html and 'class="brand__mark"' in home_html and 'viewBox="0 0 48 48"' in home_html, "new brand symbol (1 + slash tile) replaces the old 4-pane window mark")
        ok((ROOT / "assets/logos/netflix.png").exists() and (ROOT / "assets/logos/youtube.svg").exists() and (ROOT / "assets/brand/mark.png").exists() and (ROOT / "assets/apple-touch-icon.png").exists(),
           "local bundle: 7 OTT logos + YouTube mark + brand mark + apple-touch-icon")
        _tech = re.search(r'<details class="tech">.*?</details>', home_html, re.S)
        _outside = home_html.replace(_tech.group(0), "") if _tech else home_html
        # 내장 JSON(dataset) 제외한 보이는 글만 검사
        _visible = re.sub(r'<script[^>]*>.*?</script>', '', _outside, flags=re.S)
        _jargon = [w for w in ["실측", "스냅샷", "방법론", "에디션", "한계가치", "매트릭스", "TMDB 미등록", "브랜드 수", "api-snapshot"] if w in _visible]
        ok(len(_jargon) == 0 and _tech is not None, f"first-level copy free of developer jargon (outside collapsible tech details): {_jargon}")
        ok("출처와 안내" in home_html and "어디서 가져왔고" in home_html and "기술·출처 상세 보기" in home_html, "#data reads as friendly Q&A with collapsible 기술·출처 상세")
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
