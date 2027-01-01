// v17 — verify_court.py 가 호출하는 Node 교차검산 러너.
// web/src/court.js (타임머신·피고석·판결문 공유 URL) 와 web/src/schedule.js (7일 편성표) 를
// 실제 데이터로 계산해 JSON 으로 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {
  timeMachine, judgeText, avgLine, defendants, defendantFact, defendantMeta,
  verdictQuery, parseShare, shareUrl, verdictLine, caseNo, VERDICTS, TM_MIN, TM_MAX,
} from '../web/src/court.js';
import {buildSchedule} from '../web/src/schedule.js';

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

process.stdout.write(JSON.stringify({tm, judges, avg, defs, defFacts, share, sched, lines, bad, caseNo: caseNo(ds), verdicts: VERDICTS, keys}));
