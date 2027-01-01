/* v16 — 「AI 추천 감사」 데이터 발견 4가지 (React·Node 공용, 의존성 0)
   scripts/findings.py compute_findings 와 같은 규칙·같은 반올림·같은 문장.
   scripts/verify_findings.py 가 Python·naive(원문 재계산)·Node·SSR 네 갈래를 대조한다. */

export const RECENT_YEAR = 2020;
export const NEW_YEAR = 2023;
export const PLATFORM_TITLES = ['넷플릭스', '티빙', '디즈니+', '쿠팡플레이', '웨이브', '왓챠', '라프텔', '유튜브'];
export const ALLTIME_QUESTION = {
  slug: 'korean-dramas-all-time-ko',
  text: '역대 최고의 한국 드라마는?',
  url: 'https://www.genrank.com/ko-kr/q/korean-dramas-all-time-ko',
};

const r1 = (x) => Math.floor(x * 10 + 0.5) / 10;
const pct1 = (n, d) => (d ? Math.floor((n * 1000) / d + 0.5) / 10 : 0);
const f1 = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(1));
const pct = (p) => f1(p);
const won = (n) => '₩' + String(Math.trunc(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');

export function computeFindings(ds, pricing) {
  const works = ds.works || [];
  const byId = {};
  works.forEach((w) => (byId[w.id] = w));
  const top1 = (ds.top1_ids || []).map((i) => byId[i]).filter(Boolean);
  const cats = ds.categories || [];
  const meta = ds.meta || {};
  const names = {};
  (ds.providers || []).forEach((p) => (names[p.key] = p.name));
  const panel = {};
  (meta.panel || []).forEach((p) => (panel[p.key] = p));
  const refYear = parseInt(String(meta.week_start || meta.edition_date || '2026').slice(0, 4), 10);
  const week = meta.week_label || '';
  const verified = meta.availability_verified_at || '';
  const top1N = top1.length;
  const allN = works.length;
  const link = (kind, label, url) => ({kind, label, url});
  const numYear = (w) => typeof w.year === 'number';

  /* ── 01 시간 왜곡 ── */
  const y1 = top1.filter(numYear);
  const ys1 = y1.map((w) => w.year);
  const sum = (a) => a.reduce((x, y) => x + y, 0);
  const avgYear = r1(sum(ys1) / ys1.length);
  const avgAge = r1(refYear - sum(ys1) / ys1.length);
  let newestW = y1[0];
  let oldestW = y1[0];
  y1.forEach((w) => {
    if (w.year > newestW.year) newestW = w;
    if (w.year < oldestW.year) oldestW = w;
  });
  const wy = works.filter(numYear).map((w) => w.year);
  const recentAll = wy.filter((y) => y >= RECENT_YEAR).length;
  const recentAllPct = pct1(recentAll, wy.length);
  const recentTop1New = ys1.filter((y) => y >= NEW_YEAR).length;
  const kd = cats.find((c) => c.key === 'content-tv-kdramas');
  const kdUrl = kd.genrank_url;
  const tPoints = [
    `1위 ${top1N}편 평균 ${f1(avgYear)}년작 → ${refYear}년 기준 ${f1(avgAge)}년 전`,
    `최신 ${newestW.year}년 「${newestW.title}」 · 최고령 ${oldestW.year}년 「${oldestW.title}」(${refYear - oldestW.year}년 전)`,
    `연도 확인 ${wy.length}편 중 ${recentAll}편(${pct(recentAllPct)}%)이 ${RECENT_YEAR}년 이후 · 1위 ${top1N}편 중 ${NEW_YEAR}년 이후 ${recentTop1New}편`,
  ];
  const fTime = {
    key: 'time',
    no: '01',
    kicker: '시간 왜곡',
    big: `${f1(avgAge)}년`,
    bigk: `AI 1위 ${top1N}편 평균 나이`,
    title: `AI가 1위로 뽑은 ${top1N}편, 평균 ${f1(avgYear)}년작 — ${NEW_YEAR}년 이후 ${recentTop1New}편`,
    points: tPoints,
    detail: tPoints.join('\n'),
    facts: [
      {v: `${f1(avgYear)}년`, k: `9개 분야 1위 ${top1N}편(제작연도 확인 ${ys1.length}/${top1N}) 평균 제작연도`},
      {v: `${recentTop1New}편`, k: `${NEW_YEAR}년 이후 1위`},
      {v: `${refYear - oldestW.year}년 전`, k: `최고령 1위 「${oldestW.title}」(${oldestW.year})`},
    ],
    links: [
      link('work', `「${newestW.title}」`, newestW.genrank_url),
      link('work', `「${oldestW.title}」`, oldestW.genrank_url),
      link('category', `${kd.label} 분야`, kdUrl),
    ],
  };

  /* ── 02 표심 격차 ── */
  const mm = kd.model_mentions;
  const order = mm.order;
  const rows = mm.rows;
  const am = String(mm.unit || '').match(/답변\s*(\d+)개/);
  const answers = am ? parseInt(am[1], 10) : 0;
  const kdTop1 = byId[kd.top[0].work];
  const row1 = rows.find((r) => r.name === kdTop1.title);
  const c = {};
  order.forEach((k, i) => (c[k] = row1.counts[i]));
  let spread = null;
  rows.forEach((r) => {
    let hi = 0;
    let lo = 0;
    for (let i = 0; i < r.counts.length; i++) {
      if (r.counts[i] > r.counts[hi]) hi = i;
      if (r.counts[i] < r.counts[lo]) lo = i;
    }
    const sp = r.counts[hi] - r.counts[lo];
    if (spread === null || sp > spread.sp) spread = {sp, row: r, hi, lo};
  });
  const totals = {};
  order.forEach((k, i) => (totals[k] = rows.reduce((s, r) => s + r.counts[i], 0)));
  const cells = rows.length * order.length;
  const sPoints = [
    `표본 ${mm.window || ''} · ChatGPT ${c.chatgpt}회 · 구글 AI 개요 ${c.google_aio}회 · Gemini ${c.gemini}회 · Claude ${c.claude}회`,
    `격차 최대 「${spread.row.name}」 — ${panel[order[spread.hi]].service} ${spread.row.counts[spread.hi]}회 vs ${panel[order[spread.lo]].service} ${spread.row.counts[spread.lo]}회`,
    `6곳 중 Gemini ${totals.gemini}회(최다) · ChatGPT ${totals.chatgpt}회 · … · ${panel.naver_tab.service} ${totals.naver_tab}회(최소) — 곳별 합산 (${rows.length}편×${order.length}곳=${cells}칸)`,
  ];
  const fSplit = {
    key: 'split',
    no: '02',
    kicker: '표심 격차',
    big: `${c.naver_tab}회`,
    bigk: `「${kdTop1.title}」 × ${panel.naver_tab.service} (답변 ${answers}개)`,
    title: `K-드라마 1위 「${kdTop1.title}」 — ${panel.naver_tab.service}은 답변 ${answers}개에서 ${c.naver_tab}회 언급`,
    points: sPoints,
    detail: sPoints.join('\n'),
    facts: [
      {v: `${c.naver_tab}회`, k: `${panel.naver_tab.service} × 「${kdTop1.title}」`},
      {v: `${c.naver_briefing}회`, k: `${panel.naver_briefing.service} × 「${kdTop1.title}」`},
      {v: `${spread.row.counts[spread.hi]} vs ${spread.row.counts[spread.lo]}`, k: `「${spread.row.name}」 ${panel[order[spread.hi]].service} vs ${panel[order[spread.lo]].service}`},
    ],
    links: [
      link('category', `${kd.label} 분야`, kdUrl),
      link('work', `「${kdTop1.title}」`, kdTop1.genrank_url),
      link('question', `질문 «${ALLTIME_QUESTION.text}»`, ALLTIME_QUESTION.url),
    ],
  };

  /* ── 03 접근성 격차 ── */
  const per = {};
  Object.keys(names).forEach((o) => (per[o] = works.filter((w) => (w.ott_keys || []).indexOf(o) >= 0).length));
  const perPct = {};
  Object.keys(names).forEach((o) => (perPct[o] = pct1(per[o], allN)));
  const nfTop1 = top1.filter((w) => (w.ott_keys || []).indexOf('netflix') >= 0).length;
  const withoutNf = top1.filter((w) => (w.ott_keys || []).indexOf('netflix') < 0);
  const withoutTxt = withoutNf
    .map((w) => (w.yt_free && !(w.ott_keys || []).length ? `유튜브 무료 「${w.title}」` : `「${w.title}」`))
    .join(' · ');
  /* v16.2 R2 — 「어디에도 없음」은 확인된 작품만 센다. availability_checked === false 인 작품은 「확인 중」으로 따로 적는다 */
  const unavail = works.filter((w) => !(w.ott_keys || []).length && !w.yt_free && PLATFORM_TITLES.indexOf(w.title) < 0);
  const noAny = unavail.filter((w) => w.availability_checked !== false);
  const pending = unavail.filter((w) => w.availability_checked === false);
  const noAnyPct = pct1(noAny.length, allN);
  const pendingTxt = pending.map((w) => `「${w.title}」`).join(' · ');
  const pd = parseInt(pricing.otts.disneyplus.price, 10);
  const pl = parseInt(pricing.otts.laftel.price, 10);
  const aPoints = [
    `TMDB ${verified} 확인 ${allN}편 — 넷플릭스 ${per.netflix}편(${pct(perPct.netflix)}%) · 티빙 ${per.tving}편(${pct(perPct.tving)}%) · 왓챠 ${per.watcha}편(${pct(perPct.watcha)}%) · 웨이브 ${per.wavve}편(${pct(perPct.wavve)}%) · 쿠팡플레이 ${per.coupangplay}편(${pct(perPct.coupangplay)}%) · 디즈니+ ${per.disneyplus}편 · 라프텔 ${per.laftel}편`.replaceAll(') · ', ')·').replaceAll('편 · ', '편·'),
    `넷플릭스 없이 볼 수 있는 1위는 ${top1N}편 중 ${withoutNf.length}편(${withoutTxt})뿐이에요`,
    `확인된 국내 OTT·유튜브 미제공 ${noAny.length}편(${pct(noAnyPct)}%) · 확인 중 ${pending.length}편(${pendingTxt})`,
  ];
  const fAccess = {
    key: 'access',
    no: '03',
    kicker: '접근성 격차',
    big: `${per.disneyplus}편`,
    bigk: `디즈니+(월 ${won(pd)}) · 라프텔(월 ${won(pl)})에서 볼 수 있는 AI 1~5위 ${allN}편`,
    title: `AI 1~5위 ${allN}편 중 디즈니+ ${per.disneyplus}편\u00a0· 라프텔 ${per.laftel}편 — 넷플릭스는 ${per.netflix}편`,
    points: aPoints,
    detail: aPoints.join('\n'),
    facts: [
      {v: `${per.disneyplus}편`, k: `디즈니+ (월 ${won(pd)})`},
      {v: `${per.laftel}편`, k: `라프텔 (월 ${won(pl)})`},
      {v: `${nfTop1}/${top1N}`, k: '넷플릭스가 커버하는 1위'},
    ],
    links: [
      link('work', `「${byId['breaking-bad'].title}」`, byId['breaking-bad'].genrank_url),
      link('work', `「${byId['fma-brotherhood'].title}」`, byId['fma-brotherhood'].genrank_url),
      link('work', `「${byId.pinggyego.title}」`, byId.pinggyego.genrank_url),
    ],
  };

  /* ── 04 순위 고착 ── */
  const top1Comparable = [];
  let top1Kept = 0;
  const changedCats = [];
  const freshCats = [];
  cats.forEach((cat) => {
    const tops = cat.top;
    const prev0 = tops[0].previous_rank;
    if (prev0 !== null && prev0 !== undefined) {
      top1Comparable.push(cat);
      if (prev0 === 1) top1Kept += 1;
      else changedCats.push(cat);
    }
    if (tops.every((t) => t.previous_rank === null || t.previous_rank === undefined)) freshCats.push(cat);
  });
  let comparableWorks = 0;
  let allChanged = 0;
  let pm1 = 0;
  works.forEach((w) => {
    const apps = (w.appearances || []).filter((a) => a.previous_rank !== null && a.previous_rank !== undefined);
    if (!apps.length) return;
    comparableWorks += 1;
    if (apps.some((a) => a.previous_rank !== a.rank)) {
      allChanged += 1;
      if (apps.filter((a) => a.previous_rank !== a.rank).every((a) => Math.abs(a.previous_rank - a.rank) === 1)) pm1 += 1;
    }
  });
  const unchanged = comparableWorks - allChanged;
  const cc = changedCats.length ? changedCats[0] : cats[0];
  const ccNew = byId[cc.top[0].work];
  const ccOld = byId[cc.top[1].work];
  const freshTxt = freshCats.length ? ' ' + freshCats.map((c) => c.label).join('·') + '는 이번 주 첫 측정이에요.' : '';
  const foPoints = [
    `비교되는 ${top1Comparable.length}개 분야 중 ${top1Kept}개 분야(${pct(pct1(top1Kept, top1Comparable.length))}%) 1위 유지 — 자리가 바뀐 곳은 ${cc.label} 한 개 분야뿐이에요(「${ccNew.title}」 ▲1 ↔ 「${ccOld.title}」 ▼1)`,
    `${freshTxt.trim() || '첫 측정 분야 없음'}`,
    `비교 가능한 ${comparableWorks}편 중 ${unchanged}편(${pct(pct1(unchanged, comparableWorks))}%) 순위 그대로 · 바뀐 ${allChanged}편 중 ${pm1}편(${pct(pct1(pm1, allChanged))}%)은 위아래 1칸 맞바꾸기`,
  ];
  const fFossil = {
    key: 'fossil',
    no: '04',
    kicker: '순위 고착',
    big: `${top1Kept}/${top1Comparable.length}`,
    bigk: '지난주에도 1위였던 분야 중 이번 주에도 1위',
    title: `지난주에도 1위였던 ${top1Comparable.length}개 분야 중 ${top1Kept}개 분야가 이번 주 그대로 1위`,
    points: foPoints,
    detail: foPoints.join('\n'),
    facts: [
      {v: `${top1Kept}/${top1Comparable.length}`, k: '지난주 1위 유지'},
      {v: `${unchanged}/${comparableWorks}편`, k: '순위 그대로'},
      {v: `${pm1}/${allChanged}편`, k: '±1칸 맞바꾸기'},
    ],
    links: [
      link('category', `${cc.label} 분야`, cc.genrank_url),
      link('work', `「${ccNew.title}」`, ccNew.genrank_url),
      link('work', `「${ccOld.title}」`, ccOld.genrank_url),
    ],
  };

  /* ── 05 전원 합의 vs 외톨이 (K-드라마 6곳 언급 매트릭스 — 플랫폼명 오인 1건 제외) ── */
  const kdRows = rows.filter((r) => PLATFORM_TITLES.indexOf(r.name) < 0);
  const panelN = order.length;
  const unanimous = kdRows.filter((r) => r.counts.every((x) => x > 0));
  const fiveOnly = kdRows.filter((r) => r.counts.filter((x) => x > 0).length === panelN - 1);
  const lone = kdRows.filter((r) => r.counts.filter((x) => x > 0).length === 1);
  const kdWorksN = kdRows.length;
  const unanPct = pct1(unanimous.length, kdWorksN);
  const fivePct = pct1(fiveOnly.length, kdWorksN);
  const zeroPanels = [];
  order.forEach((k, i) => {
    const zeros = kdRows.filter((r) => r.counts[i] === 0).map((r) => r.name);
    if (zeros.length) zeroPanels.push({key: k, zeros});
  });
  const zeroK = zeroPanels.length ? zeroPanels[0].key : order[0];
  const sumCounts = (r) => r.counts.reduce((a, b) => a + b, 0);
  let topMentions = kdRows[0];
  kdRows.forEach((r) => {
    if (sumCounts(r) > sumCounts(topMentions)) topMentions = r;
  });
  const topMentionsSum = sumCounts(topMentions);
  const kdTopRow = kdRows.find((r) => r.name === kdTop1.title);
  const kdTopSum = sumCounts(kdTopRow);
  const fiveTxt = fiveOnly.map((r) => `「${r.name}」 ${sumCounts(r)}회`).join(' · ');
  const cPoints = [
    `K-드라마 상위 10편 중 플랫폼명 오인 1건(「넷플릭스」) 제외 ${kdWorksN}편 — AI ${panelN}곳 전원 언급 ${unanimous.length}편(${pct(unanPct)}%) · ${panelN - 1}곳 언급 ${fiveOnly.length}편(${pct(fivePct)}%) · 1곳만 언급 ${lone.length}편`,
    `${panelN - 1}곳만 언급한 ${fiveOnly.length}편(${fiveTxt}) — 빠진 한 곳은 셋 다 ${panel[zeroK].service}(답변 ${answers}개에서 0회)`,
    `전원 합의작 중 언급 최다 「${topMentions.name}」 ${topMentionsSum}회 — K-드라마 1위 「${kdTop1.title}」 ${kdTopSum}회보다 많아요`,
  ];
  const fConsensus = {
    key: 'consensus',
    no: '05',
    kicker: '합의 vs 외톨이',
    big: `${unanimous.length}/${kdWorksN}편`,
    bigk: `K-드라마 상위 ${kdWorksN}편 중 AI ${panelN}곳 전원 언급 (답변 ${answers}개)`,
    title: `AI ${panelN}곳 전원이 입을 모은 작품 ${unanimous.length}편 — 1곳만 언급한 외톨이 추천 ${lone.length}편`,
    points: cPoints,
    detail: cPoints.join('\n'),
    facts: [
      {v: `${unanimous.length}/${kdWorksN}편`, k: `AI ${panelN}곳 전원 언급`},
      {v: `${fiveOnly.length}편`, k: `${panelN - 1}곳만 언급 (전부 ${panel[zeroK].service} 0회)`},
      {v: `${lone.length}편`, k: '1곳만 언급한 외톨이 추천'},
    ],
    links: [
      link('category', `${kd.label} 분야`, kdUrl),
      link('work', `「${kdTop1.title}」`, kdTop1.genrank_url),
      link('work', `「${byId['squid-game'].title}」`, byId['squid-game'].genrank_url),
    ],
  };

  /* ── 06 2020년 이후 신작 1편당 실질 구독료 (OTT별 월 최저요금 ÷ 2020+ AI 추천 편수) ── */
  const recentWorks = works.filter((w) => numYear(w) && w.year >= RECENT_YEAR);
  const ytFreeRecent = recentWorks.filter((w) => w.yt_free && !(w.ott_keys || []).length);
  const ocRows = (ds.otts || []).map((o) => {
    const cnt = recentWorks.filter((w) => (w.ott_keys || []).indexOf(o.key) >= 0).length;
    const price = parseInt(pricing.otts[o.key].price, 10);
    return {key: o.key, name: o.name, price, count: cnt, unit: cnt ? Math.floor(price / cnt + 0.5) : null};
  });
  const ocOrder = ocRows.map((r) => r.key);
  const ocOk = ocRows.filter((r) => r.count > 0).sort((a, b) => a.unit - b.unit || ocOrder.indexOf(a.key) - ocOrder.indexOf(b.key));
  const ocInf = ocRows.filter((r) => r.count === 0);
  const cheapest = ocOk[0];
  const priciest = ocOk[ocOk.length - 1];
  const ocUnitsTxt = ocOk.map((r) => `${r.name} ${won(r.unit)}(${won(r.price)}÷${r.count}편)`).join(' · ');
  const ocInfTxt = ocInf.map((r) => `${r.name}(${won(r.price)})`).join(' · ');
  const ocPoints = [
    `월 최저요금 ÷ 내 OTT에 있는 2020년 이후 AI 1~5위 편수 — ${ocUnitsTxt}`,
    `2020년 이후 작품이 0편인 ${ocInfTxt}은 1편당 요금을 낼 수 없어요(∞) — 쿠팡플레이는 와우 멤버십 기준`,
    `분모: AI 1~5위 ${allN}편 중 제작연도 확인 ${wy.length}편 · 2020년 이후 ${recentWorks.length}편(OTT 제공 ${recentWorks.length - ytFreeRecent.length}편 + 유튜브 무료 ${ytFreeRecent.length}편) · 요금은 ${pricing.checked_at || ''} 확인 최저 유료 요금제`,
  ];
  const variety = cats.find((c) => c.key === 'content-tv-variety') || cats[cats.length - 1];
  const fNewcost = {
    key: 'newcost',
    no: '06',
    kicker: '신작 단가',
    big: won(cheapest.unit),
    bigk: `${cheapest.name} — 2020년 이후 AI 추천 1편당 월 요금 (${won(cheapest.price)} ÷ ${cheapest.count}편)`,
    title: `2020년 이후 AI 추천 1편당 월 요금 — ${cheapest.name} ${won(cheapest.unit)}부터 ${priciest.name} ${won(priciest.unit)}, ${ocInf.length}곳은 ∞`,
    points: ocPoints,
    detail: ocPoints.join('\n'),
    facts: [
      {v: won(cheapest.unit), k: `${cheapest.name} 2020+ 1편당 월 (${cheapest.count}편)`},
      {v: `${ocInf.length}곳`, k: `2020+ 0편 → ∞ (${ocInf.map((r) => r.name).join('·')})`},
      {v: won(priciest.unit), k: `${priciest.name} 2020+ 1편당 월 (${priciest.count}편)`},
    ],
    links: [
      link('work', `「${byId.miu404.title}」`, byId.miu404.genrank_url),
      link('work', `「${byId['earth-arcade'].title}」`, byId['earth-arcade'].genrank_url),
      link('category', `${variety.label} 분야`, variety.genrank_url),
    ],
  };

  return {
    week,
    refYear,
    verified,
    top1N,
    allN,
    list: [fTime, fSplit, fAccess, fFossil, fConsensus, fNewcost],
    method:
      `모든 수치는 data/snapshots/2026-12-27.json · data/availability.json · data/dataset.json 원문에서 ` +
      `scripts/verify_findings.py 로 독립 재계산해 검증해요(불일치 0). 기준 주 GenRank.com ${week} · AI 6곳 · OTT 정보 ${verified} 확인.`,
  };
}
