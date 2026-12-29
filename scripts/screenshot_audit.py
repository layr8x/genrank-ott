#!/usr/bin/env python3
"""Responsive + JS error audit & screenshots for the built site.

Runs a local HTTP server on contests/genrank-ott, opens the site in Playwright Chromium
(390px mobile / 320px / 1280px desktop / light theme), checks for JS errors and horizontal
overflow, exercises the interactive features (heatmap, question board, marginal-value
calculator, share-card download/copy), asserts their results, and saves screenshots into
docs/screenshots/.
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


def main():
    from playwright.sync_api import sync_playwright
    from PIL import Image

    httpd, port = serve()
    base = f"http://127.0.0.1:{port}"
    report = {"pages": [], "errors": [], "checks": []}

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
        # mobile Chromium은 넘치는 콘텐츠에 맞춰 레이아웃 뷰포트를 넓히므로(innerWidth) 그것도 본다
        if m["iw"] > m["vw"] + 1:
            overflow = max(overflow, round(m["iw"] - m["vw"]))
        report["pages"].append({"name": name, "url": page.url, "overflow_px": overflow, "title": m["title"], "bodyH": m["bodyH"]})
        if overflow > 1:
            report["errors"].append(f"overflow {overflow}px on {name}")
        return m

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
        # 로컬 서브셋 woff2 세 종이 실제로 로드되는지
        fonts_ok = page.evaluate("""() => ({
            h: document.fonts.check('600 24px Hahmlet'),
            p: document.fonts.check('400 16px Pretendard'),
            m: document.fonts.check('500 12px "IBM Plex Mono"'),
            faces: [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).filter((v, i, a) => a.indexOf(v) === i)
        })""")
        ok(fonts_ok["h"] and fonts_ok["p"] and fonts_ok["m"] and len(fonts_ok["faces"]) >= 3,
           f"local fonts loaded: Hahmlet · Pretendard · IBM Plex Mono ({fonts_ok})")
        # 첫 화면(1280×900) 높이: 히어로·보드·필터줄과 첫 티켓 상단이 한눈에
        fold = page.evaluate("""() => {
            const r = s => { const el = document.querySelector(s); return el ? el.getBoundingClientRect() : null; };
            return { vh: window.innerHeight, board: Math.round(r('#board').bottom), firstTicket: Math.round(r('.ticket').top) };
        }""")
        ok(fold["board"] <= fold["vh"] and fold["firstTicket"] < fold["vh"],
           f"above the fold @1280×900: board bottom {fold['board']}px · first ticket top {fold['firstTicket']}px (vh {fold['vh']})")
        page.screenshot(path=str(SHOTS / "01-desktop-home-hero.png"))
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "02-desktop-home-tickets.png"))

        # 넷플릭스 선택 → 전광판·계산기·성적표·티켓이 한 번에 바뀐다
        page.click('.chip[data-ott="netflix"]')
        page.wait_for_timeout(400)
        check(page, "home-1280-netflix", errs)
        sr1 = page.inner_text("#srStatus")
        ok("넷플릭스" in sr1 and "볼 수 있음 5편" in sr1 and "못 봄 4편" in sr1, f"chip change announced to screen readers ({sr1})")
        bars = page.evaluate("() => ({on: document.querySelector('#barOn').style.flexGrow, free: document.querySelector('#barFree').style.flexGrow, off: document.querySelector('#barOff').style.flexGrow})")
        ok(bars == {"on": "5", "free": "1", "off": "3"}, f"ratio bar redraws for 넷플릭스 5/1/3 ({bars})")
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(250)
        page.screenshot(path=str(SHOTS / "03-desktop-home-netflix.png"))

        # 내 성적표 블록 + 문구 복사 + PNG 저장
        ok(page.inner_text("#shareLine").find("4편 못 봄") >= 0, "share line: 넷플릭스 → 4편 못 봄")
        page.locator("#sharecard").screenshot(path=str(SHOTS / "03b-desktop-sharecard-netflix.png"))
        canvas_px = page.evaluate(
            """() => {
              const c = document.querySelector('#shareCanvas');
              const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
              let accent = 0, paper = 0, dark = 0;
              for (let i = 0; i < d.length; i += 4 * 37) {
                const r = d[i], g = d[i+1], bl = d[i+2];
                if (r > 140 && g < 100 && bl < 80) accent++;
                else if (r > 225 && g > 220 && bl > 205) paper++;
                else if (r < 70 && g < 70 && bl < 70) dark++;
              }
              return {w: c.width, h: c.height, accent, paper, dark};
            }"""
        )
        ok(canvas_px["w"] == 1080 and canvas_px["h"] == 1350, f"share canvas 1080×1350 ({canvas_px['w']}×{canvas_px['h']})")
        ok(canvas_px["accent"] > 50 and canvas_px["paper"] > 200 and canvas_px["dark"] > 200,
           f"share canvas drawn on paper with vermilion accent (accent={canvas_px['accent']} paper={canvas_px['paper']} ink={canvas_px['dark']})")

        try:
            page.click("#shareCopy")
            page.wait_for_timeout(300)
            clip = page.evaluate("() => navigator.clipboard.readText()")
            ok("출처: GenRank.com" in clip and "넷플릭스" in clip and "못 봄" in clip,
               "copy button copies scorecard text with 출처: GenRank.com")
            ok("복사" in page.inner_text("#shareStatus"), "copy status announced")
        except Exception as e:
            ok(False, f"clipboard read failed: {e}")

        with page.expect_download(timeout=15000) as dl_info:
            page.click("#shareSave")
        dl = dl_info.value
        card_path = SHOTS / "23-share-card-netflix.png"
        dl.save_as(str(card_path))
        im = Image.open(card_path)
        ok(im.size == (1080, 1350), f"downloaded share card PNG is 1080×1350 ({im.size}, {card_path.stat().st_size} bytes)")
        ok(dl.suggested_filename == "genrank-ott-scorecard-netflix.png", f"download filename {dl.suggested_filename}")
        ok("저장" in page.inner_text("#shareStatus"), "save status announced")

        # OTT 1개 더 구독하면? — 넷플릭스 기준 후보 1위 = 웨이브 (+1편)
        page.evaluate("document.querySelector('#addone').scrollIntoView()")
        page.wait_for_timeout(350)
        check(page, "home-1280-addone", errs)
        page.screenshot(path=str(SHOTS / "05d-desktop-addone-netflix.png"))
        first_row = page.evaluate("() => { const r = document.querySelector('#addOneList .mrow__btn'); return {name: r.querySelector('.mrow__name').textContent, gain: r.querySelector('.mrow__gain b').textContent, aria: r.getAttribute('aria-label'), count: document.querySelector('#addOneCount').textContent}; }")
        ok(first_row["name"] == "웨이브" and first_row["gain"] == "+1", f"marginal top candidate after 넷플릭스 = 웨이브 +1 ({first_row['name']} {first_row['gain']})")
        ok("5편 볼 수 있음" in first_row["count"] and "4편 못 봄" in first_row["count"], f"marginal count line ({first_row['count']})")
        page.click('#addOneList [data-add-ott="wavve"]')
        page.wait_for_timeout(400)
        after = page.evaluate("() => ({watch: document.querySelector('#cntWatch').textContent, miss: document.querySelector('#cntMiss').textContent, chips: Array.from(document.querySelectorAll('#addOneNow .mchip')).map(x => x.getAttribute('data-rm-ott')), status: document.querySelector('#addOneStatus').textContent, pressed: document.querySelector('.chip[data-ott=\"wavve\"]').getAttribute('aria-pressed')})")
        ok(after["watch"] == "6" and after["miss"] == "3", f"adding 웨이브 from calculator flips board to 6/3 ({after['watch']}/{after['miss']})")
        ok(after["chips"] == ["netflix", "wavve"] and after["pressed"] == "true", f"chips/strip sync ({after['chips']}, aria-pressed={after['pressed']})")
        ok("웨이브" in after["status"] and "6편" in after["status"], f"calculator announces result ({after['status']})")
        page.screenshot(path=str(SHOTS / "05e-desktop-addone-added-wavve.png"))
        page.click('#addOneNow [data-rm-ott="wavve"]')
        page.wait_for_timeout(400)
        back = page.evaluate("() => ({watch: document.querySelector('#cntWatch').textContent, chips: Array.from(document.querySelectorAll('#addOneNow .mchip')).map(x => x.getAttribute('data-rm-ott'))})")
        ok(back["watch"] == "5" and back["chips"] == ["netflix"], f"removing 웨이브 restores 넷플릭스 only ({back['watch']}, {back['chips']})")

        # 1~5위까지
        page.click('.seg[data-scope="all"]')
        page.wait_for_timeout(350)
        check(page, "home-1280-all", errs)
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.wait_for_timeout(250)
        page.screenshot(path=str(SHOTS / "02b-desktop-home-all-ranks.png"))
        page.click('.seg[data-scope="top1"]')
        page.wait_for_timeout(250)
        # 서랍
        page.evaluate("document.querySelector('#list').scrollIntoView()")
        page.click('.ticket [data-open]')
        page.wait_for_timeout(400)
        check(page, "home-1280-drawer", errs)
        page.screenshot(path=str(SHOTS / "04-desktop-drawer.png"))
        dr = page.evaluate("""() => ({
            active: document.activeElement && document.activeElement.id,
            inert: document.querySelector('main').inert === true,
            ariaHidden: document.querySelector('main').getAttribute('aria-hidden'),
            modal: document.querySelector('#drawer').getAttribute('aria-modal')
        })""")
        ok(dr["active"] == "drawerClose" and dr["inert"] and dr["ariaHidden"] == "true" and dr["modal"] == "true",
           f"drawer opens as modal: close button focused, background inert ({dr})")
        page.keyboard.press("Shift+Tab")
        page.wait_for_timeout(100)
        ok(page.evaluate("() => !!document.activeElement.closest('#drawer')"), "drawer focus trap keeps Shift+Tab inside")
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)
        esc_state = page.evaluate("() => ({hidden: document.querySelector('#drawer').hidden, inert: document.querySelector('main').inert === true, back: !!(document.activeElement && document.activeElement.getAttribute('data-open'))})")
        ok(esc_state["hidden"] and not esc_state["inert"] and esc_state["back"], f"Esc closes drawer, releases inert, returns focus to opener ({esc_state})")
        # 키보드 포커스 링: 버밀리온, 종이 티켓 안 링크에는 진한 버밀리온
        page.evaluate("document.querySelector('#ottChips .chip').focus()")
        page.keyboard.press("Tab")
        page.wait_for_timeout(100)
        ring1 = page.evaluate("() => { const c = getComputedStyle(document.activeElement); return c.outlineStyle + ' ' + c.outlineWidth + ' ' + c.outlineColor; }")
        ok("solid 2px rgb(175, 54, 30)" == ring1, f"keyboard focus ring is 2px vermilion ({ring1})")
        page.evaluate("document.querySelector('.ticket__title a').focus()")
        ring2 = page.evaluate("() => { const c = getComputedStyle(document.activeElement); return c.outlineStyle + ' ' + c.outlineWidth + ' ' + c.outlineColor; }")
        ok("solid 2px rgb(142, 40, 21)" == ring2, f"focus ring on paper ticket uses deep vermilion for contrast ({ring2})")

        # 6곳 표심 히트맵 — 열(Gemini) 누르기 · 불일치 순 · 행 누르기
        page.evaluate("document.querySelector('#taste').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "05-desktop-taste.png"))
        page.click('.heat__col[data-heat-col="3"]')
        page.wait_for_timeout(250)
        d_txt = page.inner_text("#heatDetail")
        ok("Gemini" in d_txt and "언급" in d_txt, f"heatmap column click shows model profile ({d_txt[:60]}…)")
        page.locator(".heat").screenshot(path=str(SHOTS / "05b-desktop-heatmap-col-gemini.png"))
        page.click('[data-heat-sort="split"]')
        page.wait_for_timeout(250)
        split_first = page.evaluate("() => document.querySelector('.matrix--heat tbody tr .heat__row').textContent")
        zero_attr = page.evaluate("() => document.querySelector('.matrix--heat tbody tr').getAttribute('data-zero')")
        ok(zero_attr == "1", f"split sort puts most-divisive first (zero={zero_attr}, {split_first})")
        page.locator(".heat").screenshot(path=str(SHOTS / "05b2-desktop-heatmap-split.png"))
        page.click('[data-heat-sort="rank"]')
        page.click('.heat__row[data-heat-row="0"]')
        page.wait_for_timeout(200)
        r_txt = page.inner_text("#heatDetail")
        ok("갯마을 차차차" in r_txt and "5곳" in r_txt and "네이버 AI탭" in r_txt, f"heatmap row click shows work votes ({r_txt[:70]}…)")
        page.click('.heat__row[data-heat-row="0"]')
        page.click('.heat__col[data-heat-col="3"]')
        page.wait_for_timeout(150)

        # 질문별 1위 역전 보드 — Q2 클릭 → 갯마을 차차차 3위
        page.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "05c-desktop-qboard-q1.png"))
        page.click('.qtile[data-qi="2"]')
        page.wait_for_timeout(250)
        q_state = page.evaluate("""() => ({
            sel: document.querySelector('.qtile[data-qi="2"]').getAttribute('aria-selected'),
            p1hidden: document.querySelector('#qp-1').hidden,
            p2hidden: document.querySelector('#qp-2').hidden,
            text: document.querySelector('#qp-2').innerText
        })""")
        ok(q_state["sel"] == "true" and q_state["p1hidden"] and not q_state["p2hidden"], "question board switches to Q2 panel")
        ok("갯마을 차차차" in q_state["text"] and "3위" in q_state["text"], "Q2 panel says 종합 1위 갯마을 차차차 is 3rd")
        page.screenshot(path=str(SHOTS / "05c-desktop-qboard-q2.png"))
        page.click('.qtile[data-qi="7"]')
        page.wait_for_timeout(200)
        q7 = page.inner_text("#qp-7")
        ok("갯마을 차차차" in q7 and "1위" in q7, "Q7 panel shows 갯마을 차차차 as 1st")
        page.click('.qtile[data-qi="1"]')
        page.wait_for_timeout(150)

        # 나머지 페이지
        for path, name in [
            ("/c/content-tv-kdramas/index.html", "06-desktop-category-kdrama.png"),
            ("/w/hometown-cha-cha-cha/index.html", "07-desktop-work.png"),
            ("/ott/netflix/index.html", "08-desktop-ott.png"),
            ("/q/content-tv-kdramas-1/index.html", "09-desktop-question.png"),
        ]:
            page.goto(base + path, wait_until="networkidle")
            page.wait_for_timeout(400)
            check(page, name, errs)
            page.screenshot(path=str(SHOTS / name))
        # 작품 페이지: “왜 1위였나” 시트 + 링크 복사 버튼
        page.goto(base + "/w/hometown-cha-cha-cha/index.html", wait_until="networkidle")
        page.wait_for_timeout(350)
        ok(page.locator(".sheet__cell").count() == 3, "work page shows the why-1st editorial sheet (3 cells)")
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
        page.screenshot(path=str(SHOTS / "06b-desktop-category-taste.png"))
        # 카테고리 페이지에서도 히트맵·질문 보드가 동작한다
        page.click('.qtile[data-qi="5"]')
        page.wait_for_timeout(200)
        ok(not page.evaluate("() => document.querySelector('#qp-5').hidden"), "category page: question board switches to Q5")
        page.click('.heat__col[data-heat-col="0"]')
        page.wait_for_timeout(200)
        ok("ChatGPT" in page.inner_text("#heatDetail"), "category page: heatmap column click works")
        page.locator(".heat").screenshot(path=str(SHOTS / "06c-desktop-category-heatmap-col.png"))

        # 여러 OTT를 고른 경우의 성적표(넷플릭스 + 티빙) — 제목·문구가 둘 다 들어간다
        page.goto(base + "/index.html", wait_until="networkidle")
        page.wait_for_timeout(600)
        page.evaluate("document.documentElement.style.scrollBehavior='auto'")
        page.click('.chip[data-ott="tving"]')
        page.wait_for_timeout(350)
        ok("내 OTT: 넷플릭스 + 티빙" in page.inner_text("#shareLine"), "multi-OTT share line: 넷플릭스 + 티빙")
        with page.expect_download(timeout=15000) as dl2_info:
            page.click("#shareSave")
        dl2 = dl2_info.value
        card2 = SHOTS / "23b-share-card-netflix-tving.png"
        dl2.save_as(str(card2))
        ok(dl2.suggested_filename == "genrank-ott-scorecard-netflix-tving.png" and Image.open(card2).size == (1080, 1350),
           f"multi-OTT card saved ({dl2.suggested_filename})")
        page.click('#ottChips .chip[data-ott="tving"]')
        page.wait_for_timeout(200)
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
        mfold = page2.evaluate("""() => {
            const b = document.querySelector('#board').getBoundingClientRect();
            const c = document.querySelector('#ottChips .chip').getBoundingClientRect();
            return { vh: window.innerHeight, boardBottom: Math.round(b.bottom), chipTop: Math.round(c.top) };
        }""")
        ok(mfold["boardBottom"] <= mfold["vh"] and mfold["chipTop"] < mfold["vh"],
           f"above the fold @390×844: picker + board visible without scroll (chip top {mfold['chipTop']}px · board bottom {mfold['boardBottom']}px · vh {mfold['vh']})")
        page2.screenshot(path=str(SHOTS / "10-mobile-home-hero.png"))
        # 모바일 탭 타깃: 눈에 보이는 버튼·탭·칩·칩 링크는 44px 이상 (히트맵 열 머리는 6칸 표 안이라 예외)
        small = page2.evaluate("""() => Array.from(document.querySelectorAll('button, .btn, .chip, .tab, .pill, .seg, .more, .mchip, summary, .ticket__cat, .ticket__title a, .mini__t a, .mini__play, .foot__row a, .foot__source a, .crumb a'))
            .filter(el => !el.closest('[hidden]') && !el.classList.contains('heat__col'))
            .map(el => { const r = el.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height), n: (el.textContent || '').trim().slice(0, 18) }; })
            .filter(x => x.w > 0 && x.h > 0 && (x.h < 44 || x.w < 44))
            .map(x => x.n + ' (' + x.w + '×' + x.h + ')')""")
        ok(len(small) == 0, f"mobile tap targets ≥ 44px ({len(small)} under: {small[:4]})")
        page2.evaluate("document.querySelector('#list').scrollIntoView()")
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "11-mobile-home-tickets.png"))
        page2.evaluate("window.scrollTo(0,0)")
        page2.click('.chip[data-ott="netflix"]')
        page2.wait_for_timeout(400)
        page2.screenshot(path=str(SHOTS / "12-mobile-home-netflix.png"))
        page2.locator("#sharecard").scroll_into_view_if_needed()
        page2.wait_for_timeout(250)
        page2.locator("#sharecard").screenshot(path=str(SHOTS / "27-mobile-sharecard-netflix.png"))
        check(page2, "home-390-sharecard", errs2)
        # 계산기 (모바일)
        page2.evaluate("document.querySelector('#addone').scrollIntoView()")
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "24-mobile-addone-netflix.png"))
        check(page2, "home-390-addone", errs2)
        page2.click('#addOneList [data-add-ott="wavve"]')
        page2.wait_for_timeout(300)
        page2.screenshot(path=str(SHOTS / "24b-mobile-addone-added.png"))
        page2.click('#addOneNow [data-rm-ott="wavve"]')
        page2.wait_for_timeout(300)
        # 서랍 (모바일)
        page2.evaluate("window.scrollTo(0,0)")
        page2.click('.ticket [data-open]')
        page2.wait_for_timeout(450)
        check(page2, "home-390-drawer", errs2)
        page2.screenshot(path=str(SHOTS / "13-mobile-drawer.png"))
        page2.click('#drawerClose')
        page2.wait_for_timeout(200)
        # 히트맵 · 질문 보드 (모바일)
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
        # 디즈니+ (1위 0편 → 빈 결과 + 2~5위 안내)
        page2.evaluate("window.scrollTo(0,0)")
        page2.click('.chip[data-ott="netflix"]')
        page2.click('.chip[data-ott="disneyplus"]')
        page2.click('.tab[data-status="watch"]')
        page2.wait_for_timeout(350)
        check(page2, "home-390-empty", errs2)
        empty_bits = page2.evaluate("() => ({kick: document.querySelector('#emptyKicker').textContent, sub: document.querySelector('#fallbackTitle').textContent, subH: !document.querySelector('#fallbackTitle').hidden})")
        ok(empty_bits["kick"] == "디즈니+" and empty_bits["subH"] and "2~5위" in empty_bits["sub"], f"empty state has bespoke kicker + fallback heading ({empty_bits})")
        page2.evaluate("document.querySelector('#list').scrollIntoView()")
        page2.wait_for_timeout(250)
        page2.screenshot(path=str(SHOTS / "14-mobile-empty-disneyplus.png"))
        # 다 없다
        page2.click('.chip[data-ott="none"]')
        page2.click('.tab[data-status="all"]')
        page2.wait_for_timeout(300)
        check(page2, "home-390-none", errs2)
        page2.evaluate("window.scrollTo(0,0)")
        page2.wait_for_timeout(200)
        page2.screenshot(path=str(SHOTS / "15-mobile-none-free.png"))
        # 카테고리/작품 모바일
        for path, name in [
            ("/c/content-tv-kdramas/index.html", "16-mobile-category.png"),
            ("/w/unnatural/index.html", "17-mobile-work-unavailable.png"),
            ("/ott/tving/index.html", "18-mobile-ott.png"),
        ]:
            page2.goto(base + path, wait_until="networkidle")
            page2.wait_for_timeout(400)
            check(page2, name, errs2)
            page2.screenshot(path=str(SHOTS / name))
        if errs2:
            report["errors"] += errs2

        # ── 320px & light theme ──────────────────────
        ctx3 = b.new_context(viewport={"width": 320, "height": 700}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
        page3 = ctx3.new_page()
        errs3 = []
        page3.on("pageerror", lambda e: errs3.append(str(e)))
        page3.on("console", lambda m: errs3.append("console: " + m.text) if m.type == "error" else None)
        page3.goto(base + "/index.html", wait_until="networkidle")
        page3.wait_for_timeout(700)
        page3.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check(page3, "home-320", errs3)
        page3.screenshot(path=str(SHOTS / "19-mobile-320-hero.png"))
        page3.click('.chip[data-ott="netflix"]')
        page3.wait_for_timeout(350)
        check(page3, "home-320-netflix", errs3)
        page3.evaluate("document.querySelector('#addone').scrollIntoView()")
        page3.wait_for_timeout(250)
        page3.screenshot(path=str(SHOTS / "28-mobile-320-addone.png"))
        page3.evaluate("document.querySelector('.heat').scrollIntoView()")
        page3.wait_for_timeout(250)
        page3.screenshot(path=str(SHOTS / "29-mobile-320-heatmap.png"))
        page3.click('.heat__col[data-heat-col="3"]')
        page3.wait_for_timeout(200)
        check(page3, "home-320-heatmap-col", errs3)
        page3.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page3.wait_for_timeout(250)
        page3.screenshot(path=str(SHOTS / "29b-mobile-320-qboard.png"))
        page3.locator("#sharecard").scroll_into_view_if_needed()
        page3.wait_for_timeout(200)
        page3.locator("#sharecard").screenshot(path=str(SHOTS / "29c-mobile-320-sharecard.png"))
        check(page3, "home-320-sharecard", errs3)
        if errs3:
            report["errors"] += errs3

        ctx4 = b.new_context(viewport={"width": 1280, "height": 900}, locale="ko-KR", color_scheme="dark")
        page4 = ctx4.new_page()
        page4.add_init_script("try{localStorage.setItem('gr-ott:theme','dark')}catch(e){}")
        errs4 = []
        page4.on("pageerror", lambda e: errs4.append(str(e)))
        page4.on("console", lambda m: errs4.append("console: " + m.text) if m.type == "error" else None)
        page4.goto(base + "/index.html", wait_until="networkidle")
        page4.wait_for_timeout(800)
        page4.evaluate("document.documentElement.style.scrollBehavior='auto'")
        check(page4, "home-1280-dark", errs4)
        dark_bg = page4.evaluate("() => ({theme: document.documentElement.getAttribute('data-theme'), bg: getComputedStyle(document.body).backgroundColor, label: document.querySelector('#themeToggle').textContent})")
        ok(dark_bg["theme"] == "dark" and dark_bg["bg"] == "rgb(22, 21, 19)", f"심야 상영관 dark theme applies (#161513) ({dark_bg})")
        page4.screenshot(path=str(SHOTS / "20-desktop-dark.png"))
        page4.click('.chip[data-ott="netflix"]')
        page4.wait_for_timeout(350)
        page4.locator("#sharecard").scroll_into_view_if_needed()
        page4.wait_for_timeout(200)
        page4.locator("#sharecard").screenshot(path=str(SHOTS / "32-desktop-dark-sharecard.png"))
        page4.evaluate("document.querySelector('#addone').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "31-desktop-dark-addone.png"))
        page4.evaluate("document.querySelector('.heat').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "30-desktop-dark-heatmap.png"))
        page4.click('.heat__col[data-heat-col="3"]')
        page4.wait_for_timeout(200)
        page4.locator(".heat").screenshot(path=str(SHOTS / "30b-desktop-dark-heatmap-col.png"))
        page4.evaluate("document.querySelector('.qboard').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "30c-desktop-dark-qboard.png"))
        page4.evaluate("document.querySelector('#list').scrollIntoView()")
        page4.wait_for_timeout(250)
        page4.screenshot(path=str(SHOTS / "21-desktop-dark-tickets.png"))
        if errs4:
            report["errors"] += errs4

        # 테마 토글 버튼으로 라이트(종이) ↔ 다크(심야)가 실제로 바뀐다
        page4.click("#themeToggle")
        page4.wait_for_timeout(250)
        toggled = page4.evaluate("() => ({theme: document.documentElement.getAttribute('data-theme'), bg: getComputedStyle(document.body).backgroundColor, label: document.querySelector('#themeToggle').textContent, saved: localStorage.getItem('gr-ott:theme')})")
        ok(toggled["theme"] is None and toggled["bg"] == "rgb(245, 242, 234)" and toggled["saved"] == "light", f"객석 불 켜기 toggle returns to paper (#F5F2EA) and saves ({toggled})")

        # ── 404 — 깊은 주소에서도 스타일·링크가 열려야 한다 ─────────────
        # 404.html 은 배포 원본(https://layr8x.github.io/genrank-ott) 절대 주소를 쓰므로
        # 그 원본 요청을 로컬 파일로 돌려 실제와 같은 조건(deep path + 404 상태)으로 시험한다.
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
            ok(m5["bg"] == "rgb(245, 242, 234)" and m5["abs"] >= 20 and "아무것도 없습니다" in m5["h1"], f"404 at deep path is styled with absolute links · {name} ({m5})")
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
    sys.exit(1 if report["errors"] else 0)


if __name__ == "__main__":
    main()
