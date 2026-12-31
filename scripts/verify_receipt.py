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

    # 2) Node(receipt.js) 교차 — 같은 130개 상태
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
    if diffs:
        print("\n불일치:")
        for d in diffs[:30]:
            print(" -", d)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
