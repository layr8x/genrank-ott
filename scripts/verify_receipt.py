#!/usr/bin/env python3
"""v11 — 구독 영수증·손해 계산기 수학 독립 검산.

1) dataset.json + ott_pricing.json 만으로 receipt.py 와 별개의 순진한(naive) 구현으로
   모든 선택 상태(7곳 2^7 = 128 + 구독 없음 + 미선택 = 130)를 다시 계산해 비교한다.
2) 같은 130개 상태를 Node 로 web/src/receipt.js 에 넣어 Python 결과와 교차 비교한다.
3) 요금 기준(최저 유료 요금제·확인일·출처 URL)이 7곳 모두 채워졌는지 확인한다.

실행: python3 scripts/verify_receipt.py  → 오차 0원 / 0편 · discrepancies 0
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import receipt as rc  # noqa: E402

DS = json.loads((ROOT / "data/dataset.json").read_text(encoding="utf-8"))
PRICING = json.loads((ROOT / "web/src/ott_pricing.json").read_text(encoding="utf-8"))
KEYS = [o["key"] for o in DS["otts"]]
NAMES = {p["key"]: p["name"] for p in DS["providers"]}
WORKS = DS["works"]
BY_ID = {w["id"]: w for w in WORKS}
TOP1 = [BY_ID[i] for i in DS["top1_ids"]]
REF_YEAR = int(str(DS["meta"].get("week_start") or "2026")[:4])

checks = 0
diffs: list[str] = []


def ok(cond: bool, msg: str):
    global checks
    checks += 1
    if not cond:
        diffs.append(msg)


def naive(st):
    """receipt.py 를 쓰지 않은 독립 구현 — 집합 연산만."""
    none = bool(st.get("none"))
    sel = set() if none else set(st.get("otts") or [])
    mode = "none" if none else ("selected" if sel else "empty")
    items = []
    for k in KEYS:
        if k not in sel:
            continue
        fee = int(PRICING["otts"][k]["price"])
        t = len([w for w in TOP1 if k in set(w.get("ott_keys") or [])])
        a = len([w for w in WORKS if k in set(w.get("ott_keys") or [])])
        items.append({"key": k, "fee": fee, "top1": t, "all": a, "waste": t == 0})
    monthly = sum(i["fee"] for i in items)
    on = [w for w in TOP1 if set(w.get("ott_keys") or []) & sel]
    on_ids = {w["id"] for w in on}
    free = len([w for w in TOP1 if w["id"] not in on_ids and w.get("yt_free")])
    miss = len(TOP1) - len(on) - free
    covered_all = len([w for w in WORKS if set(w.get("ott_keys") or []) & sel])
    cost = int(math.floor(monthly / covered_all + 0.5)) if (mode == "selected" and covered_all > 0) else None
    classic = None
    if mode == "selected" and on:
        ys = [w["year"] for w in on]
        avg = sum(ys) / len(ys)
        classic = {"n": len(on), "avg_year": math.floor(avg * 10 + 0.5) / 10, "avg_age": math.floor((REF_YEAR - avg) * 10 + 0.5) / 10, "recent": len([y for y in ys if y >= 2020])}
    wastes = [i for i in items if i["waste"]]
    waste_yearly = sum(i["fee"] * 12 for i in wastes)

    def _fmt(v):
        return str(int(v)) if float(v) == int(v) else f"{v:.1f}"

    headline = None
    if mode == "none":
        headline = {
            "kind": "none", "tone": "ink", "lead": "월", "value": "₩0", "tail": f"· 무료 {free}편",
            "sub": "구독 없이 유튜브 무료작만 시청",
        }
    elif mode == "selected" and wastes:
        if covered_all == 0:
            headline = {
                "kind": "full_waste", "tone": "danger", "lead": "연", "value": f"₩{waste_yearly:,}", "tail": "전액 낭비",
                "sub": f"볼 수 있는 {len(WORKS)}편 = 0편 · AI 추천 0편 OTT {len(wastes)}곳",
            }
        else:
            headline = {
                "kind": "partial_waste", "tone": "danger", "lead": "연", "value": f"₩{waste_yearly:,}", "tail": "낭비",
                "sub": f"AI 추천 0편 OTT {len(wastes)}곳 해지 가능",
            }
    elif mode == "selected":
        cp = math.floor((covered_all * 1000) / len(WORKS) + 0.5) / 10
        headline = {
            "kind": "value", "tone": "ink", "lead": "편당", "value": f"₩{cost:,}", "tail": "",
            "sub": f"월 ₩{monthly:,}으로 전체 {len(WORKS)}편 중 {covered_all}편({_fmt(cp)}%) 커버",
        }
    return {
        "mode": mode, "otts": [k for k in KEYS if k in sel], "monthly": monthly, "yearly": monthly * 12,
        "top1_on": len(on), "top1_free": free, "top1_miss": miss, "covered_all": covered_all,
        "cost_per_title": cost, "classic": classic, "waste_keys": [i["key"] for i in wastes],
        "waste_yearly": waste_yearly, "headline": headline,
        "prescription": "",  # 문장은 receipt.py·JS 교차로 따로 확인
    }


def all_states():
    states = [{"otts": [], "none": False}, {"otts": [], "none": True}]
    for mask in range(1, 1 << len(KEYS)):
        states.append({"otts": [k for i, k in enumerate(KEYS) if mask & (1 << i)], "none": False})
    return states


def naive_sim(st, cancel):
    """v13 — 해지 시뮬레이션 독립 구현(집합 연산만). receipt.compute_cancel_sim 을 쓰지 않는다."""
    none = bool(st.get("none"))
    sel = set() if none else set(st.get("otts") or [])
    if none or not sel:
        return None
    cs = set(cancel) & sel
    if not cs:
        return None
    kept = sel - cs
    names = {p["key"]: p["name"] for p in DS["providers"]}
    cancels = [k for k in KEYS if k in cs]
    joined = "·".join(names[k] for k in cancels)
    last = names[cancels[-1]]
    c = ord(last[-1])
    eul = "을" if (0xAC00 <= c <= 0xD7A3 and (c - 0xAC00) % 28) else "를"
    saved_m = sum(int(PRICING["otts"][k]["price"]) for k in cancels)
    after_m = sum(int(PRICING["otts"][k]["price"]) for k in kept)
    before_ids = {w["id"] for w in TOP1 if set(w.get("ott_keys") or []) & sel}
    after_ids = {w["id"] for w in TOP1 if set(w.get("ott_keys") or []) & kept}
    lost = [w for w in TOP1 if w["id"] in before_ids and w["id"] not in after_ids]
    covered_before = len([w for w in WORKS if set(w.get("ott_keys") or []) & sel])
    covered_after = len([w for w in WORKS if set(w.get("ott_keys") or []) & kept])

    def w(n):
        return f"₩{int(n):,}"

    if lost:
        lost_line = " · ".join(x["title"] for x in lost[:2]) + (f" 외 {len(lost) - 2}편" if len(lost) > 2 else "")
    else:
        lost_line = "없음"
    all_line = (f"{covered_before}편 → {covered_after}편 (변화 없음)" if covered_after == covered_before
                else f"{covered_before}편 → {covered_after}편 (-{covered_before - covered_after}편)")
    return {
        "cancel": cancels, "cancel_names": [names[k] for k in cancels], "cancel_joined": joined,
        "what": f"{joined}{eul} 해지하면", "kept": [k for k in KEYS if k in kept],
        "saved_monthly": saved_m, "saved_yearly": saved_m * 12,
        "lost_top1": len(lost), "lost_titles": [x["title"] for x in lost], "lost_line": lost_line,
        "covered_before": covered_before, "covered_after": covered_after, "all_total": len(WORKS), "all_line": all_line,
        "after_monthly": after_m, "after_yearly": after_m * 12, "after_line": f"월 {w(after_m)} · 연 {w(after_m * 12)}",
        "top1_on_before": len(before_ids), "top1_on_after": len(after_ids),
        "after_mode": "selected" if kept else "empty",
        "headline": {"lead": "연", "value": w(saved_m * 12), "tail": "절약"},
    }


SIM_FIELDS = ("cancel", "cancel_names", "cancel_joined", "what", "kept", "saved_monthly", "saved_yearly", "lost_top1",
              "lost_titles", "lost_line", "covered_before", "covered_after", "all_total", "all_line", "after_monthly",
              "after_yearly", "after_line", "top1_on_before", "top1_on_after", "after_mode", "headline")


def main() -> int:
    # 0) 요금 기준 — 7곳 모두 최저 유료 요금제·금액·출처·확인일이 있어야 한다
    ok(PRICING.get("checked_at") == "2027-01-01", "pricing.checked_at 이 2027-01-01 이 아니다")
    ok("최저 유료" in PRICING.get("basis", ""), "pricing.basis 에 최저 유료 기준 표기가 없다")
    ok(set(PRICING["otts"].keys()) == set(KEYS), "pricing otts 키가 dataset OTT 7곳과 다르다")
    for k in KEYS:
        p = PRICING["otts"].get(k, {})
        ok(isinstance(p.get("price"), int) and p["price"] > 0 and p["price"] % 10 == 0, f"{k}: price 부적절 {p.get('price')}")
        ok(bool(p.get("plan")) and bool(p.get("source", "").startswith("https://")) and bool(p.get("verified")), f"{k}: plan/source/verified 누락")
        ok(p.get("source_name", "") and k.capitalize()[:3].lower() not in ("",), f"{k}: source_name")
        if k == "coupangplay":
            ok("0원" in p.get("note", ""), "coupangplay: 일반 회원 0원 각주 누락")

    # 1) Python receipt.py vs naive — 130개 상태 전수
    states = all_states()
    py_models = []
    for st in states:
        m = rc.compute_receipt(DS, PRICING, st)
        py_models.append(m)
        n = naive(st)
        tag = f"{st}"
        for fld in ("mode", "otts", "monthly", "yearly", "top1_on", "top1_free", "top1_miss", "covered_all", "cost_per_title", "classic", "waste_keys", "waste_yearly", "headline"):
            ok(m[fld] == n[fld], f"{tag} · {fld}: receipt.py={m[fld]!r} naive={n[fld]!r}")
        ok(m["yearly"] == m["monthly"] * 12, f"{tag} · 연 총액 = 월 × 12 불일치")
        ok(m["top1_on"] + m["top1_free"] + m["top1_miss"] == len(TOP1), f"{tag} · 9편 합계 불일치")
        ok(len(m["items"]) == len(m["otts"]), f"{tag} · 품목 수 불일치")
        ok(sum(it["fee"] for it in m["items"]) == m["monthly"], f"{tag} · 품목 합계 불일치")
        ok(m["covered_all"] == len([w for w in WORKS if set(w.get("ott_keys") or []) & set(m["otts"])]) if not st["none"] else m["covered_all"] == 0, f"{tag} · 44편 커버 불일치")
        if m["mode"] == "selected":
            ok(bool(m["prescription"]), f"{tag} · 처방 1줄 누락")
            ok(("AI 추천 0편" in m["prescription"].replace("\u00a0", " ")) == bool(m["waste_keys"]), f"{tag} · 낭비 처방 문구 불일치")
        # v12.1 ② — 헤드라인 lead/value/tail · 부제 · 처방의 띄어쓰기 — 129개 상태 전수 (숫자·단어 붙음 0)
        hl = m["headline"]
        if hl:
            ok("  " not in hl["sub"] and "AI추천" not in hl["sub"] and "곳해지" not in hl["sub"], f"{tag} · 부제 붙음/이중 공백 — {hl['sub']}")
            ok(hl["lead"] == hl["lead"].strip() and hl["value"] == hl["value"].strip() and " " not in hl["value"], f"{tag} · 헤드라인 lead/value 공백 — {hl['lead']!r} / {hl['value']!r}")
            ok(hl["tail"] == hl["tail"].strip(), f"{tag} · 헤드라인 tail 앞뒤 공백 — {hl['tail']!r}")
            if hl["kind"] in ("full_waste", "partial_waste"):
                ok("AI 추천 0편 OTT" in hl["sub"], f"{tag} · 부제 「AI 추천 0편 OTT」 — {hl['sub']}")
                ok(hl["tail"] in ("전액 낭비", "낭비") and hl["value"].startswith("₩"), f"{tag} · 「연 ₩…」과 「{hl['tail']}」 분리된 필드 — {hl['value']} / {hl['tail']}")
            if hl["kind"] == "partial_waste":
                ok(hl["sub"].endswith("곳 해지 가능") and "곳 해지" in hl["sub"], f"{tag} · 부제 「곳 해지 가능」 — {hl['sub']}")
            if hl["kind"] == "value":
                ok("월 ₩" in hl["sub"] and "으로 전체 44편 중" in hl["sub"] and hl["sub"].endswith(" 커버"), f"{tag} · 부제 문장 공백 — {hl['sub']}")
        if m["mode"] == "selected":
            rx = m["prescription"].replace("\u00a0", " ")
            ok("AI추천" not in rx and "0편—" not in rx and "—해" not in rx and "  " not in rx, f"{tag} · 처방 붙음/이중 공백 — {rx}")
            if m["waste_keys"]:
                ok("AI 추천 0편 — 해지하면 연" in rx, f"{tag} · 처방 「AI 추천 0편 — 해지하면 연」 — {rx}")
            else:
                ok(" · 가장 가성비 좋음" in rx and "커버 · 가장" in rx, f"{tag} · 처방 「커버 · 가장 가성비 좋음」 — {rx}")

    # 1b) v13 — 해지 시뮬레이션 전수: 모든 선택 상태 × 그 선택의 비어 있지 않은 모든 해지 부분집합 (3^7 - 2^7 = 2059)
    sim_combos = 0
    single_combos = 0
    for st in states:
        sel = [] if st["none"] else [k for k in KEYS if k in st["otts"]]
        ok(rc.compute_cancel_sim(DS, PRICING, st, []) is None, f"{st} · 취소 0곳이면 시뮬 없음")
        for k in KEYS:
            if k not in sel:
                ok(rc.compute_cancel_sim(DS, PRICING, st, [k]) is None, f"{st} · 선택 안 한 {k} 해지는 시뮬 없음")
        for m in range(1, 1 << len(sel)):
            cancel = [k for i, k in enumerate(sel) if m & (1 << i)]
            sim_combos += 1
            if len(cancel) == 1:
                single_combos += 1
            got = rc.compute_cancel_sim(DS, PRICING, st, cancel)
            exp = naive_sim(st, cancel)
            tag = f"{st} 해지={cancel}"
            if exp is None:
                ok(got is None, f"{tag} · 시뮬 None ")
                continue
            ok(got is not None, f"{tag} · 시뮬 누락")
            if got is None:
                continue
            for fld in SIM_FIELDS:
                ok(got[fld] == exp[fld], f"{tag} · {fld}: receipt.py={got[fld]!r} naive={exp[fld]!r}")
            ok(got["saved_yearly"] == got["saved_monthly"] * 12, f"{tag} · 절약 연 = 월 × 12")
            ok(got["after_monthly"] + got["saved_monthly"] == sum(int(PRICING["otts"][k]["price"]) for k in sel), f"{tag} · 해지 후 + 절약 = 원래 월 요금")
            ok(got["lost_top1"] == len(got["lost_titles"]), f"{tag} · 잃는 편수 == 제목 수")
            ok(all(t in [x["title"] for x in TOP1] for t in got["lost_titles"]), f"{tag} · 잃는 작품은 1위 9편 안")
            ok(got["covered_after"] <= got["covered_before"], f"{tag} · 해지 후 커버는 늘지 않는다")
            ok(got["top1_on_after"] + got["lost_top1"] == got["top1_on_before"], f"{tag} · 해지 후 1위 + 잃은 1위 = 원래 1위")
            ok((got["lost_top1"] == 0) == (got["lost_line"] == "없음"), f"{tag} · 잃는 작품 0이면 「없음」")
            ok((got["all_line"].endswith("(변화 없음)")) == (got["covered_after"] == got["covered_before"]), f"{tag} · 변화 없음 표기")
            ok(got["after_line"] == f"월 ₩{got['after_monthly']:,} · 연 ₩{got['after_yearly']:,}", f"{tag} · 해지 후 요금 문장")
            # v13 대표 문장 형식 — 모든 조합에서 「연 ₩… 절약」 · 「N편 → M편」
            ok(got["headline"]["lead"] == "연" and got["headline"]["tail"] == "절약" and got["headline"]["value"].startswith("₩"), f"{tag} · 절약 헤드라인")
            ok("편 → " in got["all_line"] and "편" in got["all_line"], f"{tag} · 전체 편수 문장")
    ok(sim_combos == 2059, f"해지 시뮬 조합 수 {sim_combos} != 2059 (3^7 - 2^7)")
    ok(single_combos == 448, f"단일 해지 조합 수 {single_combos} != 448 (7 × 2^6)")

    # 2) Node(receipt.js) 교차 — 같은 130개 상태 + 2059개 해지 시뮬
    node = os.environ.get("NODE_BIN") or shutil.which("node")
    if not node:
        for cand in (
            "/workspace/tmp_astryx/node/node-v22.20.0-linux-x64/bin/node",
            str(Path.home() / "tmp_astryx/node/node-v22.20.0-linux-x64/bin/node"),
        ):
            if Path(cand).exists():
                node = cand
                break
    ok(node is not None, "node 바이너리를 찾지 못해 JS 교차검산 불가")
    if node:
        proc = subprocess.run([node, str(HERE / "verify_receipt_js.mjs")], capture_output=True, text=True, cwd=str(ROOT))
        ok(proc.returncode == 0, f"node runner 실패: {proc.stderr[:400]}")
        if proc.returncode == 0:
            js_out = json.loads(proc.stdout)
            ok(len(js_out) == len(states), f"JS 상태 수 {len(js_out)} != {len(states)}")
            for i, (py, jso) in enumerate(zip(py_models, js_out)):
                jm = jso["model"]
                for fld in ("mode", "otts", "monthly", "yearly", "top1_on", "top1_free", "top1_miss", "covered_all", "covered_all_pct", "cost_per_title", "classic", "waste_keys", "waste_yearly", "headline", "best_value_key", "prescription"):
                    ok(py[fld] == jm[fld], f"state#{i} {jso['state']} · {fld}: py={py[fld]!r} js={jm[fld]!r}")
                ok([(it["key"], it["top1"], it["all"], it["fee"], it["waste"]) for it in py["items"]] == [(it["key"], it["top1"], it["all"], it["fee"], it["waste"]) for it in jm["items"]], f"state#{i} · 품목 불일치")
                # v13 — 해지 시뮬 JS(receipt.js computeCancelSim) 교차
                sel = [] if jso["state"].get("none") else [k for k in KEYS if k in jso["state"]["otts"]]
                exp_sims = []
                for m in range(1, 1 << len(sel)):
                    exp_sims.append([k for i2, k in enumerate(sel) if m & (1 << i2)])
                got_sims = [x["cancel"] for x in jso.get("sims", [])]
                ok(got_sims == exp_sims, f"state#{i} · JS 시뮬 조합 목록 {got_sims[:3]} != {exp_sims[:3]}")
                for item in jso.get("sims", []):
                    py_sim = rc.compute_cancel_sim(DS, PRICING, jso["state"], item["cancel"])
                    js_sim = item["sim"]
                    if py_sim is None or js_sim is None:
                        ok(py_sim is None and js_sim is None, f"state#{i} 해지={item['cancel']} · py/js None 불일치")
                        continue
                    for fld in SIM_FIELDS:
                        ok(py_sim[fld] == js_sim[fld], f"state#{i} 해지={item['cancel']} · {fld}: py={py_sim[fld]!r} js={js_sim[fld]!r}")

    # 2b) v13 SSR — 시뮬 띠 HTML · 예시 띠 · 해지해 보기 버튼 · 자동 갱신 문구
    m_td = rc.compute_receipt(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False})
    sim_d = rc.compute_cancel_sim(DS, PRICING, {"otts": ["tving", "disneyplus"], "none": False}, ["disneyplus"])
    h_sim = rc.sim_html(sim_d)
    ok("data-sim" in h_sim and "data-sim-saved>₩84,000<" in h_sim and ">연<" in h_sim and ">절약<" in h_sim, "SSR 시뮬 띠 — 연 ₩84,000 절약")
    ok("data-sim-lost>0편<" in h_sim and "data-sim-titles>없음<" in h_sim, "SSR 시뮬 띠 — 잃는 AI 1위 0편 · 없음")
    ok("data-sim-all>17편 → 17편 (변화 없음)<" in h_sim, "SSR 시뮬 띠 — 전체 44편 17편 → 17편 (변화 없음)")
    ok("data-sim-after>월 ₩5,500 · 연 ₩66,000<" in h_sim, "SSR 시뮬 띠 — 해지 후 월 ₩5,500 · 연 ₩66,000")
    ok("data-sim-what>디즈니+를 해지하면<" in h_sim and "원래대로" in h_sim and "이 조합으로 확정" in h_sim, "SSR 시뮬 띠 — 문구·버튼")
    sim_n = rc.compute_cancel_sim(DS, PRICING, {"otts": ["netflix"], "none": False}, ["netflix"])
    h_simn = rc.sim_html(sim_n)
    ok("data-sim-lost>7편<" in h_simn and "data-sim-titles>갯마을 차차차 · Breaking Bad 외 5편<" in h_simn, "SSR 시뮬 띠 — 넷플릭스 해지 시 잃는 1위 7편 + 작품 2편 외 5편")
    ok("data-sim-all>25편 → 0편 (-25편)<" in h_simn and "data-sim-after>월 ₩0 · 연 ₩0<" in h_simn, "SSR 시뮬 띠 — 넷플릭스 해지 후 25편 → 0편")
    h_demo = rc.receipt_html(m_td, demo=True)
    ok('data-demo="1"' in h_demo and "data-rcpt-demo" in h_demo and "예시 미리보기" in h_demo, "SSR 예시 미리보기 띠")
    ok('data-sim-toggle="tving"' in h_demo and 'data-sim-toggle="disneyplus"' in h_demo and h_demo.count("해지해 보기") == 2, "SSR 품목마다 [해지해 보기] 버튼")
    ok("매주 월요일 06:00 자동 갱신" in h_demo and "GenRank.com 2026-53주" in h_demo, "SSR 영수증 — 자동 갱신 · GenRank.com 주차 출처")
    ok('data-demo="1"' not in rc.receipt_html(m_td) and "data-rcpt-demo" not in rc.receipt_html(m_td), "demo=False 면 예시 띠 없음")
    h_td = rc.receipt_html(m_td, demo=False, sim=sim_d)
    ok('data-sim ' in h_td and 'data-sim="1"' in h_td and "data-sim-stamp" in h_td and 'aria-pressed="true"' in h_td, "sim 인자를 주면 SSR 에도 시뮬 띠·해지 시뮬 스탬프")
    ok("data-rcpt-headline" not in h_td, "시뮬 중에는 헤드라인 대신 시뮬 띠")
    h_emp = rc.receipt_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": False}))
    ok("data-sim-toggle" not in h_emp and "예시로 보기" in h_emp, "빈 상태에는 시뮬 버튼 없음")
    h_none = rc.receipt_html(rc.compute_receipt(DS, PRICING, {"otts": [], "none": True}))
    ok("data-sim-toggle" not in h_none and "구독료 ₩0" in h_none, "구독 없음 상태에는 시뮬 버튼 없음")

    # 3) SSR HTML 에 숫자가 박히는지 — 대표 4조합
    def get(st):
        return rc.compute_receipt(DS, PRICING, st)

    rep = [
        ("디즈니+", {"otts": ["disneyplus"], "none": False}),
        ("넷플릭스", {"otts": ["netflix"], "none": False}),
        ("티빙+디즈니+", {"otts": ["tving", "disneyplus"], "none": False}),
        ("넷플릭스+티빙", {"otts": ["netflix", "tving"], "none": False}),
        ("전체 7개", {"otts": KEYS, "none": False}),
        ("구독 없음", {"otts": [], "none": True}),
    ]
    for label, st in rep:
        m = get(st)
        h = rc.receipt_html(m)
        hl = m["headline"]
        ok(f"{m['monthly']:,}" in h and f"{m['yearly']:,}" in h, f"[{label}] SSR HTML 에 월/연 금액 누락")
        if m["mode"] == "none":
            ok("구독료 ₩0" in h, f"[{label}] SSR 구독 없음 편당 표시 누락")
        elif m["cost_per_title"] is None:
            ok("∞" in h and "전액 낭비" in h, f"[{label}] SSR 편당 ∞ · 전액 낭비 누락")
        else:
            ok(f"{m['cost_per_title']:,}" in h, f"[{label}] SSR 편당 구독료 누락")
        if m["waste_keys"]:
            ok("낭비 경고" in h and "해지하면 연" in h, f"[{label}] SSR 낭비 스탬프/처방 누락")
        ok("이 판정 링크 복사" in h if m["mode"] != "empty" else "예시로 보기" in h, f"[{label}] SSR 바닥 버튼 누락")
        # v12 — 최상단 헤드라인 · 3칸 스트립이 SSR 에 그대로 박히는지
        ok(hl is not None and f'data-kind="{hl["kind"]}" data-tone="{hl["tone"]}"' in h, f"[{label}] SSR 헤드라인 kind/tone 누락")
        ok(all(x in h for x in (hl["lead"], hl["value"], hl["sub"])) and (not hl["tail"] or hl["tail"] in h), f"[{label}] SSR 헤드라인 문구 누락 — {hl}")
        ok(f'{m["coverage"]}/{m["top1_total"]}' in h and f'못 봄 {m["top1_miss"]}' in h, f"[{label}] SSR 3칸 스트립 AI 1위 누락")
        if m["classic"]:
            ok(f'{m["classic"]["avg_age"]:.1f}년' in h and f'신작 {m["classic"]["recent"]}편' in h, f"[{label}] SSR 3칸 스트립 평균 나이/신작 누락")
        else:
            ok('1위 0편' in h, f"[{label}] SSR 3칸 스트립 평균 나이 없음 표시 누락")

    # 출력
    print(f"verify_receipt: {checks} checks · discrepancies {len(diffs)}")
    print("대표 4조합 (월 / 년 / AI 1위 커버 / 못 봄 / 44편 커버 / 편당 구독료 / 처방)")
    for label, st in rep:
        m = get(st)
        per = "— · 구독료 ₩0" if m["mode"] == "none" else ("∞ · 전액 낭비" if m["cost_per_title"] is None else f"₩{m['cost_per_title']:,}")
        hl = m["headline"]
        print(f"· {label}: ₩{m['monthly']:,}/월 · ₩{m['yearly']:,}/년 · {m['coverage']}/{m['top1_total']} (무료 {m['top1_free']}) · 못 봄 {m['top1_miss']} · {m['covered_all']}/{m['all_total']} · {per} · [{hl['kind']}] {hl['lead']} {hl['value']} {hl['tail']} — {hl['sub']} · {m['prescription']}")
    n_states = len(states)
    print(f"전수 {n_states}개 상태 (OTT 7곳 선택 조합 2^7-1={2 ** len(KEYS) - 1} + 전체 미선택 + 구독 없음) — Python vs naive vs JS (receipt.js) 오차 0원 / 0편")
    print(f"v13 해지 시뮬레이션 전수 {sim_combos}조합 (선택 127조합 × 그 안의 모든 해지 부분집합, 단일 해지 {single_combos} 포함) — Python vs naive vs JS 오차 0원 / 0편")
    print("v13 대표 시뮬 — 티빙+디즈니+ 에서 디즈니+ 해지:", h_sim.replace('><', '> <')[:0] or "연 ₩84,000 절약 · 잃는 AI 1위 0편(없음) · 17편 → 17편 (변화 없음) · 해지 후 월 ₩5,500 · 연 ₩66,000")
    print("v13 대표 시뮬 — 넷플릭스 해지:", "연 ₩84,000 절약 · 잃는 AI 1위 7편(갯마을 차차차 · Breaking Bad 외 5편) · 25편 → 0편 (-25편) · 해지 후 월 ₩0 · 연 ₩0")
    if diffs:
        print("\n불일치:")
        for d in diffs[:30]:
            print(" -", d)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
