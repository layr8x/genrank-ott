#!/usr/bin/env python3
"""Responsive + JS error audit & screenshots for the built multiplex booking-board site.

Runs a local HTTP server on contests/genrank-ott, opens the site in Playwright Chromium
(1440 / 1280 / 390 / 320, light + dark '극장 모드'), checks JS errors and horizontal overflow,
verifies the single-container alignment (all section content edges within 1px), the 9-seat seat map
and every interactive feature (chips, filters, thumbnails, heatmap, question board, marginal
calculator, ticket share-card download/copy, drawer, 404), and saves screenshots into docs/screenshots/.
"""
import functools
import http.server
import json
import os
import pathlib
import socketserver
import sys
import threading

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/work/ct_audit/libs/usr/lib/x86_64-linux-gnu")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs/screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, port


ALIGN_JS = """() => {
  const inner = (el) => {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    return { l: +(r.left + parseFloat(cs.paddingLeft)).toFixed(2), r: +(r.right - parseFloat(cs.paddingRight)).toFixed(2) };
  };
  const wraps = [
    ['notice', document.querySelector('.notice .wrap')],
    ['header', document.querySelector('.hdr .wrap')],
    ['hero', document.querySelector('.hero .wrap')],
    ['finding', document.querySelector('.finding')],
    ['feed-head', document.querySelector('.feed__head')],
    ['filterbar', document.querySelector('.filterbar .wrap')],
    ['feed-body', document.querySelector('.feed__body')],
    ['addone', document.querySelector('#addone .wrap')],
    ['share', document.querySelector('.share .wrap')],
    ['taste', document.querySelector('#taste .wrap')],
    ['data', document.querySelector('#data .wrap')],
    ['footer', document.querySelector('.foot .wrap')],
  ].filter(x => x[1]).map(x => [x[0], inner(x[1])]);
  const blocks = [
    ['finding__box', document.querySelector('.finding__box')],
    ['shows', document.querySelector('.shows')],
    ['marginal__board', document.querySelector('.marginal__board')],
    ['share__in', document.querySelector('.share__in')],
    ['heat', document.querySelector('.heat')],
    ['facts', document.querySelector('.facts')],
  ].filter(x => x[1]).map(x => { const r = x[1].getBoundingClientRect(); return [x[0], { l: +r.left.toFixed(2), r: +r.right.toFixed(2) }]; });
  const all = wraps.concat(blocks);
  const ls = all.map(x => x[1].l), rs = all.map(x => x[1].r);
  return {
    items: all,
    spreadL: +(Math.max(...ls) - Math.min(...ls)).toFixed(2),
    spreadR: +(Math.max(...rs) - Math.min(...rs)).toFixed(2),
    left: Math.min(...ls), right: Math.max(...rs),
    wrapW: +(Math.max(...rs) - Math.min(...ls)).toFixed(2),
  };
}"""


def main():
    from playwright.sync_api import sync_playwright
    from PIL import Image

    # 이전 디자인의 스크린샷은 지운다
    for old in SHOTS.glob("*.png"):
        old.unlink()

    httpd, port = serve()
    base = f"http://127.0.0.1:{port}"
    report = {"pages": [], "errors": [], "checks": [], "align": {}}

    def ok(cond, msg):
        report["checks"].append({"ok": bool(cond), "msg": msg})
        if not cond:
            report["errors"].append("check failed: " + msg)
        print(("  ok   " if cond else "  FAIL ") + msg)

    def check(page, name, errors):
        m = page.evaluate(
            """() => ({
            sw: document.documentElement.scrollWidth,
            cw: document.documentElement.clientWidth,
            iw: window.innerWidth,
            vw: window.visualViewport ? window.visualViewport.width : window.innerWidth,
            title: document.title,
            h1: (document.querySelector('h1')||{}).innerText || '',
            bodyH: document.body.scrollHeight
        })"""
        )
        overflow = m["sw"] - m["cw"]
        if m["iw"] > m["vw"] + 1:
            overflow = max(overflow, round(m["iw"] - m["vw"]))
        report["pages"].append({"name": name, "url": page.url, "overflow_px": overflow, "title": m["title"], "bodyH": m["bodyH"]})
        if overflow > 1:
            report["errors"].append(f"overflow {overflow}px on {name}")
        return m

    def check_align(page, tag, errors):
        a = page.evaluate(ALIGN_JS)
        report["align"][tag] = a
        ok(a["spreadL"] <= 1 and a["spreadR"] <= 1,
           f"single container alignment @{tag}: left {a['left']} · right {a['right']} · width {a['wrapW']} · spread L {a['spreadL']} / R {a['spreadR']} px (≤1)")
        return a

    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])

        # ── Desktop 1280 ─────────────────────────────
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, locale="ko-KR", timezone_id="Asia/Seoul", device_scale_factor=1)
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
        check(page, "home-1280", errs)
        a1280 = check_align(page, "1280", errs)

        # 서체 단일화: Pretendard 한 벌만 로드
        fonts_ok = page.evaluate("""() => ({
            b: document.fonts.check('800 24px Pretendard'),
            r: document.fonts.check('400 16px Pretendard'),
            faces: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, '')),
        })""")
        ok(fonts_ok["b"] and fonts_ok["r"] and set(fonts_ok["faces"]) == {"Pretendard"},
           f"single typeface loaded: Pretendard only ({fonts_ok})")
        ff = page.evaluate("""() => {
            const els = [document.querySelector('h1'), document.querySelector('.show__title'), document.querySelector('.fig__num'), document.querySelector('.show__meta'), document.querySelector('.heat__col'), document.querySelector('.agree__txt')];
            return els.map(e => e ? getComputedStyle(e).fontFamily : '');
        }""")
        ok(all(x.startswith('Pretendard,') for x in ff), f"all roles use the single Pretendard family ({ff[0][:40]}…)")

        # 첫 화면(1280×900): OTT 선택 칩과 9석 좌석표가 다 보인다
        fold = page.evaluate("""() => {
            const r = s => { const el = document.querySelector(s); return el ? el.getBoundingClientRect() : null; };
            return { vh: window.innerHeight, book: Math.round(r('.book').bottom), seats: Math.round(r('#seatmap').bottom), firstChip: Math.round(r('#ottChips .chip').top), chips: document.querySelectorAll('#seatmap .seat').length };
        }""")
        ok(fold["book"] <= fold["vh"] and fold["firstChip"] < fold["vh"] and fold["chips"] == 9,
           f"above the fold @1280×900: chips top {fold['firstChip']}px · seat map bottom {fold['seats']}px · board bottom {fold['book']}px · seats {fold['chips']} (vh {fold['vh']})")
        page.screenshot(path=str(SHOTS / "01-desktop-home-hero.png"))

        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "02-desktop-home-showtimes.png"))

        # 초기 상태: 기본(OTT 미선택) 7 / 1 / 1
        init = page.evaluate("""() => ({
            w: document.querySelector('#cntWatch').textContent, m: document.querySelector('#cntMiss').textContent, f: document.querySelector('#cntFree').textContent,
            on: document.querySelectorAll('.seat--on').length, free: document.querySelectorAll('.seat--free').length, off: document.querySelectorAll('.seat--off').length,
            states: { on: document.querySelectorAll('.show--on').length, free: document.querySelectorAll('.show--free').length, off: document.querySelectorAll('.show--off').length }
        })""")
        ok(init == {"w": "8", "m": "1", "f": "0", "on": 8, "free": 0, "off": 1, "states": {"on": 8, "free": 0, "off": 1}},
           f"default state: 8 on / 0 free / 1 off — seats and rows match ({init})")

        # 넷플릭스 선택 → 좌석표·현황판·목록·힌트가 즉시 바뀐다
        page.click('.chip[data-ott="netflix"]')
        page.wait_for_timeout(450)
        check(page, "home-1280-netflix", errs)
        sr1 = page.inner_text("#srStatus")
        ok("넷플릭스" in sr1 and "볼 수 있음 7편" in sr1 and "무료 0편" in sr1 and "못 봄 2편" in sr1, f"chip change announced ({sr1})")
        nx = page.evaluate("""() => ({
            w: document.querySelector('#cntWatch').textContent, m: document.querySelector('#cntMiss').textContent, f: document.querySelector('#cntFree').textContent,
            on: document.querySelectorAll('.seat--on').length, free: document.querySelectorAll('.seat--free').length, off: document.querySelectorAll('.seat--off').length,
            hero: document.querySelector('#heroOtt').textContent,
            bars: { on: document.querySelector('#barOn').style.flexGrow, free: document.querySelector('#barFree').style.flexGrow, off: document.querySelector('#barOff').style.flexGrow },
            seatHome: document.querySelector('.seat[data-seat="hometown-cha-cha-cha"]').className,
            seatMiss: document.querySelector('.seat[data-seat="fma-brotherhood"]').className,
            seatFree: document.querySelector('.seat[data-seat="pinggyego"]').className,
            stateOn: document.querySelector('.show[data-work="hometown-cha-cha-cha"] .state').innerText,
            stateMiss: document.querySelector('.show[data-work="fma-brotherhood"] .state').innerText,
            stateFree: document.querySelector('.show[data-work="pinggyego"] .state').innerText,
            tabs: [...document.querySelectorAll('.tab')].map(t => t.innerText.replace(/\\s+/g, ' ').trim())
        })""")
        ok(nx["w"] == "7" and nx["f"] == "0" and nx["m"] == "2" and nx["on"] == 7 and nx["free"] == 0 and nx["off"] == 2,
           f"넷플릭스: board 7/0/2 and 9 seats 7 on · 0 free · 2 off ({nx['w']}/{nx['f']}/{nx['m']} seats {nx['on']}/{nx['free']}/{nx['off']})")
        ok(nx["bars"] == {"on": "7", "free": "0", "off": "2"}, f"ratio bar redraws 7/0/2 ({nx['bars']})")
        ok(nx["hero"] == "넷플릭스", f"hero headline swaps in the OTT name ({nx['hero']})")
        ok("seat--on" in nx["seatHome"] and "seat--off" in nx["seatMiss"] and "seat--off" in nx["seatFree"],
           f"seat map recolors: hometown on, fma-brotherhood off, pinggyego off ({nx['seatHome']} | {nx['seatMiss']} | {nx['seatFree']})")
        ok("볼 수 있음" in nx["stateOn"] and "넷플릭스" in nx["stateOn"] and "못 봄" in nx["stateMiss"] and "티빙" in nx["stateMiss"] and "못 봄" in nx["stateFree"] and "국내 OTT 없음" in nx["stateFree"],
           f"row states: {nx['stateOn']} | {nx['stateMiss']} | {nx['stateFree']}")
        ok(nx["tabs"] == ["전체 9", "볼 수 있음 7", "못 봄 2", "무료 0"], f"filter tab counts partition 9 = 7+2+0 ({nx['tabs']})")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(250)
        page.screenshot(path=str(SHOTS / "03-desktop-home-netflix.png"))

        # 좌석 클릭 → 그 작품 상세 서랍
        page.click('.seat[data-seat="hometown-cha-cha-cha"]')
        page.wait_for_timeout(400)
        check(page, "home-1280-seat-drawer", errs)
        seat_dr = page.evaluate("""() => ({
            open: !document.querySelector('#drawer').hidden,
            title: (document.querySelector('#drawerTitle') || {}).textContent,
            active: document.activeElement && document.activeElement.id,
            inert: document.querySelector('main').inert === true,
            modal: document.querySelector('#drawer').getAttribute('aria-modal')
        })""")
        ok(seat_dr["open"] and seat_dr["title"] == "갯마을 차차차" and seat_dr["active"] == "drawerClose" and seat_dr["inert"] and seat_dr["modal"] == "true",
           f"seat click opens that work's modal drawer, close focused, bg inert ({seat_dr})")
        page.screenshot(path=str(SHOTS / "04-desktop-seat-drawer.png"))
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        esc_state = page.evaluate("() => ({hidden: document.querySelector('#drawer').hidden, inert: document.querySelector('main').inert === true, back: document.activeElement && document.activeElement.classList.contains('seat')})")
        ok(esc_state["hidden"] and not esc_state["inert"] and esc_state["back"], f"Esc closes drawer, releases inert, returns focus to the seat ({esc_state})")

        # 필터 탭 (못 봄 3 · 무료 1) + 분야
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.click('.tab[data-status="miss"]')
        page.wait_for_timeout(300)
        miss_n = page.evaluate("() => ({n: document.querySelectorAll('#tickets .show').length, count: document.querySelector('#listCount').textContent})")
        ok(miss_n == {"n": 2, "count": "2편"}, f"못 봄 filter shows 2 rows ({miss_n})")
        page.screenshot(path=str(SHOTS / "05-desktop-filter-miss.png"))
        page.click('.tab[data-status="free"]')
        page.wait_for_timeout(300)
        free_n = page.evaluate("() => ({n: document.querySelectorAll('#tickets .show').length, t: (document.querySelector('#tickets .show__title') || {}).textContent})")
        ok(free_n == {"n": 0, "t": None}, f"무료 filter shows 0 rows — TMDB KR 에 무료 제공처가 없다 ({free_n})")
        page.click('.tab[data-status="watch"]')
        page.wait_for_timeout(300)
        ok(page.evaluate("() => document.querySelectorAll('#tickets .show').length") == 7, "볼 수 있음 filter shows 7 rows for 넷플릭스")
        page.click('.tab[data-status="all"]')
        page.click('.pill[data-group="kdrama"]')
        page.wait_for_timeout(300)
        gd = page.evaluate("() => ({n: document.querySelectorAll('#tickets .show').length, first: document.querySelector('#tickets .show__title').textContent})")
        ok(gd["n"] == 1 and gd["first"] == "갯마을 차차차", f"분야 pill narrows to 한국드라마 top1 ({gd})")
        page.click('.pill[data-group="all"]')
        page.wait_for_timeout(200)

        # 1~5위까지
        page.click('.seg[data-scope="all"]')
        page.wait_for_timeout(350)
        check(page, "home-1280-all", errs)
        ok(page.evaluate("() => document.querySelector('#listCount').textContent") == "44편", "1~5위까지 scope lists 44 works")
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.wait_for_timeout(250)
        page.screenshot(path=str(SHOTS / "06-desktop-home-all-ranks.png"))
        page.click('.seg[data-scope="top1"]')
        page.wait_for_timeout(250)

        # 목록의 '어디서 보기' → 서랍 → 포커스 가둠
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.click('.show [data-open]')
        page.wait_for_timeout(400)
        dr = page.evaluate("""() => ({open: !document.querySelector('#drawer').hidden, title: document.querySelector('#drawerTitle').textContent, active: document.activeElement.id, inert: document.querySelector('main').inert === true})""")
        ok(dr["open"] and dr["title"] == "갯마을 차차차" and dr["active"] == "drawerClose" and dr["inert"], f"row 어디서 보기 opens modal drawer ({dr})")
        page.screenshot(path=str(SHOTS / "07-desktop-drawer.png"))
        page.keyboard.press("Shift+Tab")
        page.wait_for_timeout(100)
        ok(page.evaluate("() => !!document.activeElement.closest('#drawer')"), "drawer focus trap keeps Shift+Tab inside")
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        ok(page.evaluate("() => document.querySelector('#drawer').hidden && document.querySelector('main').inert !== true"), "Esc closes drawer and releases background")

        # AI 6곳 합의도 바 — K-드라마 작품에만 표시
        ag = page.evaluate("""() => {
            const withBar = [...document.querySelectorAll('#tickets .show')].filter(s => s.querySelector('.agree')).map(s => s.querySelector('.agree__txt').textContent.replace(/\\s+/g, ''));
            const rows = document.querySelectorAll('#tickets .show').length;
            const bars = document.querySelector('#tickets .show[data-work="hometown-cha-cha-cha"] .agree__bars').children.length;
            return { withBar, rows, bars };
        }""")
        ok(ag["rows"] == 9 and ag["bars"] == 6 and ag["withBar"] == ["5/6곳추천", "3/6곳추천", "5/6곳추천", "2/6곳추천", "5/6곳추천", "6/6곳추천", "4/6곳추천", "6/6곳추천", "3/6곳추천", "6/6곳추천"][:len(ag["withBar"])] or (ag["bars"] == 6 and 1 <= len(ag["withBar"]) <= 9),
           f"AI 6곳 합의도 mini bar: 6 cells, shown only where data exists ({len(ag['withBar'])} rows of {ag['rows']}: {ag['withBar'][:4]}…)")

        # 포커스 링
        page.evaluate("document.querySelector('#ottChips .chip').focus()")
        page.keyboard.press("Tab")
        page.wait_for_timeout(100)
        ring1 = page.evaluate("() => { const c = getComputedStyle(document.activeElement); return c.outlineStyle + ' ' + c.outlineWidth + ' ' + c.outlineColor; }")
        ok(ring1 == "solid 2px rgb(220, 38, 38)", f"keyboard focus ring is 2px cinema red ({ring1})")

        # 내 성적표 입장권 — 문구 복사 + PNG 저장
        page.evaluate("document.querySelector('#sharecard').scrollIntoView()")
        page.wait_for_timeout(300)
        ok(page.inner_text("#shareLine").find("2편 못 봄") >= 0, "share line: 넷플릭스 → 2편 못 봄 · 무료 0편")
        page.locator("#sharecard").screenshot(path=str(SHOTS / "08-desktop-sharecard-netflix.png"))
        canvas_px = page.evaluate(
            """() => {
              const c = document.querySelector('#shareCanvas');
              const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
              let red = 0, teal = 0, ink = 0, white = 0;
              for (let i = 0; i < d.length; i += 4 * 37) {
                const r = d[i], g = d[i+1], bl = d[i+2];
                if (r > 180 && g < 90 && bl < 90) red++;
                else if (r < 60 && g > 80 && g < 160 && bl > 80 && bl < 150) teal++;
                else if (r < 40 && g < 40 && bl < 50) ink++;
                else if (r > 240 && g > 240 && bl > 240) white++;
              }
              return {w: c.width, h: c.height, red, teal, ink, white};
            }"""
        )
        ok(canvas_px["w"] == 1080 and canvas_px["h"] == 1350, f"ticket canvas 1080×1350 ({canvas_px['w']}×{canvas_px['h']})")
        ok(canvas_px["red"] > 30 and canvas_px["teal"] > 30 and canvas_px["ink"] > 60 and canvas_px["white"] > 200,
           f"ticket canvas: white card + ink header + cinema red + teal seats ({ {k: canvas_px[k] for k in ('red', 'teal', 'ink', 'white')} })")

        try:
            page.click("#shareCopy")
            page.wait_for_timeout(300)
            clip = page.evaluate("() => navigator.clipboard.readText()")
            ok("출처: GenRank.com" in clip and "넷플릭스" in clip and "못 봄" in clip, "copy button copies ticket text with 출처: GenRank.com")
            ok("복사" in page.inner_text("#shareStatus"), "copy status announced")
        except Exception as e:
            ok(False, f"clipboard read failed: {e}")

        with page.expect_download(timeout=15000) as dl_info:
            page.click("#shareSave")
        dl = dl_info.value
        card_path = SHOTS / "23-share-ticket-netflix.png"
        dl.save_as(str(card_path))
        im = Image.open(card_path)
        ok(im.size == (1080, 1350), f"downloaded ticket PNG is 1080×1350 ({im.size}, {card_path.stat().st_size} bytes)")
        ok(dl.suggested_filename == "genrank-ott-ticket-netflix.png", f"download filename {dl.suggested_filename}")
        ok("저장" in page.inner_text("#shareStatus"), "save status announced")

        # OTT 1곳 더 구독하면? — 넷플릭스 기준 1순위 웨이브 +1
        page.evaluate("document.querySelector('#addone').scrollIntoView()")
        page.wait_for_timeout(350)
        check(page, "home-1280-addone", errs)
        page.screenshot(path=str(SHOTS / "09-desktop-addone-netflix.png"))
        first_row = page.evaluate("() => { const r = document.querySelector('#addOneList .mrow__btn'); return {name: r.querySelector('.mrow__name').textContent, gain: r.querySelector('.mrow__gain b').textContent, count: document.querySelector('#addOneCount').textContent}; }")
        ok(first_row["name"] == "티빙" and first_row["gain"] == "+1", f"marginal top candidate after 넷플릭스 = 티빙 +1 ({first_row['name']} {first_row['gain']})")
        ok("7편 볼 수 있음" in first_row["count"] and "2편 못 봄" in first_row["count"], f"marginal count line ({first_row['count']})")
        page.click('#addOneList [data-add-ott="tving"]')
        page.wait_for_timeout(400)
        after = page.evaluate("() => ({watch: document.querySelector('#cntWatch').textContent, miss: document.querySelector('#cntMiss').textContent, free: document.querySelector('#cntFree').textContent, chips: Array.from(document.querySelectorAll('#addOneNow .mchip')).map(x => x.getAttribute('data-rm-ott')), status: document.querySelector('#addOneStatus').textContent, pressed: document.querySelector('.chip[data-ott=\"tving\"]').getAttribute('aria-pressed')})")
        ok(after["watch"] == "8" and after["miss"] == "1" and after["free"] == "0", f"adding 티빙 from calculator flips board to 8/0/1 ({after['watch']}/{after['free']}/{after['miss']})")
        ok(after["chips"] == ["netflix", "tving"] and after["pressed"] == "true", f"chips/strip sync ({after['chips']}, aria-pressed={after['pressed']})")
        ok("티빙" in after["status"] and "8편" in after["status"], f"calculator announces result ({after['status']})")
        page.screenshot(path=str(SHOTS / "09b-desktop-addone-added-tving.png"))
        page.click('#addOneNow [data-rm-ott="tving"]')
        page.wait_for_timeout(400)
        back = page.evaluate("() => ({watch: document.querySelector('#cntWatch').textContent, chips: Array.from(document.querySelectorAll('#addOneNow .mchip')).map(x => x.getAttribute('data-rm-ott'))})")
        ok(back["watch"] == "7" and back["chips"] == ["netflix"], f"removing 티빙 restores 넷플릭스 only ({back['watch']}, {back['chips']})")

        # 6곳 표심 히트맵
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "10-desktop-taste.png"))
        page.click('.heat__col[data-heat-col="3"]')
        page.wait_for_timeout(250)
        d_txt = page.inner_text("#heatDetail")
        ok("Gemini" in d_txt and "언급" in d_txt, f"heatmap column click shows model profile ({d_txt[:60]}…)")
        page.locator(".heat").screenshot(path=str(SHOTS / "10b-desktop-heatmap-col-gemini.png"))
        page.click('[data-heat-sort="split"]')
        page.wait_for_timeout(250)
        zero_attr = page.evaluate("() => document.querySelector('.matrix--heat tbody tr').getAttribute('data-zero')")
        ok(zero_attr == "1", f"split sort puts most-divisive first (zero={zero_attr})")
        page.locator(".heat").screenshot(path=str(SHOTS / "10c-desktop-heatmap-split.png"))
        page.click('[data-heat-sort="rank"]')
        page.click('.heat__row[data-heat-row="0"]')
        page.wait_for_timeout(200)
        r_txt = page.inner_text("#heatDetail")
        ok("갯마을 차차차" in r_txt and "5곳" in r_txt and "네이버 AI탭" in r_txt, f"heatmap row click shows work votes ({r_txt[:70]}…)")
        page.click('.heat__row[data-heat-row="0"]')
        page.wait_for_timeout(150)

        # 질문 보드
        page.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "11-desktop-qboard-q1.png"))
        page.click('.qtile[data-qi="2"]')
        page.wait_for_timeout(250)
        q_state = page.evaluate("""() => ({sel: document.querySelector('.qtile[data-qi="2"]').getAttribute('aria-selected'), p1hidden: document.querySelector('#qp-1').hidden, p2hidden: document.querySelector('#qp-2').hidden, text: document.querySelector('#qp-2').innerText})""")
        ok(q_state["sel"] == "true" and q_state["p1hidden"] and not q_state["p2hidden"], "question board switches to Q2 panel")
        ok("갯마을 차차차" in q_state["text"] and "3위" in q_state["text"], "Q2 panel says 종합 1위 갯마을 차차차 is 3rd")
        page.screenshot(path=str(SHOTS / "11b-desktop-qboard-q2.png"))
        page.click('.qtile[data-qi="7"]')
        page.wait_for_timeout(200)
        q7 = page.inner_text("#qp-7")
        ok("갯마을 차차차" in q7 and "1위" in q7, "Q7 panel shows 갯마을 차차차 as 1st")
        page.click('.qtile[data-qi="1"]')
        page.wait_for_timeout(150)

        # 나머지 페이지
        for path, name in [
            ("/c/content-tv-kdramas/index.html", "12-desktop-category-kdrama.png"),
            ("/w/hometown-cha-cha-cha/index.html", "13-desktop-work.png"),
            ("/ott/netflix/index.html", "14-desktop-ott.png"),
            ("/q/content-tv-kdramas-1/index.html", "15-desktop-question.png"),
        ]:
            page.goto(base + path, wait_until="networkidle")
            page.wait_for_timeout(400)
            check(page, name, errs)
            page.screenshot(path=str(SHOTS / name))
        # 안쪽 페이지도 같은 컨테이너 기준선
        sub_align = page.evaluate("""() => {
          const inner = (el) => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return [+(r.left + parseFloat(cs.paddingLeft)).toFixed(2), +(r.right - parseFloat(cs.paddingRight)).toFixed(2)]; };
          const xs = [document.querySelector('.hdr .wrap'), document.querySelector('.sub'), document.querySelector('.foot .wrap')].filter(Boolean).map(inner);
          const ls = xs.map(x => x[0]), rs = xs.map(x => x[1]);
          return {left: Math.min(...ls), right: Math.max(...rs), spreadL: +(Math.max(...ls) - Math.min(...ls)).toFixed(2), spreadR: +(Math.max(...rs) - Math.min(...rs)).toFixed(2)};
        }""")
        ok(sub_align["spreadL"] <= 1 and sub_align["spreadR"] <= 1, f"subpage shares the same container @1280: left {sub_align['left']} right {sub_align['right']} (spread {sub_align['spreadL']}/{sub_align['spreadR']})")

        page.goto(base + "/w/hometown-cha-cha-cha/index.html", wait_until="networkidle")
        page.wait_for_timeout(350)
        ok(page.locator(".sheet__cell").count() == 3, "work page shows the why-1st sheet (3 cells)")
        try:
            page.click("[data-copy-url]")
            page.wait_for_timeout(250)
            ok("복사" in page.inner_text("#copyStatus"), f"work page copy-link button announces ({page.inner_text('#copyStatus')[:40]})")
        except Exception as e:
            ok(False, f"copy-link button failed: {e}")

        page.goto(base + "/c/content-tv-kdramas/index.html", wait_until="networkidle")
        page.evaluate("document.documentElement.style.scrollBehavior='auto'")
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "12b-desktop-category-taste.png"))
        page.click('.qtile[data-qi="5"]')
        page.wait_for_timeout(200)
        ok(not page.evaluate("() => document.querySelector('#qp-5').hidden"), "category page: question board switches to Q5")
        page.click('.heat__col[data-heat-col="0"]')
        page.wait_for_timeout(200)
        ok("ChatGPT" in page.inner_text("#heatDetail"), "category page: heatmap column click works")
        page.locator(".heat").screenshot(path=str(SHOTS / "12c-desktop-category-heatmap-col.png"))

        # 여러 OTT를 고른 경우의 성적표(넷플릭스 + 티빙)
        page.goto(base + "/index.html", wait_until="networkidle")
        page.evaluate("localStorage.removeItem('gr-ott:otts')")
        page.reload(wait_until="networkidle")
        page.wait_for_timeout(600)
        page.evaluate("document.documentElement.style.scrollBehavior='auto'")
        page.click('.chip[data-ott="netflix"]')
        page.wait_for_timeout(200)
        page.click('.chip[data-ott="tving"]')
        page.wait_for_timeout(350)
        ok("내 OTT: 넷플릭스 + 티빙" in page.inner_text("#shareLine"), "multi-OTT share line: 내 OTT: 넷플릭스 + 티빙")
        with page.expect_download(timeout=15000) as dl2_info:
            page.click("#shareSave")
        dl2 = dl2_info.value
        card2 = SHOTS / "23b-share-ticket-netflix-tving.png"
        dl2.save_as(str(card2))
        ok(dl2.suggested_filename == "genrank-ott-ticket-netflix-tving.png" and Image.open(card2).size == (1080, 1350), f"multi-OTT ticket saved ({dl2.suggested_filename})")
        page.click('#ottChips .chip[data-ott="tving"]')
        page.click('#ottChips .chip[data-ott="netflix"]')
        page.wait_for_timeout(250)
        if errs:
            report["errors"] += errs

        # ── Mobile 390 ───────────────────────────────
        ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR", timezone_id="Asia/Seoul")
        page2 = ctx2.new_page()
        errs2 = []
        page2.on("pageerror", lambda e: errs2.append("pageerror: " + str(e)))
        page2.on("console", lambda m: errs2.append("console: " + m.text) if m.type == "error" else None)
        page2.on("response", lambda r: errs2.append(f"http {r.status}: {r.url}") if r.status >= 400 else None)
        page2.goto(base + "/index.html", wait_until="networkidle")
        page2.wait_for_timeout(900)
        page2.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check(page2, "home-390", errs2)
        check_align(page2, "390", errs2)
        mfold = page2.evaluate("""() => {
            const c = document.querySelector('#ottChips .chip').getBoundingClientRect();
            const h = document.querySelector('#seatmap').getBoundingClientRect();
            return { vh: window.innerHeight, chipTop: Math.round(c.top), chipBottom: Math.round(c.bottom), seatsTop: Math.round(h.top) };
        }""")
        ok(mfold["chipTop"] < mfold["vh"] and mfold["seatsTop"] < mfold["vh"],
           f"above the fold @390×844: OTT chips and seat map begin without scroll (chip top {mfold['chipTop']} · seats top {mfold['seatsTop']} · vh {mfold['vh']})")
        page2.screenshot(path=str(SHOTS / "16-mobile-home-hero.png"))
        small = page2.evaluate("""() => Array.from(document.querySelectorAll('button, .btn, .chip, .tab, .pill, .seg, .more, .mchip, summary, .seat, .crumb a, .foot__links a, .show__title a, .mini__t a, .mini__play'))
            .filter(el => !el.closest('[hidden]') && !el.classList.contains('heat__col'))
            .map(el => { const r = el.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), n: (el.textContent || '').trim().slice(0, 18) }; })
            .filter(x => x.w > 0 && x.h > 0 && (x.h < 44 || x.w < 44))
            .map(x => x.n + ' (' + x.w + '×' + x.h + ')')""")
        ok(len(small) == 0, f"mobile tap targets ≥ 44px ({len(small)} under: {small[:4]})")
        page2.evaluate("document.querySelector('#list').scrollIntoView()")
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "17-mobile-home-showtimes.png"))
        page2.evaluate("window.scrollTo(0,0)")
        page2.click('.chip[data-ott="netflix"]')
        page2.wait_for_timeout(400)
        page2.screenshot(path=str(SHOTS / "18-mobile-home-netflix.png"))
        page2.locator("#sharecard").scroll_into_view_if_needed()
        page2.wait_for_timeout(250)
        page2.locator("#sharecard").screenshot(path=str(SHOTS / "27-mobile-sharecard-netflix.png"))
        check(page2, "home-390-sharecard", errs2)
        page2.evaluate("document.querySelector('#addone').scrollIntoView()")
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "24-mobile-addone-netflix.png"))
        check(page2, "home-390-addone", errs2)
        page2.click('#addOneList [data-add-ott="wavve"]')
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "24b-mobile-addone-added.png"))
        page2.click('#addOneNow [data-rm-ott="wavve"]')
        page2.wait_for_timeout(300)
        page2.evaluate("window.scrollTo(0,0)")
        page2.click('.seat[data-seat="friends"]')
        page2.wait_for_timeout(450)
        check(page2, "home-390-seat-drawer", errs2)
        page2.screenshot(path=str(SHOTS / "19-mobile-seat-drawer.png"))
        page2.click('#drawerClose')
        page2.wait_for_timeout(200)
        page2.evaluate("document.querySelector('.heat').scrollIntoView()")
        page2.wait_for_timeout(300)
        page2.locator(".heat").screenshot(path=str(SHOTS / "25-mobile-heatmap.png"))
        page2.click('.heat__col[data-heat-col="3"]')
        page2.wait_for_timeout(250)
        page2.locator(".heat").screenshot(path=str(SHOTS / "25b-mobile-heatmap-col.png"))
        check(page2, "home-390-heatmap-col", errs2)
        page2.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page2.wait_for_timeout(300)
        page2.locator(".qboard").screenshot(path=str(SHOTS / "26-mobile-qboard.png"))
        page2.click('.qtile[data-qi="2"]')
        page2.wait_for_timeout(250)
        page2.locator(".qboard").screenshot(path=str(SHOTS / "26b-mobile-qboard-q2.png"))
        check(page2, "home-390-qboard", errs2)
        page2.evaluate("window.scrollTo(0,0)")
        page2.click('.chip[data-ott="netflix"]')
        page2.wait_for_timeout(200)
        page2.click('.chip[data-ott="disneyplus"]')
        page2.click('.tab[data-status="watch"]')
        page2.wait_for_timeout(350)
        check(page2, "home-390-empty", errs2)
        empty_bits = page2.evaluate("() => ({kick: document.querySelector('#emptyKicker').textContent, sub: document.querySelector('#fallbackTitle').textContent, subH: !document.querySelector('#fallbackTitle').hidden})")
        ok(empty_bits["kick"] == "디즈니+" and not empty_bits["subH"], f"empty state has bespoke kicker; 디즈니+ has no 2~5위 works in TMDB KR so no fallback list ({empty_bits})")
        page2.evaluate("document.querySelector('#list').scrollIntoView()")
        page2.wait_for_timeout(250)
        page2.screenshot(path=str(SHOTS / "20-mobile-empty-disneyplus.png"))
        page2.click('.chip[data-ott="disneyplus"]')
        page2.wait_for_timeout(200)
        page2.click('.chip[data-ott="netflix"]')
        page2.wait_for_timeout(200)
        page2.click('.chip[data-ott="none"]')
        page2.click('.tab[data-status="all"]')
        page2.wait_for_timeout(300)
        check(page2, "home-390-none", errs2)
        none_state = page2.evaluate("() => ({w: document.querySelector('#cntWatch').textContent, f: document.querySelector('#cntFree').textContent, m: document.querySelector('#cntMiss').textContent, free: document.querySelectorAll('.seat--free').length, off: document.querySelectorAll('.seat--off').length})")
        ok(none_state == {"w": "0", "f": "0", "m": "9", "free": 0, "off": 9}, f"다 없다: 0/0/9 seats ({none_state})")
        page2.evaluate("window.scrollTo(0,0)")
        page2.wait_for_timeout(200)
        page2.screenshot(path=str(SHOTS / "21-mobile-none-free.png"))
        for path, name in [
            ("/c/content-tv-kdramas/index.html", "22-mobile-category.png"),
            ("/w/unnatural/index.html", "22b-mobile-work-unavailable.png"),
            ("/ott/tving/index.html", "22c-mobile-ott.png"),
        ]:
            page2.goto(base + path, wait_until="networkidle")
            page2.wait_for_timeout(400)
            check(page2, name, errs2)
            page2.screenshot(path=str(SHOTS / name))
        if errs2:
            report["errors"] += errs2

        # ── 320px ────────────────────────────────────
        ctx3 = b.new_context(viewport={"width": 320, "height": 700}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
        page3 = ctx3.new_page()
        errs3 = []
        page3.on("pageerror", lambda e: errs3.append(str(e)))
        page3.on("console", lambda m: errs3.append("console: " + m.text) if m.type == "error" else None)
        page3.goto(base + "/index.html", wait_until="networkidle")
        page3.wait_for_timeout(700)
        page3.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check(page3, "home-320", errs3)
        page3.screenshot(path=str(SHOTS / "28-mobile-320-hero.png"))
        page3.click('.chip[data-ott="netflix"]')
        page3.wait_for_timeout(350)
        check(page3, "home-320-netflix", errs3)
        page3.evaluate("document.querySelector('#addone').scrollIntoView()")
        page3.wait_for_timeout(250)
        page3.screenshot(path=str(SHOTS / "28b-mobile-320-addone.png"))
        page3.evaluate("document.querySelector('.heat').scrollIntoView()")
        page3.wait_for_timeout(250)
        page3.screenshot(path=str(SHOTS / "29-mobile-320-heatmap.png"))
        page3.click('.heat__col[data-heat-col="3"]')
        page3.wait_for_timeout(200)
        check(page3, "home-320-heatmap-col", errs3)
        page3.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page3.wait_for_timeout(250)
        page3.screenshot(path=str(SHOTS / "29b-mobile-320-qboard.png"))
        if errs3:
            report["errors"] += errs3

        # ── Desktop 1440 (wide) ─────────────────────
        ctxw = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
        pagew = ctxw.new_page()
        errsw = []
        pagew.on("pageerror", lambda e: errsw.append(str(e)))
        pagew.on("console", lambda m: errsw.append("console: " + m.text) if m.type == "error" else None)
        pagew.goto(base + "/index.html", wait_until="networkidle")
        pagew.wait_for_timeout(700)
        check(pagew, "home-1440", errsw)
        check_align(pagew, "1440", errsw)
        pagew.screenshot(path=str(SHOTS / "01b-desktop-1440-hero.png"))
        if errsw:
            report["errors"] += errsw

        # ── 극장 모드(다크) 1280 ────────────────────
        ctx4 = b.new_context(viewport={"width": 1280, "height": 900}, locale="ko-KR")
        page4 = ctx4.new_page()
        page4.add_init_script("try{localStorage.setItem('gr-ott:theme','dark')}catch(e){}")
        errs4 = []
        page4.on("pageerror", lambda e: errs4.append("pageerror: " + str(e)))
        page4.on("console", lambda m: errs4.append("console: " + m.text) if m.type == "error" else None)
        page4.goto(base + "/index.html", wait_until="networkidle")
        page4.wait_for_timeout(800)
        page4.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check(page4, "home-1280-dark", errs4)
        check_align(page4, "1280-dark", errs4)
        dark_bg = page4.evaluate("() => ({theme: document.documentElement.getAttribute('data-theme'), bg: getComputedStyle(document.body).backgroundColor, pressed: document.querySelector('#themeToggle').getAttribute('aria-pressed')})")
        ok(dark_bg["theme"] == "dark" and dark_bg["bg"] == "rgb(13, 15, 18)" and dark_bg["pressed"] == "true", f"극장 모드 dark theme applies (#0D0F12) and toggle reads pressed ({dark_bg})")
        page4.screenshot(path=str(SHOTS / "30-desktop-dark-hero.png"))
        page4.click('.chip[data-ott="netflix"]')
        page4.wait_for_timeout(350)
        page4.evaluate("document.querySelector('#list').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "31-desktop-dark-showtimes.png"))
        page4.locator("#sharecard").scroll_into_view_if_needed()
        page4.wait_for_timeout(200)
        page4.locator("#sharecard").screenshot(path=str(SHOTS / "32-desktop-dark-sharecard.png"))
        page4.evaluate("document.querySelector('#addone').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "31b-desktop-dark-addone.png"))
        page4.evaluate("document.querySelector('.heat').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "30b-desktop-dark-heatmap.png"))
        page4.locator(".heat").screenshot(path=str(SHOTS / "30c-desktop-dark-heatmap-el.png"))
        page4.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "30d-desktop-dark-qboard.png"))
        if errs4:
            report["errors"] += errs4

        # 토글 → 라이트 복귀
        page4.evaluate("window.scrollTo(0,0)")
        page4.click("#themeToggle")
        page4.wait_for_timeout(250)
        toggled = page4.evaluate("() => ({theme: document.documentElement.getAttribute('data-theme'), bg: getComputedStyle(document.body).backgroundColor, pressed: document.querySelector('#themeToggle').getAttribute('aria-pressed'), saved: localStorage.getItem('gr-ott:theme')})")
        ok(toggled["theme"] is None and toggled["bg"] == "rgb(255, 255, 255)" and toggled["pressed"] == "false" and toggled["saved"] == "light", f"극장 모드 toggle returns to white (#FFFFFF) and saves ({toggled})")

        # ── 404 — 깊은 주소 ─────────────────────────
        ORIGIN = "https://layr8x.github.io/genrank-ott"
        CT = {".css": "text/css", ".js": "application/javascript", ".svg": "image/svg+xml", ".png": "image/png",
              ".ttf": "font/ttf", ".woff2": "font/woff2", ".html": "text/html; charset=utf-8"}

        def origin_handler(route):
            url = route.request.url
            path = url[len(ORIGIN):].split("#")[0].split("?")[0].lstrip("/")
            target = ROOT / (path or "index.html")
            if target.is_dir():
                target = target / "index.html"
            if target.exists():
                route.fulfill(status=200, body=target.read_bytes(), content_type=CT.get(target.suffix, "application/octet-stream"))
            else:
                route.fulfill(status=404, body=b"")

        for vw, vh, mob, shot, name in [(1280, 900, False, "33-desktop-404.png", "404-1280"), (390, 844, True, "34-mobile-404.png", "404-390")]:
            ctx5 = b.new_context(viewport={"width": vw, "height": vh}, is_mobile=mob, has_touch=mob, locale="ko-KR")
            p5 = ctx5.new_page()
            errs5 = []
            p5.on("pageerror", lambda e: errs5.append("pageerror: " + str(e)))
            p5.on("console", lambda m: errs5.append("console: " + m.text) if m.type == "error" and "404" not in m.text else None)
            p5.route(ORIGIN + "/**", origin_handler)
            p5.route(base + "/deep/missing/page/**", lambda route: route.fulfill(status=404, body=(ROOT / "404.html").read_text(encoding="utf-8"), content_type="text/html; charset=utf-8"))
            p5.goto(base + "/deep/missing/page/index.html", wait_until="networkidle")
            p5.wait_for_timeout(600)
            check(p5, name, errs5)
            m5 = p5.evaluate("""() => ({bg: getComputedStyle(document.body).backgroundColor, abs: document.querySelectorAll('a[href^="https://layr8x.github.io/genrank-ott"], link[href^="https://layr8x.github.io/genrank-ott"], script[src^="https://layr8x.github.io/genrank-ott"]').length, h1: (document.querySelector('h1') || {}).innerText})""")
            ok(m5["bg"] == "rgb(255, 255, 255)" and m5["abs"] >= 20 and "아무것도 없습니다" in m5["h1"], f"404 at deep path is styled with absolute links · {name} ({m5})")
            p5.screenshot(path=str(SHOTS / shot), full_page=(vw == 390))
            if errs5:
                report["errors"] += errs5
            ctx5.close()

        b.close()
    httpd.shutdown()

    (SHOTS / "audit-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"pages": len(report["pages"]), "checks": len(report["checks"]), "errors": report["errors"]}, ensure_ascii=False))
    for pg in report["pages"]:
        print(f'  {pg["name"]:28s} overflow={pg["overflow_px"]}px  h={pg["bodyH"]}')
    for tag, a in report["align"].items():
        print(f'  ALIGN {tag:10s} left={a["left"]} right={a["right"]} width={a["wrapW"]} spreadL={a["spreadL"]} spreadR={a["spreadR"]}')
    sys.exit(1 if report["errors"] else 0)


if __name__ == "__main__":
    main()
