'use strict';
// Source-pinned Shark 23 original automation unlock predicates, not full gameplay.
const assert = require('node:assert/strict');
const {boot} = require('../shark-imr.cjs');

const {evaluate,read} = boot('shark');
const original = read('js/features/automation.js'); // SHA-256 verified by boot.
const lines = original.split(/\r?\n/);
const declared = [];
for (let i=0;i<lines.length-1;i++){
  const match = /^    ([a-z_]+): \{$/.exec(lines[i]);
  if (!match) continue;
  const unlock = /^        unl: \(\)=>(.*),$/.exec(lines[i+1]);
  if (!unlock) continue;
  declared.push({id:match[1],line:i+2,source_expression:unlock[1].trim()});
}
const ids = Object.keys(JSON.parse(evaluate('JSON.stringify(Object.keys(AUTOMATION))')));
const snapshot = require('./automation-interval-samples.json');
assert.equal(snapshot.source_commit,'7c4003568bc62e070cb35e612674efce9ee2ef90');
assert.equal(declared.length,23,'Unexpected original automation unlock declaration count');
assert.deepEqual(declared.map(x=>x.id),ids,'Source declaration and original VM registry disagree');
assert.deepEqual(ids,snapshot.rows.map(x=>x.id),'Source registry and frozen cost/interval inventory disagree');

function probe(name,setup){
  const observed=JSON.parse(evaluate(`JSON.stringify((()=>{
    player=getPlayerData();reloadTemp();for(let i=0;i<4;i++)updateTemp();
    ${setup}
    return Object.fromEntries(Object.entries(AUTOMATION).map(([id,automation])=>
      [id,!!automation.unl()]));
  })())`,'shark-automation-unlocks-'+name,20000));
  assert.equal(Object.keys(observed).length,23,name+' missing unlock results');
  assert.deepEqual(Object.keys(observed),ids);
  return {name,unlocked:ids.filter(id=>observed[id]),results:observed,
          original_initial_state_reachable:null};
}
const cases=[
  probe('fresh',''),
  probe('feature1','player.feature=1;'),
  probe('feature2','player.feature=2;'),
  probe('feature2_ice_depth100',
        'player.feature=2;player.explore.unl=2;player.explore.depth[1]=E(100);updateTemp();'),
  probe('core_reset_once','player.core.times=1;'),
  probe('humanoid_reset_once','player.humanoid.times=1;'),
  probe('feature25','player.feature=25;'),
  probe('best_bh2','player.singularity.best_bh=E(2);'),
  probe('best_bh5','player.singularity.best_bh=E(5);'),
  probe('omni_tier0','player.omni.active=true;'),
  probe('omni_tier9','player.omni.active=true;player.omni.tier=E(9);'),
  probe('omni_tier19','player.omni.active=true;player.omni.tier=E(19);'),
  probe('omni_tier22','player.omni.active=true;player.omni.tier=E(22);'),
  probe('omni_tier30','player.omni.active=true;player.omni.tier=E(30);'),
];
const byName=Object.fromEntries(cases.map(item=>[item.name,item.results]));
assert.deepEqual(cases[0].unlocked,[],'No original autos should be initially unlocked');
assert.equal(byName.feature1.shark,false);
assert.equal(byName.feature1.su,false);
assert.equal(byName.feature2.shark,true);
assert.equal(byName.feature2.su,true);
assert.equal(byName.feature2.spu,false,'Later prestige automation is separate');
assert.equal(byName.feature2_ice_depth100.spu,true);
assert.equal(byName.core_reset_once.eu,true);
assert.equal(byName.humanoid_reset_once.core_reactor,true);
assert.equal(byName.humanoid_reset_once.core_radiation,true);
assert.equal(byName.feature25.nucleobase,true);
assert.equal(byName.best_bh2.shark,true);
assert.equal(byName.best_bh2.spu,true);
assert.equal(byName.best_bh5.research,true);
assert.equal(byName.omni_tier0.shark,false);
assert.equal(byName.omni_tier0.osu,false);
for(const [name,id] of [
  ['omni_tier9','osu'],['omni_tier19','ostu'],
  ['omni_tier22','ue'],['omni_tier30','nucleus']]){
  assert.equal(byName[name][id],true,name+' expected original Omni automation');
}
const summary={
 game_id:'shark',
 original_source_commit:snapshot.source_commit,
 source_file:'js/features/automation.js',
 source_sha256:require('../../sources/deployment-evidence.json')
   .find(x=>x.game_id==='shark'&&x.repository_path==='js/features/automation.js').sha256,
 scope:'original_source_vm_automation_unl_predicates_under_injected_states',
 source_declared_automations:declared.length,
 injected_state_vectors:cases.length,
 original_unl_invocations:declared.length*cases.length,
 source_anchor_lines:declared.map(({id,line})=>({id,line})),
 cases:cases.map(({name,unlocked})=>({name,unlocked,
                                    verified_normal_gameplay_reachability:false})),
 first_unlock_times_verified:0,
 first_purchase_times_verified:0,
 full_game_automation_eligibility_verified:false,
 automatic_balance_ready:false,
};
assert.equal(summary.original_unl_invocations,322);
console.log(JSON.stringify(summary));
