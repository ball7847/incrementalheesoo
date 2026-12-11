'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {boot}=require('../shark-imr.cjs');
const {experiment,compareNative}=require('./prestige-native-sparse-probe.cjs');
const projection=require('./prestige-projection-samples.json');
const policy=projection.sweepPolicies.find(p=>p.id==='fixed-600');
const results=[];
for(const buyP1 of [false,true]){
 const runtime=boot('shark',undefined,{directGlobals:true});
 const run=options=>JSON.parse(runtime.evaluate('JSON.stringify(('+experiment.toString()+')('+JSON.stringify(policy)+',false,false,'+JSON.stringify(options)+'))','native-recovery',210000));
 const first=run({buyP1});
 assert.equal(first.first.prestigeReady,3052.4);
 assert.equal(first.reset.reward,'1');
 assert.equal(first.reset.afterP1.level,buyP1?'1':'0');
 const baseline={fish:first.final.fish,sharkLevel:first.final.sharkLevel,fishRate:first.final.fishRate};
 const next=run({prestigeTimes:1,buyP1:false,baseline});
 assert.equal(next.reset.beforeP1.times,2);
 results.push({policy:buyP1?'spend-first-shard-p1':'save-first-shard',baseline,firstReset:first.reset,
  nextPrestigeSeconds:next.first.prestigeReady,recovery:next.recovery,firstUpgrades:next.upgradeFirst,
  final:next.final,secondReset:next.reset,checkpoints:next.checkpoints,events:next.events});
}
const output={game_id:'shark',version_id:projection.version_id,model_level:'M2',evidence_level:'E3',
 start_state_provenance:'continuous original initialization through first reset; no injected checkpoint',
 time_basis:'game_seconds_since_first_reset',horizonSeconds:7200,
 scheduler:'10Hz original calc; prefix s1 stop120/s2 once through 320 seconds of each cycle, then fixed600; stable cache skips',
 recovery_definition:'first post-production/action observation >= pre-reset fish balance, shark level, or cached fish production separately',
 normal_play_verified:false,automatic_balance_ready:false,
 omitted:['independent browser reference','research','automation','p2 and later purchases','Core','offline/save'],results};
console.log('SHARK_PRESTIGE_RECOVERY_RESULT='+JSON.stringify(output));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/prestige-recovery-samples.json',JSON.stringify(output,null,2)+'\n');
if(process.argv.includes('--check'))compareNative(output,require('./prestige-recovery-samples.json'));
console.log('SHARK_PRESTIGE_RECOVERY_OK');
