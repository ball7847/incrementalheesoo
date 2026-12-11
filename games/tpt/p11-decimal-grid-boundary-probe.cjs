'use strict';
// Source-pinned Decimal repeated accrual threshold audit. Does NOT implement browser tick.
const assert=require('node:assert/strict');
const vm=require('node:vm');
const {source}=require('./source-audit.cjs');
const decimalSource=source('tpt','js/technical/break_eternity.js');
const fixture=require('./first-p11-clock-sensitivity-samples.json');
const ctx=vm.createContext({});
vm.runInContext(decimalSource.text,ctx,{timeout:5000});
const clocks=[.05,.1,.5];
function sample(dt){
 ctx.dt=dt;
 return JSON.parse(vm.runInContext(`(function(){
 const goal=new Decimal(10),gain=new Decimal(1),step=gain.mul(dt);
 let p=new Decimal(0);
 const exactTick=Math.round(10/dt);
 let atMathematicalBoundary=null,firstReachedTick=null,firstReachedBalance=null;
 for(let tick=1;tick<=exactTick+3;tick++){
  p=p.add(step);
  if(tick===exactTick)atMathematicalBoundary=p.toString();
  if(firstReachedTick===null&&p.gte(goal)){
   firstReachedTick=tick;firstReachedBalance=p.toString();
  }
 }
 return JSON.stringify({dt,step:step.toString(),exactTick,
  mathematicallyExpectedSeconds:10,atMathematicalBoundary,
  boundaryShortfall:new Decimal(10).sub(new Decimal(atMathematicalBoundary)).toString(),
  firstReachedTick,firstReachedSeconds:firstReachedTick*dt,firstReachedBalance});
})()`,ctx,{timeout:5000}));
}
const results=clocks.map(sample);
const expected=fixture.policies.find(x=>x.policy==='first0_buy0');
assert.ok(expected);
for(const r of results){
 const observed=expected.clocks.find(x=>x.dt_seconds===r.dt);
 assert.ok(observed);
 assert.equal(r.firstReachedSeconds,observed.second_prestige_seconds,
  'isolated Decimal threshold is not enough to explain source p11 cycle clock '+r.dt);
}
assert.equal(results.find(x=>x.dt===.1).firstReachedTick,101);
assert.equal(results.find(x=>x.dt===.5).firstReachedTick,20);
assert.equal(results.find(x=>x.dt===.05).firstReachedTick,200);
const output={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:decimalSource.expected.sha256,
 source:'official break_eternity.js Decimal; compare original p11 two-Prestige 3-clock fixture',
 scope:'isolated 1 Point/s from p11 with repeated Decimal additions and >= 10 condition; no reset/UI state',
 model_level:'M1',evidence_level:'E2',normal_play_verified:false,
 clocks:results,referenceClockEventSeconds:expected.clocks.map(c=>({dt:c.dt_seconds,secondPrestige:c.second_prestige_seconds}))};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./p11-decimal-grid-boundary-samples.json'));
if(process.argv.includes('--write'))require('node:fs').writeFileSync(__dirname+'/p11-decimal-grid-boundary-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('TPT_P11_DECIMAL_GRID='+JSON.stringify(output));
