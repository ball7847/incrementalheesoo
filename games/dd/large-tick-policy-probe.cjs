'use strict';
// Original-deployed script expressions anchored. Deterministic 150ms / 500ms two-clock scheduling.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const upstream=source('dd','scripts/script.js').text;
const baseProduction='game.goldPerSecond = game.miners.mul(game.fire.div(10).add(1).log10().mul(2).add(1))';
const nativeGain='if (game.unlocks < 35 || game.nuclearPastaUpgradesBought[3] || (game.nuclearPastaState != 2 && game.nuclearPastaState != 5)) game.gold = game.gold.add(game.goldPerSecond.div(timeDivider))';
assert.ok(upstream.includes(baseProduction),'deployed initial Gold production expression changed');
assert.ok(upstream.includes(nativeGain),'deployed large tick gold gain changed');
assert.ok(upstream.includes('setInterval(updateSmall, 150)'),'deployed small update cadence changed');
assert.ok(upstream.includes('setInterval(updateLarge, 500)'),'deployed large update cadence changed');
const ctx=createContext({
 document:{getElementById:()=>({textContent:'',style:{}}),
 getElementsByClassName:()=>Array.from({length:128},()=>({textContent:'',style:{}}))},
 format:x=>String(x)
});
for(const file of ['scripts/break_eternity.js','scripts/gold.js'])
 runInContext(source('dd',file).text,ctx,{timeout:5000});
const result=JSON.parse(runInContext(`JSON.stringify((()=>{
 const rows=[];
 const production=${JSON.stringify(baseProduction)};
 const accrual=${JSON.stringify(nativeGain)};
 for(const platinum of [0,1,2])for(const policy of ['single','bulk','none']){
  game={gold:new Decimal(0),goldPerClick:new Decimal(1),
   goldPerSecond:new Decimal(0),miners:new Decimal(0),
   minerCost:new Decimal(20),platinumUpgradesBought:[0,0,0,platinum],
   fire:new Decimal(0),unlocks:0,nuclearPastaUpgradesBought:[0,0,0,0],nuclearPastaState:0};
  const events=[],points=[];
  eval(production); // initial small update before first 500ms large tick
  let firstMiner=null,firstFive=null,firstTen=null;
  for(let ms=50;ms<=300000;ms+=50){
   // Small 150ms and large 500ms ticks are modeled on a shared 50ms integer clock.
   if(ms%150===0)eval(production);
   if(ms%500!==0)continue;
   const second=ms/1000;
   const timeDivider=2; // 1000ms / 500ms; exact fixed elapsed
   eval(accrual);
   if(ms%1000===0)produceGold(); // one explicit manual user click each second
   if(policy!=='none'){
    const before=game.miners.toNumber();
    if(policy==='single')buyMiner();else buyMaxMiners();
    const after=game.miners.toNumber();
    if(after>before){
     events.push({second,before,after,gold:game.gold.toString()});
     if(firstMiner===null)firstMiner=second;
     if(firstFive===null && after>=5)firstFive=second;
     if(firstTen===null && after>=10)firstTen=second;
    }
   }
   if(ms%10000===0)points.push({second,miners:game.miners.toNumber(),
    gold:game.gold.toString(),nextCost:game.minerCost.toString()});
  }
  rows.push({platinum,policy,firstMiner,firstFive,firstTen,
    ending:{miners:game.miners.toString(),gold:game.gold.toString(),nextCost:game.minerCost.toString()},
    points,events});
 }
 return rows;
})())`,ctx,{timeout:180000}));
assert.equal(result.length,9);
for(const x of result){
 assert.equal(x.points.length,30);
 if(x.policy==='none'){assert.equal(x.ending.miners,'0');assert.equal(x.ending.gold,'300');}
}
const output={game_id:'dd',source_reference:require('./inventory.json').version_id,
 scope:'deterministic_150ms_small_500ms_large_update_native_purchase',
 methodology:'pinned updateSmall base Gold/s cache every 150ms, pinned updateLarge Gold accrual every 500ms with fixed elapsed .5s; manual click every 1s and source buyMiner/buyMaxMiners after each 500ms accrual. No full browser UI or other game systems.',
 scenarios:result};
if(process.argv.includes('--check')){
 const saved=require('./large-tick-policy-samples.json');
 const {decimalNear}=require('../../tools/runtime-snapshot-compare.cjs');
 assert.equal(output.source_reference,saved.source_reference);
 assert.equal(output.scope,saved.scope);
 assert.equal(output.methodology,saved.methodology);
 assert.equal(output.scenarios.length,saved.scenarios.length);
 for(let i=0;i<result.length;i++){
  const a=result[i],b=saved.scenarios[i];
  for(const key of ['platinum','policy','firstMiner','firstFive','firstTen'])
   assert.deepEqual(a[key],b[key]);
  assert.equal(a.ending.miners,b.ending.miners);
  for(const key of ['gold','nextCost'])assert.ok(decimalNear(a.ending[key],b.ending[key]),`scenario ${i} ${key}`);
  assert.equal(a.events.length,b.events.length);
  assert.equal(a.points.length,b.points.length);
  for(let j=0;j<a.points.length;j++){
   assert.equal(a.points[j].miners,b.points[j].miners);
   assert.ok(decimalNear(a.points[j].gold,b.points[j].gold));
  }
 }
 // Fixed event ordering gives the same checkpoints as the 500ms immediate-cache model
 // because every purchase at a 500ms boundary is followed by a 150ms refresh before
 // the next 500ms production credit. This is a bounded equivalence, not universal.
 const baseline=require('./native-time-policy-samples.json');
 for(let i=0;i<result.length;i++){
  const a=result[i],b=baseline.scenarios[i];
  assert.deepEqual([a.firstMiner,a.firstFive,a.firstTen],
    [b.firstMiner,b.firstFive,b.firstTen],`baseline milestone ${i}`);
  assert.equal(a.ending.miners,b.ending.miners);
  assert.ok(decimalNear(a.ending.gold,b.ending.gold),`baseline remaining gold ${i}`);
  for(let j=0;j<a.points.length;j++){
   assert.equal(a.points[j].miners,b.points[j].miners);
   assert.ok(decimalNear(a.points[j].gold,b.points[j].gold));
  }
 }
 console.log(JSON.stringify({verified_scenarios:result.length,
  total_events:result.reduce((v,x)=>v+x.events.length,0)}));
}else console.log(JSON.stringify(output));
