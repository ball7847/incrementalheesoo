'use strict';
const { boot } = require('../shark-imr.cjs');
const inventory = require('./inventory.json');
const { evaluate } = boot('shark');

const candidates = inventory.candidates.filter(candidate =>
  candidate.symbol.startsWith('SHARK_UPGRADES[') &&
  candidate.fields?.cost?.type === 'function');

if (candidates.length !== 23) throw new Error('SHARK_UPGRADES function-cost population changed');

const results = [];
for (const candidate of candidates) {
  const samples = [];
  for (const level of [0, 1, 2]) {
    try {
      const sample = evaluate(`(() => {
        const value = ${candidate.symbol}.cost(E(${level}));
        if (value === undefined || value === null) return {kind:'missing',value:null};
        return {kind: typeof value, value: value.toString()};
      })()`);
      samples.push({level, ...JSON.parse(JSON.stringify(sample))});
    } catch (e) {
      samples.push({level, kind:'error', reason: String(e.name ?? 'Error')});
    }
  }
  results.push({
    id: candidate.id, version_id: candidate.version_id,
    name: candidate.name.original, source: candidate.evidence[0],
    test_environment: 'pinned original runtime, fresh default player, four temp refreshes',
    observations: samples,
    effect_verified: false,
    purchase_rule_verified: false,
    unlocked_at_level_verified: false,
  });
}
const report = {
  game_id:'shark', scope:'fresh_state_cost_function_probe_not_final_purchase_price',
  version_id:inventory.version_id,
  candidate_count:candidates.length,
  observations:results.reduce((n,row)=>n+row.observations.length,0),
  error_count:results.reduce((n,row)=>n+row.observations.filter(x=>x.kind==='error').length,0),
  records:results,
};
if (process.argv.includes('--check')) {
  const assert = require('node:assert/strict');
  const stored = require('./upgrade-cost-samples.json');
  assert.deepEqual(report,stored);
} else {
  console.log(JSON.stringify(report,null,2));
}
