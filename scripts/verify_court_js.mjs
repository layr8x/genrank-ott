// v17 — verify_court.py 가 호출하는 Node 교차검산 러너.
// web/src/court.js (타임머신·피고석·판결문 공유 URL) 와 web/src/schedule.js (7일 편성표) 를
// 실제 데이터로 계산해 JSON 으로 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {
  timeMachine, judgeText, avgLine, defendants, defendantFact, defendantMeta,
  verdictQuery, parseShare, shareUrl, verdictLine, caseNo, VERDICTS, TM_MIN, TM_MAX,
  gameSeed, gamePlan, parseTmSeed, scoreCard, modeInfo, TM_ROUNDS,
} from '../web/src/court.js';
import {buildSchedule, channelRule} from '../web/src/schedule.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const ds = JSON.parse(fs.readFileSync(path.join(root, 'data/dataset.json'), 'utf8'));
const keys = ds.otts.map((o) => o.key);

const tm = timeMachine(ds);
const judges = [];
for (let i = 0; i < tm.items.length; i++) {
  for (let g = TM_MIN; g <= TM_MAX; g++) judges.push({i, guess: g, text: judgeText(tm.items[i], g)});
}
const avg = avgLine(tm);
const defs = defendants(ds);
const defFacts = defs.list.map((d) => ({key: d.key, fact: defendantFact(d), meta: defendantMeta(d)}));

// 129 상태 = 7개 OTT 부분집합 2^7(빈 집합 포함) + 구독 없음
const states = [];
for (let mask = 0; mask < 1 << keys.length; mask++) {
  const sel = keys.filter((_, i) => mask & (1 << i));
  states.push({name: 'm' + mask, sel, none: false});
}
states.push({name: 'none', sel: [], none: true});

const share = {};
const sched = {};
const lines = {};
for (const st of states) {
  for (const v of [null, 'guilty', 'innocent']) {
    const q = verdictQuery(st.sel, st.none, v);
    share[st.name + '|' + (v || '-')] = {q, parse: parseShare(q, keys), url: shareUrl('https://layr8t.github.io', '/genrank-ott/', st.sel, st.none, v)};
  }
  sched[st.name] = buildSchedule(ds, st.sel, st.none);
  lines[st.name] = {guilty: verdictLine(ds, 'guilty', st.sel, st.none), innocent: verdictLine(ds, 'innocent', st.sel, st.none)};
}
// 잘못된 값 방어
const bad = {a: parseShare('v=hack&ott=foo,netflix,netflix', keys), b: parseShare('', keys), c: parseShare('?ott=none&v=innocent', keys)};

// v18.0 — 3라운드 미니게임(시드→3편) · 연도 감각 성적표 · 판결 모드 문장
const defSeed = gameSeed(ds);
const seedList = [defSeed, 0, 1, 7, 42, 123456789, 4294967295];
for (let x = 100; x < 140; x++) seedList.push(x);
const plans = {};
seedList.forEach((sd) => (plans[String(sd)] = gamePlan(tm, sd)));
const guessSets = [[2021, 2021, 2021], [1994, 2021, 2010], [2000, 2000, 2000], [2013, 2014, 2014], [2026, 2026, 2026], [1990, 1990, 1990], [1994, 1989, 2022], [2021, 2018, 2006]];
const scores = [];
[defSeed, 0, 7].forEach((sd) => {
  const pl = gamePlan(tm, sd);
  guessSets.forEach((gs) => {
    const rounds = pl.map((ix, i) => ({index: ix, guess: gs[i]}));
    scores.push({seed: sd, plan: pl, guesses: gs, score: scoreCard(tm, rounds)});
  });
});
const modeCases = [
  ['guilty', 12500, 84000, 3, 9], ['guilty', 5500, 0, 4, 9], ['innocent', 12500, 84000, 3, 9], ['innocent', 0, 0, 0, 9], ['none', 12500, 0, 3, 9],
];
const modes = modeCases.map((c) => ({args: c, info: modeInfo(c[0], c[1], c[2], c[3], c[4])}));
const seedParses = ['', '?tmseed=123', 'tmseed=0', '?ott=netflix&tmseed=4294967295', '?tmseed=-1', '?tmseed=4294967296', '?tmseed=abc', '?tmseed=', '?tmseed=0012'].map((q) => ({q, v: parseTmSeed(q)}));
const rules = {};
[['m128', ['netflix']], ['m0', []], ['demo', ['tving', 'disneyplus']], ['none', []], ['m127', keys]].forEach(([nm, sel], i) => {
  rules[nm + '_' + i] = channelRule(ds, buildSchedule(ds, sel, nm === 'none'));
});

process.stdout.write(JSON.stringify({tm, judges, avg, defs, defFacts, share, sched, lines, bad, caseNo: caseNo(ds), verdicts: VERDICTS, keys, game: {defSeed, plans, scores, seedParses, TM_ROUNDS}, modes, rules}));
