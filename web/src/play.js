/* v15 — 「오늘의 놀이 · 내 기록」 순수 계산 (React·Node 공용, 의존성 0)
   ① 10초 블라인드 배틀 · ② 내 본전 타이머 · ③ 누적 절약 · 주간 리포트
   scripts/play.py 와 같은 규칙·같은 반올림. scripts/verify_play.py 가 둘을 교차 검산한다.
   저장은 이 기기의 localStorage 에만(로그인 0) — 차단(프라이빗 모드)이면 메모리 폴백. 서버 0. 가짜 데이터 0. */

export const BATTLE_KEY = 'gr-ott:battle_v1';
export const WATCHLOG_KEY = 'gr-ott:watchlog_v1';
export const SAVINGS_KEY = 'gr-ott:savings_v1';
export const LEGACY_WISH_KEY = 'gr-ott:wishlist'; /* v8 부록 보드의 「찜」 — 읽기만 한다 */
export const LEGACY_WATCHED_KEY = 'gr-ott:watched'; /* v8 부록 보드의 「봤어요」 — 읽기만 한다 */
export const PLAY_EVENT = 'gr-ott:v15-changed';
export const GOAL_OPTIONS = [3, 5, 10];
export const DEFAULT_GOAL = 3;

/* ── 저장소: localStorage 가 막히면(프라이빗 모드·Node) 메모리 폴백으로 0에러 ── */
const MEM = new Map();
export function readRaw(key) {
  try {
    const v = window.localStorage.getItem(key);
    if (v !== null) return v;
  } catch (e) {
    /* localStorage 차단 → 메모리 폴백 */
  }
  return MEM.has(key) ? MEM.get(key) : null;
}
export function writeRaw(key, val) {
  MEM.set(key, val);
  try {
    window.localStorage.setItem(key, val);
  } catch (e) {
    /* ignore */
  }
}
export function readJson(key) {
  const raw = readRaw(key);
  if (raw == null) return null;
  try {
    return JSON.parse(raw);
  } catch (e) {
    return null;
  }
}
export function writeJson(key, obj) {
  writeRaw(key, JSON.stringify(obj));
}

/* ── KST 시각(UTC+9) — 날짜/월 경계는 한국 시간 기준 ── */
/* v16.1 — 기록용 ISO 시각도 KST 벽시계 기준(00~09시 KST에 UTC 날짜가 어제로 찍히던 문제) */
export function kstIso(nowMs) {
  const ms = nowMs == null ? Date.now() : Number(nowMs);
  return new Date(ms + 9 * 3600 * 1000).toISOString();
}

export function kstStamp(nowMs) {
  const d = new Date(nowMs + 9 * 3600 * 1000);
  const iso = d.toISOString();
  return {date: iso.slice(0, 10), month: iso.slice(0, 7)};
}

/* ── 결정적 난수(문자열 → 시드, mulberry32) — Python play.py 와 같은 값 ── */
export function hashSeed(str) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}
export function mulberry32(seed) {
  let a = seed | 0;
  return function () {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ══════════════════════════════════════════════════════════════════════════
   ① ⚔️ 10초 블라인드 배틀
   ══════════════════════════════════════════════════════════════════════════ */

export function defaultBattle() {
  return {v: 1, sets: 0, rounds: 0, matched: 0, comparable: 0, avg: null, last: null, favorites: []};
}

export function sanitizeBattle(obj) {
  const out = defaultBattle();
  if (!obj || typeof obj !== 'object') return out;
  const int = (x) => (typeof x === 'number' && isFinite(x) && x >= 0 ? Math.floor(x) : 0);
  out.sets = int(obj.sets);
  out.rounds = int(obj.rounds);
  out.matched = int(obj.matched);
  out.comparable = int(obj.comparable);
  out.avg = typeof obj.avg === 'number' && isFinite(obj.avg) ? Math.floor(obj.avg + 0.5) : out.comparable ? Math.floor((out.matched * 100) / out.comparable + 0.5) : null;
  out.favorites = Array.isArray(obj.favorites) ? obj.favorites.filter((x) => typeof x === 'string') : [];
  const l = obj.last;
  if (l && typeof l === 'object' && Array.isArray(l.picks) && typeof l.top === 'string') {
    out.last = {
      picks: l.picks.filter((x) => typeof x === 'string').slice(0, 3),
      matched: int(l.matched),
      comparable: int(l.comparable),
      ties: int(l.ties),
      rate: typeof l.rate === 'number' && isFinite(l.rate) ? Math.floor(l.rate + 0.5) : null,
      top: l.top,
      at: typeof l.at === 'string' ? l.at : '',
    };
  }
  return out;
}
export function loadBattle() {
  return sanitizeBattle(readJson(BATTLE_KEY));
}
export function saveBattle(b) {
  writeJson(BATTLE_KEY, b);
  return b;
}

const selOf = (ds, sel) => {
  const keys = ds.otts.map((o) => o.key);
  const raw = Array.isArray(sel) ? sel : [];
  return keys.filter((k) => raw.indexOf(k) >= 0);
};

/* 내 OTT(선택한 OTT 기준)에서 볼 수 있는 작품. 비어 있으면(또는 2편 미만) 전체 작품에서. */
export function battlePool(ds, sel) {
  const s = selOf(ds, sel);
  const all = ds.works.map((w) => w.id);
  if (!s.length) return all;
  const pool = ds.works.filter((w) => (w.ott_keys || []).some((k) => s.indexOf(k) >= 0)).map((w) => w.id);
  return pool.length >= 2 ? pool : all;
}

export function selKeyOf(ds, sel) {
  const s = selOf(ds, sel);
  return s.length ? s.join(',') : 'all';
}

/* 첫 배틀 시드 — 주(week_start) × 내 OTT 선택으로 결정(SSR·첫 화면 같은 조합). */
export function initialSeed(ds, sel) {
  return hashSeed(`${ds.meta.week_start || ''}|${selKeyOf(ds, sel)}`);
}

/* 3판 짝 — 풀을 시드로 섞어 6편을 겹치지 않게 뽑는다(풀이 작으면 돌려 쓴다). 같은 편끼리는 붙지 않는다. */
export function battlePlan(ds, sel, seed) {
  const arr = battlePool(ds, sel).slice();
  const rng = mulberry32(seed >>> 0);
  for (let i = arr.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    const t = arr[i];
    arr[i] = arr[j];
    arr[j] = t;
  }
  const rounds = [];
  for (let r = 0; r < 3; r++) rounds.push([arr[(2 * r) % arr.length], arr[(2 * r + 1) % arr.length]]);
  return rounds;
}

/* AI 6곳 우위 — GenRank 지수(6곳 종합 점수, appearances[0].score)가 높은 쪽. 같으면 동률(-1). */
export function aiPick(wa, wb) {
  const sa = Number(wa.appearances[0].score);
  const sb = Number(wb.appearances[0].score);
  if (sa > sb + 1e-9) return 0;
  if (sb > sa + 1e-9) return 1;
  return -1;
}

export function judgeBattle(ds, rounds, picks) {
  const byId = {};
  ds.works.forEach((w) => (byId[w.id] = w));
  let matched = 0;
  let comparable = 0;
  let ties = 0;
  for (let i = 0; i < rounds.length; i++) {
    const [a, b] = rounds[i];
    const p = picks[i];
    if (p !== a && p !== b) continue;
    const ap = aiPick(byId[a], byId[b]);
    if (ap < 0) {
      ties += 1;
      continue;
    }
    comparable += 1;
    if (p === (ap === 0 ? a : b)) matched += 1;
  }
  const rate = comparable ? Math.floor((matched * 100) / comparable + 0.5) : null;
  /* 오늘의 1편 — 가장 많이 이긴 작품, 동률이면 마지막에 고른 쪽 */
  const cnt = {};
  picks.forEach((p) => (cnt[p] = (cnt[p] || 0) + 1));
  let top = picks[picks.length - 1];
  let best = cnt[top] || 0;
  for (let i = picks.length - 1; i >= 0; i--) {
    const p = picks[i];
    if ((cnt[p] || 0) > best) {
      best = cnt[p];
      top = p;
    }
  }
  return {picks: picks.slice(), rounds: rounds.map((r) => r.slice()), matched, comparable, ties, rate, top};
}

/* ══════════════════════════════════════════════════════════════════════════
   v16 — 배틀 결과 → AI 편향 진단 (내 선택 3편 vs AI 1위 9편의 제작연도)
   scripts/play.py battle_diagnosis 와 같은 규칙·같은 문장. verify_findings.py 가 교차 검산한다.
   ══════════════════════════════════════════════════════════════════════════ */
const fmt1 = (v) => (Number.isInteger(v) ? String(v) : v.toFixed(1));

export function battleDiagnosis(ds, picks) {
  if (!Array.isArray(picks) || picks.length === 0) return null;
  const byId = {};
  (ds.works || []).forEach((w) => (byId[w.id] = w));
  const refYear = parseInt(String((ds.meta && (ds.meta.week_start || ds.meta.edition_date)) || '2026').slice(0, 4), 10);
  const ys = picks.map((id) => (byId[id] ? byId[id].year : null)).filter((y) => typeof y === 'number');
  if (ys.length === 0) return null;
  const top1 = (ds.top1_ids || []).map((i) => byId[i]).filter((w) => w && typeof w.year === 'number');
  if (top1.length === 0) return null;
  const sum = (a) => a.reduce((x, y) => x + y, 0);
  const pickAvgRaw = sum(ys) / ys.length;
  const topAvgRaw = sum(top1.map((w) => w.year)) / top1.length;
  const pickAvgYear = Math.floor(pickAvgRaw * 10 + 0.5) / 10;
  const topAvgYear = Math.floor(topAvgRaw * 10 + 0.5) / 10;
  const pickAvgAge = Math.floor((refYear - pickAvgRaw) * 10 + 0.5) / 10;
  const topAvgAge = Math.floor((refYear - topAvgRaw) * 10 + 0.5) / 10;
  const diff = Math.floor((pickAvgRaw - topAvgRaw) * 10 + 0.5) / 10;
  const recent = ys.filter((y) => y >= 2020).length;
  const recentTop1 = top1.filter((w) => w.year >= 2020).length;
  const n = picks.length;
  const mine = `내가 고른 ${n}편 평균 ${fmt1(pickAvgYear)}년작(${fmt1(pickAvgAge)}년 전 · 2020년 이후 ${recent}/${n}편)`;
  const ai = `AI 1위 ${top1.length}편 평균 ${fmt1(topAvgYear)}년작(${fmt1(topAvgAge)}년 전 · 2020년 이후 ${recentTop1}/${top1.length}편)`;
  let text;
  if (diff > 0) text = `${mine} — ${ai}보다 ${fmt1(diff)}년 최신이에요.`;
  else if (diff < 0) text = `${mine} — ${ai}보다 ${fmt1(-diff)}년 더 오래된 작품이에요.`;
  else text = `${mine} — ${ai}와 같은 나이예요.`;
  const detail = `AI 일치율은 같은 쪽 선택 비율, 이 진단은 AI 구작 편향(1위 ${top1.length}편 평균 ${fmt1(topAvgAge)}년 전)에서 얼마나 벗어났는지 보여 줘요.`;
  return {n, nYear: ys.length, pickAvgYear, pickAvgAge, topAvgYear, topAvgAge, diff, recent, recentTop1, topN: top1.length, refYear, text, detail};
}

export function updateBattle(battle, judged, nowIso) {
  const b = sanitizeBattle(battle);
  b.sets += 1;
  b.rounds += judged.picks.length;
  b.matched += judged.matched;
  b.comparable += judged.comparable;
  b.avg = b.comparable ? Math.floor((b.matched * 100) / b.comparable + 0.5) : null;
  b.last = {
    picks: judged.picks.slice(),
    matched: judged.matched,
    comparable: judged.comparable,
    ties: judged.ties,
    rate: judged.rate,
    top: judged.top,
    at: nowIso || '',
  };
  return b;
}

export function toggleFavorite(battle, id) {
  const b = sanitizeBattle(battle);
  b.favorites = b.favorites.indexOf(id) >= 0 ? b.favorites.filter((x) => x !== id) : [...b.favorites, id];
  return b;
}

/* ══════════════════════════════════════════════════════════════════════════
   ② ⏱ 내 본전 타이머
   ══════════════════════════════════════════════════════════════════════════ */

export function defaultWatchlog(month) {
  return {v: 1, month: month || '', watched: {}, goal: DEFAULT_GOAL, history: []};
}

export function sanitizeWatchlog(obj) {
  const out = defaultWatchlog('');
  if (!obj || typeof obj !== 'object') return out;
  out.month = typeof obj.month === 'string' && /^\d{4}-\d{2}$/.test(obj.month) ? obj.month : '';
  if (obj.watched && typeof obj.watched === 'object' && !Array.isArray(obj.watched)) {
    Object.keys(obj.watched).forEach((k) => {
      if (typeof obj.watched[k] === 'string') out.watched[k] = obj.watched[k];
    });
  }
  out.goal = GOAL_OPTIONS.indexOf(obj.goal) >= 0 ? obj.goal : DEFAULT_GOAL;
  out.history = Array.isArray(obj.history)
    ? obj.history
        .filter((h) => h && typeof h === 'object' && typeof h.month === 'string')
        .map((h) => ({
          month: h.month,
          count: typeof h.count === 'number' ? Math.max(0, Math.floor(h.count)) : 0,
          goal: GOAL_OPTIONS.indexOf(h.goal) >= 0 ? h.goal : DEFAULT_GOAL,
        }))
        .slice(-12)
    : [];
  return out;
}

/* 달이 바뀌면 새 달 기록 시작 — 이전 달은 요약 히스토리로 보관 */
export function rollWatchlog(log, monthKey) {
  const out = sanitizeWatchlog(log);
  if (!monthKey) return out;
  if (!out.month) {
    out.month = monthKey;
    return out;
  }
  if (out.month === monthKey) return out;
  out.history = [...out.history, {month: out.month, count: Object.keys(out.watched).length, goal: out.goal}].slice(-12);
  out.month = monthKey;
  out.watched = {};
  return out;
}

export function loadWatchlog(monthKey) {
  return rollWatchlog(readJson(WATCHLOG_KEY), monthKey);
}
export function saveWatchlog(log) {
  writeJson(WATCHLOG_KEY, log);
  return log;
}

export function toggleWatched(log, id, dateIso) {
  const out = sanitizeWatchlog(log);
  const watched = {...out.watched};
  if (watched[id]) delete watched[id];
  else watched[id] = dateIso || '';
  return {...out, watched};
}
export function setGoal(log, goal) {
  const out = sanitizeWatchlog(log);
  out.goal = GOAL_OPTIONS.indexOf(goal) >= 0 ? goal : DEFAULT_GOAL;
  return out;
}

export function roundHalf(n) {
  return Math.floor(n + 0.5);
}

/* 이달 본전 계산 — 월 구독료 합 ÷ 이번 달 「봤어요」 편수 */
export function breakevenModel(ds, pricing, sel, log) {
  const s = selOf(ds, sel);
  const names = {};
  ds.providers.forEach((p) => (names[p.key] = p.name));
  const byId = {};
  ds.works.forEach((w) => (byId[w.id] = w));
  const items = s.map((k) => ({
    key: k,
    name: names[k] || k,
    plan: pricing.otts[k] ? pricing.otts[k].plan : '',
    fee: pricing.otts[k] ? Number(pricing.otts[k].price) : 0,
  }));
  const fee = items.reduce((a, it) => a + it.fee, 0);
  const ids = Object.keys(log.watched || {}).filter((id) => byId[id]);
  const count = ids.length;
  const unit = count > 0 ? roundHalf(fee / count) : null;
  const goal = log.goal || DEFAULT_GOAL;
  const remain = Math.max(0, goal - count);
  const pct = Math.min(100, roundHalf((count / goal) * 100));
  const goalText = remain > 0 ? `이달 목표 ${goal}편 중 ${count}편 · ${remain}편만 더!` : `이달 목표 ${goal}편 달성!`;
  const ottRows = items.map((it) => {
    const n = ids.filter((id) => (byId[id].ott_keys || []).indexOf(it.key) >= 0).length;
    const u = n > 0 ? roundHalf(it.fee / n) : null;
    return {
      key: it.key,
      name: it.name,
      fee: it.fee,
      count: n,
      unit: u,
      text: u === null ? `${it.name} ₩${String(it.fee).replace(/\B(?=(\d{3})+(?!\d))/g, ',')}/${n}편` : `${it.name} ₩${String(it.fee).replace(/\B(?=(\d{3})+(?!\d))/g, ',')}/${n}편 = ₩${String(u).replace(/\B(?=(\d{3})+(?!\d))/g, ',')}`,
      pct: Math.min(100, roundHalf((n / goal) * 100)),
    };
  });
  return {sel: s, items, monthly: fee, count, unit, goal, remain, pct, goalText, ottRows, watchedIds: ids};
}

/* 본전 타이머 목록 — 내 OTT 작품(없으면 전체 44편) · 찜 우선 → 이달 봤어요 → 기본 순서 */
export function watchList(ds, sel, log, favorites) {
  const s = selOf(ds, sel);
  const fav = Array.isArray(favorites) ? favorites : [];
  let pool = ds.works.filter((w) => (w.ott_keys || []).some((k) => s.indexOf(k) >= 0));
  if (!pool.length) pool = ds.works.slice();
  const idx = new Map(ds.works.map((w, i) => [w.id, i]));
  const rank = (w) => {
    const fi = fav.indexOf(w.id);
    if (fi >= 0) return [0, fi];
    if (log.watched && log.watched[w.id]) return [1, idx.get(w.id)];
    return [2, idx.get(w.id)];
  };
  return pool.slice().sort((a, b) => {
    const ra = rank(a);
    const rb = rank(b);
    return ra[0] - rb[0] || ra[1] - rb[1];
  });
}

/* ══════════════════════════════════════════════════════════════════════════
   ③ 💰 누적 절약 · 주간 리포트
   ══════════════════════════════════════════════════════════════════════════ */

export function defaultSavings() {
  return {v: 1, canceled: [], quizStreak: {lastWeek: null, count: 0}, weeklyPicks: {}};
}

export function sanitizeSavings(obj) {
  const out = defaultSavings();
  if (!obj || typeof obj !== 'object') return out;
  out.canceled = Array.isArray(obj.canceled)
    ? obj.canceled
        .filter((c) => c && typeof c === 'object' && typeof c.ott === 'string')
        .map((c) => ({
          ott: c.ott,
          monthly: typeof c.monthly === 'number' && isFinite(c.monthly) ? Math.max(0, Math.floor(c.monthly)) : 0,
          at: typeof c.at === 'string' ? c.at : '',
        }))
    : [];
  const qs = obj.quizStreak;
  if (qs && typeof qs === 'object') {
    out.quizStreak = {
      lastWeek: typeof qs.lastWeek === 'string' ? qs.lastWeek : null,
      count: typeof qs.count === 'number' && isFinite(qs.count) ? Math.max(0, Math.floor(qs.count)) : 0,
    };
  }
  if (obj.weeklyPicks && typeof obj.weeklyPicks === 'object' && !Array.isArray(obj.weeklyPicks)) {
    Object.keys(obj.weeklyPicks)
      .sort()
      .slice(-8)
      .forEach((k) => {
        if (Array.isArray(obj.weeklyPicks[k])) out.weeklyPicks[k] = obj.weeklyPicks[k].filter((x) => typeof x === 'string');
      });
  }
  return out;
}
export function loadSavings() {
  return sanitizeSavings(readJson(SAVINGS_KEY));
}
export function saveSavings(s) {
  writeJson(SAVINGS_KEY, s);
  return s;
}

export function cancelYearly(canceled) {
  return (canceled || []).reduce((a, c) => a + (Number(c.monthly) || 0) * 12, 0);
}

/* 해지 확정 1탭 — 이미 기록된 OTT 면 취소(되돌리기) */
export function toggleCanceled(savings, ott, monthly, nowIso) {
  const s = sanitizeSavings(savings);
  const has = s.canceled.some((c) => c.ott === ott);
  if (has) s.canceled = s.canceled.filter((c) => c.ott !== ott);
  else s.canceled = [...s.canceled, {ott, monthly: Math.max(0, Math.floor(Number(monthly) || 0)), at: nowIso || ''}];
  return s;
}

/* 'YYYY-MM-DD' − 7일 */
export function prevWeekStart(weekStart) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(weekStart || ''));
  if (!m) return '';
  const t = Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3])) - 7 * 86400000;
  return new Date(t).toISOString().slice(0, 10);
}

/* 이번 주 퀴즈를 다 풀면(답 보기 3/3) 연속 주차 +1 — 지난주에 이어서면 +1, 끊기면 1부터 */
export function markQuizDone(savings, weekStart) {
  const s = sanitizeSavings(savings);
  if (!weekStart) return s;
  const q = s.quizStreak;
  if (q.lastWeek === weekStart) return s;
  const cont = q.lastWeek && prevWeekStart(weekStart) === q.lastWeek && q.count > 0;
  s.quizStreak = {lastWeek: weekStart, count: cont ? q.count + 1 : 1};
  return s;
}

export function markQuizDoneInStorage(weekStart) {
  const next = markQuizDone(loadSavings(), weekStart);
  saveSavings(next);
  return next;
}

/* 이번 주 내 기록(찜·시청) 스냅샷 — 최근 8주만 보관 */
export function syncWeeklyPicks(savings, weekStart, ids) {
  const s = sanitizeSavings(savings);
  if (!weekStart) return s;
  s.weeklyPicks = {...s.weeklyPicks, [weekStart]: (ids || []).slice().sort()};
  const keys = Object.keys(s.weeklyPicks).sort();
  if (keys.length > 8) {
    keys.slice(0, keys.length - 8).forEach((k) => delete s.weeklyPicks[k]);
  }
  return s;
}

export function unionIds(...lists) {
  const seen = {};
  const out = [];
  lists.forEach((l) => {
    (Array.isArray(l) ? l : []).forEach((x) => {
      if (typeof x === 'string' && !seen[x]) {
        seen[x] = true;
        out.push(x);
      }
    });
  });
  return out;
}

/* WoW 후보 — receipt.py wow_items 와 같은 규칙(previous_rank 가 있고 플랫폼명이 아닌 실제 작품) */
export function wowItems(ds) {
  const PLATFORM = ['넷플릭스', '티빙', '디즈니+', '쿠팡플레이', '웨이브', '왓챠', '라프텔', '유튜브'];
  const byId = {};
  ds.works.forEach((w) => (byId[w.id] = w));
  const items = [];
  ds.categories.forEach((c, ci) => {
    (c.top || []).forEach((t, ti) => {
      if (t.previous_rank == null) return;
      const w = byId[t.work];
      if (!w) return;
      if (PLATFORM.indexOf(String(w.title || '').trim()) >= 0) return;
      items.push({id: w.id, title: w.title, cat: c.label, prev: Number(t.previous_rank), rank: Number(t.rank), delta: Number(t.previous_rank) - Number(t.rank), url: w.genrank_url || c.genrank_url, ci, ti});
    });
  });
  return items;
}

/* 주간 내 기록 리포트 — 내 찜·시청작 중 이번 주 WoW 변동이 있는 작품 */
export function weeklyReport(ds, ids, weekLabel, refreshLabel) {
  const mine = new Set(ids || []);
  const all = wowItems(ds);
  const tracked = all.filter((x) => mine.has(x.id));
  const changed = tracked.filter((x) => x.delta !== 0);
  changed.sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta) || a.rank - b.rank || a.ci - b.ci || a.ti - b.ti);
  const list = changed.map((x) => ({...x, dir: x.delta > 0 ? 'up' : 'down'}));
  const count = list.length;
  const text = count > 0 ? `내 찜/시청작 중 ${count}편이 순위 변동!` : `이번 주 찜한 작품 변동 0편 · ${refreshLabel || '매주 월요일 06:00 자동 비교'}`;
  return {mineCount: mine.size, tracked: tracked.length, count, text, list, weekLabel: weekLabel || ''};
}

export function streakView(savings, weekStart) {
  const q = sanitizeSavings(savings).quizStreak;
  const doneThisWeek = !!weekStart && q.lastWeek === weekStart && q.count > 0;
  const alive = !!q.lastWeek && (q.lastWeek === weekStart || prevWeekStart(weekStart) === q.lastWeek);
  return {doneThisWeek, count: alive ? q.count : 0, alive};
}
