// v11 — verify_receipt.py 가 호출하는 Node 교차검산 러너.
// data/dataset.json 과 web/src/ott_pricing.json 을 읽어 web/src/receipt.js 로
// 모든 선택 상태(7곳 2^7 = 128 + none + empty)를 계산하고 JSON 으로 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {computeReceipt} from '../web/src/receipt.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const ds = JSON.parse(fs.readFileSync(path.join(root, 'data/dataset.json'), 'utf8'));
const pricing = JSON.parse(fs.readFileSync(path.join(root, 'web/src/ott_pricing.json'), 'utf8'));
const keys = ds.otts.map((o) => o.key);

const states = [{otts: [], none: false}, {otts: [], none: true}];
for (let mask = 1; mask < 1 << keys.length; mask++) {
  states.push({otts: keys.filter((_, i) => mask & (1 << i)), none: false});
}

const out = states.map((st) => ({state: st, model: computeReceipt(ds, pricing, st)}));
process.stdout.write(JSON.stringify(out));
