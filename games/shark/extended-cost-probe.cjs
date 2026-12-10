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
console.log(JSON.stringify({
  game_id:'shark', version_id:inventory.version_id,
  scope:'default_state_partial_cost_function_probe_no_unlock_or_purchase',
  candidate_count:result.length,sample_count:result.length*3,group_counts:groupCounts,
  records:result,
},null,2));
