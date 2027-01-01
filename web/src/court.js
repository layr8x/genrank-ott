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
/* v18.0 — 제1호 증거 타임머신 3라운드 미니게임 + 연도 감각 성적표 */
export const TM_ROUNDS = 3;
export const MODE_BADGE = {guilty: '해지 집행 모드', innocent: '본전 회수 모드'};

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

/* ── v18.0 3라운드 미니게임 — 시드 → 3편(Fisher–Yates · mulberry32, scripts/court.py 와 같은 값) ── */
function hashSeed(str) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}
function mulberry32(seed) {
  let a = seed | 0;
  return function () {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function gameSeed(ds) {
  const meta = ds.meta || {};
  return hashSeed('tm|' + String(meta.week_start || meta.edition_date || ''));
}
export function gamePlan(tm, seed) {
  const arr = [];
  for (let i = 0; i < tm.top1N; i++) arr.push(i);
  const rng = mulberry32(Number(seed) >>> 0);
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    const t = arr[i];
    arr[i] = arr[j];
    arr[j] = t;
  }
  return arr.slice(0, TM_ROUNDS);
}
export function parseTmSeed(search) {
  const raw = String(search || '').replace(/^\?/, '');
  for (const seg of raw.split('&')) {
    if (!seg) continue;
    const idx = seg.indexOf('=');
    const k = idx < 0 ? seg : seg.slice(0, idx);
    const v = idx < 0 ? '' : seg.slice(idx + 1);
    if (k === 'tmseed') {
      if (!/^\d+$/.test(v)) return null;
      const n = Number(v);
      return n >= 0 && n <= 0xffffffff ? n : null;
    }
  }
  return null;
}

/* 3라운드 성적표 — rounds=[{index, guess}]. 평균·차이는 0.1 단위 정수로 계산(scripts/court.py 와 같은 문장·숫자). */
export function scoreCard(tm, rounds) {
  const n = rounds.length;
  const totalT = rounds.reduce((a, r) => a + parseInt(r.guess, 10) * 10, 0);
  const userT = n ? Math.floor(totalT / n + 0.5) : 0;
  const aiT = Math.floor(tm.avgYear * 10 + 0.5);
  const diffT = userT - aiT;
  const userY = f1(userT / 10);
  const aiY = tm.avgYearText;
  let cmpText;
  if (diffT > 0) cmpText = `AI는 당신보다 ${f1(diffT / 10)}년 과거에 삽니다`;
  else if (diffT < 0) cmpText = `AI는 당신보다 ${f1(-diffT / 10)}년 최신작을 뽑습니다`;
  else cmpText = 'AI와 당신의 연도 감각은 같아요';
  const rows = [];
  let exact = 0;
  for (const r of rounds) {
    const it = tm.items[r.index];
    const g = parseInt(r.guess, 10);
    const hit = it.year != null && g === it.year;
    if (hit) exact += 1;
    rows.push({index: r.index, title: it.title, guess: g, year: it.year, age: it.age, diff: it.year != null ? g - it.year : null, exact: hit});
  }
  const line = `당신의 평균 연도: ${userY}년 vs AI 6곳 1위 평균: ${aiY}년`;
  const copyLine = `나의 연도 감각 평균 ${userY}년 vs AI 6곳 1위 평균 ${aiY}년 — ${cmpText} · ${n}편 중 ${exact}편 정확!`;
  return {n, avgYearTenths: userT, aiYearTenths: aiT, diffTenths: diffT, avgYearText: userY, aiAvgText: aiY, avgAgeText: tm.avgAgeText, compareText: cmpText, exact, rows, line, copyLine};
}

/* v18.0 판결 모드 — 유죄=[해지 집행 모드] · 무죄=[본전 회수 모드]. scripts/court.py mode_info 와 같은 문장. */
export function modeInfo(verdict, monthly, wasteYearly, airing, total) {
  if (verdict !== 'guilty' && verdict !== 'innocent') return null;
  if (verdict === 'guilty') {
    const line = wasteYearly > 0
      ? `이번 달 ₩${Number(monthly).toLocaleString('en-US')} · 연 ₩${Number(wasteYearly).toLocaleString('en-US')} 낭비 — 청구서에서 [해지해 보기]로 줄이고 [해지 실행 도구]로 바로 해지하세요.`
      : `이번 달 ₩${Number(monthly).toLocaleString('en-US')} · 낭비 ₩0 — 지금 조합은 낭비가 없어요. 청구서에서 볼 수 있는 편수를 확인하세요.`;
    return {
      key: 'guilty', badge: MODE_BADGE.guilty, kicker: '사건 선고 · 유죄 확정',
      title: '구독료 낭비 인정 — 지금 해지 집행하세요',
      line, cta: '청구서 · 해지 도구 열기',
      schedKicker: '해지 집행 전 마지막 편성',
      schedLede: `유죄 판결 — 해지 집행 전에 이번 주 볼 수 있는 ${airing}편을 먼저 챙기세요.`,
      bingeTitle: `정주행 체크리스트 — 이번 주 바로 볼 ${airing}편`,
      bingeNote: '해지 집행 전에 이번 주 방송되는 편만 담았어요. 체크하면 이 브라우저에 저장돼요.',
    };
  }
  return {
    key: 'innocent', badge: MODE_BADGE.innocent, kicker: '사건 선고 · 무죄 확정',
    title: '그래도 볼 만함 — 이번 주 본전부터 회수하세요',
    line: `이번 주 내 OTT에서 바로 볼 수 있는 ${airing}편(전체 ${total}편 중) — 정주행 체크리스트로 하나씩 지우고 본전 타이머로 편당 단가를 낮추세요.`,
    cta: '정주행 체크리스트 · 본전 타이머 열기',
    schedKicker: '이번 주 바로 볼 편 — 정주행 체크리스트',
    schedLede: `무죄 판결 — 이번 주 내 OTT에서 볼 수 있는 ${airing}편부터 정주행하세요. 다 보면 본전 타이머의 편당 단가가 내려가요.`,
    bingeTitle: `정주행 체크리스트 — 이번 주 바로 볼 ${airing}편`,
    bingeNote: '이번 주 내 OTT에서 방송되는 편만 담았어요. 체크하면 이 브라우저에 저장돼요.',
  };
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
