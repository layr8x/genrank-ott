// v12 — verify_viral.py 가 호출하는 Node 교차검산 러너.
// data/dataset.json 을 읽어 web/src/viral.js computeViral(ds) 를 JSON 으로 출력한다.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {computeViral} from '../web/src/viral.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '..');
const ds = JSON.parse(fs.readFileSync(path.join(root, 'data/dataset.json'), 'utf8'));
process.stdout.write(JSON.stringify(computeViral(ds)));
