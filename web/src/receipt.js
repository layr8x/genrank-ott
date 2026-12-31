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

function isFree(w) {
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

  return {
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
}
