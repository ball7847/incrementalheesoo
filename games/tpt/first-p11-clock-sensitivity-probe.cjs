'use strict';
// Source-pinned 25s initial Prestige/p11 experiment at three controlled clocks.
// Parent original probe still owns source VM functions and 0.5s golden snapshot.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {execFileSync}=require('node:child_process');
const path=require('node:path');
const source=path.join(__dirname,'first-p11-two-prestige-probe.cjs');
const base=require('./first-p11-two-prestige-samples.json');
const clocks=[.05,.1,.5];
function run(dt){
 const raw=execFileSync(process.execPath,['--expose-internals',source,'--dt='+dt],{
  encoding:'utf8',timeout:240000,maxBuffer:10*1024*1024});
 const out=JSON.parse(raw);assert.equal(out.dt_seconds,dt);
 assert.equal(out.horizon_seconds,25);
 assert.equal(out.policies.length,5);
 return out;
}
const observed=clocks.map(dt=>({dt,data:run(dt)}));
assert.deepEqual(observed.find(x=>x.dt===.5).data,base,'modified reference .5s baseline');
const result={game_id:'tpt',version_id:base.version_id,
 source_sha256:base.source_sha256,
 scope:'same restricted source-native p/p11 purchase and points flow, original Decimal, synthetic .05/.1/.5s clocks',
 source_model_level:'M2',normal_browser_crosscheck:false,
 original_reference_seconds:.5,horizon_seconds:25,
 policies:base.policies.map((p,i)=>{
  const clocks=observed.map(({dt,data})=>{
   const x=data.policies[i];assert.equal(x.policy.name,p.policy.name);
   assert.equal(x.first_prestige_seconds,p.first_prestige_seconds);
   assert.equal(x.p11_buy_seconds,p.p11_buy_seconds);
   if(p.p11_buy_seconds===null)assert.equal(x.second_prestige_seconds,null);
   return {dt_seconds:dt,first_prestige_seconds:x.first_prestige_seconds,
    p11_buy_seconds:x.p11_buy_seconds,second_prestige_seconds:x.second_prestige_seconds,
    seconds_vs_half_tick:x.second_prestige_seconds===null?null:x.second_prestige_seconds-p.second_prestige_seconds,
    ending_points:x.final.points,ending_ppoints:x.final.p,
    ending_point_rate:x.final.pointsPerSecond,ending_p11:x.final.p11};
  });
  return {policy:p.policy.name,clocks};
 })};
if(process.argv.includes('--check'))assert.deepEqual(result,require('./first-p11-clock-sensitivity-samples.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/first-p11-clock-sensitivity-samples.json',JSON.stringify(result,null,2)+'\\n');
console.log('TPT_P11_CLOCK_MATRIX='+JSON.stringify(result));
