/* v12 — AI 반전 퀴즈 3문항 + 이번 주 순위 급변(WoW) 미니 보드 (React·Node 공용, 의존성 0)
   scripts/viral.py 의 compute_viral(ds) 와 같은 규칙·같은 반올림. data/*.json 은 읽기만 한다. */

/* v12.1 — 04 데이터 출처 Q4 와 같은 플랫폼명(작품이 아니라 OTT 서비스 이름) 목록.
   scripts/viral.py PLATFORM_TITLES 와 같은 집합. */
export const PLATFORM_TITLES = ['넷플릭스', '티빙', '디즈니+', '쿠팡플레이', '웨이브', '왓챠', '라프텔', '유튜브'];

export function isPlatformTitle(title) {
  return PLATFORM_TITLES.indexOf(String(title || '').trim()) >= 0;
}

export function pct1(n, d) {
  if (!d) return 0;
  return Math.floor((n * 1000) / d + 0.5) / 10;
}

export function r1(x) {
  return Math.floor(x * 10 + 0.5) / 10;
}

export function fmtNum(v) {
  return Number.isInteger(v) ? String(v) : Number(v).toFixed(1);
}

export function computeViral(ds) {
  const works = ds.works;
  const cats = ds.categories;
  const meta = ds.meta;
  const panel = {};
  (meta.panel || []).forEach((p) => (panel[p.key] = p));
  const byId = {};
  works.forEach((w) => (byId[w.id] = w));
  const byTitle = {};
  works.forEach((w) => (byTitle[w.title] = w));
  const refYear = parseInt(String(meta.week_start || meta.edition_date || '2026').slice(0, 4), 10);
  const week = meta.week_label || '';

  // ── 1. 시간 왜곡 — 분야별 1~5위 평균 방영 연도/나이 ──
  const catAges = [];
  cats.forEach((c, ci) => {
    const ys = (c.top || [])
      .map((t) => (byId[t.work] || {}).year)
      .filter((y) => typeof y === 'number');
    if (!ys.length) return;
    const avg = ys.reduce((a, b) => a + b, 0) / ys.length;
    catAges.push({
      key: c.key, label: c.label, url: c.genrank_url,
      avg_year: r1(avg), avg_age: r1(refYear - avg), ci,
    });
  });
  const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
  const oldest = catAges.slice().sort((a, b) =>
    cmp(b.avg_age, a.avg_age) || cmp(b.avg_year, a.avg_year) || cmp(a.ci, b.ci)
  )[0];
  const newest = catAges.slice().sort((a, b) =>
    cmp(a.avg_age, b.avg_age) || cmp(a.avg_year, b.avg_year) || cmp(a.ci, b.ci)
  )[0];

  // ── 2. AI 편향 — K-드라마 상위 10편 × 6곳 언급에서 '티빙' 비중 ──
  const kd = cats.find((c) => c.model_mentions);
  const mm = kd.model_mentions;
  const order = mm.order;
  const rows = mm.rows;
  const mapped = rows.filter((r) => byTitle[r.name] && (byTitle[r.name].ott_keys || []).length);
  const biasRows = order.map((k, i) => {
    const den = mapped.reduce((s, r) => s + r.counts[i], 0);
    const n = mapped.reduce(
      (s, r) => s + ((byTitle[r.name].ott_keys || []).includes('tving') ? r.counts[i] : 0),
      0
    );
    const p = panel[k] || {};
    return {key: k, service: p.service, model: p.model || '', n, den, pct: pct1(n, den), idx: i};
  });
  const hi = biasRows.slice().sort((a, b) => cmp(b.pct, a.pct) || cmp(a.idx, b.idx))[0];
  const lo = biasRows.slice().sort((a, b) => cmp(a.pct, b.pct) || cmp(a.idx, b.idx))[0];
  const ratio = lo.pct > 0 ? r1(hi.pct / lo.pct) : 0;

  // ── 3. 이번 주 급변(WoW) — previous_rank 가 있는 분야 1~5위 가운데 실제 작품만 ──
  let tracked = 0;
  let changed = 0;
  const trackedCats = [];
  const excluded = [];
  const ups = [];
  const downs = [];
  let seq = 0;
  cats.forEach((c, ci) => {
    let catHasPrev = false;
    (c.top || []).forEach((t, ti) => {
      const prev = t.previous_rank;
      if (prev == null) return;
      catHasPrev = true;
      const w = byId[t.work];
      // v12.1 — 플랫폼명(예: 「넷플릭스」)은 작품이 아니므로 WoW 모집단에서 뺀다.
      if (isPlatformTitle(w.title)) {
        if (excluded.indexOf(w.title) < 0) excluded.push(w.title);
        return;
      }
      tracked += 1;
      const item = {
        id: w.id, title: w.title, cat: c.label,
        prev: Number(prev), rank: Number(t.rank), delta: Number(prev) - Number(t.rank),
        url: w.genrank_url || c.genrank_url, caturl: c.genrank_url,
        seq, ci, ti,
      };
      seq += 1;
      if (item.delta > 0) {
        changed += 1;
        ups.push(item);
      } else if (item.delta < 0) {
        changed += 1;
        downs.push(item);
      }
    });
    if (catHasPrev) trackedCats.push(c.label);
  });
  ups.sort((a, b) => cmp(-a.delta, -b.delta) || cmp(a.rank, b.rank) || cmp(a.ci, b.ci) || cmp(a.ti, b.ti));
  downs.sort((a, b) => cmp(a.delta, b.delta) || cmp(a.rank, b.rank) || cmp(a.ci, b.ci) || cmp(a.ti, b.ti));
  const topUps = ups.slice(0, 3);
  const topDowns = downs.slice(0, 3);
  const surge = ups[0] || null;

  const pub = (x) => ({
    id: x.id, title: x.title, cat: x.cat, prev: x.prev, rank: x.rank, delta: x.delta, url: x.url, caturl: x.caturl,
  });

  const quiz = [
    {
      key: 'time',
      tab: '시간 왜곡',
      kicker: '시간 왜곡 반전',
      question: `AI 6곳이 ${oldest.label} 1~5위로 꼽은 작품, 평균 몇 년 전 작품일까요?`,
      answer: `${oldest.avg_age.toFixed(1)}년 전`,
      answer_sub: `${oldest.avg_year.toFixed(1)}년작`,
      detail: `가장 오래된 분야 ${oldest.label} 1~5위 평균 ${oldest.avg_year.toFixed(1)}년작. 가장 최근 ${newest.label}는 ${newest.avg_age.toFixed(1)}년 전(${newest.avg_year.toFixed(1)}년작)이에요.`,
      url: oldest.url,
      src_label: `GenRank ${oldest.label} 원문 ↗`,
    },
    {
      key: 'bias',
      tab: 'AI 편향',
      kicker: 'AI 편향 반전',
      question: "같은 K-드라마를 물어도 AI에 따라 '티빙' 언급 비중이 몇 배나 다를까요?",
      answer: `${hi.service} ${fmtNum(hi.pct)}% vs ${lo.service} ${fmtNum(lo.pct)}%`,
      answer_sub: `${fmtNum(ratio)}배 차이`,
      detail: `K-드라마 상위 10편 중 국내 OTT 확인 ${mapped.length}편 기준 — ${hi.service} 티빙 언급 ${hi.n}/${hi.den} vs ${lo.service} ${lo.n}/${lo.den}. 같은 작품을 물어도 AI마다 보는 OTT가 달라요.`,
      url: kd.genrank_url,
      src_label: `GenRank ${kd.label} 원문 ↗`,
    },
  ];
  if (surge) {
    quiz.push({
      key: 'wow',
      tab: '이번 주 급변',
      kicker: '이번 주 급변 반전',
      question: `지난주 ${surge.prev}위였다가 이번 주(${week}) ${surge.rank}위로 뛴 작품은?`,
      answer: `「${surge.title}」`,
      answer_sub: `+${surge.delta}계단`,
      detail: `${surge.cat} · 지난주 ${surge.prev}위 → 이번 주 ${surge.rank}위 · GenRank.com ${week}`,
      url: surge.url,
      src_label: `GenRank 「${surge.title}」 원문 ↗`,
    });
  }

  const noPrevCats = cats.filter((c) => trackedCats.indexOf(c.label) < 0).map((c) => c.label);
  // v12.1 — 히어로 왼쪽 「이번 주 한눈에」 요약 — 1위 평균 나이 · 지난주 대비 변동 편수.
  const top1Years = (ds.top1_ids || [])
    .map((id) => byId[id])
    .filter((w) => w && typeof w.year === 'number')
    .map((w) => w.year);
  const top1AvgYear = top1Years.length ? top1Years.reduce((a, b) => a + b, 0) / top1Years.length : 0;
  const weekSummary = {
    week,
    top1_n: top1Years.length,
    avg_year: r1(top1AvgYear),
    avg_age: r1(refYear - top1AvgYear),
    changed,
    tracked,
  };
  const wow = {
    week,
    tracked,
    changed,
    cats: trackedCats.length,
    excluded,
    no_prev_cats: noPrevCats,
    ups: topUps.map(pub),
    downs: topDowns.map(pub),
    // v13.3 — WoW 보드 「전체 변동 목록」: TOP3 밖 변동작(예: 지구마불 세계여행 +2)까지 전부.
    all_ups: ups.map(pub),
    all_downs: downs.map(pub),
    surge: surge ? pub(surge) : null,
    refresh: '매주 월요일 06:00 자동 갱신 — 다음 주 순위 변동도 확인하세요',
  };
  return {quiz, wow, week_summary: weekSummary};
}
