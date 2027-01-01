// v13 — verify_receipt.py 가 호출하는 Node 교차검산 러너.
// data/dataset.json 과 web/src/ott_pricing.json 을 읽어 web/src/receipt.js 로
// 모든 선택 상태(7곳 2^7 = 128 + none + empty)와, 선택 안에서 가능한 모든 해지 조합(비어 있지 않은 부분집합)의
// 해지 시뮬레이션(computeCancelSim)을 계산하고 JSON 으로 출력한다.
// v13.2 — 상태마다 my_wow·snapshot·save_first 를 함께 싣고, 129×129 저장 스냅샷 비교(compareSnapshot) 행렬도 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {computeReceipt, computeCancelSim, compareSnapshot, receiptText, icsContent, defaultCheckDate, cancelTargets, normalizeCheckDate, PUBLIC_SITE_URL} from '../web/src/receipt.js';
import {ddayInfo, migrateCancelState, sanitizeCancelState, ottCancelState, cancelDone, setCancelCheck, setCancelDate, cancelSummary, kstToday, dayDiff} from '../web/src/receipt.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const ds = JSON.parse(fs.readFileSync(path.join(root, 'data/dataset.json'), 'utf8'));
const pricing = JSON.parse(fs.readFileSync(path.join(root, 'web/src/ott_pricing.json'), 'utf8'));
const keys = ds.otts.map((o) => o.key);

const states = [{otts: [], none: false}, {otts: [], none: true}];
for (let mask = 1; mask < 1 << keys.length; mask++) {
  states.push({otts: keys.filter((_, i) => mask & (1 << i)), none: false});
}

const out = states.map((st) => {
  const model = computeReceipt(ds, pricing, st);
  const sims = [];
  if (model.mode === 'selected') {
    const sel = model.otts;
    for (let m = 1; m < 1 << sel.length; m++) {
      const cancel = sel.filter((_, i) => m & (1 << i));
      const sim = computeCancelSim(ds, pricing, st, cancel);
      sims.push({cancel, sim, text: sim ? receiptText(model, sim, {origin: PUBLIC_SITE_URL}) : '', targets: cancelTargets(model, sim)});
    }
  }
  return {state: st, model, sims, text: receiptText(model, null, {origin: PUBLIC_SITE_URL}), targets: cancelTargets(model, null)};
});
const cmps = out.map((prev) => out.map((cur) => compareSnapshot(prev.model.snapshot, cur.model)));
/* v13.4 — .ics · 기본 점검일 교차검산 (고정 now·date 로 결정적) */
const FIXED_NOW = '2027-01-01T07:17:00Z';
const FIXED_DATE = '2027-01-04';
const icsOf = (keys, cancel) => {
  const st = keys === null ? {otts: [], none: true} : {otts: keys, none: false};
  const model = computeReceipt(ds, pricing, st);
  const sim = cancel ? computeCancelSim(ds, pricing, st, cancel) : null;
  return {text: icsContent(model, sim, {date: FIXED_DATE, now: FIXED_NOW}), def: icsContent(model, sim, {now: FIXED_NOW})};
};
const vics = {
  demo: icsOf(['tving', 'disneyplus'], null),
  demoSim: icsOf(['tving', 'disneyplus'], ['disneyplus']),
  netflix: icsOf(['netflix'], null),
  all7: icsOf(ds.otts.map((o) => o.key), null),
  none: icsOf(null, null),
};
const vdates = ['2027-01-01T07:17:00Z', '2027-01-03T14:59:00Z', '2027-01-03T15:00:00Z', '2027-01-04T00:00:00Z', '2027-01-10T15:00:00Z', '2026-12-31T15:30:00Z'].map((t) => ({t, d: defaultCheckDate(t)}));
const vnorm = ['2027-01-04', '2027-02-30', '2027-1-4', '', 'abc', '2027-12-31', '2028-02-29'].map((x) => ({x, n: normalizeCheckDate(x)}));
/* v14 — D-day · 이전 마이그레이션 · OTT별 체크리스트/점검일 상태기계 교차검산 (고정 now·date) */
const V_DDAY = [
  ['2027-01-04', '2027-01-01T07:17:00Z'],
  ['2027-01-04', '2027-01-03T14:59:00Z'],
  ['2027-01-04', '2027-01-03T15:00:00Z'],
  ['2027-01-04', '2027-01-04T15:30:00Z'],
  ['2026-12-31', '2027-01-01T07:00:00Z'],
  ['2028-02-29', '2028-02-27T15:00:00Z'],
  ['2027-12-31', '2027-01-01T00:00:00Z'],
  ['2027-02-30', '2027-01-01T00:00:00Z'],
  ['', '2027-01-01T00:00:00Z'],
  ['2027-01-01', '2027-01-01T00:00:00Z'],
];
const vdday = V_DDAY.map(([d, now]) => ({d, now, out: ddayInfo(d, now), today: kstToday(now)}));
const vdiff = [['2027-01-01', '2027-01-04'], ['2027-01-04', '2027-01-01'], ['2027-01-01', '2027-01-01'], ['2027-02-30', '2027-01-01'], ['2026-12-31', '2027-01-01']].map(([a, b]) => ({a, b, out: dayDiff(a, b)}));

const MIG = [
  [null, '{"watch":true,"billing":true}', ['disneyplus']],
  [null, '{"watch":true,"billing":true}', ['netflix', 'tving']],
  [null, '{"contract":false}', ['tving']],
  ['not json', '{"profile":true}', ['tving']],
  ['{"version":2,"otts":{"tving":{"checks":{"watch":true},"date":"2027-02-01"}}}', '{"watch":true}', ['tving']],
  ['{"version":1,"otts":{"tving":{"checks":{"watch":true}}}}', '{"profile":true}', ['tving']],
  [null, null, ['tving']],
  [null, '{"watch":true}', []],
  ['{"version":2,"otts":{"BAD":{"checks":{"watch":true}},"tving":{"checks":{"nope":true,"watch":true},"date":"2027-02-30"},"wavve":{"checks":{},"date":""},"watcha":{"checks":{"billing":true},"date":"2027-03-08"}}}', null, ['tving']],
  ['[]', null, ['tving']],
];
const vmig = MIG.map(([v2, v1, targets]) => ({v2, v1, targets, out: migrateCancelState(v2, v1, targets)}));
const vsan = ['{"version":2,"otts":{"tving":{"checks":{"watch":true,"bogus":true},"date":"2027-02-30"}}}', '{"version":2,"otts":[]}', '{"version":2}', '{"version":3,"otts":{}}', 'nope'].map((x) => ({x, out: sanitizeCancelState((() => { try { return JSON.parse(x); } catch (e) { return undefined; } })())}));

let st = migrateCancelState(null, null, ['netflix', 'tving']).state;
const vop = [];
const snap = (label) => vop.push({label, state: st, done_n: cancelDone(st, 'netflix'), done_t: cancelDone(st, 'tving'), cur_n: ottCancelState(st, 'netflix'), cur_t: ottCancelState(st, 'tving'), sum: cancelSummary(st, ['netflix', 'tving'], '2027-01-01T07:17:00Z')});
vop.push({label: 'init', state: st, done_n: cancelDone(st, 'netflix'), done_t: cancelDone(st, 'tving'), cur_n: ottCancelState(st, 'netflix'), cur_t: ottCancelState(st, 'tving'), sum: cancelSummary(st, ['netflix', 'tving'], '2027-01-01T07:17:00Z')});
st = setCancelCheck(st, 'tving', 'watch', true);
st = setCancelCheck(st, 'tving', 'billing', true);
snap('tving2');
st = setCancelCheck(st, 'tving', 'watch', false);
snap('tving1');
st = setCancelDate(st, 'tving', '2027-01-05');
snap('tvingdate');
st = setCancelDate(st, 'tving', '2027-02-30');
snap('baddate');
st = setCancelCheck(st, 'netflix', 'profile', true);
snap('netflix1');
st = setCancelCheck(st, 'netflix', 'profile', false);
snap('netflix0');
st = setCancelCheck(st, 'bogusott', 'watch', true);
snap('badott');
st = setCancelCheck(st, 'tving', 'nope', true);
snap('badid');
st = setCancelCheck(st, 'tving', 'billing', false);
snap('tving0date');
const vsum = [
  {state: {version: 2, otts: {}}, targets: ['disneyplus'], now: '2027-01-01T07:17:00Z'},
  {state: {version: 2, otts: {disneyplus: {checks: {watch: true, billing: true}, date: ''}}}, targets: ['disneyplus'], now: '2027-01-01T07:17:00Z'},
  {state: {version: 2, otts: {netflix: {checks: {watch: true}, date: '2027-01-05'}}}, targets: ['netflix', 'tving'], now: '2027-01-01T07:17:00Z'},
  {state: {version: 2, otts: {tving: {checks: {}, date: '2027-01-04'}}}, targets: ['netflix', 'tving'], now: '2027-01-04T15:00:00Z'},
  {state: {version: 2, otts: {}}, targets: [], now: '2027-01-01T07:17:00Z'},
].map((x) => ({...x, out: cancelSummary(x.state, x.targets, x.now)}));
process.stdout.write(JSON.stringify({states: out, cmps, vics, vdates, vnorm, vdday, vdiff, vmig, vsan, vop, vsum}));
