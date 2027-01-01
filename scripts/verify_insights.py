#!/usr/bin/env python3
"""v9 전수 검증 ① — 사이트에 보이는 새 통계를 data/dataset.json·data/availability.json 에서
독립적으로(insights.py 를 import 하지 않고) 다시 계산해 빌드된 index.html 의 SSR 숫자와 대조한다.
0 discrepancy → exit 0, 아니면 exit 1.
"""
from __future__ import annotations

import html as _html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
AV = json.loads((ROOT / "data/availability.json").read_text(encoding="utf-8"))
HTML = (ROOT / "index.html").read_text(encoding="utf-8")
TEXT = _html.unescape(re.sub(r"<[^>]+>", "", HTML))


def pct1(n: int, d: int) -> float:
    return ((2000 * n + d) // (2 * d)) / 10.0 if d else 0.0


def fmt(v: float) -> str:
    return str(int(v)) if float(v) == int(v) else f"{v:.1f}"


errors: list[str] = []
checked = 0


def check(cond: bool, label: str, got=None, exp=None):
    global checked
    checked += 1
    if not cond:
        errors.append(f"{label}: got={got!r} expected={exp!r}")


works = DS["works"]
by_id = {w["id"]: w for w in works}
by_title = {w["title"]: w for w in works}
top1 = [by_id[i] for i in DS["top1_ids"]]
meta = DS["meta"]
panel = {p["key"]: p for p in meta["panel"]}
ott_name = {p["key"]: p["name"] for p in DS["providers"]}

# availability.json 교차확인 — dataset의 ott_keys가 availability.json offers 와 같은지
av_bad = []
for w in works:
    av_w = AV["works"].get(w["id"])
    if av_w is None:
        continue
    av_otts = sorted({o["ott"] for o in av_w.get("offers", []) if o["ott"] in [x["key"] for x in DS["otts"]]})
    if av_otts != sorted(w.get("ott_keys") or []):
        av_bad.append((w["id"], av_otts, w.get("ott_keys")))
check(len(av_bad) == 0, "dataset.json ott_keys == availability.json offers (cross-file)", av_bad[:3], [])

# ── 1. AI 6곳 × OTT 편향 ──
kd = next(c for c in DS["categories"] if c.get("model_mentions"))
mm = kd["model_mentions"]
order = mm["order"]
rows = mm["rows"]
mapped = [r for r in rows if r["name"] in by_title and (by_title[r["name"]].get("ott_keys") or [])]
assert len(mapped) == 5
for i, k in enumerate(order):
    den = sum(r["counts"][i] for r in mapped)
    for o in ("netflix", "tving", "wavve", "watcha"):
        n = sum(r["counts"][i] for r in mapped if o in by_title[r["name"]]["ott_keys"])
        p = pct1(n, den)
        pat = rf'data-bias-row="{k}"[^>]*>.*?<td data-ott="{o}" data-n="{n}" data-den="{den}" data-pct="{p:.1f}"'
        m = re.search(rf'<tr data-bias-row="{k}" data-den="{den}">(.*?)</tr>', HTML, re.S)
        tds = re.findall(r'<td data-ott="([^"]+)" data-n="(\d+)" data-den="(\d+)" data-pct="([\d.]+)">.*?<b>([^<]+)</b><small>([^<]+)</small>', m.group(1)) if m else []
        td = next((t for t in tds if t[0] == o), None)
        check(td is not None and int(td[1]) == n and int(td[2]) == den and td[3] == f"{p:.1f}" and td[4] == f"{fmt(p)}%" and td[5] == f"{n}/{den}",
              f"bias {panel[k]['service']}×{ott_name[o]} ({n}/{den} = {p:.1f}%)", td, (n, den, p))

# ── 2. 44편 공급 편중 ──
for o in DS["otts"]:
    k = o["key"]
    n = sum(1 for w in works if k in (w.get("ott_keys") or []))
    p = pct1(n, len(works))
    m = re.search(rf'data-sup-ott="{k}" data-n="{n}" data-pct="{p:.1f}"', HTML)
    check(m is not None, f"supply bar {ott_name[k]} {n}/{len(works)} = {p:.1f}%", m is not None, True)
with_ott = [w for w in works if w.get("ott_keys")]
excl = [w for w in with_ott if len(w["ott_keys"]) == 1]
excl_nf = [w for w in excl if w["ott_keys"][0] == "netflix"]
check(f"한 곳에서만 볼 수 있는 작품 {len(excl)}편" in TEXT, "exclusive count", len(excl), "in HTML")
check(f"(OTT 있는 {len(with_ott)}편의 {pct1(len(excl), len(with_ott)):.1f}%)" in TEXT, "exclusive pct", pct1(len(excl), len(with_ott)), "in HTML")
check(f"{len(excl_nf)}편({pct1(len(excl_nf), len(excl)):.1f}%)이 넷플릭스 독점" in TEXT, "netflix exclusive", len(excl_nf), "in HTML")

# ── 3. 시간 왜곡 ──
def bk(y):
    return "~1999" if y < 2000 else "2000~2009" if y <= 2009 else "2010~2019" if y <= 2019 else "2020~2026"

yw = [w for w in works if isinstance(w.get("year"), int)]
ref = int(str(meta["week_start"])[:4])
for key in ("~1999", "2000~2009", "2010~2019", "2020~2026"):
    n = sum(1 for w in yw if bk(w["year"]) == key)
    p = pct1(n, len(yw))
    check(f'data-bucket="{key}" data-n="{n}" data-pct="{p:.1f}"' in HTML, f"year bucket {key} {n}/{len(yw)} = {p:.1f}%", n, "in HTML")
avg_all = round(ref - sum(w["year"] for w in yw) / len(yw), 1)
avg_top1 = round(ref - sum(w["year"] for w in top1) / len(top1), 1)
check(avg_top1 == 12.4 and f"평균 {avg_top1:.1f}년" in TEXT, "top1 avg age 12.4년", avg_top1, 12.4)
check(f"44편 평균 {avg_all:.1f}년" in TEXT, "all44 avg age 12.0년", avg_all, 12.0)
cat_ages = []
for c in DS["categories"]:
    ys = [by_id[t["work"]]["year"] for t in c["top"] if isinstance(by_id[t["work"]].get("year"), int)]
    if ys:
        cat_ages.append((round(ref - sum(ys) / len(ys), 1), c["label"], round(sum(ys) / len(ys), 1)))
old = max(cat_ages)
new = min(cat_ages)
check(old[1] == "코미디 시리즈" and old[0] == 27.6 and f"{old[1]} {old[0]:.1f}년" in TEXT, "oldest category 27.6년", old, "in HTML")
check(new[1] == "리얼리티 TV" and new[0] == 5.6 and f"{new[1]} {new[0]:.1f}년" in TEXT, "newest category 5.6년", new, "in HTML")

# ── 4. 표심 격차 ──
unanim = [r for r in rows if all(c > 0 for c in r["counts"])]
check(f"{len(unanim)}/{len(rows)}편 만장일치" in TEXT, "unanimous count", len(unanim), "in HTML")
split = max(rows, key=lambda r: max(r["counts"]) - min(r["counts"]))
smax = max(range(6), key=lambda i: split["counts"][i])
smin = min(range(6), key=lambda i: split["counts"][i])
check(split["name"] == "비밀의 숲" and split["counts"][smax] == 10 and split["counts"][smin] == 0 and panel[order[smax]]["service"] == "Gemini" and panel[order[smin]]["service"] == "네이버 AI탭",
      "most split work 비밀의 숲 Gemini 10 vs 네이버 AI탭 0", (split["name"], split["counts"][smax], split["counts"][smin]), None)
check("「비밀의 숲」 Gemini 10회 · 네이버 AI탭 0회 — 가장 많이 갈린 작품 (격차 10)" in TEXT, "most split fact in HTML", None, None)
best = max(((c, r["name"], i) for r in rows for i, c in enumerate(r["counts"])))
serv_tot = [sum(r["counts"][i] for r in rows) for i in range(6)]
grand = sum(serv_tot)
check(best == (11, "시그널", 3) and panel[order[3]]["service"] == "Gemini" and f"Gemini → 「시그널」 11회" in TEXT, "max single Gemini 시그널 11회", best, None)
check(f"답변 32개 중 11개({pct1(11, 32):.1f}%)" in TEXT and f"전체 언급 {serv_tot[3]}회의 {pct1(11, serv_tot[3]):.1f}%" in TEXT, "max single pct 34.4% / 16.9%", (pct1(11, 32), pct1(11, serv_tot[3])), None)
zeros = [(panel[k]["service"], sum(1 for r in rows if r["counts"][i] == 0)) for i, k in enumerate(order)]
zt = max(zeros, key=lambda x: x[1])
check(zt == ("네이버 AI탭", 3) and "네이버 AI탭은 10편 중 3편" in TEXT, "zero model 네이버 AI탭 3편", zt, None)
over = max(((r["counts"][i] / serv_tot[i]) / (sum(r["counts"]) / grand), k, i, r) for i, k in enumerate(order) for r in rows if r["counts"][i] > 0)
idx = round(over[0], 1)
check(idx == 2.3 and panel[over[1]]["service"] == "네이버 AI탭" and over[3]["name"] == "오징어 게임", "overindex 네이버 AI탭→오징어 게임 2.3배", (idx, panel[over[1]]["service"], over[3]["name"]), None)
check("네이버 AI탭 → 「오징어 게임」 — 이 AI 언급의 29.2% (전체 평균 12.5%의 2.3배)" in TEXT, "overindex fact in HTML", None, None)
surges = []
for c in DS["categories"]:
    for t in c["top"]:
        prev = t.get("previous_rank")
        if prev and prev != t["rank"]:
            surges.append((prev - t["rank"], by_id[t["work"]]["title"], prev, t["rank"]))
sg = max(surges)
check(sg == (202, "슈츠", 204, 2) and "「슈츠」 지난주 204위 → 이번 주 2위 (+202계단)" in TEXT, "surge 슈츠 204→2 (+202)", sg, None)

# ── 5. 발견 카드 3장 문구 == 계산값 ──
check(f"{old[1]}는 평균 {old[0]:.1f}년 전 작품" in TEXT, "discover card time big", None, None)
check(f"{old[1]} 1~5위 평균 {old[2]:.1f}년작 · {new[1]}는 {new[0]:.1f}년({new[2]:.1f}년작)" in TEXT, "discover card time desc", None, None)
tv = [(pct1(sum(r["counts"][i] for r in mapped if "tving" in by_title[r["name"]]["ott_keys"]), sum(r["counts"][i] for r in mapped)), k) for i, k in enumerate(order)]
hi = max(tv, key=lambda x: (x[0], -order.index(x[1])))
lo = min(tv, key=lambda x: (x[0], order.index(x[1])))
exp_bias_big = f"티빙 언급 비중 {fmt(hi[0])}% vs {fmt(lo[0])}%"
check(exp_bias_big == "티빙 언급 비중 75% vs 25%" and exp_bias_big in TEXT, "discover card bias big", exp_bias_big, "in HTML")
check(f"{panel[hi[1]]['service']} {fmt(hi[0])}% · {panel[lo[1]]['service']} {fmt(lo[0])}% — K-드라마 상위 10편 중 OTT 확인 {len(mapped)}편 기준" in HTML, "discover card bias desc", None, None)
check("지난주 204위 → 이번 주 2위" in TEXT and "「슈츠」 · 드라마 시리즈 · +202계단" in HTML, "discover card surge big/desc", None, None)

print(f"verify_insights: {checked} checks · discrepancies: {len(errors)}")
for e in errors:
    print("  DISCREPANCY:", e)
sys.exit(1 if errors else 0)
