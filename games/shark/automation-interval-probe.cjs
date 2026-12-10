'use strict';
// All source-registered automation interval levels, one-time runtime observation.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate}=boot('shark');
const result=JSON.parse(evaluate(`JSON.stringify((()=>{
 const rows=[];
 for(const [id,a] of Object.entries(AUTOMATION)){
   const current=player.auto[id];
   const n=Math.ceil(Math.log(AUTO_MIN_INTERVAL/a.interval[0])/Math.log(a.interval[1]));
   rows.push({id,currency:a.curr,base_interval:a.interval[0],reduction:a.interval[1],
    max_level:a.max,expected_max:n,first_cost:a.cost(0).toString(),
    default_unlock:!!a.unl(),
    first_level_interval:Math.max(a.interval[0]*a.interval[1],AUTO_MIN_INTERVAL),
    cap_interval:Math.max(a.interval[0]*a.interval[1]**a.max,AUTO_MIN_INTERVAL)});
 }
 return {fps:FPS,min_interval:AUTO_MIN_INTERVAL,rows};
})())`));
assert.equal(result.rows.length,23,'source registry population changed');
for(const r of result.rows){
 assert.equal(r.max_level,r.expected_max,r.id);
 assert.ok(r.max_level>=1 && Number.isInteger(r.max_level),r.id);
 assert.ok(r.cap_interval>=result.min_interval-1e-12,r.id);
 assert.ok(r.cap_interval<=result.min_interval+1e-12,r.id);
 assert.ok(r.first_level_interval>0 && r.reduction>0 && r.reduction<1,r.id);
}
if (process.argv.includes('--check')) {
 const stored=require('./automation-interval-samples.json');
 const observed={game_id:'shark',source_commit:require('./inventory.json').version_id,scope:'source_runtime_automation_interval_initial_state',...result};
 for(const k of ['game_id','source_commit','scope','fps','min_interval'])assert.deepEqual(observed[k],stored[k],k);
 assert.deepEqual(observed.rows,stored.rows,'pinned automation rows changed');
 console.log(JSON.stringify({verified_automation_entries:result.rows.length,source:'pinned runtime'}));
} else console.log(JSON.stringify({game_id:'shark',source_commit:require('./inventory.json').version_id,scope:'source_runtime_automation_interval_initial_state',...result}));
