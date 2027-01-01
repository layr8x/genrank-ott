/* v17 — 「AI 추천 청문회」 제1막 계산 (scripts/court.py 와 같은 규칙·같은 문장·같은 숫자).
   ① 타임머신 제1호 증거 — AI 1위 9편의 제작연도·나이(기준 연도 − 제작연도)
   ② 피고석 AI 6곳 — K-드라마 상위 10편 model_mentions 실측 언급 수(과장·추측 0)
   ③ 제2막 판결문 — 사건번호·공유 URL 파라미터(?v=guilty|innocent&ott=…) 직렬화/복원 */

export const PLATFORM_TITLES = ['넷플릭스', '티빙', '디즈니+', '쿠팡플레이', '웨이브', '왓챠', '라프텔', '유튜브'];
export const TM_MIN = 1990;
export const TM_MAX = 2026;
export const TM_START = 2021;
/* 피고석 순서 — 청문회 호명 순 (Gemini · ChatGPT · 네이버 AI탭 · Claude · 구글 AI 개요 · 네이버 AI 브리핑) */
export const DEFENDANT_ORDER = ['gemini', 'chatgpt', 'naver_tab', 'claude', 'google_aio', 'naver_briefing'];

export const VERDICTS = {
  guilty: {key: 'guilty', stamp: '유죄', btn: '유죄 — 구독료 낭비 인정', phrase: '구독료 낭비 인정'},
  innocent: {key: 'innocent', stamp: '무죄', btn: '무죄 — 그래도 볼 만함', phrase: '그래도 볼 만함'},
};

function r1(x) {
  return Math.round(x * 10) / 10;
}
function sum1(x) {
  return Math.floor(x * 10 + 0.5) / 10;
}
export function f1(v) {
  const n = Number(v);
  return Number.isInteger(n) ? String(n) : n.toFixed(1);
}

export function caseNo(ds) {
  const meta = ds.meta || {};
  const ym = String(meta.week_start || meta.edition_date || '2026-01-01').match(/(\d{4})/);
  const wm = String(meta.week_label || '').match(/(\d+)\s*주/);
  return `${ym ? ym[1] : '2026'}-W${wm ? wm[1] : '53'}`;
}

/* ① 타임머신 — 9개 분야 1위 9편 */
export function timeMachine(ds) {
  const byId = new Map((ds.works || []).map((w) => [w.id, w]));
  const top1 = (ds.top1_ids || []).map((id) => byId.get(id)).filter(Boolean);
  const meta = ds.meta || {};
  const refYear = parseInt(String(meta.week_start || meta.edition_date || '2026').slice(0, 4), 10) || 2026;
  const items = top1.map((w, i) => {
    const p = (w.appearances && w.appearances[0]) || w.primary || {};
    const year = typeof w.year === 'number' ? w.year : null;
    return {
      index: i,
      id: w.id,
      title: w.title,
      year: year,
      age: year == null ? null : refYear - year,
      category: p.category_label || '',
      poster: w.poster || '',
      genrankUrl: w.genrank_url || '',
    };
  });
  const ys = items.map((x) => x.year).filter((y) => typeof y === 'number');
  const n = ys.length;
  const avg = n ? ys.reduce((a, b) => a + b, 0) / n : 0;
  const avgYear = sum1(avg);
  const avgAge = sum1(refYear - avg);
  let oldest = 0;
  let newest = 0;
  items.forEach((x, i) => {
    if (typeof x.year !== 'number') return;
    if (typeof items[oldest].year !== 'number' || x.year < items[oldest].year) oldest = i;
    if (typeof items[newest].year !== 'number' || x.year > items[newest].year) newest = i;
  });
  return {
    refYear: refYear,
    top1N: items.length,
    yearCount: n,
    items: items,
    avgYear: avgYear,
    avgAge: avgAge,
    avgYearText: f1(avgYear),
    avgAgeText: f1(avgAge),
    oldestIndex: oldest,
    newestIndex: newest,
    min: TM_MIN,
    max: TM_MAX,
    start: TM_START,
  };
}

export function ageTextOf(item) {
  return item.age == null ? '' : `${item.age}년 전`;
}

/* 연도 판정 반전 문장 — 「당신 예상: 2021년 → 실제: 1994년 (32년 전!)」 */
export function judgeText(item, guessYear) {
  const g = Math.round(Number(guessYear) || 0);
  const tail = g === item.year ? ' — 정확해요!' : '';
  return `당신 예상: ${g}년 → 실제: ${item.year}년 (${item.age}년 전!)${tail}`;
}

export function avgLine(tm) {
  return `AI 1위 ${tm.top1N}편 평균 ${tm.avgYearText}년작 — AI 시계는 ${tm.avgAgeText}년 전에 멈춰 있어요.`;
}

/* ② 피고석 — K-드라마 model_mentions 실측치만 */
export function defendants(ds) {
  const cats = ds.categories || [];
  const kd = cats.find((c) => c.key === 'content-tv-kdramas') || cats[0];
  const panel = {};
  ((ds.meta && ds.meta.panel) || []).forEach((p) => {
    panel[p.key] = p;
  });
  const mm = (kd && kd.model_mentions) || {order: [], rows: [], unit: '', window: ''};
  const order = mm.order || [];
  const rows = mm.rows || [];
  const m = String(mm.unit || '').match(/답변\s*(\d+)\s*개/);
  const answers = m ? parseInt(m[1], 10) : 0;
  const byId = new Map((ds.works || []).map((w) => [w.id, w]));
  const kdTop1 = kd && kd.top && kd.top[0] ? byId.get(kd.top[0].work) : null;
  const top1Title = kdTop1 ? kdTop1.title : '';
  const top1Row = rows.find((r) => r.name === top1Title) || {counts: []};
  const totals = order.map((_, i) => rows.reduce((s, r) => s + (r.counts[i] || 0), 0));
  const list = DEFENDANT_ORDER.filter((k) => order.indexOf(k) >= 0).map((k) => {
    const ci = order.indexOf(k);
    const p = panel[k] || {service: k, model: '', weight: 0};
    const works = rows.filter((r) => PLATFORM_TITLES.indexOf(r.name) < 0);
    let maxRow = works[0] || {name: '', counts: []};
    for (const r of works) {
      if ((r.counts[ci] || 0) > (maxRow.counts[ci] || 0)) maxRow = r;
    }
    return {
      key: k,
      service: p.service || k,
      model: p.model || '',
      weight: p.weight || 0,
      total: totals[ci] || 0,
      top1Count: top1Row.counts[ci] || 0,
      top1Title: top1Title,
      maxTitle: maxRow.name,
      maxCount: maxRow.counts[ci] || 0,
      answers: answers,
      window: mm.window || '',
      rows: rows.length,
      category: kd ? kd.label : '',
      url: kd ? kd.genrank_url || '' : '',
    };
  });
  return {
    list: list,
    order: order,
    answers: answers,
    window: mm.window || '',
    rows: rows.length,
    category: kd ? kd.label : '',
    categoryKey: kd ? kd.key : '',
    url: kd ? kd.genrank_url || '' : '',
  };
}

export function defendantFact(d) {
  const head = `${d.category} 상위 ${d.rows}편 합산 언급 ${d.total}회 (답변 ${d.answers}개)`;
  if (d.maxTitle === d.top1Title) {
    return `${head} — 1위이자 최다 언급 「${d.top1Title}」 ${d.maxCount}회`;
  }
  return `${head} — 1위 「${d.top1Title}」 ${d.top1Count}회 · 최다 언급 「${d.maxTitle}」 ${d.maxCount}회`;
}

export function defendantMeta(d) {
  return `${d.model} · 가중치 ${f1(d.weight)}%`;
}

/* ③ 판결문 공유 URL — ?v=guilty|innocent&ott=netflix,tving (사람이 읽는 그대로, 쉼표 유지) */
export function verdictQuery(otts, none, verdict) {
  const parts = [];
  if (verdict === 'guilty' || verdict === 'innocent') parts.push(`v=${verdict}`);
  const valid = (otts || []).filter(Boolean);
  if (none) parts.push('ott=none');
  else if (valid.length) parts.push(`ott=${valid.join(',')}`);
  return parts.join('&');
}

export function shareUrl(origin, pathname, otts, none, verdict) {
  const q = verdictQuery(otts, none, verdict);
  return `${origin}${pathname}${q ? `?${q}` : ''}`;
}

export function parseShare(search, ottKeys) {
  const sp = new URLSearchParams(String(search || '').replace(/^\?/, ''));
  const v = sp.get('v');
  const verdict = v === 'guilty' || v === 'innocent' ? v : null;
  const raw = sp.get('ott');
  let otts = [];
  let none = false;
  let hasOtt = false;
  if (raw != null) {
    const parts = raw.split(',').map((s) => s.trim()).filter(Boolean);
    if (parts.length === 1 && parts[0] === 'none') {
      none = true;
      hasOtt = true;
    } else {
      const seen = [];
      for (const k of parts) {
        if (ottKeys.indexOf(k) >= 0 && seen.indexOf(k) < 0) seen.push(k);
      }
      if (seen.length) {
        otts = seen;
        hasOtt = true;
      }
    }
  }
  return {verdict: verdict, otts: otts, none: none, hasOtt: hasOtt};
}

/* 판결 요약 1줄 — 「사건번호 2026-W53 · 유죄 — 구독료 낭비 인정 · 내 OTT: 티빙 + 디즈니+」 */
export function verdictLine(ds, verdictKey, otts, none) {
  const v = VERDICTS[verdictKey];
  if (!v) return '';
  const names = {};
  (ds.otts || []).forEach((o) => {
    names[o.key] = o.name;
  });
  const picked = (otts || []).filter((k) => names[k]);
  const combo = none ? '구독 없음' : picked.length ? picked.map((k) => names[k]).join(' + ') : '고른 OTT 없음';
  return `사건번호 ${caseNo(ds)} · ${v.stamp} — ${v.phrase} · 내 OTT: ${combo}`;
}
