// 데이터 인덱스 · OTT 로고 경로 · 상태 판정 로직 (구 app.js 의 순수 로직을 이식)
export const OTT_KEY_STORE = 'gr-ott:otts';
// v8 — 로그인 없이 이 기기에만 저장하는 「봤어요 / 찜」
export const WATCHED_KEY_STORE = 'gr-ott:watched';
export const WISH_KEY_STORE = 'gr-ott:wishlist';
// v8 — 「최근작(2020~)」 필터 기준 연도
export const RECENT_YEAR = 2020;

export function isRecentWork(w) {
  return typeof w.year === 'number' && w.year >= RECENT_YEAR;
}

/* v8 — 실제 작품 직통 URL 인지(비어 있거나 검색 결과 페이지면 직통 아님).
   availability.json 의 제공처에는 작품 직통 url 이 없고, 플랫폼 공식 검색 화면을 연다. */
export function isDirectUrl(url) {
  return !!url && !isSearchUrl(url);
}

/* v8 — 「못 봄」 작품 드로어의 「내 OTT에서 대신 볼 작품」 추천.
   같은 분야에서 지금 고른 OTT 조합으로 볼 수 있거나 무료인 작품 1~2편 → 없으면 전체 44편 상위작에서 정직하게 대체. */
export function altRecommendations(w, ds, ix, st) {
  const p = primaryApp(w);
  const okState = (x) => {
    const c = stateOf(x, st, ix.OTT);
    return c === 'on' || c === 'free';
  };
  const byTop = (a, b) => {
    const pa = primaryApp(a);
    const pb = primaryApp(b);
    return pa.rank - pb.rank || (pb.score || 0) - (pa.score || 0) || (a.best_rank || 99) - (b.best_rank || 99);
  };
  const others = ds.works.filter((x) => x.id !== w.id);
  const same = others.filter((x) => primaryApp(x).category === p.category && okState(x)).sort(byTop).slice(0, 2);
  if (same.length) return {same: true, items: same};
  return {same: false, items: others.filter(okState).sort(byTop).slice(0, 2)};
}

// 모든 OTT 로고는 투명 배경 단색 벡터 SVG (web/src/logos.json 단일 원본 · Logos.jsx / build_site.py 인라인 렌더).
export const LOGO_SVG = new Set(['netflix', 'tving', 'coupangplay', 'wavve', 'disneyplus', 'watcha', 'laftel', 'youtube']);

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
    /* v6.4 — actName: 버튼이 실제로 열리는 플랫폼 이름(href 의 주인). 드로어 버튼은 이 이름을 그대로 쓴다. */
    const first = matched[0];
    const actName = first ? ix.OTT_NAME[first.ott] || first.ott : '';
    /* v8 — 직통 재생 URL 이 없고 공식 검색 화면을 열면 「검색 열기」로 정직하게 표기 */
    const hrefOn = first ? first.url : '';
    return {cls, where: nm, marks, href: hrefOn, actLabel: isDirectUrl(hrefOn) ? '바로보기' : '검색 열기', actKind: 'on', short: nm, actName, search: !isDirectUrl(hrefOn)};
  }
  if (cls === 'free') {
    if (free.length) {
      const fn = ottNames(free, ix.OTT_NAME).join(' · ');
      const first = free[0];
      const nm = ix.OTT_NAME[first.ott] || first.ott;
      return {cls, where: fn + '에서 무료', marks: free.map((o) => o.ott).filter((k, i, a) => a.indexOf(k) === i), href: first.url, actLabel: nm === '유튜브' ? '유튜브' : nm, actKind: 'free', short: nm, actName: nm, search: !isDirectUrl(first.url)};
    }
    const yt = (ix.SEARCH && ix.SEARCH.youtube ? ix.SEARCH.youtube : 'https://www.youtube.com/results?search_query={q}').replace('{q}', encodeURIComponent(w.title));
    return {cls, where: '유튜브 무료', marks: ['youtube'], href: yt, actLabel: '유튜브', actKind: 'free', short: '유튜브', actName: '유튜브', search: true};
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
  return {cls: 'off', where, marks, href: '', actLabel: '못 봄', actKind: 'off', short: '', actName: '', search: false};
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

/* v6.1 — 목록에 보이는 결과 집합(검색 결과 등)에서 상태별 편수를 센다. */
export function stateCounts(works, st, ix) {
  let watch = 0,
    free = 0,
    miss = 0;
  works.forEach((w) => {
    const c = stateOf(w, st, ix.OTT);
    if (c === 'on') watch++;
    else if (c === 'free') free++;
    else miss++;
  });
  return {total: works.length, watch, free, miss};
}

/* v6.1 — 홈 첫 화면 데이터 훅: 1위 9편의 OTT별 편수 · 평균 연식 (dataset.json 에서만 계산). */
export function top1Stats(ds, ix) {
  const top1 = ix.top1;
  const total = top1.length;
  const byOtt = {};
  ix.OTT.forEach((k) => (byOtt[k] = 0));
  top1.forEach((w) =>
    (w.ott_keys || []).forEach((k) => {
      if (byOtt[k] != null) byOtt[k]++;
    })
  );
  const years = top1.map((w) => w.year).filter((y) => typeof y === 'number');
  const refYear = parseInt(String(ds.meta.week_start || ds.meta.edition_date || ds.meta.confirmed_at || '').slice(0, 4), 10) || new Date().getFullYear();
  const avgYear = years.length ? years.reduce((a, b) => a + b, 0) / years.length : 0;
  const avgAge = years.length ? Math.round((refYear - avgYear) * 10) / 10 : 0;
  const sorted = years.slice().sort((a, b) => a - b);
  const medianYear = sorted.length ? sorted[Math.floor(sorted.length / 2)] : 0;
  const singleOtt = top1.filter((w) => (w.ott_keys || []).length === 1).length;
  const noOtt = top1.filter((w) => (w.ott_keys || []).length === 0).length;
  const freeOnly = top1.filter((w) => (w.ott_keys || []).length === 0 && w.yt_free).length;
  return {total, byOtt, years: years.length, avgYear: Math.round(avgYear * 10) / 10, avgAge, medianYear, singleOtt, noOtt, freeOnly, refYear};
}

/* v6.1 — 드로어 1줄 인사이트: model_mentions 에서 가장 큰 격차 한 쌍. 데이터가 없으면 null. */
export function mentionGap(cat, title, ds) {
  const mm = cat && cat.model_mentions;
  if (!mm || !mm.rows || !mm.order) return null;
  const row = mm.rows.find((r) => r.name === title);
  if (!row || !row.counts || !row.counts.length) return null;
  const panel = {};
  (ds.meta.panel || []).forEach((p) => (panel[p.key] = p));
  let hi = 0,
    lo = 0;
  row.counts.forEach((c, i) => {
    if (c > row.counts[hi]) hi = i;
    if (c < row.counts[lo]) lo = i;
  });
  const spread = row.counts[hi] - row.counts[lo];
  if (spread <= 0) return null;
  const hiKey = mm.order[hi];
  const loKey = mm.order[lo];
  const hiName = (panel[hiKey] && panel[hiKey].service) || hiKey;
  const loName = (panel[loKey] && panel[loKey].service) || loKey;
  return {
    hiKey, loKey, hiName, loName,
    hiCount: row.counts[hi], loCount: row.counts[lo], spread,
    text: `가장 큰 격차: ${hiName} ${row.counts[hi]}회 vs ${loName} ${row.counts[lo]}회`,
  };
}

/* v6.4 — 히트맵 표 바로 위 1줄 결론: 로봇 말투("최다 … · 최저 …") 대신 사람이 읽는 문장.
   예) 「Gemini가 가장 많이 꼽고(65회), 네이버 AI탭은 3편을 빼놓았어요」 */
export function heatLead(cat, panel) {
  const mm = cat && cat.model_mentions;
  if (!mm || !mm.rows || !mm.rows.length) return '';
  const order = mm.order;
  const totals = order.map((k, i) => mm.rows.reduce((s, r) => s + r.counts[i], 0));
  const zeros = order.map((k, i) => mm.rows.filter((r) => r.counts[i] === 0).length);
  let hi = 0,
    lo = 0;
  totals.forEach((t, i) => {
    if (t > totals[hi]) hi = i;
    if (t < totals[lo]) lo = i;
  });
  const nm = (k) => (panel[k] && panel[k].service) || k;
  const hiName = nm(order[hi]);
  const loName = nm(order[lo]);
  if (hi === lo) {
    return zeros[lo]
      ? `${loName}${topicParticle(loName)} ${zeros[lo]}편을 빼놓았어요`
      : `${hiName}${iGaParticle(hiName)} ${totals[hi]}회로 가장 많이 언급됐어요`;
  }
  const tail = zeros[lo]
    ? `${loName}${topicParticle(loName)} ${zeros[lo]}편을 빼놓았어요`
    : `${loName}${topicParticle(loName)} ${totals[lo]}회로 가장 적어요`;
  return `${hiName}${iGaParticle(hiName)} 가장 많이 꼽고(${totals[hi]}회), ${tail}`;
}

/* v6.4 — 드로어 AI 한 줄 판정: 「AI 6곳 중 5곳 추천 · 네이버 AI탭만 0회」.
   0회인 곳이 없으면 「AI 6곳 모두 추천」, 여러 곳이면 이름을 이어 붙인다. 데이터가 없으면 null. */
export function mentionVerdict(cat, title, ds) {
  const mm = cat && cat.model_mentions;
  if (!mm || !mm.rows) return null;
  const row = mm.rows.find((r) => r.name === title);
  if (!row || !row.counts || !row.counts.length) return null;
  const panel = {};
  (ds.meta.panel || []).forEach((p) => (panel[p.key] = p));
  const total = row.counts.length;
  const mentioned = row.counts.filter((c) => c > 0).length;
  const zeros = mm.order.filter((k, i) => row.counts[i] === 0).map((k) => (panel[k] && panel[k].service) || k);
  const text = zeros.length === 0
    ? `AI ${total}곳 모두 추천`
    : `AI ${total}곳 중 ${mentioned}곳 추천 · ${zeros.join(' · ')}만 0회`;
  return {text, mentioned, total, zeros};
}

/* v7 — 「왜 1위가 다 고전일까?」 1줄 인사이트: K-드라마 질문 N개 중 M개가 역대·일반 추천 질문.
   dataset.json 의 질문 문장만으로 센다(하드코딩 금지). build_site.py 의 classic_reason() 과 같은 규칙·같은 문장. */
export function classicReason(ds) {
  const kd = (ds.categories || []).find((c) => c.key === 'content-tv-kdramas');
  const qs = (kd && kd.questions) || [];
  if (!qs.length) return '';
  const now = qs.filter((q) => /요즘|방영|최신|신작|이번 주|최근/.test(q.text || '')).length;
  const general = qs.length - now;
  if (!general) return '';
  return `AI에 던진 K-드라마 질문 ${qs.length}개 중 ${general}개가 '역대·일반 추천' 질문이라 학습 데이터에 많이 쌓인 고전 명작이 계속 1위에 올라요.`;
}

/* v6.3 — 받침에 맞춘 주제 조사(은/는). 디즈니+처럼 '+'로 끝나면 '는'. */
export function topicParticle(name) {
  const s = String(name || '');
  if (!s) return '는';
  const c = s.charCodeAt(s.length - 1);
  if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28 ? '은' : '는';
  return '는';
}

/* v6.4 — 받침에 맞춘 조사: 로/으로 (디즈니+·넷플릭스 → 로, 티빙 → 으로). */
export function roParticle(name) {
  const s = String(name || '');
  if (!s) return '로';
  const c = s.charCodeAt(s.length - 1);
  if (c >= 0xac00 && c <= 0xd7a3) {
    const jong = (c - 0xac00) % 28;
    return jong && jong !== 8 ? '으로' : '로';
  }
  return '로';
}

/* v6.4 — 받침에 맞춘 주어 조사: 이/가 (네이버 AI탭 → 이, Gemini → 가). */
export function iGaParticle(name) {
  const s = String(name || '');
  if (!s) return '가';
  const c = s.charCodeAt(s.length - 1);
  if (c >= 0xac00 && c <= 0xd7a3) return (c - 0xac00) % 28 ? '이' : '가';
  return '가';
}

/* v6.1 — OTT 링크가 작품 딥링크가 아니라 검색 결과 페이지인지 판별(링크가 정직한지 안내에 쓴다). */
export function isSearchUrl(url) {
  return /(\/search|[?&](q|query|keyword|searchWord|search_query)=|\/results\?)/i.test(String(url || ''));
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

/* ═══════════════════════════════════════════════════════════════════
   v9 — 「AI 사각지대 진단」 계산 (scripts/insights.py 와 같은 규칙·같은 반올림)
   dataset.json 만으로 세운다. 원본 데이터는 건드리지 않는다.
   ═══════════════════════════════════════════════════════════════════ */
export function pct1(n, d) {
  if (!d) return 0.0;
  return Math.floor((n * 1000) / d + 0.5) / 10;
}
export function r1(x) {
  return Math.floor(x * 10 + 0.5) / 10;
}
export function fmtPct(v) {
  return Number.isInteger(v) ? String(v) : v.toFixed(1);
}
export function qUrl(slug) {
  return `https://www.genrank.com/ko-kr/q/${slug}`;
}

export function computeInsights(ds) {
  const works = ds.works;
  const cats = ds.categories;
  const meta = ds.meta;
  const otts = ds.otts.map((o) => o.key);
  const ottName = {};
  ds.providers.forEach((p) => (ottName[p.key] = p.name));
  const panel = {};
  meta.panel.forEach((p) => (panel[p.key] = p));
  const refYear = parseInt(String(meta.week_start || meta.edition_date || '').slice(0, 4), 10);
  const byId = {};
  works.forEach((w) => (byId[w.id] = w));
  const byTitle = {};
  works.forEach((w) => (byTitle[w.title] = w));
  const top1 = ds.top1_ids.map((i) => byId[i]).filter(Boolean);

  // 1. AI 6곳 × OTT 편향
  const kd = cats.find((c) => c.model_mentions);
  const mm = kd.model_mentions;
  const order = mm.order;
  const rows = mm.rows;
  const mappedRows = rows.filter((r) => byTitle[r.name] && (byTitle[r.name].ott_keys || []).length);
  const unmappedN = rows.length - mappedRows.length;
  const ansM = String(mm.unit || '').match(/답변\s*(\d+)개/);
  const answers = ansM ? parseInt(ansM[1], 10) : 0;
  const biasCols = ['netflix', 'tving', 'wavve', 'watcha'];
  const biasRows = order.map((k, i) => {
    const den = mappedRows.reduce((s, r) => s + r.counts[i], 0);
    const cells = biasCols.map((o) => {
      const n = mappedRows.reduce((s, r) => s + ((byTitle[r.name].ott_keys || []).indexOf(o) >= 0 ? r.counts[i] : 0), 0);
      return {key: o, n, pct: pct1(n, den)};
    });
    return {key: k, service: panel[k].service, model: panel[k].model || '', weight: panel[k].weight, den, cells};
  });
  const zerosNote = otts.filter((o) => biasCols.indexOf(o) < 0 && order.every((k, i) => mappedRows.reduce((s, r) => s + ((byTitle[r.name].ott_keys || []).indexOf(o) >= 0 ? r.counts[i] : 0), 0) === 0)).map((o) => ottName[o]);
  const hiLo = (ci) => {
    let hi = biasRows[0], lo = biasRows[0];
    biasRows.forEach((r) => {
      if (r.cells[ci].pct > hi.cells[ci].pct || (r.cells[ci].pct === hi.cells[ci].pct && order.indexOf(r.key) < order.indexOf(hi.key))) hi = r;
      if (r.cells[ci].pct < lo.cells[ci].pct || (r.cells[ci].pct === lo.cells[ci].pct && order.indexOf(r.key) < order.indexOf(lo.key))) lo = r;
    });
    return [hi, lo];
  };
  const [tHi, tLo] = hiLo(1);
  const [wHi, wLo] = hiLo(2);
  const bias = {
    catLabel: kd.label, catUrl: kd.genrank_url, window: mm.window || '', answers,
    mappedCount: mappedRows.length, unmappedCount: unmappedN, mappedTitles: mappedRows.map((r) => r.name),
    cols: biasCols.map((o) => ({key: o, name: ottName[o]})), zeroNote: zerosNote.join(' · '),
    rows: biasRows, netflixAll: biasRows.every((r) => r.cells[0].n === r.den), netflixPct: biasRows.length ? biasRows[0].cells[0].pct : 0,
    tvingHi: {service: tHi.service, pct: tHi.cells[1].pct}, tvingLo: {service: tLo.service, pct: tLo.cells[1].pct},
    wavveHi: {service: wHi.service, pct: wHi.cells[2].pct}, wavveLo: {service: wLo.service, pct: wLo.cells[2].pct},
  };

  // 2. 44편 공급 편중
  const perOtt = otts.map((o) => {
    const n = works.filter((w) => (w.ott_keys || []).indexOf(o) >= 0).length;
    return {key: o, name: ottName[o], n, pct: pct1(n, works.length), top1: top1.filter((w) => (w.ott_keys || []).indexOf(o) >= 0).length};
  });
  const withOtt = works.filter((w) => (w.ott_keys || []).length);
  const exclusive = withOtt.filter((w) => w.ott_keys.length === 1);
  const exNf = exclusive.filter((w) => w.ott_keys[0] === 'netflix');
  const platformTitles = ['넷플릭스', '티빙', '디즈니+', '쿠팡플레이', '웨이브', '왓챠', '라프텔', '유튜브'];
  const noOttNoYt = works.filter((w) => !(w.ott_keys || []).length && !w.yt_free && w.availability_checked !== false && platformTitles.indexOf(w.title) < 0);
  const supply = {
    total: works.length, withOtt: withOtt.length, noOtt: works.length - withOtt.length,
    ytFree: works.filter((w) => w.yt_free).length, noOttNoYt: noOttNoYt.length, noOttNoYtNames: noOttNoYt.map((w) => w.title),
    exclusive: exclusive.length, exclusivePct: pct1(exclusive.length, withOtt.length),
    exclusiveNetflix: exNf.length, exclusiveNetflixPct: pct1(exNf.length, exclusive.length),
    perOtt,
  };

  // 3. 시간 왜곡
  const bKey = (y) => (y < 2000 ? '~1999' : y <= 2009 ? '2000~2009' : y <= 2019 ? '2010~2019' : '2020~2026');
  const bdefs = [['~1999', '1999년 이전'], ['2000~2009', '2000~2009'], ['2010~2019', '2010~2019'], ['2020~2026', '2020년 이후']];
  const yworks = works.filter((w) => typeof w.year === 'number');
  const ytop1 = top1.filter((w) => typeof w.year === 'number');
  const buckets = bdefs.map(([key, label]) => {
    const n = yworks.filter((w) => bKey(w.year) === key).length;
    return {key, label, n, pct: pct1(n, yworks.length)};
  });
  const top1Buckets = bdefs.map(([key, label]) => {
    const n = ytop1.filter((w) => bKey(w.year) === key).length;
    return {key, label, n, pct: pct1(n, ytop1.length)};
  });
  const avgYearAll = yworks.reduce((s, w) => s + w.year, 0) / yworks.length;
  const avgYearTop1 = ytop1.reduce((s, w) => s + w.year, 0) / ytop1.length;
  const catAges = cats.map((c) => {
    const ys = c.top.map((t) => byId[t.work]).filter((w) => w && typeof w.year === 'number').map((w) => w.year);
    if (!ys.length) return null;
    const av = ys.reduce((a, b) => a + b, 0) / ys.length;
    return {key: c.key, label: c.label, avgYear: r1(av), avgAge: r1(refYear - av), url: c.genrank_url};
  }).filter(Boolean);
  const oldest = catAges.reduce((a, b) => (b.avgAge > a.avgAge || (b.avgAge === a.avgAge && b.avgYear > a.avgYear) ? b : a));
  const newest = catAges.reduce((a, b) => (b.avgAge < a.avgAge || (b.avgAge === a.avgAge && b.avgYear < a.avgYear) ? b : a));
  const recent = buckets[buckets.length - 1];
  const time = {
    allN: works.length, yearKnown: yworks.length, missingYear: works.length - yworks.length,
    missingYearNames: works.filter((w) => typeof w.year !== 'number').map((w) => w.title),
    buckets, top1Buckets, top1N: ytop1.length, avgAgeAll: r1(refYear - avgYearAll), avgAgeTop1: r1(refYear - avgYearTop1),
    oldest, newest, recentN: recent.n, recentPct: recent.pct,
  };

  // 4. 표심 격차
  const unanimous = rows.filter((r) => r.counts.every((c) => c > 0));
  const splitRows = rows.map((r) => {
    let hi = 0, lo = 0;
    r.counts.forEach((c, i) => {
      if (c > r.counts[hi]) hi = i;
      if (c < r.counts[lo]) lo = i;
    });
    return {work: r.name, hiKey: order[hi], hiService: panel[order[hi]].service, hi: r.counts[hi], loKey: order[lo], loService: panel[order[lo]].service, lo: r.counts[lo], spread: r.counts[hi] - r.counts[lo]};
  });
  let mostSplit = splitRows[0];
  splitRows.forEach((x) => {
    if (x.spread > mostSplit.spread || (x.spread === mostSplit.spread && rows.findIndex((r) => r.name === x.work) < rows.findIndex((r) => r.name === mostSplit.work))) mostSplit = x;
  });
  let best = null;
  rows.forEach((r, ri) => r.counts.forEach((c, i) => {
    if (best === null || c > best.c) best = {c, name: r.name, i, ri};
  }));
  const serviceTotals = order.map((_, i) => rows.reduce((s, r) => s + r.counts[i], 0));
  const grandTotal = serviceTotals.reduce((a, b) => a + b, 0);
  const zeroByModel = order.map((k, i) => {
    const zs = rows.filter((r) => r.counts[i] === 0).map((r) => r.name);
    return {key: k, service: panel[k].service, zeros: zs.length, names: zs};
  });
  let zeroModel = zeroByModel[0];
  zeroByModel.forEach((x) => {
    if (x.zeros > zeroModel.zeros || (x.zeros === zeroModel.zeros && order.indexOf(x.key) < order.indexOf(zeroModel.key))) zeroModel = x;
  });
  let over = null;
  order.forEach((k, i) => rows.forEach((r) => {
    if (r.counts[i] <= 0) return;
    const share = r.counts[i] / serviceTotals[i];
    const overall = r.counts.reduce((a, b) => a + b, 0) / grandTotal;
    const idx = share / overall;
    if (over === null || idx > over.idx) over = {idx, k, i, row: r, share, overall};
  }));
  const surges = [];
  cats.forEach((c) => c.top.forEach((t) => {
    const prev = t.previous_rank;
    if (prev && prev !== t.rank) {
      const w = byId[t.work];
      surges.push({id: t.work, title: w.title, catLabel: c.label, catUrl: c.genrank_url, url: w.genrank_url, prev, rank: t.rank, gain: prev - t.rank});
    }
  }));
  const surge = surges.reduce((a, b) => (b.gain > a.gain ? b : a));
  const gap = {
    catLabel: kd.label, catUrl: kd.genrank_url, answers, worksN: rows.length, unanimous: unanimous.length,
    mostSplit,
    maxSingle: {work: best.name, service: panel[order[best.i]].service, count: best.c, serviceTotal: serviceTotals[best.i],
      pctOfService: pct1(best.c, serviceTotals[best.i]), answers, pctOfAnswers: pct1(best.c, answers)},
    zeroModel,
    overindex: {service: panel[over.k].service, work: over.row.name, index: r1(over.idx), count: over.row.counts[over.i], modelTotal: serviceTotals[over.i],
      sharePct: pct1(over.row.counts[over.i], serviceTotals[over.i]), overallPct: pct1(over.row.counts.reduce((a, b) => a + b, 0), grandTotal)},
    surge,
  };
  const categories = cats.map((c) => ({key: c.key, label: c.label, url: c.genrank_url}));
  return {week: meta.week_label || '', verified: meta.availability_verified_at || '', refYear, bias, supply, time, gap, categories};
}

export function discoverCards(ins) {
  const t = ins.time, b = ins.bias, s = ins.gap.surge;
  return [
    {key: 'time', kicker: 'AI 시간 왜곡', big: `${t.oldest.label}는 평균 ${t.oldest.avgAge.toFixed(1)}년 전 작품`,
      desc: `${t.oldest.label} 1~5위 평균 ${t.oldest.avgYear.toFixed(1)}년작 · ${t.newest.label}는 ${t.newest.avgAge.toFixed(1)}년(${t.newest.avgYear.toFixed(1)}년작)`,
      srcLabel: `근거 원문 · GenRank ${t.oldest.label} ↗`, url: t.oldest.url},
    {key: 'bias', kicker: 'AI 6곳 편향', big: `티빙 언급 비중 ${fmtPct(b.tvingHi.pct)}% vs ${fmtPct(b.tvingLo.pct)}%`,
      desc: `${b.tvingHi.service} ${fmtPct(b.tvingHi.pct)}% · ${b.tvingLo.service} ${fmtPct(b.tvingLo.pct)}% — K-드라마 상위 10편 중 OTT 확인 ${b.mappedCount}편 기준`,
      srcLabel: `근거 원문 · GenRank ${b.catLabel} ↗`, url: b.catUrl},
    {key: 'surge', kicker: '이번 주 급상승', big: `지난주 ${s.prev}위 → 이번 주 ${s.rank}위`,
      desc: `「${s.title}」 · ${s.catLabel} · +${s.gain}계단`, srcLabel: `근거 원문 · GenRank 「${s.title}」 ↗`, url: s.url},
  ];
}
