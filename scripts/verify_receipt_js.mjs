// v13 — verify_receipt.py 가 호출하는 Node 교차검산 러너.
// data/dataset.json 과 web/src/ott_pricing.json 을 읽어 web/src/receipt.js 로
// 모든 선택 상태(7곳 2^7 = 128 + none + empty)와, 선택 안에서 가능한 모든 해지 조합(비어 있지 않은 부분집합)의
// 해지 시뮬레이션(computeCancelSim)을 계산하고 JSON 으로 출력한다.
// v13.2 — 상태마다 my_wow·snapshot·save_first 를 함께 싣고, 129×129 저장 스냅샷 비교(compareSnapshot) 행렬도 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {computeReceipt, computeCancelSim, compareSnapshot} from '../web/src/receipt.js';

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
      sims.push({cancel, sim: computeCancelSim(ds, pricing, st, cancel)});
    }
  }
  return {state: st, model, sims};
});
const cmps = out.map((prev) => out.map((cur) => compareSnapshot(prev.model.snapshot, cur.model)));
process.stdout.write(JSON.stringify({states: out, cmps}));
