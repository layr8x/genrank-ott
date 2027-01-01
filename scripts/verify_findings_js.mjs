// v16 — verify_findings.py 가 호출하는 Node 교차검산 러너.
// web/src/findings.js computeFindings 와 web/src/play.js battleDiagnosis 를 실제 데이터로 계산해 JSON 으로 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {computeFindings} from '../web/src/findings.js';
import {battleDiagnosis, battlePlan, initialSeed} from '../web/src/play.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const ds = JSON.parse(fs.readFileSync(path.join(root, 'data/dataset.json'), 'utf8'));
const pricing = JSON.parse(fs.readFileSync(path.join(root, 'web/src/ott_pricing.json'), 'utf8'));

const findings = computeFindings(ds, pricing);

// battleDiagnosis — 여러 선택 상태의 첫 판 조합 + 동점·연도 없음 합성 데이터
const keys = ds.otts.map((o) => o.key);
const diag = [];
for (let mask = 0; mask < 1 << keys.length; mask++) {
  const sel = keys.filter((_, i) => mask & (1 << i));
  if (!sel.length) continue;
  const seed = initialSeed(ds, sel);
  const rounds = battlePlan(ds, sel, seed);
  const picks = [rounds[0][0], rounds[1][1], rounds[2][0]];
  diag.push({sel, seed, picks, d: battleDiagnosis(ds, picks)});
}
const tieDs = {works: [], top1_ids: [], meta: {week_start: '2026-12-27'}};
diag.push({sel: [], seed: 0, picks: [], d: battleDiagnosis(ds, [])});
diag.push({sel: [], seed: 0, picks: ['hometown-cha-cha-cha', 'friends', 'pinggyego'], d: battleDiagnosis(ds, ['hometown-cha-cha-cha', 'friends', 'pinggyego'])});
diag.push({sel: [], seed: 0, picks: ['fma-brotherhood', 'unnamed-work', 'homety'], d: battleDiagnosis(ds, ['fma-brotherhood', 'unnamed-work', 'homety'])});
diag.push({sel: [], seed: 0, picks: ['a', 'b'], d: battleDiagnosis(tieDs, ['a', 'b'])});

process.stdout.write(JSON.stringify({findings, diag}));
