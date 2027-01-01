// v15 — verify_play.py 가 호출하는 Node 교차검산 러너.
// web/src/play.js 로 배틀(풀·시드·3판 짝·AI 우위·일치율·오늘의 1편·누적), 본전 타이머(단가·게이지·OTT별·목록 정렬),
// 누적 절약(합산·취소·주간 리포트·퀴즈 연속·월 경계)을 계산해 JSON 으로 출력한다. Python play.py 와 같은 값이어야 한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import * as P from '../web/src/play.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const ds = JSON.parse(fs.readFileSync(path.join(root, 'data/dataset.json'), 'utf8'));
const pricing = JSON.parse(fs.readFileSync(path.join(root, 'web/src/ott_pricing.json'), 'utf8'));
const keys = ds.otts.map((o) => o.key);
const WEEK = ds.meta.week_start || '';

const states = [{key: 'empty', otts: [], none: false}, {key: 'none', otts: [], none: true}];
for (let mask = 1; mask < 1 << keys.length; mask++) {
  states.push({key: keys.filter((_, i) => mask & (1 << i)).join(','), otts: keys.filter((_, i) => mask & (1 << i)), none: false});
}
const stateSel = (st) => (st.none ? [] : st.otts);

const out = {};

// 1) 시드·풀·3판 짝
out.plans = [];
for (const st of states) {
  const sel = stateSel(st);
  const init = P.initialSeed(ds, sel);
  const seeds = [0, 1, 7, init, (init + 1) >>> 0, (init + 2) >>> 0];
  out.plans.push({st: st.key, pool: P.battlePool(ds, sel), init, plans: seeds.map((s) => P.battlePlan(ds, sel, s))});
}

// 2) AI 우위 전수 쌍
out.ai = [];
for (let i = 0; i < ds.works.length; i++) {
  for (let j = i + 1; j < ds.works.length; j++) {
    out.ai.push(P.aiPick(ds.works[i], ds.works[j]));
  }
}

// 3) judgeBattle — 상태마다 시드 고정 1개, 8개 고르기 조합 전수
out.judge = [];
for (const st of states) {
  const sel = stateSel(st);
  const seed = P.initialSeed(ds, sel);
  const rounds = P.battlePlan(ds, sel, seed);
  const rows = [];
  for (let mask = 0; mask < 8; mask++) {
    const picks = [0, 1, 2].map((r) => rounds[r][(mask >> r) & 1]);
    rows.push(P.judgeBattle(ds, rounds, picks));
  }
  out.judge.push({st: st.key, rounds, rows});
}

// 3b) 누적 배틀 — demo 상태에서 8조합을 차례로 쌓는다
{
  const sel = ['tving', 'disneyplus'];
  let b = P.defaultBattle();
  const trace = [];
  for (let seedOff = 0; seedOff < 8; seedOff++) {
    const seed = (P.initialSeed(ds, sel) + seedOff) >>> 0;
    const rounds = P.battlePlan(ds, sel, seed);
    const picks = [rounds[0][seedOff & 1], rounds[1][(seedOff >> 1) & 1], rounds[2][(seedOff >> 2) & 1]];
    const j = P.judgeBattle(ds, rounds, picks);
    b = P.updateBattle(b, j, `2027-01-0${seedOff + 1}T00:00:00.000Z`);
    trace.push(b);
  }
  out.battleTrace = trace;
  out.battleSanitize = P.sanitizeBattle(JSON.parse(JSON.stringify({...b, junk: 1})));
}

// 4) favorites 토글
{
  let b = P.defaultBattle();
  b = P.toggleFavorite(b, 'squid-game');
  b = P.toggleFavorite(b, 'frieren');
  b = P.toggleFavorite(b, 'squid-game');
  b = P.toggleFavorite(b, 'squid-game');
  out.fav = b.favorites;
}

// 5) breakeven — 모든 상태 × 봤어요 조합
const WORKIDS = ds.works.map((w) => w.id);
out.breakeven = [];
for (const st of states) {
  const sel = stateSel(st);
  const variants = [
    {watched: {}, goal: 3},
    {watched: {[WORKIDS[0]]: '2027-01-01'}, goal: 3},
    {watched: {[WORKIDS[0]]: '2027-01-01', [WORKIDS[1]]: '2027-01-02', [WORKIDS[7]]: '2027-01-03'}, goal: 3},
    {watched: {[WORKIDS[0]]: '2027-01-01', [WORKIDS[1]]: '2027-01-02', [WORKIDS[7]]: '2027-01-03'}, goal: 5},
    {watched: {bad1: 'x', [WORKIDS[2]]: 'd', bad2: 'y'}, goal: 10},
  ];
  for (const v of variants) {
    const log = P.rollWatchlog({v: 1, month: '2027-01', watched: v.watched, goal: v.goal, history: []}, '2027-01');
    const m = P.breakevenModel(ds, pricing, sel, log);
    out.breakeven.push({st: st.key, goal: v.goal, n: Object.keys(v.watched).length, m: {monthly: m.monthly, count: m.count, unit: m.unit, goal: m.goal, remain: m.remain, pct: m.pct, goalText: m.goalText, ottRows: m.ottRows.map((r) => ({key: r.key, count: r.count, unit: r.unit, pct: r.pct, text: r.text})), watchedIds: m.watchedIds}});
  }
}

// 6) watch_list 정렬
out.watchlist = [];
for (const st of [{key: 'demo', otts: ['tving', 'disneyplus'], none: false}, {key: 'netflix', otts: ['netflix'], none: false}, {key: 'all', otts: [], none: false}, {key: 'none', otts: [], none: true}, {key: 'disneyplus', otts: ['disneyplus'], none: false}]) {
  const sel = stateSel(st);
  const log = P.rollWatchlog({v: 1, month: '2027-01', watched: {'the-glory': 'd', 'stranger': 'd', 'squid-game': 'd'}, goal: 3, history: []}, '2027-01');
  const favs = ['high-kick', 'stranger', 'hometown-cha-cha-cha'];
  out.watchlist.push({st: st.key, ids: P.watchList(ds, sel, log, favs).map((w) => w.id)});
}

// 7) 월 경계 rollWatchlog
{
  let log = P.defaultWatchlog('2026-11');
  log = P.toggleWatched(log, 'a', '2026-11-03');
  log = P.toggleWatched(log, 'b', '2026-11-04');
  log = P.setGoal(log, 5);
  const dec = P.rollWatchlog(log, '2026-12');
  const dec2 = P.toggleWatched(dec, 'c', '2026-12-01');
  const dec3 = P.toggleWatched(dec2, 'c', '2026-12-01');
  const jan = P.rollWatchlog(dec3, '2027-01');
  const same = P.rollWatchlog(jan, '2027-01');
  out.roll = {dec, dec2, dec3, jan, same};
  // 12개 넘는 히스토리 상한
  let h = P.defaultWatchlog('2020-01');
  for (let y = 2020; y < 2032; y++) {
    for (let m = 1; m <= 12; m++) {
      const mm = `${y}-${String(m).padStart(2, '0')}`;
      h = P.rollWatchlog(h, mm);
    }
  }
  out.rollHistLen = h.history.length;
  out.rollHistTail = h.history.slice(-2);
}

// 8) 절약·퀴즈 연속·주간 리포트
{
  let s = P.defaultSavings();
  s = P.toggleCanceled(s, 'disneyplus', 7000, '2027-01-01T10:00:00.000Z');
  s = P.toggleCanceled(s, 'tving', 5500, '2027-01-01T10:01:00.000Z');
  const total2 = P.cancelYearly(s.canceled);
  s = P.toggleCanceled(s, 'tving', 5500, '2027-01-01T10:02:00.000Z');
  const total1 = P.cancelYearly(s.canceled);
  out.cancel = {s, total2, total1};
  out.prevWeeks = ['2027-01-03', '2026-12-27', '2027-01-04', '2026-12-28', '2026-03-02', '2026-03-01', '2024-03-04', 'bad'].map((w) => P.prevWeekStart(w));
  // 연속: 6주 연속 → 끊김 → 다시 1
  let q = P.defaultSavings();
  const streak = [];
  for (const w of ['2026-11-22', '2026-11-29', '2026-12-06', '2026-12-13', '2026-12-20', '2026-12-27']) {
    q = P.markQuizDone(q, w);
    streak.push(q.quizStreak.count);
  }
  q = P.markQuizDone(q, '2026-12-27');
  streak.push(q.quizStreak.count);
  q = P.markQuizDone(q, '2027-01-10');
  streak.push(q.quizStreak.count);
  out.quiz = {streak, final: q.quizStreak};
  out.streakViews = [
    P.streakView({v: 1, quizStreak: {lastWeek: '2026-12-27', count: 4}}, '2026-12-27'),
    P.streakView({v: 1, quizStreak: {lastWeek: '2026-12-20', count: 3}}, '2026-12-27'),
    P.streakView({v: 1, quizStreak: {lastWeek: '2026-12-13', count: 2}}, '2026-12-27'),
    P.streakView({v: 1, quizStreak: {lastWeek: null, count: 0}}, '2026-12-27'),
  ];
  // 주간 리포트 — 여러 내 작품 집합
  const wow = P.wowItems(ds);
  const changedIds = wow.filter((x) => x.delta !== 0).map((x) => x.id);
  const cases = {
    none: [],
    oneChanged: [changedIds[0]],
    allChanged: changedIds,
    unchangedOnly: wow.filter((x) => x.delta === 0).slice(0, 3).map((x) => x.id),
    mix: [...changedIds.slice(0, 4), 'squid-game', 'the-glory', 'not-a-work'],
  };
  out.weekly = {};
  for (const k of Object.keys(cases)) out.weekly[k] = P.weeklyReport(ds, cases[k], ds.meta.week_label, '매주 월요일 06:00 자동 비교');
  out.wowMeta = {len: wow.length, changed: changedIds.length, ids: changedIds};
  out.union = P.unionIds(['a', 'b'], ['b', 'c'], null, ['d'], ['a']);
  let wp = P.defaultSavings();
  for (let i = 0; i < 10; i++) wp = P.syncWeeklyPicks(wp, `2026-${String(i + 1).padStart(2, '0')}-01`, ['z', 'a', `w${i}`]);
  out.weeklyPicksKeys = Object.keys(wp.weeklyPicks);
  out.weeklyPicksLast = wp.weeklyPicks['2026-10-01'];
}

// 9) KST 경계
out.kst = [0, 1767200000000, Date.UTC(2026, 11, 31, 14, 59, 59), Date.UTC(2026, 11, 31, 15, 0, 0), Date.UTC(2027, 11, 31, 14, 59, 59), Date.UTC(2027, 11, 31, 15, 0, 0)].map((ms) => P.kstStamp(ms));

// 10) localStorage 없는 환경(메모리 폴백) — write 후 read
P.writeJson(P.BATTLE_KEY, {v: 1, sets: 2});
P.writeRaw('gr-ott:test_raw', 'hello');
out.mem = {battle: P.readJson(P.BATTLE_KEY), raw: P.readRaw('gr-ott:test_raw'), bad: P.readJson(P.WATCHLOG_KEY)};

// 11) sanitize 방어
out.sanitize = {
  battle: P.sanitizeBattle({sets: 'x', rounds: -3, matched: 2.9, comparable: 4, avg: 49.6, favorites: ['a', 3, null], last: {picks: ['a', 2, 'b'], top: 'a', matched: 1.2, comparable: 2, ties: 0, rate: 50, at: 'x'}}),
  battleNull: P.sanitizeBattle(null),
  watchlog: P.sanitizeWatchlog({month: '2027-1', watched: {a: 'd', b: 3}, goal: 7, history: [{month: '2026-12', count: 2.7, goal: 3}, {nope: 1}]}),
  savings: P.sanitizeSavings({canceled: [{ott: 'tving', monthly: 5500.9, at: 'x'}, {monthly: 3}], quizStreak: {lastWeek: 5, count: -2}, weeklyPicks: {a: ['x', 1]}}),
};

process.stdout.write(JSON.stringify(out));
