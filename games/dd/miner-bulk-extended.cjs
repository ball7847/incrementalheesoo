'use strict';
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const ctx=createContext({
 document:{
  getElementById:()=>({textContent:'',style:{}}),
  getElementsByClassName:()=>Array.from({length:128},()=>({textContent:'',style:{}})),
 },
 format:x=>String(x),
});
for(const file of ['scripts/break_eternity.js','scripts/gold.js'])
 runInContext(source('dd',file).text,ctx,{timeout:5000});
const result=JSON.parse(runInContext(`JSON.stringify((()=>{
 function scenario(gold,platinum,bulk){
  game={gold:new Decimal(gold),goldPerClick:new Decimal(1),
    miners:new Decimal(0),minerCost:new Decimal(20),
    platinumUpgradesBought:[0,0,0,platinum],fire:new Decimal(0)};
  if(bulk)buyMaxMiners();
  else for(let i=0;i<100;i++){
   const before=game.miners.toNumber();buyMiner();
   if(game.miners.toNumber()===before)break;
  }
  return {miners:game.miners.toNumber(),gold:game.gold.toNumber(),cost:game.minerCost.toNumber()};
 }
 const rows=[];
 for(const platinum of [0,1,2]){
  let equal=0,bulkLower=0,bulkHigher=0,maxDelta=0;
  let first=[],last=[],totalMissingMiners=0;
  for(let gold=501;gold<=2000;gold++){
   const single=scenario(gold,platinum,false),bulk=scenario(gold,platinum,true);
   if(single.gold<0 || bulk.gold<0)throw Error('negative balance');
   const diff=single.miners-bulk.miners;
   if(diff===0)equal++;
   else{
    if(diff>0){bulkLower++;totalMissingMiners+=diff;}else bulkHigher++;
    maxDelta=Math.max(maxDelta,Math.abs(diff));
    const rec={gold,single,bulk,difference:diff};
    if(first.length<8)first.push(rec);
    last.push(rec);if(last.length>8)last.shift();
   }
  }
  rows.push({platinum_upgrade_index3:platinum,gold_from:501,gold_to:2000,
   samples:1500,equal,bulkLower,bulkHigher,maxDelta,totalMissingMiners,first,last});
 }
 return rows;
})())`,ctx,{timeout:240000}));
assert.equal(result.length,3);
for(const r of result) {
 assert.equal(r.equal+r.bulkLower+r.bulkHigher,1500);
 assert.ok(r.maxDelta>=0 && r.totalMissingMiners>=0);
}
const report={game_id:'dd',version_id:require('./inventory.json').version_id,
 original:'SHA-256 pinned deployed scripts/gold.js',
 scope:'isolated gold 501..2000 integer, platinum upgrade index3 0,1,2, no production timers',
 samples:4500,results:result};
if(process.argv.includes('--check')){
 const saved=require('./miner-bulk-extended-summary.json');
 assert.deepEqual(report,saved,'native DD bulk purchase behavior diverged from pinned evidence');
 console.log(JSON.stringify({verified:report.samples,summary:report.results.map(x=>({
  platinum:x.platinum_upgrade_index3,different:x.bulkLower+x.bulkHigher,bulkLower:x.bulkLower,bulkHigher:x.bulkHigher
 }))}));
}else console.log(JSON.stringify(report));
