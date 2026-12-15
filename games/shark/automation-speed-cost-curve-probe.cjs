'use strict';
/* Direct source VM observation of the 23 original interval-speed costs. */
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate}=boot('shark');
const stored=require('./automation-interval-samples.json');
const source=require('../../sources/deployment-evidence.json');
const pinned=source.find(x=>x.game_id==='shark'&&x.repository_path==='js/features/automation.js');
assert.equal(pinned.sha256,'b50cb7bc3628b409c95c92536f0c12aff324aa1b54baade4d7b08b9093486a7b');
assert.equal(stored.source_commit,'7c4003568bc62e070cb35e612674efce9ee2ef90');
const observed=JSON.parse(evaluate(`JSON.stringify((()=>{
  return Object.entries(AUTOMATION).map(([id,entry])=>{
    const current=player.auto[id];
    const levels=[0,1,Math.max(1,Math.floor(entry.max/2)),entry.max-1];
    const unique=[...new Set(levels)];
    const samples=unique.map(level=>{
      const value=entry.cost(level);
      return {level,cost:value.toString()};
    });
    return {id,currency:entry.curr,max_level:entry.max,
            initial_level:current[0],initial_enabled:current[1],
            samples,first_cost:entry.cost(0).toString(),
            source_unlocked_initial:!!entry.unl()};
  });
})())`,'shark-native-23-auto-costs',30000));
assert.equal(observed.length,23,'Expected 23 original source automation entries');
const ids=observed.map(x=>x.id);
assert.equal(new Set(ids).size,23,'Duplicate source automation IDs');
const lookup=new Map(stored.rows.map(x=>[x.id,x]));
assert.deepEqual(ids,stored.rows.map(x=>x.id),'Original automation ordering changed');
for(const row of observed){
  const expected=lookup.get(row.id);
  assert.ok(expected,'Unknown source id '+row.id);
  assert.equal(row.currency,expected.currency,row.id+' currency');
  assert.equal(row.max_level,expected.max_level,row.id+' max level');
  assert.equal(row.first_cost,expected.first_cost,row.id+' first cost');
  assert.equal(row.samples.length,4,row.id+' boundary samples');
  assert.equal(row.samples[0].cost,row.first_cost,row.id+' initial sample');
  assert.equal(row.samples[0].level,0,row.id+' first level');
  assert.equal(row.samples[row.samples.length-1].level,row.max_level-1,row.id+' last buyable level');
  assert.equal(row.initial_level,0,row.id+' initial speed level');
  assert.equal(row.initial_enabled,false,row.id+' initial enabled');
}
const byId=Object.fromEntries(observed.map(x=>[x.id,x]));
assert.equal(byId.shark.samples[1].cost,'3000');
assert.equal(byId.su.samples[1].cost,'2000');
assert.equal(byId.shark.samples[2].cost,'1.4348907e+10');
assert.equal(byId.su.samples[2].cost,'256000');
const result={
  game_id:'shark',
  status:'pinned_original_vm_automation_speed_cost_curve_samples',
  original_source_commit:stored.source_commit,
  source_file:'js/features/automation.js',
  source_sha256:pinned.sha256,
  automation_count:observed.length,
  cost_observations:observed.reduce((sum,row)=>sum+row.samples.length,0),
  speed_cost_sample_levels:'0,1,floor(max_level/2),max_level-1',
  purchase_results_executed_for_all_23:false,
  original_unlock_times_verified:0,
  normal_gameplay_reachability_verified:false,
  source_full_game_parity_verified:false,
  automatic_balance_ready:false,
  records:observed,
};
if(process.argv.includes('--check')){
  // Assertions above are the check. Do not regenerate or accept a new
  // source baseline without manual SHA review.
  console.log(JSON.stringify({status:result.status,source_sha256:pinned.sha256,
    automation_count:result.automation_count,
    cost_observations:result.cost_observations,
    shark_level1:byId.shark.samples[1].cost,
    su_level1:byId.su.samples[1].cost}));
} else console.log(JSON.stringify(result));
