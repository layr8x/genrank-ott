#!/usr/bin/env python3
"""브랜드 검수 시트 — 새 심볼(열린 뷰파인더 + 한 점)을 16px · 28px · 200% 확대 · 앱 아이콘 · 탭 컨텍스트로
한 장에 나란히 놓고 docs/brand/brand-audit-sheet.png 로 저장한다.

실제 산출물(assets/favicon.svg · assets/brand/mark.png · apple-touch-icon.png · icon-512.png · og/home.png)을
그대로 불러와 렌더하므로, 시트와 사이트가 어긋날 수 없다.
"""
from __future__ import annotations

import base64
import os
import pathlib

os.environ.setdefault("LD_LIBRARY_PATH", "/workspace/work/ct_audit/libs/usr/lib/x86_64-linux-gnu")

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs/brand/brand-audit-sheet.png"


def data_uri(path: pathlib.Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def build_html() -> str:
    fav = (ROOT / "assets/favicon.svg").read_text(encoding="utf-8").strip()
    # 인라인 SVG 는 id 충돌이 없도록 그대로 사용 (title 제거)
    fav_inline = fav.replace("<title>1위인데, 못 봅니다</title>", "")
    fav_big = fav_inline.replace('width="16"', "").replace("<svg ", '<svg width="28" height="28" ').replace('viewBox="0 0 32 32">', 'viewBox="0 0 32 32">')
    font = data_uri(ROOT / "assets/fonts/pretendard-var.woff2", "font/woff2")
    mark = data_uri(ROOT / "assets/brand/mark.png", "image/png")
    touch = data_uri(ROOT / "assets/apple-touch-icon.png", "image/png")
    icon512 = data_uri(ROOT / "assets/icon-512.png", "image/png")
    og = data_uri(ROOT / "og/home.png", "image/png")
    return f"""<!doctype html><html lang="ko"><meta charset="utf-8"><style>
@font-face {{ font-family:"Pretendard"; src:url({font}) format("woff2"); font-weight:45 930; font-display:block; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; width:1440px; background:#08090B; color:#F5F5F4; font-family:Pretendard,sans-serif; -webkit-font-smoothing:antialiased; }}
.sheet {{ padding:48px 56px 52px; }}
h1 {{ margin:0; font-size:24px; font-weight:700; letter-spacing:-0.03em; }}
.sub {{ margin:8px 0 0; font-size:14px; color:#A3A9B1; letter-spacing:-0.01em; }}
.rule {{ height:1px; background:rgba(255,255,255,.08); margin:30px 0 26px; }}
.row {{ display:flex; align-items:flex-end; gap:36px; }}
.cell {{ display:flex; flex-direction:column; gap:10px; }}
.cap {{ font-size:11px; letter-spacing:.06em; color:#80858E; }}
.box {{ display:flex; align-items:center; justify-content:center; border:1px solid rgba(255,255,255,.08); border-radius:12px; background:#08090B; }}
.b16 {{ width:72px; height:72px; }}
.b28 {{ width:88px; height:88px; }}
.b64 {{ width:128px; height:128px; }}
.b180 {{ width:180px; height:180px; padding:0; overflow:hidden; border-radius:40px; border-color:rgba(255,255,255,.12); }}
.b512 {{ width:148px; height:148px; overflow:hidden; border-radius:33px; border-color:rgba(255,255,255,.12); }}
.b180 img, .b512 img {{ width:100%; height:100%; display:block; }}
.tile28 {{ width:88px; height:88px; }}
.tile28 img {{ width:44px; height:44px; border-radius:10px; }}
.zoom {{ flex:1; }}
.zoombox {{ height:148px; display:flex; align-items:center; gap:14px; padding:0 26px; border:1px solid rgba(255,255,255,.08); border-radius:12px; background:#08090B; }}
.zoombox .mk {{ width:84px; height:84px; }}
.zoombox .wm {{ font-size:54px; letter-spacing:-0.03em; white-space:nowrap; }}
.wm b {{ font-weight:700; }} .wm .n {{ font-size:1.045em; line-height:.9; display:inline-block; transform:translateY(-.015em); }}
.wm .c {{ display:inline-block; margin-left:-.04em; }} .wm .r {{ font-weight:450; color:#C3C8CE; }}
.tabs {{ display:flex; flex-direction:column; gap:14px; }}
.tab {{ display:flex; align-items:center; gap:10px; width:330px; height:40px; padding:0 12px; border-radius:10px 10px 0 0; font-size:13px; }}
.tab.light {{ background:#FFFFFF; color:#303134; }}
.tab.chrome {{ background:#DEE1E6; color:#303134; }}
.tab.dark {{ background:#202124; color:#E8EAED; }}
.tab .x {{ margin-left:auto; opacity:.45; }}
.tab svg {{ width:16px; height:16px; flex:none; }}
.ogwrap {{ width:430px; border-radius:12px; overflow:hidden; border:1px solid rgba(255,255,255,.1); }}
.ogwrap img {{ width:100%; display:block; }}
.foot {{ margin-top:26px; font-size:12px; color:#80858E; letter-spacing:-0.005em; }}
.two {{ display:flex; gap:44px; align-items:flex-start; }}
</style>
<div class="sheet">
  <h1>1위인데, 못 봅니다 — 브랜드 검수 시트</h1>
  <p class="sub">심볼: 열린 뷰파인더 + 한 점. 오른쪽 위 모서리가 열린 프레임(볼 수 없는 1위) 안에 남은 초점 한 점. 16px부터 512px까지 같은 기하.</p>
  <div class="rule"></div>
  <div class="two">
    <div>
      <div class="row">
        <div class="cell"><div class="cap">16 PX · FAVICON</div><div class="box b16">{fav_inline}</div></div>
        <div class="cell"><div class="cap">28 PX · HEADER (TRANSPARENT)</div><div class="box b28">{fav_big}</div></div>
        <div class="cell"><div class="cap">28 PX · TILE</div><div class="box tile28"><img src="{mark}" alt=""></div></div>
        <div class="cell"><div class="cap">64 PX · TILE</div><div class="box b64"><img src="{mark}" width="56" height="56" alt=""></div></div>
        <div class="cell"><div class="cap">APPLE TOUCH 180</div><div class="box b180"><img src="{touch}" alt=""></div></div>
        <div class="cell"><div class="cap">APP ICON 512</div><div class="box b512"><img src="{icon512}" alt=""></div></div>
      </div>
      <div class="row" style="margin-top:30px">
        <div class="cell zoom"><div class="cap">200% 확대 · 헤더 락업 (심볼 42px + 워드마크 27px × 2)</div>
          <div class="zoombox"><img class="mk" src="{mark}" alt=""><span class="wm"><b><span class="n">1</span>위인데<span class="c">,</span></b> <span class="r">못 봅니다</span></span></div>
        </div>
      </div>
    </div>
    <div>
      <div class="cap" style="margin-bottom:10px">탭 컨텍스트 · 16PX FAVICON</div>
      <div class="tabs">
        <div class="tab light">{fav_inline}<span>1위인데, 못 봅니다</span><span class="x">×</span></div>
        <div class="tab chrome">{fav_inline}<span>1위인데, 못 봅니다</span><span class="x">×</span></div>
        <div class="tab dark">{fav_inline}<span>1위인데, 못 봅니다</span><span class="x">×</span></div>
      </div>
      <div class="cap" style="margin:22px 0 10px">OG 1200×630 · 홈</div>
      <div class="ogwrap"><img src="{og}" alt=""></div>
    </div>
  </div>
  <p class="foot">산출물 그대로 렌더: assets/favicon.svg · assets/brand/mark.png · assets/apple-touch-icon.png · assets/icon-512.png · og/home.png (70장 일괄)</p>
</div>
</html>"""


def main():
    from playwright.sync_api import sync_playwright

    OUT.parent.mkdir(parents=True, exist_ok=True)
    html_path = OUT.parent / "_sheet.html"
    html_path.write_text(build_html(), encoding="utf-8")
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        pg.goto(html_path.as_uri())
        pg.wait_for_timeout(900)
        pg.locator(".sheet").screenshot(path=str(OUT))
        b.close()
    html_path.unlink(missing_ok=True)
    print("brand sheet →", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
