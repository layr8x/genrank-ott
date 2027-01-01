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
export const SAVE_FIRST_LABEL = '해지 절약 우선';
export const REFRESH_LABEL = '매주 월요일 06:00 자동 갱신';
/* v17.1 R4 — 다음 자동 갱신(weekly_refresh.yml cron "0 21 * * 0" UTC = 월요일 06:00 KST) 라벨.
   scripts/receipt.py next_refresh_label 과 같은 규칙. 예: 「1월 4일(월) 06:00 KST」 */
export const REFRESH_WORKFLOW_URL = 'https://github.com/layr8x/genrank-ott/blob/main/.github/workflows/weekly_refresh.yml';
export function nextRefreshLabel(now) {
  const t = now instanceof Date ? now : new Date();
  const dt = new Date(t.getTime());
  const add = (7 - dt.getUTCDay()) % 7; // 다음 일요일(UTC)
  let target = Date.UTC(dt.getUTCFullYear(), dt.getUTCMonth(), dt.getUTCDate() + add, 21, 0, 0);
  if (target <= t.getTime()) target += 7 * 24 * 3600 * 1000;
  const k = new Date(target + 9 * 3600 * 1000); // KST = UTC+9 → 월요일 06:00
  const wd = ['일', '월', '화', '수', '목', '금', '토'][k.getUTCDay()];
  return `${k.getUTCMonth() + 1}월 ${k.getUTCDate()}일(${wd}) ${String(k.getUTCHours()).padStart(2, '0')}:00 KST`;
}
export const RECEIPT_KICKER = 'OTT 구독 해지·교체 영수증 시뮬레이터';
export const GENRANK_SOURCE_URL = 'https://www.genrank.com/ko-kr'; // 2027-01-01 브라우저 확인 HTTP 200

// v13.2 — viral.js PLATFORM_TITLES 와 같은 집합. OTT 서비스 이름을 작품 엔티티로 잡은 경우를 WoW 에서 제외한다.
export const PLATFORM_TITLES = ['넷플릭스', '티빙', '디즈니+', '쿠팡플레이', '웨이브', '왓챠', '라프텔', '유튜브'];

/* v13.2 — 이번 주 내 OTT 변동(WoW). scripts/receipt.py compute_my_wow 와 같은 규칙·문장.
   후보 = categories[].top[] 가운데 previous_rank 가 있고 플랫폼명이 아닌 실제 작품 중, 내가 고른 OTT 에서 볼 수 있는 것. */
export function computeMyWow(ds, st) {
  const byId = {};
  ds.works.forEach((w) => (byId[w.id] = w));
  const none = !!(st && st.none);
  const keys = ds.otts.map((o) => o.key);
  const raw = (st && st.otts) || [];
  const sel = none ? [] : keys.filter((k) => raw.indexOf(k) >= 0);
  const selset = new Set(sel);
  const items = [];
  ds.categories.forEach((c, ci) => {
    (c.top || []).forEach((t, ti) => {
      if (t.previous_rank == null) return;
      const w = byId[t.work];
      if (!w) return;
      if (PLATFORM_TITLES.indexOf(String(w.title || '').trim()) >= 0) return;
      items.push({
        id: w.id, title: w.title, cat: c.label,
        prev: Number(t.previous_rank), rank: Number(t.rank), delta: Number(t.previous_rank) - Number(t.rank),
        url: w.genrank_url || c.genrank_url, caturl: c.genrank_url, ci, ti, otts: w.ott_keys || [],
      });
    });
  });
  const mine = items.filter((x) => selset.size > 0 && x.otts.some((k) => selset.has(k)));
  const changed = mine.filter((x) => x.delta !== 0);
  const ups = changed.filter((x) => x.delta > 0).slice().sort((a, b) => {
    if (b.delta !== a.delta) return b.delta - a.delta;
    if (a.rank !== b.rank) return a.rank - b.rank;
    if (a.ci !== b.ci) return a.ci - b.ci;
    return a.ti - b.ti;
  });
  const downs = changed.filter((x) => x.delta < 0).slice().sort((a, b) => {
    if (a.delta !== b.delta) return a.delta - b.delta;
    if (a.rank !== b.rank) return a.rank - b.rank;
    if (a.ci !== b.ci) return a.ci - b.ci;
    return a.ti - b.ti;
  });
  let lead = null;
  let dir = null;
  if (ups.length || downs.length) {
    const cands = [];
    if (ups.length) cands.push([0, ups[0]]);
    if (downs.length) cands.push([1, downs[0]]);
    cands.sort((a, b) => {
      const da = Math.abs(a[1].delta);
      const db = Math.abs(b[1].delta);
      if (db !== da) return db - da;
      if (a[0] !== b[0]) return a[0] - b[0];
      if (a[1].rank !== b[1].rank) return a[1].rank - b[1].rank;
      if (a[1].ci !== b[1].ci) return a[1].ci - b[1].ci;
      return a[1].ti - b[1].ti;
    });
    dir = cands[0][0] === 0 ? 'up' : 'down';
    const d = cands[0][1];
    lead = {id: d.id, title: d.title, cat: d.cat, prev: d.prev, rank: d.rank, delta: d.delta, url: d.url};
  }
  const count = changed.length;
  let move = '';
  let label = '0편';
  let text = `이번 주 내 OTT 변동 0편 · ${REFRESH_LABEL}`;
  if (lead) {
    const arrow = dir === 'up' ? '▲' : '▼';
    const signed = lead.delta > 0 ? `+${lead.delta}` : String(lead.delta);
    move = `${arrow} ${lead.title} ${signed}`;
    label = `${count}편 순위 이동`;
    text = `이번 주 내 OTT 변동: ${label} · ${move}`;
  }
  return {count, tracked: mine.length, lead, dir, move, label, text, refresh: REFRESH_LABEL, empty: count === 0};
}

/* v13.2 — 저장 스냅샷(localStorage gr-ott:last_receipt) 비교. scripts/receipt.py verdict_core·snapshot_of·compare_snapshot 과 같은 문장. */
export function verdictCore(m) {
  if (m.mode === 'empty') return '아직 선택 없음';
  if (m.mode === 'none') return `연 ${won(0)} · 무료 ${m.top1_free}편`;
  if (m.waste_yearly > 0) return `연 ${won(m.waste_yearly)} 낭비`;
  return `연 ${won(0)} 최적`;
}

export function snapshotOf(m) {
  return {otts: m.otts.slice(), none: !!m.none, monthly: m.monthly, waste_yearly: m.waste_yearly, covered: m.covered_all, core: verdictCore(m)};
}

export function compareSnapshot(prev, m) {
  const cur = snapshotOf(m);
  const okPrev =
    prev && typeof prev === 'object' && ['monthly', 'waste_yearly', 'covered', 'core'].every((k) => prev[k] !== undefined && prev[k] !== null);
  if (!okPrev) {
    const detail = '조합을 바꾸면 지난 판정과 비교해 드려요';
    return {kind: 'first', detail, text: `이 브라우저에 저장됨 · ${detail}`};
  }
  const same =
    Number(prev.monthly) === cur.monthly && Number(prev.waste_yearly) === cur.waste_yearly &&
    Number(prev.covered) === cur.covered && String(prev.core) === cur.core;
  if (same) {
    const extra = m.mode === 'selected' ? ` · ${cur.covered}편` : '';
    const detail = `지난번과 같은 판정 — ${cur.core}${extra}`;
    return {kind: 'same', detail, text: `이 브라우저에 저장됨 · ${detail}`};
  }
  const detail = String(prev.core) === cur.core
    ? `지난번 ${prev.core} (커버 ${Number(prev.covered)}편) → 지금 ${cur.covered}편`
    : `지난번 ${prev.core} → 지금 ${cur.core}`;
  return {kind: 'diff', detail, text: `이 브라우저에 저장됨 · ${detail}`};
}

/* v16 — 영수증 근거 GenRank.com 원문 딥링크 3종 (작품 · 분야 · 질문). scripts/receipt.py deep_links 와 같은 규칙. */
export const ALLTIME_QUESTION = {
  slug: 'korean-dramas-all-time-ko',
  text: '역대 최고의 한국 드라마는?',
  url: 'https://www.genrank.com/ko-kr/q/korean-dramas-all-time-ko',
};

export function deepLinks(ds, m) {
  const byId = {};
  (ds.works || []).forEach((w) => (byId[w.id] = w));
  const top1 = (ds.top1_ids || []).map((i) => byId[i]).filter(Boolean);
  if (!top1.length) return null;
  const sel = ((m && m.otts) || []).slice();
  const covered = m && m.mode === 'selected' ? top1.filter((w) => (w.ott_keys || []).some((k) => sel.indexOf(k) >= 0)) : [];
  const w = covered.length ? covered[0] : top1[0];
  const p = w.primary || (w.appearances && w.appearances[0]) || {};
  const cat = {key: p.category || '', label: p.category_label || '', url: p.genrank_url || ''};
  const q = cat.key === 'content-tv-kdramas' ? ALLTIME_QUESTION : null;
  return {
    work: {id: w.id, title: w.title, url: w.genrank_url || p.genrank_url || ''},
    category: cat,
    question: q,
    on_selection: covered.length > 0,
  };
}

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
  const sw = computeSwap(result, comboTable(ds, pricing), names, keys, top1FreeAll, top1.length, works.length);
  result.swap = sw.swap;
  result.pareto_optimal = sw.pareto_optimal;
  result.pareto_text = sw.pareto_optimal ? '동일 예산 최강 조합' : '';
  result.pareto = sw.pareto;
  result.swap_apply_label = SWAP_APPLY_LABEL;
  result.save_first = sw.save_first;
  // v13.2 — 이번 주 내 OTT 변동(WoW 실측) · 저장 스냅샷
  result.my_wow = computeMyWow(ds, st);
  // v14 — 중복 구독(겹침) 경고: 2곳 이상 고른 상태에서만
  result.overlap = computeOverlap(ds, sel, items, coveredAll, top1On);
  result.snapshot = snapshotOf(result);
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

function freeStep(top1FreeAll, allTotal, current) {
  return {
    keys: [], free: true, label: '무료', cost: 0, cost_label: won(0),
    covered_all: 0, top1: top1FreeAll, count_label: `무료 AI 1위 ${top1FreeAll}편`,
    meta: `전체 0/${allTotal}편`, current,
  };
}

function paretoFrontier(rows, names, keys, top1Total, allTotal) {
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
        count_label: `전체 ${r.covered}/${allTotal}편`,
        meta: `AI 1위 ${r.top1}/${top1Total}`,
        current: false,
      });
    }
  });
  return out;
}

export function computeSwap(model, rows, names, keys, top1FreeAll, top1Total, allTotal) {
  const mode = model.mode;
  let swap = null;
  let paretoOptimal = false;
  let saveFirst = null;
  let pareto = [];
  const freeStepData = freeStep(top1FreeAll, allTotal, false);
  if (mode !== 'selected') {
    if (mode === 'none') {
      freeStepData.current = true;
      pareto = [freeStepData].concat(paretoFrontier(rows, names, keys, top1Total, allTotal));
    }
    return {swap, pareto_optimal: paretoOptimal, pareto, save_first: saveFirst};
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
    compare: swapCompare(model, r, saveYearly, addCovered, addTop1),
    };
  }
  // v13.2 — 교체 처방도 파레토 최적도 아닌 상태 = 단순 해지만이 절약책. 가장 많이 아끼는 부분집합 1개를 요약한다.
  if (!swap && !paretoOptimal) {
    const sub = [];
    rows.forEach((r) => {
      const ks = r.keys;
      const proper = ks.length < cur.length && isSubset(ks);
      if (!proper) return;
      if (!((r.cost <= C && r.covered > N) || (r.covered >= N && r.cost < C))) return;
      const add = r.covered - N;
      const addTop1 = r.top1 - model.top1_on;
      const save = (C - r.cost) * 12;
      const idx = ks.map((k) => String(keys.indexOf(k))).join('');
      const score = [-save, -add, -r.top1, ks.length, r.cost];
      sub.push({score, idx, r, addTop1});
    });
    const safeSub = sub.filter((c) => c.addTop1 >= 0);
    const pool = safeSub.length ? safeSub : sub;
    if (pool.length) {
      pool.sort((a, b) => cmpTuple(a.score, b.score) || (a.idx < b.idx ? -1 : a.idx > b.idx ? 1 : 0));
      const r = pool[0].r;
      const addTop1 = pool[0].addTop1;
      const keep = new Set(r.keys);
      const dropKeys = model.otts.filter((k) => !keep.has(k));
      const dropNames = dropKeys.map((k) => names[k] || k);
      const saveMonthly = C - r.cost;
      const saveYearly = saveMonthly * 12;
      const addCovered = r.covered - N;
      const saveText = saveYearly > 0 ? `연 ${won(saveYearly)} 절약` : '요금 그대로';
      const addText = addCovered > 0 ? `+${addCovered}편` : `같은 ${N}편`;
      const top1Text = addTop1 > 0 ? ` · AI 1위 +${addTop1}편` : addTop1 < 0 ? ` · AI 1위 ${addTop1}편` : '';
      saveFirst = {
        drop_keys: dropKeys, drop_names: dropNames, keep_keys: r.keys.slice(),
        after_cost: r.cost, after_yearly: r.cost * 12,
        covered_before: N, covered_after: r.covered, add_covered: addCovered,
        save_monthly: saveMonthly, save_yearly: saveYearly, add_top1: addTop1,
        text: `${dropNames.join('·')} 해지 → 월 ${won(r.cost)} · ${addText} · ${saveText}${top1Text}`,
        label: SAVE_FIRST_LABEL,
      };
    }
  }
  pareto = [freeStepData].concat(paretoFrontier(rows, names, keys, top1Total, allTotal)).map((s) => ({
    ...s,
    current: !s.free && s.keys.length === cur.length && s.keys.every((k) => cur.indexOf(k) >= 0),
  }));
  return {swap, pareto_optimal: paretoOptimal, pareto, save_first: saveFirst};
}

/* v14 — 「교체 비교」: 현재 조합 vs 교체 조합을 4개 지표로 나란히 (연 비용 · 편당 가격 · AI 1위 · 전체 편수).
   값은 전부 computeSwap 에서 이미 계산한 실측(to_cost·to_covered·to_top1)과 model 에서만 만든다.
   scripts/receipt.py compute_swap 의 swap["compare"] 와 같은 문장·같은 부호. */
export function swapCompare(model, r, saveYearly, addCovered, addTop1) {
  const fromPer = model.covered_all > 0 ? Math.floor(model.monthly / model.covered_all + 0.5) : null;
  const toPer = r.covered > 0 ? Math.floor(r.cost / r.covered + 0.5) : null;
  const signedWon = (d) => (d > 0 ? `−${won(d)}` : d < 0 ? `+${won(-d)}` : '변화 없음');
  const perDelta = fromPer == null || toPer == null ? '—' : toPer < fromPer ? `−${won(fromPer - toPer)}` : toPer > fromPer ? `+${won(toPer - fromPer)}` : '변화 없음';
  const perDir = fromPer == null || toPer == null ? 'same' : toPer < fromPer ? 'good' : toPer > fromPer ? 'bad' : 'same';
  const cnt = (d) => (d > 0 ? `+${d}편` : d < 0 ? `${d}편` : '변화 없음');
  const rows = [
    {key: 'yearly', label: '연 비용', from: won(model.yearly), to: won(r.cost * 12), delta: signedWon(saveYearly), dir: saveYearly > 0 ? 'good' : saveYearly < 0 ? 'bad' : 'same'},
    {key: 'per', label: '편당 가격', from: fromPer == null ? '—' : won(fromPer), to: toPer == null ? '—' : won(toPer), delta: perDelta, dir: perDir},
    {key: 'top1', label: 'AI 1위', from: `${model.top1_on}/${model.top1_total}`, to: `${r.top1}/${model.top1_total}`, delta: cnt(addTop1), dir: addTop1 > 0 ? 'good' : addTop1 < 0 ? 'bad' : 'same'},
    {key: 'all', label: '전체 편수', from: `${model.covered_all}/${model.all_total}`, to: `${r.covered}/${model.all_total}`, delta: cnt(addCovered), dir: addCovered > 0 ? 'good' : addCovered < 0 ? 'bad' : 'same'},
  ];
  return {rows, from_per: fromPer, to_per: toPer, from_monthly: model.monthly, to_monthly: r.cost};
}

/* v14 — 중복 구독(겹침) 계산: 2곳 이상 고르면 「같은 작품이 몇 편 겹치는지 · 실질 순증이 몇 편인지」를 실측으로 센다.
   · dup     = 고른 OTT 중 2곳 이상에서 볼 수 있는 작품 수(겹치는 작품 편수, distinct)
   · extra   = 개별 커버 합 − 합집합(중복 슬롯 수)
   · net     = 합집합 − 가장 넓은 단일 OTT 커버 (둘째 OTT부터 실제로 새로 보는 편수)
   · top1_*  = 같은 계산을 AI 1위 9편에 대해
   scripts/receipt.py compute_overlap 과 같은 규칙·같은 문장. */
export function computeOverlap(ds, sel, items, coveredAll, top1On) {
  if (!sel || sel.length < 2) return null;
  const onN = (w) => {
    const ks = w.ott_keys || [];
    return sel.reduce((n, k) => n + (ks.indexOf(k) >= 0 ? 1 : 0), 0);
  };
  const byId = {};
  ds.works.forEach((w) => (byId[w.id] = w));
  const top1 = ds.top1_ids.map((i) => byId[i]).filter(Boolean);
  const dup = ds.works.reduce((n, w) => n + (onN(w) >= 2 ? 1 : 0), 0);
  const top1Dup = top1.reduce((n, w) => n + (onN(w) >= 2 ? 1 : 0), 0);
  const slots = items.reduce((s, it) => s + it.all, 0);
  const top1Slots = items.reduce((s, it) => s + it.top1, 0);
  const singleMax = Math.max.apply(null, items.map((it) => it.all));
  const top1SingleMax = Math.max.apply(null, items.map((it) => it.top1));
  const net = coveredAll - singleMax;
  const top1Net = top1On - top1SingleMax;
  const joined = items.map((it) => it.name).join('+');
  const text = dup > 0 ? `겹침 ${dup}편(AI 1위 ${top1Dup}편) — 실질 순증 ${net}편` : `겹침 0편 — 실질 순증 ${net}편`;
  const title = `${joined} 합집합 ${coveredAll}편 = 개별 ${slots}편 − 중복 슬롯 ${slots - coveredAll}편 · 가장 넓은 단일 OTT ${singleMax}편보다 새로 보는 ${net}편`;
  return {
    n: sel.length, joined, slots, union: coveredAll, dup, extra: slots - coveredAll,
    top1_slots: top1Slots, top1_union: top1On, top1_dup: top1Dup, single_max: singleMax, top1_single_max: top1SingleMax,
    net, top1_net: top1Net, warn: dup > 0, text, title,
  };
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

/* ══════════════════════════════════════════════════════════════════════════
   v13.4 — 해지 실행 도구: 체크리스트 · 공식 해지 안내 링크 · 텍스트 영수증 · .ics 점검 알림
   scripts/receipt.py 의 같은 이름 함수와 규칙·문장이 같다 (verify_receipt.py 가 교차 검산).
   ══════════════════════════════════════════════════════════════════════════ */

/* 공식 해지 안내·멤버십 페이지 — 2027-01-01 직접 열어 확인한 URL 만 싣는다 (추정 URL 금지).
   watcha·laftel 고객센터는 국가별 접속 차단/봇 확인 뒤 정상 200 으로 열렸다. */
export const CANCEL_LINKS = {
  netflix: {name: '넷플릭스', label: '넷플릭스 고객센터 — 해지 방법', url: 'https://help.netflix.com/ko/node/407'},
  tving: {name: '티빙', label: '티빙 고객센터 — 이용권 해지·철회 방법 안내', url: 'https://www.tving.com/help/notice/137039'},
  coupangplay: {name: '쿠팡플레이', label: '쿠팡 뉴스룸 — 와우 멤버십 해지 안내', url: 'https://news.coupang.com/archives/64216/'},
  wavve: {name: '웨이브', label: '웨이브 고객센터 — 자동결제 해지 방법', url: 'https://www.wavve.com/customer/faq?faqId=3872'},
  disneyplus: {name: '디즈니+', label: '디즈니+ 고객센터 — 멤버십 취소 안내', url: 'https://help.disneyplus.com/ko/article/disneyplus-cancel'},
  watcha: {name: '왓챠', label: '왓챠 고객센터 — 구독 해지 방법', url: 'https://help.watcha.com/hc/ko/articles/31326576396825'},
  laftel: {name: '라프텔', label: '라프텔 고객센터 — 멤버십 해지', url: 'https://help.laftel.net/hc/ko/articles/6011133529231'},
};

/* 해지 전 확인 체크리스트 — localStorage(gr-ott:cancel_check) 에 유지 */
export const CANCEL_CHECKLIST = [
  {id: 'watch', text: '시청 중인 작품·남은 회차 마무리', sub: '다운로드해 둔 콘텐츠 포함'},
  {id: 'billing', text: '다음 결제일 확인', sub: '결제일 전에 해지하면 다음 달 청구가 없어요'},
  {id: 'profile', text: '프로필·시청 기록·찜 목록 백업', sub: '재가입하면 초기화될 수 있어요'},
  {id: 'contract', text: '연간 약정·할인 위약금 확인', sub: '해지 전에 약정·할인 조건부터 보기'},
];

export const PUBLIC_SITE_URL = 'https://layr8x.github.io/genrank-ott/';
export const CHECK_KEY_STORE = 'gr-ott:cancel_check'; /* v13.4 레거시(전역 체크리스트) — v14 에서 v2 로 마이그레이션 */
export const CANCEL_STATE_KEY = 'gr-ott:cancel_check_v2'; /* v14 — OTT별 체크리스트 + OTT별 점검일 */
export const CANCEL_STATE_VERSION = 2;
export const ICS_HOUR = '0900';
export const ICS_END_HOUR = '0930';

/* 해지 실행 대상 — 시뮬 중이면 그 해지 대상, 아니면 AI 추천 0편(낭비) OTT, 둘 다 없으면 현재 조합 전체. */
export function cancelTargets(m, sim) {
  if (!m || m.mode !== 'selected') return [];
  if (sim && Array.isArray(sim.cancel) && sim.cancel.length) {
    return m.otts.filter((k) => sim.cancel.indexOf(k) >= 0);
  }
  if (m.waste_keys && m.waste_keys.length) return m.waste_keys.slice();
  return m.otts.slice();
}

function plainSpaces(s) {
  return String(s == null ? '' : s).replace(/\u00A0/g, ' ');
}

/* ══════════════════════════════════════════════════════════════════════════
   v14 — OTT별 해지 체크리스트 + OTT별 점검일(localStorage gr-ott:cancel_check_v2) + D-day
   · v13.4 전역 키(gr-ott:cancel_check = {watch:true,…}) 는 첫 대상 OTT 로 1회 마이그레이션한다.
   scripts/receipt.py 의 같은 이름 함수와 규칙·문장이 같다 (verify_receipt.py 가 교차 검산).
   ══════════════════════════════════════════════════════════════════════════ */
function parseJsonSafe(raw) {
  if (raw == null) return undefined;
  if (typeof raw === 'object') return raw;
  try {
    return JSON.parse(raw);
  } catch (e) {
    return undefined;
  }
}

function freshCancelState() {
  return {version: CANCEL_STATE_VERSION, otts: {}};
}

/* v2 상태를 검증·정규화한다. 형식이 v2 가 아니면 null (마이그레이션 판단용). */
export function sanitizeCancelState(obj) {
  if (!obj || typeof obj !== 'object' || Array.isArray(obj)) return null;
  if (Number(obj.version) !== CANCEL_STATE_VERSION) return null;
  const src = obj.otts;
  if (!src || typeof src !== 'object' || Array.isArray(src)) return null;
  const out = {};
  Object.keys(src).forEach((k) => {
    if (!/^[a-z][a-z0-9]*$/.test(k)) return;
    const v = src[k];
    if (!v || typeof v !== 'object' || Array.isArray(v)) return;
    const checks = {};
    if (v.checks && typeof v.checks === 'object' && !Array.isArray(v.checks)) {
      CANCEL_CHECKLIST.forEach((c) => {
        if (v.checks[c.id] === true) checks[c.id] = true;
      });
    }
    const date = normalizeCheckDate(v.date);
    if (Object.keys(checks).length || date) out[k] = {checks, date};
  });
  return {version: CANCEL_STATE_VERSION, otts: out};
}

/* v13.4 전역 체크리스트({watch:true,…}) → 체크된 항목만. 비었으면 null. */
export function legacyCancelChecks(v1) {
  if (!v1 || typeof v1 !== 'object' || Array.isArray(v1)) return null;
  const checks = {};
  CANCEL_CHECKLIST.forEach((c) => {
    if (v1[c.id] === true) checks[c.id] = true;
  });
  return Object.keys(checks).length ? checks : null;
}

/* v2 가 있으면 그대로, 없으면 v1 전역 체크를 첫 대상 OTT(targets[0])로 옮긴다(마이그레이션 1회). */
export function migrateCancelState(v2raw, v1raw, targets) {
  const v2 = sanitizeCancelState(parseJsonSafe(v2raw));
  if (v2) return {state: v2, migrated: false};
  const st = freshCancelState();
  const legacy = legacyCancelChecks(parseJsonSafe(v1raw));
  const list = Array.isArray(targets) ? targets.filter((k) => typeof k === 'string' && k) : [];
  if (legacy && list.length) {
    st.otts[list[0]] = {checks: legacy, date: ''};
    return {state: st, migrated: true};
  }
  return {state: st, migrated: false};
}

export function ottCancelState(state, key) {
  const v = state && state.otts && key ? state.otts[key] : null;
  if (!v) return {checks: {}, date: ''};
  return {checks: v.checks ? {...v.checks} : {}, date: v.date || ''};
}

export function cancelDone(state, key) {
  const cur = ottCancelState(state, key);
  return CANCEL_CHECKLIST.filter((c) => cur.checks[c.id] === true).length;
}

/* 체크 1개 토글 → 새 v2 상태(입력은 건드리지 않는다). */
export function setCancelCheck(state, key, id, on) {
  const base = sanitizeCancelState(state) || freshCancelState();
  if (!key || !CANCEL_CHECKLIST.some((c) => c.id === id)) return base;
  const cur = ottCancelState(base, key);
  const checks = {...cur.checks};
  if (on) checks[id] = true;
  else delete checks[id];
  const otts = {...base.otts};
  if (Object.keys(checks).length || cur.date) otts[key] = {checks, date: cur.date};
  else delete otts[key];
  return {version: CANCEL_STATE_VERSION, otts};
}

/* 점검일 저장(정규화). 잘못된 날짜면 상태를 바꾸지 않는다. */
export function setCancelDate(state, key, date) {
  const base = sanitizeCancelState(state) || freshCancelState();
  const d = normalizeCheckDate(date);
  if (!key || !d) return base;
  const cur = ottCancelState(base, key);
  const otts = {...base.otts};
  otts[key] = {checks: cur.checks, date: d};
  return {version: CANCEL_STATE_VERSION, otts};
}

/* 오늘(KST) YYYY-MM-DD */
export function kstToday(now) {
  const t = now ? new Date(now) : new Date();
  const k = new Date(t.getTime() + 9 * 3600 * 1000);
  return `${k.getUTCFullYear()}-${pad2(k.getUTCMonth() + 1)}-${pad2(k.getUTCDate())}`;
}

/* 날짜 두 개(YYYY-MM-DD)의 일 차이 to − from. 잘못된 날짜면 null. */
export function dayDiff(fromDate, toDate) {
  const a = normalizeCheckDate(fromDate);
  const b = normalizeCheckDate(toDate);
  if (!a || !b) return null;
  const ta = Date.UTC(Number(a.slice(0, 4)), Number(a.slice(5, 7)) - 1, Number(a.slice(8, 10)));
  const tb = Date.UTC(Number(b.slice(0, 4)), Number(b.slice(5, 7)) - 1, Number(b.slice(8, 10)));
  return Math.round((tb - ta) / 86400000);
}

const WEEK_KO = ['일', '월', '화', '수', '목', '금', '토'];

/* D-day — 점검일까지 남은 날(오늘 KST 기준). label 「D-3」/「D-DAY」/「D+2」, text 「D-3 · 1월 4일 점검 예정」 */
export function ddayInfo(dateStr, now) {
  const d = normalizeCheckDate(dateStr);
  if (!d) return null;
  const today = kstToday(now);
  const days = dayDiff(today, d);
  const y = Number(d.slice(0, 4));
  const mo = Number(d.slice(5, 7));
  const da = Number(d.slice(8, 10));
  const wd = WEEK_KO[new Date(Date.UTC(y, mo - 1, da)).getUTCDay()];
  const md = `${mo}월 ${da}일`;
  const long = `${md} (${wd}) 09:00 KST`;
  let label;
  let text;
  if (days > 0) {
    label = `D-${days}`;
    text = `D-${days} · ${md} 점검 예정`;
  } else if (days === 0) {
    label = 'D-DAY';
    text = `D-DAY · 오늘 ${md} 점검`;
  } else {
    label = `D+${-days}`;
    text = `${md} 점검일 지남`;
  }
  return {date: d, today, days, label, text, long, md, weekday: wd, overdue: days < 0, is_today: days === 0};
}

/* 「해지 실행 도구」 요약줄·D-day 배지용 — 대상 중 저장된 상태가 있는 첫 OTT, 없으면 targets[0]. */
export function cancelSummary(state, targets, now, opts) {
  const o = opts || {};
  const list = Array.isArray(targets) ? targets : [];
  const def = normalizeCheckDate(o.default_date) || defaultCheckDate(now);
  let key = null;
  let anySaved = false;
  for (const k of list) {
    const cur = ottCancelState(state, k);
    if (Object.keys(cur.checks).length || cur.date) {
      key = k;
      anySaved = true;
      break;
    }
  }
  if (!key) key = list[0] || null;
  const cur = key ? ottCancelState(state, key) : {checks: {}, date: ''};
  const done = key ? cancelDone(state, key) : 0;
  const savedDate = !!cur.date;
  const dd = ddayInfo(savedDate ? cur.date : def, now);
  const text = anySaved ? `확인 ${done}/4 · ${dd ? dd.label : ''}` : '체크리스트 · 텍스트 · .ics';
  return {key, done, saved_date: savedDate, date: savedDate ? cur.date : '', default_date: def, dday: dd, any_saved: anySaved, text};
}

/* v13.4 — 「이 판정 텍스트로 복사」에 담기는 깔끔한 요약 영수증 (단톡방·메모 붙여넣기용).
   현재 조합 · 연 낭비액/절약액 판정 · 처방 · (시뮬/교체/파레토/해지 절약 우선) · GenRank 출처 URL · 내 영수증 URL. */
export function receiptText(m, sim, opts) {
  if (!m || m.mode === 'empty') return '';
  const o = opts || {};
  const origin = o.origin || PUBLIC_SITE_URL;
  const week = m.week_label || '';
  const lines = [`내 OTT 해지 영수증 · GenRank.com ${week}`];
  if (m.mode === 'none') {
    lines.push('현재 조합: 구독 없음 (월 ₩0)');
  } else {
    lines.push(`현재 조합: ${m.items.map((it) => it.name).join(' + ')} (월 ${won(m.monthly)} · 연 ${won(m.yearly)})`);
  }
  if (sim && sim.cancel && sim.cancel.length) {
    const sh = sim.headline;
    lines.push(plainSpaces(`해지 시뮬: ${sim.what} ${sh.lead} ${sh.value} ${sh.tail} · 잃는 AI 1위 ${sim.lost_top1}편(${sim.lost_line}) · 전체 ${sim.all_line} · 해지 후 ${sim.after_line}`));
  }
  if (m.headline) {
    const h = m.headline;
    lines.push(plainSpaces(`판정: ${h.lead} ${h.value}${h.tail ? ' ' + h.tail : ''}`));
  }
  if (m.prescription) lines.push(plainSpaces(`처방: ${m.prescription}`));
  if (!(sim && sim.cancel && sim.cancel.length)) {
    if (m.mode === 'selected' && m.swap) lines.push(plainSpaces(`교체 처방: ${m.swap.text}`));
    else if (m.mode === 'selected' && m.pareto_optimal) lines.push(plainSpaces(`파레토 최적: ${m.pareto_text}`));
    else if (m.mode === 'selected' && m.save_first) lines.push(plainSpaces(`${m.save_first.label}: ${m.save_first.text}`));
  }
  lines.push(`출처: GenRank.com ${week} · ${GENRANK_SOURCE_URL}`);
  const q = m.mode === 'none' ? 'none' : m.otts.join(',');
  if (q) lines.push(`내 영수증: ${origin}?ott=${q}`);
  return lines.join('\n');
}

const pad2 = (n) => String(n).padStart(2, '0');

/* v13.4 — 해지 점검일 기본값: 오늘(KST) 기준 「다음 월요일」 YYYY-MM-DD (월요일이면 7일 뒤). */
export function defaultCheckDate(now) {
  const t = now ? new Date(now) : new Date();
  const kst = new Date(t.getTime() + 9 * 3600 * 1000);
  const wd = kst.getUTCDay(); /* 0=일 … 6=토 */
  let add = (8 - wd) % 7;
  if (add === 0) add = 7;
  const d = new Date(kst.getTime() + add * 86400000);
  return `${d.getUTCFullYear()}-${pad2(d.getUTCMonth() + 1)}-${pad2(d.getUTCDate())}`;
}

export function normalizeCheckDate(s) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s == null ? '' : s).trim());
  if (!m) return '';
  const y = Number(m[1]), mo = Number(m[2]), da = Number(m[3]);
  const dt = new Date(Date.UTC(y, mo - 1, da));
  if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== da) return '';
  return `${m[1]}-${m[2]}-${m[3]}`;
}

function icsEscape(s) {
  return String(s == null ? '' : s)
    .replace(/\\/g, '\\\\')
    .replace(/;/g, '\\;')
    .replace(/,/g, '\\,')
    .replace(/\r?\n/g, '\\n');
}

/* RFC 5545 §3.1 — 한 줄은 75옥텟 이하, 넘치면 CRLF + 공백 1개로 이어 쓴다. UTF-8 글자 중간은 자르지 않는다. */
function icsFold(line) {
  const s = String(line);
  const out = [];
  let cur = '';
  let curBytes = 0;
  for (const ch of s) {
    const b = new TextEncoder().encode(ch).length;
    const limit = out.length === 0 ? 75 : 74;
    if (curBytes + b > limit) {
      out.push(cur);
      cur = ch;
      curBytes = b;
    } else {
      cur += ch;
      curBytes += b;
    }
  }
  out.push(cur);
  return out.join('\r\n ');
}

export function icsFilename(date) {
  return `genrank-ott-cancel-check-${date}.ics`;
}

/* v13.4 — RFC 5545 .ics (VTIMEZONE Asia/Seoul + VEVENT + VALARM). 09:00–09:30 KST.
   parse 로 되읽어 검증한다 (audit_v13 · verify_receipt.py). */
export function icsContent(m, sim, opts) {
  const o = opts || {};
  const date = normalizeCheckDate(o.date) || defaultCheckDate(o.now);
  const nowD = o.now ? new Date(o.now) : new Date();
  const stamp = `${nowD.getUTCFullYear()}${pad2(nowD.getUTCMonth() + 1)}${pad2(nowD.getUTCDate())}T${pad2(nowD.getUTCHours())}${pad2(nowD.getUTCMinutes())}${pad2(nowD.getUTCSeconds())}Z`;
  const targets = cancelTargets(m, sim);
  const names = targets.map((k) => (CANCEL_LINKS[k] ? CANCEL_LINKS[k].name : k));
  const title = targets.length ? `OTT 해지 점검 — ${names.join('·')}` : 'OTT 구독 점검';
  const d = date.replace(/-/g, '');
  const body = receiptText(m, sim, {origin: PUBLIC_SITE_URL});
  const descLines = [body];
  targets.forEach((k) => {
    const l = CANCEL_LINKS[k];
    if (l) descLines.push(`공식 안내: ${l.label} ${l.url}`);
  });
  descLines.push(`점검일 ${date} 09:00 KST — 해지는 각 OTT 공식 앱·웹에서 직접 진행해요.`);
  const desc = descLines.join('\n');
  const lines = [
    'BEGIN:VCALENDAR',
    'VERSION:2.0',
    'PRODID:-//GenRank OTT//Cancel Check//KO',
    'CALSCALE:GREGORIAN',
    'METHOD:PUBLISH',
    'BEGIN:VTIMEZONE',
    'TZID:Asia/Seoul',
    'BEGIN:STANDARD',
    'DTSTART:19700101T000000',
    'TZOFFSETFROM:+0900',
    'TZOFFSETTO:+0900',
    'TZNAME:KST',
    'END:STANDARD',
    'END:VTIMEZONE',
    'BEGIN:VEVENT',
    `UID:genrank-ott-cancel-${d}-${targets.join('-') || 'all'}@layr8x.github.io`,
    `DTSTAMP:${stamp}`,
    `DTSTART;TZID=Asia/Seoul:${d}T${ICS_HOUR}00`,
    `DTEND;TZID=Asia/Seoul:${d}T${ICS_END_HOUR}00`,
    `SUMMARY:${icsEscape(title)}`,
    `DESCRIPTION:${icsEscape(desc)}`,
    `URL:${GENRANK_SOURCE_URL}`,
    'BEGIN:VALARM',
    'ACTION:DISPLAY',
    `DESCRIPTION:${icsEscape(title)}`,
    'TRIGGER:PT0S',
    'END:VALARM',
    'END:VEVENT',
    'END:VCALENDAR',
  ];
  return lines.map(icsFold).join('\r\n') + '\r\n';
}
