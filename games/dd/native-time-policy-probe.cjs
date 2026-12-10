'use strict';
// Isolated native buyMiner/buyMaxMiners and produceGold with explicit 500ms clock.
// Does NOT assert that browser's timers or UI click/auto-buy triggers follow this policy.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const ctx=createContext({
 document:{getElementById:()=>({textContent:'',style:{}}),
 getElementsByClassName:()=>Array.from({length:128},()=>({textContent:'',style:{}}))},
 format:x=>String(x)
});
for(const file of ['scripts/break_eternity.js','scripts/gold.js'])
 runInContext(source('dd',file).text,ctx,{timeout:5000});
const result=JSON.parse(runInContext(`JSON.stringify((()=>{
 const scenarios=[],seconds=300,clickEverySeconds=1,tickSeconds=0.5;
 for(const platinum of [0,1,2]){
  for(const policy of ['single','bulk','none']){
   game={gold:new Decimal(0),goldPerClick:new Decimal(1),
    goldPerSecond:new Decimal(0),miners:new Decimal(0),
    minerCost:new Decimal(20),platinumUpgradesBought:[0,0,0,platinum],
    fire:new Decimal(0)};
   const points=[],events=[];
   const clock=seconds/tickSeconds;
   let firstMiner=null,firstFive=null,firstTen=null;
   for(let tick=1;tick<=clock;tick++){
    const time=tick*tickSeconds;
    // Native source emits goldPerSecond via updateSmall's early zero-Fire formula: one per miner.
    game.gold=game.gold.add(game.miners.times(tickSeconds));
    if(tick % (clickEverySeconds/tickSeconds)===0)produceGold();
    if(policy!=='none'){
     const before=game.miners.toNumber();
     if(policy==='single')buyMiner(); else buyMaxMiners();
     if(game.miners.toNumber()>before){
      const next=game.miners.toNumber();
      events.push({seconds:time,before,after:next,gold:game.gold.toString()});
      if(firstMiner===null)firstMiner=time;
      if(firstFive===null && next>=5)firstFive=time;
      if(firstTen===null && next>=10)firstTen=time;
     }
    }
    if(tick%20===0)points.push({seconds:time,miners:game.miners.toNumber(),
      gold:game.gold.toString(),nextCost:game.minerCost.toString()});
   }
   scenarios.push({platinum,policy,firstMiner,firstFive,firstTen,
     ending:{miners:game.miners.toString(),gold:game.gold.toString(),
     nextCost:game.minerCost.toString()},points,events});
  }
 }
 return scenarios;
})())`,ctx,{timeout:200000}));
assert.equal(result.length,9);
for(const x of result){
 assert.equal(x.points.length,30);
 assert.ok(x.events.every(e=>e.after>e.before));
 if(x.policy==='none')assert.equal(x.ending.miners,'0');
}
const output={game_id:'dd',source_reference:require('./inventory.json').version_id,
 scope:'counterfactual_300s_500ms_fixed_production_plus_1s_click_then_source_native_purchase',
 time_policy:'per 500ms: miners*0.5 Gold; at 1s multiples native produceGold(); after that one buyMiner or one buyMaxMiners. No UI frame lag, no Fire, no automation.',
 num_scenarios:result.length,seconds:300,scenarios:result};
if(process.argv.includes('--check')){
 const stored=require('./native-time-policy-samples.json');
 const {decimalNear}=require('../../tools/runtime-snapshot-compare.cjs');
 for(const k of ['game_id','source_reference','scope','time_policy','num_scenarios','seconds'])
  assert.deepEqual(output[k],stored[k],k);
 assert.equal(stored.scenarios.length,result.length);
 for(let i=0;i<result.length;i++){
  const a=result[i],b=stored.scenarios[i];
  for(const key of ['platinum','policy','firstMiner','firstFive','firstTen'])
    assert.deepEqual(a[key],b[key],`scenario ${i} ${key}`);
  assert.equal(a.ending.miners,b.ending.miners);
  assert.ok(decimalNear(a.ending.gold,b.ending.gold),`gold scenario ${i}`);
  assert.ok(decimalNear(a.ending.nextCost,b.ending.nextCost),`cost scenario ${i}`);
  assert.equal(a.points.length,b.points.length);
  assert.equal(a.events.length,b.events.length);
  for(let j=0;j<a.points.length;j++){
   assert.equal(a.points[j].miners,b.points[j].miners);
   assert.ok(decimalNear(a.points[j].gold,b.points[j].gold));
  }
  for(let j=0;j<a.events.length;j++){
   assert.deepEqual([a.events[j].seconds,a.events[j].before,a.events[j].after],
     [b.events[j].seconds,b.events[j].before,b.events[j].after]);
   assert.ok(decimalNear(a.events[j].gold,b.events[j].gold));
  }
 }
 console.log(JSON.stringify({verified_native_time_scenarios:output.num_scenarios,
  total_events:result.reduce((a,x)=>a+x.events.length,0),
  seconds:output.seconds}));
}else console.log(JSON.stringify(output));
