'use strict';
const { boot } = require('../shark-imr.cjs');
const inventory = require('./inventory.json');
const runtime = boot('shark');
const { evaluate } = runtime;
const candidates = inventory.candidates.filter(
    row => row.fields?.cost?.type === 'function' && !row.symbol.startsWith('SHARK_UPGRADES['));
if (candidates.length !== 94) throw new Error('Extended cost-function population changed');

const result = [];
for (const candidate of candidates) {
  const observations = [];
  for (const level of [0,1,2]) {
    try {
      const value = evaluate(`(() => {
        const observed = ${candidate.symbol}.cost(E(${level}));
        return observed == null ? {kind:'missing',value:null}
          : {kind:typeof observed,value:observed.toString()};
      })()`, 'extended-cost-probe', 1000);
      observations.push({level,...JSON.parse(JSON.stringify(value))});
    } catch (error) {
      observations.push({level,kind:'error',
        reason:(error.name||'Error').slice(0,60)});
    }
  }
  result.push({
    id:candidate.id,version_id:candidate.version_id,kind:candidate.kind,
    group:candidate.symbol.split('[')[0],name:candidate.name.original,
    source:candidate.evidence[0],observations,
  });
}
const groupCounts = {};
for(const row of result) {
  const group=groupCounts[row.group]||{entities:0,successful:0,errors:0};
  group.entities++;
  group.successful += row.observations.filter(x=>x.kind!=='error').length;
  group.errors += row.observations.filter(x=>x.kind==='error').length;
  groupCounts[row.group]=group;
}
const report = {
  game_id:'shark', version_id:inventory.version_id,
  scope:'default_state_partial_cost_function_probe_no_unlock_or_purchase',
  candidate_count:result.length,sample_count:result.length*3,group_counts:groupCounts,
  records:result,
};
if (process.argv.includes('--check')) {
  const assert = require('node:assert/strict');
  const pinned = require('./extended-cost-samples.json');
  const { decimalNear } = require('../../tools/runtime-snapshot-compare.cjs');
  assert.equal(report.candidate_count, pinned.candidate_count);
  assert.equal(report.sample_count, pinned.sample_count);
  assert.deepEqual(report.group_counts, pinned.group_counts);
  assert.equal(report.records.length, pinned.records.length);
  for (let i = 0; i < report.records.length; i++) {
    const actual = report.records[i], stored = pinned.records[i];
    for (const field of ['id','version_id','kind','group','name'])
      assert.equal(actual[field], stored[field]);
    assert.deepEqual(actual.source, stored.source);
    for (let j = 0; j < 3; j++) {
      const a = actual.observations[j], b = stored.observations[j];
      assert.equal(a.level,b.level);
      assert.equal(a.kind,b.kind);
      const equal = (a.value === b.value) || decimalNear(a.value,b.value)
        || (a.value?.startsWith('ee') && b.value?.startsWith('ee')
            && Math.abs(Number(a.value.slice(2))-Number(b.value.slice(2)))
              <= 1e-10 * Math.max(1,Math.abs(Number(a.value.slice(2))),Math.abs(Number(b.value.slice(2)))));
      assert.ok(equal, `${actual.id} level=${a.level}: ${a.value} != ${b.value}`);
    }
  }
  console.log(JSON.stringify({verified_cost_functions:report.candidate_count,verified_samples:report.sample_count,
    categories:Object.keys(report.group_counts)}));
} else {
  console.log(JSON.stringify(report,null,2));
}
