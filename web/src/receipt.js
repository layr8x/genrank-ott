/* v11 — 「이달의 OTT 판정 영수증 · 손해 계산기」 순수 계산 (React·Node 공용, 의존성 0)
   scripts/receipt.py 와 같은 규칙·같은 반올림. scripts/verify_receipt.py 가 둘을 교차 검산한다. */

export function pct1(n, d) {
  if (!d) return 0;
  return Math.floor((n * 1000) / d + 0.5) / 10;
}

export function r1(x) {
  return Math.floor(x * 10 + 0.5) / 10;
}

export function fmtPct(v) {
  return Number.isInteger(v) ? String(v) : Number(v).toFixed(1);
}

export function won(n) {
  return '₩' + String(Math.trunc(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

export function topicParticle(name) {
  const s = String(name || '');
  if (!s) return '는';
  const c = s.charCodeAt(s.length - 1);
  if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28 ? '은' : '는';
  return '는';
}

export function eulReul(name) {
  /* 목적격 조사 을/를 — 받침 있으면 을, 없거나 '+' 등이면 를 */
  const s = String(name || '');
  if (!s) return '를';
  const c = s.charCodeAt(s.length - 1);
  if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28 ? '을' : '를';
  return '를';
}

export const SWAP_APPLY_LABEL = '이 조합 적용하기';
export const GENRANK_SOURCE_URL = 'https://www.genrank.com/ko-kr'; // 2027-01-01 브라우저 확인 HTTP 200

export function isFree(w) {
  if (w.yt_free) return true;
  return (w.offers || []).some((o) => o.kind === 'free' || o.kind === 'ads');
}

export function computeReceipt(ds, pricing, st) {
  const works = ds.works;
  const byId = {};
  works.forEach((w) => (byId[w.id] = w));
  const top1 = ds.top1_ids.map((i) => byId[i]).filter(Boolean);
  const keys = ds.otts.map((o) => o.key);
  const names = {};
  ds.providers.forEach((p) => (names[p.key] = p.name));
  const meta = ds.meta;
  const refYear = parseInt(String(meta.week_start || meta.edition_date || '2026').slice(0, 4), 10);
  const none = !!(st && st.none);
  const raw = (st && st.otts) || [];
  const sel = none ? [] : keys.filter((k) => raw.indexOf(k) >= 0);
  const mode = none ? 'none' : sel.length ? 'selected' : 'empty';
  const pOtts = pricing.otts;

  const items = sel.map((k) => {
    const info = pOtts[k];
    const t = top1.filter((w) => (w.ott_keys || []).indexOf(k) >= 0).length;
    const a = works.filter((w) => (w.ott_keys || []).indexOf(k) >= 0).length;
    return {
      key: k,
      name: names[k] || k,
      plan: info.plan,
      fee: Number(info.price),
      yearly: Number(info.price) * 12,
      top1: t,
      all: a,
      all_pct: pct1(a, works.length),
      waste: t === 0,
    };
  });

  const monthly = items.reduce((s, it) => s + it.fee, 0);
  const yearly = monthly * 12;

  const onIds = {};
  top1.forEach((w) => {
    if (sel.some((k) => (w.ott_keys || []).indexOf(k) >= 0)) onIds[w.id] = true;
  });
  const onWorks = top1.filter((w) => onIds[w.id]);
  const top1On = onWorks.length;
  const top1Free = top1.filter((w) => !onIds[w.id] && isFree(w)).length;
  const top1Miss = top1.length - top1On - top1Free;

  const coveredAll = works.filter((w) => sel.some((k) => (w.ott_keys || []).indexOf(k) >= 0)).length;
  const coveredAllPct = pct1(coveredAll, works.length);
  const costPerTitle = mode === 'selected' && coveredAll > 0 ? Math.floor(monthly / coveredAll + 0.5) : null;

  let classic = null;
  if (mode === 'selected' && onWorks.length) {
    const years = onWorks.map((w) => w.year).filter((y) => typeof y === 'number');
    if (years.length) {
      const avgYear = years.reduce((a, b) => a + b, 0) / years.length;
      classic = {
        n: onWorks.length,
        avg_year: r1(avgYear),
        avg_age: r1(refYear - avgYear),
        recent: years.filter((y) => y >= 2020).length,
      };
    }
  }

  const wasteItems = items.filter((it) => it.waste);
  const wasteKeys = wasteItems.map((it) => it.key);
  const wasteYearly = wasteItems.reduce((s, it) => s + it.yearly, 0);

  // v12 — 영수증 최상단 압도적 헤드라인(위계 역전). 모든 값은 위 실측 계산에서만 나온다.
  let headline = null;
  if (mode === 'none') {
    headline = {
      kind: 'none', tone: 'ink',
      lead: '월', value: won(0), tail: `· 무료 ${top1Free}편`,
      sub: '구독 없이 유튜브 무료작만 시청',
    };
  } else if (mode === 'selected' && wasteItems.length) {
    if (coveredAll === 0) {
      headline = {
        kind: 'full_waste', tone: 'danger',
        lead: '연', value: won(wasteYearly), tail: '전액 낭비',
        sub: `볼 수 있는 ${works.length}편 = 0편 · AI 추천 0편 OTT ${wasteItems.length}곳`,
      };
    } else {
      headline = {
        kind: 'partial_waste', tone: 'danger',
        lead: '연', value: won(wasteYearly), tail: '낭비',
        sub: `AI 추천 0편 OTT ${wasteItems.length}곳 해지 가능`,
      };
    }
  } else if (mode === 'selected') {
    headline = {
      kind: 'value', tone: 'ink',
      lead: '편당', value: won(costPerTitle), tail: '',
      sub: `월 ${won(monthly)}으로 전체 ${works.length}편 중 ${coveredAll}편(${fmtPct(coveredAllPct)}%) 커버`,
    };
  }

  let bestValueKey = null;
  let prescription = '';
  if (mode === 'empty') {
    prescription = '';
  } else if (mode === 'none') {
    const cnt = {};
    keys.forEach((k) => (cnt[k] = top1.filter((w) => (w.ott_keys || []).indexOf(k) >= 0).length));
    const bestK = keys.slice().sort((a, b) => cnt[b] - cnt[a] || keys.indexOf(a) - keys.indexOf(b))[0];
    prescription = `구독 없음\u00A0— 유튜브 무료 ${top1Free}편 · 못 봄 ${top1Miss}편, ${names[bestK] || bestK} 하나면 ${cnt[bestK]}편이 열려요`;
  } else if (wasteItems.length) {
    const lastName = wasteItems[wasteItems.length - 1].name;
    const joined = wasteItems.map((it) => it.name).join('·');
    prescription = `${joined}${topicParticle(lastName)} AI\u00A0추천\u00A00편\u00A0— 해지하면 연 ${won(wasteYearly)} 절약`;
  } else {
    const best = items
      .slice()
      .sort((a, b) => a.fee / a.all - b.fee / b.all || b.top1 - a.top1 || a.fee - b.fee || keys.indexOf(a.key) - keys.indexOf(b.key))[0];
    bestValueKey = best.key;
    prescription = `${best.name} 하나만으로 전체 ${works.length}편 중 ${best.all}편(${fmtPct(best.all_pct)}%) 커버 · 가장 가성비 좋음`;
  }

  const result = {
    mode,
    none,
    otts: sel,
    week_label: meta.week_label || '',
    ref_year: refYear,
    top1_total: top1.length,
    all_total: works.length,
    items,
    monthly,
    yearly,
    top1_on: top1On,
    top1_free: top1Free,
    top1_miss: top1Miss,
    coverage: top1On,
    covered_all: coveredAll,
    covered_all_pct: coveredAllPct,
    cost_per_title: costPerTitle,
    classic,
    waste_keys: wasteKeys,
    waste_yearly: wasteYearly,
    headline,
    best_value_key: bestValueKey,
    prescription,
    checked_at: pricing.checked_at || '',
    basis: pricing.basis || '',
    footnote: pricing.footnote || '',
  };
  // v13.1 — 127조합 교체 처방 · 파레토 최적 조합 (scripts/receipt.py 와 같은 규칙·같은 문장)
  const top1FreeAll = top1.filter((w) => isFree(w)).length;
  const sw = computeSwap(result, comboTable(ds, pricing), names, keys, top1FreeAll, top1.length);
  result.swap = sw.swap;
  result.pareto_optimal = sw.pareto_optimal;
  result.pareto_text = sw.pareto_optimal ? '동일 예산 최강 조합 ✓' : '';
  result.pareto = sw.pareto;
  result.swap_apply_label = SWAP_APPLY_LABEL;
  return result;
}

/* v13.1 — 127조합(2^7-1) 실측 표 */
export function comboTable(ds, pricing) {
  const works = ds.works;
  const byId = {};
  works.forEach((w) => (byId[w.id] = w));
  const top1 = ds.top1_ids.map((i) => byId[i]).filter(Boolean);
  const keys = ds.otts.map((o) => o.key);
  const pOtts = pricing.otts;
  const wSets = works.map((w) => new Set(w.ott_keys || []));
  const tSets = top1.map((w) => new Set(w.ott_keys || []));
  const rows = [];
  for (let mask = 1; mask < 1 << keys.length; mask++) {
    const sel = keys.filter((_, i) => mask & (1 << i));
    const s = new Set(sel);
    rows.push({
      keys: sel,
      mask,
      cost: sel.reduce((a, k) => a + Number(pOtts[k].price), 0),
      covered: wSets.filter((ws) => sel.some((k) => ws.has(k))).length,
      top1: tSets.filter((ts) => sel.some((k) => ts.has(k))).length,
    });
  }
  return rows;
}

function cmpTuple(a, b) {
  for (let i = 0; i < a.length; i++) {
    const x = a[i];
    const y = b[i];
    if (x < y) return -1;
    if (x > y) return 1;
    if (typeof x === 'string' && x.length !== y.length) {
      /* 문자열 idx 는 같은 길이·단일 숫자 비교만 쓴다 */
    }
  }
  return 0;
}

function paretoFrontier(rows, names, keys, top1Total) {
  const bestAt = {};
  rows.forEach((r) => {
    const c = r.cost;
    const idx = r.keys.map((k) => String(keys.indexOf(k))).join('');
    const cand = [r.covered, r.top1, -r.keys.length];
    const cur = bestAt[c];
    let better = !cur;
    if (cur) {
      for (let i = 0; i < 3; i++) {
        if (cand[i] !== cur.cand[i]) {
          better = cand[i] > cur.cand[i];
          break;
        }
      }
      if (cand[0] === cur.cand[0] && cand[1] === cur.cand[1] && cand[2] === cur.cand[2]) better = idx < cur.idx;
    }
    if (better) bestAt[c] = {cand, idx, r};
  });
  const costs = Object.keys(bestAt).map(Number).sort((a, b) => a - b);
  const out = [];
  let best = -1;
  costs.forEach((c) => {
    const r = bestAt[c].r;
    if (r.covered > best) {
      best = r.covered;
      out.push({
        keys: r.keys.slice(),
        free: false,
        label: r.keys.map((k) => names[k] || k).join('+'),
        cost: c,
        cost_label: won(c),
        covered_all: r.covered,
        top1: r.top1,
        count_label: `${r.covered}편`,
        meta: `AI 1위 ${r.top1}/${top1Total}`,
        current: false,
      });
    }
  });
  return out;
}

export function computeSwap(model, rows, names, keys, top1FreeAll, top1Total) {
  const mode = model.mode;
  let swap = null;
  let paretoOptimal = false;
  let pareto = [];
  const freeStep = {
    keys: [], free: true, label: '무료', cost: 0, cost_label: won(0),
    covered_all: 0, top1: top1FreeAll, count_label: `무료 ${top1FreeAll}편`,
    meta: `AI 1위 무료 ${top1FreeAll}편`, current: false,
  };
  if (mode !== 'selected') {
    if (mode === 'none') {
      freeStep.current = true;
      pareto = [freeStep].concat(paretoFrontier(rows, names, keys, top1Total));
    }
    return {swap, pareto_optimal: paretoOptimal, pareto};
  }
  const C = model.monthly;
  const N = model.covered_all;
  const cur = model.otts;
  const isSubset = (arr) => arr.every((k) => cur.indexOf(k) >= 0);
  let dominated = false;
  const allCands = [];
  rows.forEach((r) => {
    const same = r.keys.length === cur.length && r.keys.every((k) => cur.indexOf(k) >= 0);
    if (same) return;
    if (!((r.cost <= C && r.covered > N) || (r.covered >= N && r.cost < C))) return;
    dominated = true;
    if (isSubset(r.keys)) return;
    const add = r.covered - N;
    const addTop1 = r.top1 - model.top1_on;
    const save = (C - r.cost) * 12;
    const idx = r.keys.map((k) => String(keys.indexOf(k))).join('');
    const score = [-save, -add, -r.top1, r.keys.length, r.cost];
    allCands.push({score, idx, r, addTop1});
  });
  paretoOptimal = !dominated;
  const safe = allCands.filter((c) => c.addTop1 >= 0);
  const cands = safe.length ? safe : allCands;
  if (cands.length) {
    cands.sort((a, b) => cmpTuple(a.score, b.score) || (a.idx < b.idx ? -1 : a.idx > b.idx ? 1 : 0));
    const r = cands[0].r;
    const fromNames = model.otts.map((k) => names[k] || k);
    const toNames = r.keys.map((k) => names[k] || k);
    const fromJoined = fromNames.join('+');
    const toJoined = toNames.join('+');
    const saveMonthly = C - r.cost;
    const saveYearly = saveMonthly * 12;
    const addCovered = r.covered - N;
    const addTop1 = r.top1 - model.top1_on;
    const saveText = saveYearly > 0 ? `연 ${won(saveYearly)} 절약` : '요금 그대로';
    const addText = addCovered > 0 ? `+${addCovered}편` : `같은 ${N}편`;
    const top1Text = addTop1 > 0 ? `AI 1위 +${addTop1}편` : addTop1 < 0 ? `AI 1위 ${addTop1}편` : '';
    const route = `${fromJoined} → ${toJoined}`;
    const text = [route, saveText, addText, top1Text].filter(Boolean).join(' · ');
    swap = {
      from_keys: model.otts.slice(), from_names: fromNames, from_joined: fromJoined,
      to_keys: r.keys.slice(), to_names: toNames, to_joined: toJoined,
      to_cost: r.cost, to_yearly: r.cost * 12,
      to_covered_all: r.covered, to_top1: r.top1,
      save_monthly: saveMonthly, save_yearly: saveYearly,
      add_covered: addCovered, add_top1: addTop1,
      route, save_text: saveText, add_text: addText, top1_text: top1Text, text,
    };
  }
  pareto = [Object.assign({}, freeStep)].concat(paretoFrontier(rows, names, keys, top1Total)).map((s) => ({
    ...s,
    current: !s.free && s.keys.length === cur.length && s.keys.every((k) => cur.indexOf(k) >= 0),
  }));
  return {swap, pareto_optimal: paretoOptimal, pareto};
}

/* v13 — 원클릭 해지 시뮬레이션. 실제 선택(st)은 그대로 두고, 선택된 OTT 가운데 cancelKeys 를
   해지했을 때 「얼마 아끼고 · 1위 몇 편을 잃고 · 전체 몇 편이 줄어드는지」만 계산한다.
   scripts/receipt.py compute_cancel_sim 과 같은 규칙·같은 문장. 다르면 verify_receipt.py 가 잡는다. */
export function computeCancelSim(ds, pricing, st, cancelKeys) {
  const base = computeReceipt(ds, pricing, st);
  if (base.mode !== 'selected') return null;
  const keys = ds.otts.map((o) => o.key);
  const rawCancel = Array.isArray(cancelKeys) ? cancelKeys : [];
  const cancel = keys.filter((k) => base.otts.indexOf(k) >= 0 && rawCancel.indexOf(k) >= 0);
  if (!cancel.length) return null;
  const kept = base.otts.filter((k) => cancel.indexOf(k) < 0);
  const works = ds.works;
  const byId = {};
  works.forEach((w) => (byId[w.id] = w));
  const top1 = ds.top1_ids.map((i) => byId[i]).filter(Boolean);
  const names = {};
  ds.providers.forEach((p) => (names[p.key] = p.name));
  const fee = {};
  base.items.forEach((it) => (fee[it.key] = it.fee));
  const on = (sel) => {
    const m = {};
    top1.forEach((w) => {
      if (sel.some((k) => (w.ott_keys || []).indexOf(k) >= 0)) m[w.id] = true;
    });
    return m;
  };
  const beforeOn = on(base.otts);
  const afterOn = on(kept);
  const lost = top1.filter((w) => beforeOn[w.id] && !afterOn[w.id]);
  const coveredAfter = works.filter((w) => kept.some((k) => (w.ott_keys || []).indexOf(k) >= 0)).length;
  const savedMonthly = cancel.reduce((s, k) => s + fee[k], 0);
  const savedYearly = savedMonthly * 12;
  const afterMonthly = base.monthly - savedMonthly;
  const afterYearly = afterMonthly * 12;
  const cancelNames = cancel.map((k) => names[k] || k);
  const joined = cancelNames.join('·');
  const lostLine = lost.length
    ? lost.slice(0, 2).map((w) => w.title).join(' · ') + (lost.length > 2 ? ` 외 ${lost.length - 2}편` : '')
    : '없음';
  const allLine =
    coveredAfter === base.covered_all
      ? `${base.covered_all}편 → ${coveredAfter}편 (변화 없음)`
      : `${base.covered_all}편 → ${coveredAfter}편 (-${base.covered_all - coveredAfter}편)`;
  return {
    cancel,
    cancel_names: cancelNames,
    cancel_joined: joined,
    what: `${joined}${eulReul(cancelNames[cancelNames.length - 1])} 해지하면`,
    kept,
    saved_monthly: savedMonthly,
    saved_yearly: savedYearly,
    lost_top1: lost.length,
    lost_titles: lost.map((w) => w.title),
    lost_line: lostLine,
    covered_before: base.covered_all,
    covered_after: coveredAfter,
    all_total: base.all_total,
    all_line: allLine,
    after_monthly: afterMonthly,
    after_yearly: afterYearly,
    after_line: `월 ${won(afterMonthly)} · 연 ${won(afterYearly)}`,
    top1_on_before: base.top1_on,
    top1_on_after: top1.filter((w) => afterOn[w.id]).length,
    after_mode: kept.length ? 'selected' : 'empty',
    headline: {lead: '연', value: won(savedYearly), tail: '절약'},
  };
}
