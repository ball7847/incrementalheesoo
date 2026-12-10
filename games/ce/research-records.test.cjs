const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const { boot } = require('./runtime.cjs');

const records = JSON.parse(fs.readFileSync(path.join(__dirname, 'records.json'), 'utf8'));
const research = records.filter(record => record.kind === 'research');

test('CE research registry is complete for the eight indexed research entries', () => {
  assert.equal(research.length, 8, 'expected eight research records');
  assert.deepEqual(research.map(r => r.data.index).sort((a, b) => a - b), [0, 1, 2, 3, 4, 5, 6, 7]);
  for (const record of research) {
    assert.equal(record.id, `ce/research/${record.data.index}`);
    assert.equal(record.version_id, '1.1.37-web');
    assert.ok(record.evidence.some(e => e.path === 'scripts/progress/reboot.js'));
    for (const key of ['rp_cost_levels_0_to_2', 'money_cost_levels_0_to_2']) {
      assert.equal(record.data[key].length, 3, `${record.id} ${key}`);
      assert.ok(record.data[key].every(value => typeof value === 'string'));
    }
  }
});

test('CE research saved cost samples reproduce original deployed runtime (8 × 2 × 3)', () => {
  const { run } = boot();
  for (const record of research) {
    for (const [type, key] of [[0, 'rp_cost_levels_0_to_2'], [1, 'money_cost_levels_0_to_2']]) {
      for (let level = 0; level < 3; level++) {
        const actual = run(`calcResearchCost(${record.data.index},${type},${level}).toString()`);
        assert.equal(actual, record.data[key][level], `${record.id} type=${type} level=${level}`);
      }
    }
  }
});
