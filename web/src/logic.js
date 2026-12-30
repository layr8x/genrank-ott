// 데이터 인덱스 · OTT 로고 경로 · 상태 판정 로직 (구 app.js 의 순수 로직을 이식)
export const OTT_KEY_STORE = 'gr-ott:otts';

export const LOGO_SVG = new Set(['youtube']);
export const logoUrl = (key) => `assets/logos/${key}.${LOGO_SVG.has(key) ? 'svg' : 'png'}`;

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
  return {OTT, OTT_NAME, workById, catByKey, top1, CAT_ORDER};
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
    return {cls: 'on', label: '볼 수 있어요', where: nm, veil: '', logos: matched.map((o) => o.ott).filter((k) => k !== 'youtube')};
  }
  if (cls === 'free') {
    if (free.length) {
      const fn = ottNames(free, ix.OTT_NAME).join(' · ');
      return {cls: 'free', label: '무료', where: fn, veil: '', logos: free.map((o) => o.ott)};
    }
    return {cls: 'free', label: 'YouTube 무료', where: 'YouTube 무료', veil: '', logos: ['youtube']};
  }
  const checked = w.availability_checked !== false;
  const veil = checked ? '볼 수 없음' : '시청 정보 없음';
  let where;
  if (offers.length) {
    const other = ottNames(offers, ix.OTT_NAME).filter((n) => selNames.indexOf(n) < 0);
    where = other.length ? other.join(' · ') + '에 있어요' : ottNames(offers, ix.OTT_NAME).join(' · ') + '에 있어요';
  } else if (w.availability_checked === false) {
    where = '시청 정보를 아직 못 찾았어요';
  } else {
    where = '국내 OTT에는 없어요';
  }
  return {cls: 'off', label: '볼 수 없어요', where, veil, logos: offers.map((o) => o.ott).filter((k) => k !== 'youtube')};
}

export function whereLine(w, i) {
  const year = w.year ? `${w.year}` : '';
  if (i.cls !== 'off') return year;
  // 미시청 카드 캡션: OTT 이름은 위 로고가 말한다 — 상태만 조용히.
  if (i.where === '시청 정보를 아직 못 찾았어요' || i.where === '국내 OTT에는 없어요') return year ? `${year} · ${i.where}` : i.where;
  return year;
}

export function altKicker(w) {
  if (w.yt_free) return 'YouTube 무료 공개';
  if (w.availability_checked === false) return '시청 정보 없음';
  return '포스터 준비 중';
}

export function catTag(label) {
  return String(label).replace(/ (시리즈|프로그램)$/, '').slice(0, 4);
}
