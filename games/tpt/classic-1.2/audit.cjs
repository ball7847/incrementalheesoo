const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const pin = require('../../../sources/prestige-tree-classic.json');
const cache = process.env.MINING_SOURCE_DIR || path.resolve(__dirname, '../../../../work');
const context = vm.createContext({ setInterval: () => {}, document: {}, window: {} });
const primary = pin.files.find(row => row.path === 'js/layers.js');
let layersSource;
for (const file of ['break_eternity', 'layers', 'game']) {
  const location = `js/${file}.js`;
  const expected = pin.files.find(row => row.path === location);
  const data = fs.readFileSync(path.join(cache, `tpt-classic-deployed-js_${file}.js`));
  assert.equal(crypto.createHash('sha256').update(data).digest('hex'), expected.deployed.sha256);
  vm.runInContext(data.toString(), context, { filename: location, timeout: 5000 });
  if (file === 'layers') layersSource = data.toString().split('\n');
}

const run = script => vm.runInContext(script, context, { timeout: 5000 });
assert.equal(run('VERSION.num'), 1.2);
run(`player = getStartPlayer();
  tmp.layerAmt = { p: new Decimal(250) }; tmp.layerReqs = { p: LAYER_DATA.p.getReq() };
  tmp.gainExp = { p: new Decimal(1) }; tmp.gainMults = { p: new Decimal(1) };
  tmp.resetGain = { p: getResetGain('p') }`);
assert.equal(run("getResetGain('p').toString()"), '5');
assert.equal(run("getNextAt('p').toString()"), '360');
run(`tmp.layerAmt.p = new Decimal(9); tmp.resetGain.p = getResetGain('p');`);
assert.equal(run("getResetGain('p').toString()"), '0');
assert.equal(run("getNextAt('p').toString()"), '10');

const versionId = 'classic-1.2';
const records = [];
const candidates = [];
function record(kind, code, name, locator, data, links = []) {
  const id = `tpt/classic/${code}`;
  const line = layersSource.findIndex(source => source.includes(locator)) + 1;
  assert.ok(line > 0, locator);
  records.push({
    id, game_id: 'tpt', version_id: versionId, kind, name: { original: name },
    status: 'VERIFIED', basis: 'deployed_code', observed_on: pin.observed_on,
    evidence: [{ commit: pin.commit, path: primary.path, url: primary.deployed.url,
      sha256: primary.deployed.sha256, locator: `L${line} ${locator}`, method: 'source_review' }],
    data, links,
  });
  candidates.push({ id, name, kind, detail: 'partial' });
}
const rows = run(`Object.entries(LAYER_DATA).map(([k, v])=>[
  k, v.res, v.row, v.type, v.branches, v.exp.toString(), v.base?.toString() ?? null
])`);
const known = new Set(rows.map(row => row[0]));
for (const [key, name, row, type, branches, exponent, base] of rows) {
  assert.ok(branches.every(branch => known.has(Array.isArray(branch) ? branch[0] : branch)));
  record('prestige', `layer/${key}`, name, `\t${key}: {`,
    { row, gain_type: type, exponent, base, visual_branches: branches });
}
for (const [fn, output, expression, order] of [
  ['getResetGain', 'prestige reward', 'Normal: floor(((amount/req)^exp · multiplier)^gainExp) with gain cap; static log and exponent before scaling and owned-level subtraction.',
    'Check zero multiplier or exponent; Normal checks req and caps before floor; static applies paired thresholds before floor and subtraction.'],
  ['getNextAt', 'next input threshold', 'Normal: max(req,req·(inverseSoftcap(gain+1)^(1/gainExp)/multiplier)^(1/exp)); static inverse scale input followed by exponential cost.',
    'Static reverses late and early scaling then exponentiates; Normal inverts cap and reverses effect order before applying rounding.'],
]) {
  record('formula', `formula/${fn}`, fn, `function ${fn}(`, {
    expression, original_symbol: fn, order, output,
    inputs: ['layer', 'layer amount and requirement', 'effect multiplier and exponent', 'layer data'],
    domain: 'Classic normal/static supported branches; test case only samples normal early Prestige',
    number_engine: 'break_eternity.js (Classic 배포 사본)',
    verification: { command: 'node games/tpt/classic-1.2/audit.cjs', cases: 'Prestige 250→5 next 360; 9→0 next 10' },
  });
}
const inventory = { game_id: 'tpt', version_id: versionId, identified_count: candidates.length,
  coverage_complete: false, total_content: null, candidates };
for (const [file, data] of [['inventory.json', inventory], ['records.json', records]]) {
  const rendered = JSON.stringify(data, null, 2) + '\n';
  const target = path.join(__dirname, file);
  if (process.argv.includes('--write')) fs.writeFileSync(target, rendered);
  else assert.equal(fs.readFileSync(target, 'utf8'), rendered);
}
console.log(`Classic 1.2: ${rows.length} layers, 2 formulas, 4 numeric assertions`);
