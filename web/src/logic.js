// 데이터 인덱스 · OTT 로고 경로 · 상태 판정 로직 (구 app.js 의 순수 로직을 이식)
export const OTT_KEY_STORE = 'gr-ott:otts';

// v4 — 모든 OTT 로고는 투명 배경 단색 벡터 SVG (assets/logos/{key}.svg, web/src/logos.json 원본).
export const LOGO_SVG = new Set(['netflix', 'tving', 'coupangplay', 'wavve', 'disneyplus', 'watcha', 'laftel', 'youtube']);
export const logoUrl = (key) => `assets/logos/${key}.svg`;

export function makeIndex(ds) {
  const OTT = ds.otts.map((o) => o.key);
  const OTT_NAME = {};
  ds.providers.forEach((p) => (OTT_NAME[p.key] = p.name));
  const workById = {};
  ds.works.forEach((w, i) => {
    workById[w.id] = w;
  });
  const catByKey = {};
  ds.categories.forEach((c) => (catByKey[c.key] = c));
  const top1 = ds.top1_ids.map((id) => workById[id]).filter(Boolean);
  const CAT_ORDER = ds.categories.map((c) => c.key);
  const SEARCH = {};
  ds.providers.forEach((p) => (SEARCH[p.key] = p.search));
  return {OTT, OTT_NAME, workById, catByKey, top1, CAT_ORDER, SEARCH};
}

/* v6 — 한 줄 행의 시청 판정: 어디서 보는지(where) · 상태 점(cls) · 브랜드 마크 · 1탭 시청 링크(href) */
export function watchInfo(w, st, ix) {
  const cls = stateOf(w, st, ix.OTT);
  const offers = ottOffers(w, ix.OTT);
  const free = freeOffers(w);
  const selNames = st.otts.map((k) => ix.OTT_NAME[k]);
  if (cls === 'on') {
    let matched = st.otts.length ? offers.filter((o) => st.otts.indexOf(o.ott) >= 0) : offers.slice();
    matched.sort((a, b) => {
      const ia = st.otts.indexOf(a.ott);
      const ib = st.otts.indexOf(b.ott);
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
    });
    const nm = ottNames(matched, ix.OTT_NAME).join(' · ');
    const marks = [];
    matched.forEach((o) => {
      if (o.ott !== 'youtube' && marks.indexOf(o.ott) < 0) marks.push(o.ott);
    });
    return {cls, where: nm, marks, href: matched[0] ? matched[0].url : '', actLabel: '바로보기', actKind: 'on', short: nm};
  }
  if (cls === 'free') {
    if (free.length) {
      const fn = ottNames(free, ix.OTT_NAME).join(' · ');
      const first = free[0];
      const nm = ix.OTT_NAME[first.ott] || first.ott;
      return {cls, where: fn + '에서 무료', marks: free.map((o) => o.ott).filter((k, i, a) => a.indexOf(k) === i), href: first.url, actLabel: nm === '유튜브' ? '유튜브' : nm, actKind: 'free', short: nm};
    }
    const yt = (ix.SEARCH && ix.SEARCH.youtube ? ix.SEARCH.youtube : 'https://www.youtube.com/results?search_query={q}').replace('{q}', encodeURIComponent(w.title));
    return {cls, where: '유튜브 무료', marks: ['youtube'], href: yt, actLabel: '유튜브', actKind: 'free', short: '유튜브'};
  }
  const checked = w.availability_checked !== false;
  let where;
  if (offers.length) {
    const all = ottNames(offers, ix.OTT_NAME);
    const other = all.filter((n) => selNames.indexOf(n) < 0);
    if (st.none) where = all.join(' · ') + ' · 구독 필요';
    else if (other.length) where = other.join(' · ') + '에 있음';
    else where = all.join(' · ');
  } else if (!checked) {
    where = '어디서 볼지 확인 중';
  } else {
    where = '국내 OTT엔 없음';
  }
  const marks = [];
  offers.forEach((o) => {
    if (o.ott !== 'youtube' && marks.indexOf(o.ott) < 0) marks.push(o.ott);
  });
  return {cls: 'off', where, marks, href: '', actLabel: '못 봄', actKind: 'off', short: ''};
}

/* v6 — 검색어가 제목·원제·분야(장르) 어디에든 걸리면 찾는다 */
export function matchesQuery(w, q, ix) {
  if (!q) return true;
  const p = primaryApp(w);
  const hay = [w.title, w.tmdb_name, p.category_label, catTag(p.category), p.category].join(' ').toLowerCase();
  return hay.indexOf(q) >= 0;
}

export const primaryApp = (w) => w.appearances[0];
export const ottOffers = (w, OTT) => w.offers.filter((o) => OTT.indexOf(o.ott) >= 0);
export const freeOffers = (w) => w.offers.filter((o) => o.kind === 'free' || o.kind === 'ads');

export function ottNames(list, OTT_NAME) {
  const seen = {};
  return list
    .map((o) => OTT_NAME[o.ott] || o.ott)
    .filter((n) => {
      if (seen[n]) return false;
      seen[n] = true;
      return true;
    });
}

export function cardLogos(w) {
  const keys = [];
  (w.ott_keys || []).forEach((k) => {
    if (k !== 'youtube' && keys.indexOf(k) < 0) keys.push(k);
  });
  freeOffers(w).forEach((o) => {
    if (o.ott !== 'youtube' && keys.indexOf(o.ott) < 0) keys.push(o.ott);
  });
  if (w.yt_free) keys.push('youtube');
  return keys.filter((k) => k !== 'youtube' || w.yt_free || freeOffers(w).some((o) => o.ott === 'youtube'));
}

export function stateOf(w, st, OTT) {
  const offers = ottOffers(w, OTT);
  const free = freeOffers(w);
  if (!st.none) {
    if (st.otts.length === 0) {
      if (offers.length) return 'on';
    } else if (offers.some((o) => st.otts.indexOf(o.ott) >= 0)) {
      return 'on';
    }
  }
  if (free.length) return 'free';
  if (w.yt_free) return 'free';
  return 'off';
}

export function hasSelection(st) {
  return st.none || st.otts.length > 0;
}

export function info(w, st, ds, ix) {
  const cls = stateOf(w, st, ix.OTT);
  const offers = ottOffers(w, ix.OTT);
  const free = freeOffers(w);
  const selNames = st.otts.map((k) => ix.OTT_NAME[k]);
  if (cls === 'on') {
    const matched = st.otts.length ? offers.filter((o) => st.otts.indexOf(o.ott) >= 0) : offers;
    const nm = ottNames(matched, ix.OTT_NAME).join(' · ');
    return {cls: 'on', label: '지금 볼 수 있어요', where: nm + '에서 볼 수 있어요', short: nm, veil: '', logos: matched.map((o) => o.ott).filter((k) => k !== 'youtube')};
  }
  if (cls === 'free') {
    if (free.length) {
      const fn = ottNames(free, ix.OTT_NAME).join(' · ');
      return {cls: 'free', label: '유튜브에서 무료', where: fn + '에서 무료로 볼 수 있어요', short: fn, veil: '', logos: free.map((o) => o.ott)};
    }
    return {cls: 'free', label: '유튜브에서 무료', where: '유튜브에서 무료로 볼 수 있어요', short: '유튜브', veil: '', logos: ['youtube']};
  }
  const checked = w.availability_checked !== false;
  let veil;
  if (!checked) veil = '어디서 볼지 확인 중';
  else if (!offers.length) veil = '국내 OTT엔 없어요';
  else if (st.none) veil = '구독이 필요해요';
  else if (st.otts.length) veil = '내 OTT엔 없어요';
  else veil = '볼 수 없어요';
  let where;
  if (offers.length) {
    const all = ottNames(offers, ix.OTT_NAME);
    const other = all.filter((n) => selNames.indexOf(n) < 0);
    if (st.none) where = '구독 없이는 볼 수 없고, ' + all.join(' · ') + '에 있어요';
    else if (other.length) where = '내 OTT에는 없고, ' + other.join(' · ') + '에 있어요';
    else where = all.join(' · ') + '에 있어요';
  } else if (!checked) {
    where = '어디서 볼지 아직 확인 중이에요';
  } else {
    where = '국내 OTT에서는 볼 수 없어요';
  }
  return {cls: 'off', label: '볼 수 없어요', where, short: '', veil, logos: offers.map((o) => o.ott).filter((k) => k !== 'youtube')};
}

/* 카드 캡션 보조 줄 — OTT 이름은 캡션 오른쪽 로고가 말한다. 예외만 글로 적는다. */
export function whereLine(w, i) {
  if (i.cls !== 'off') return '';
  if (i.where === '어디서 볼지 아직 확인 중이에요' || i.where === '국내 OTT에서는 볼 수 없어요') return i.where;
  return '';
}

export function altKicker(w) {
  if (w.yt_free) return '유튜브에서 무료';
  if (w.availability_checked === false) return '어디서 볼지 확인 중';
  return '포스터 준비 중';
}

const CAT_TAG = {
  'content-tv-kdramas': 'K-드라마',
  'content-tv-drama': '드라마',
  'content-tv-comedy': '코미디',
  'content-tv-jdramas': '일드',
  'content-tv-anime': '애니',
  'content-tv-reality': '리얼리티',
  'content-tv-talk': '토크쇼',
  'content-tv-docseries': '다큐',
  'content-tv-variety': '예능',
};

export function objParticle(name) {
  const s = String(name || '');
  if (!s) return '를';
  if (s.endsWith('+')) return '를';
  const c = s.charCodeAt(s.length - 1);
  if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28 ? '을' : '를';
  return '를';
}

export function catTag(catOrLabel) {
  if (CAT_TAG[catOrLabel]) return CAT_TAG[catOrLabel];
  return String(catOrLabel).replace(/ (시리즈|프로그램)$/, '').replace(/드라마$/, '드라마');
}

export {CAT_TAG};
