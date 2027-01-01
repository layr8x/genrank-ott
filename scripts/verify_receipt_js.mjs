// v13 — verify_receipt.py 가 호출하는 Node 교차검산 러너.
// data/dataset.json 과 web/src/ott_pricing.json 을 읽어 web/src/receipt.js 로
// 모든 선택 상태(7곳 2^7 = 128 + none + empty)와, 선택 안에서 가능한 모든 해지 조합(비어 있지 않은 부분집합)의
// 해지 시뮬레이션(computeCancelSim)을 계산하고 JSON 으로 출력한다.
// v13.2 — 상태마다 my_wow·snapshot·save_first 를 함께 싣고, 129×129 저장 스냅샷 비교(compareSnapshot) 행렬도 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {computeReceipt, computeCancelSim, compareSnapshot, receiptText, icsContent, defaultCheckDate, cancelTargets, normalizeCheckDate, PUBLIC_SITE_URL} from '../web/src/receipt.js';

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
process.stdout.write(JSON.stringify({states: out, cmps, vics, vdates, vnorm}));
