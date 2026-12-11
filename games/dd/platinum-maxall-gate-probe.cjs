'use strict';
// Verify the original UI/auto-buy eligibility differs from the direct purchase helper.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const files=['scripts/break_eternity.js','scripts/constants.js','scripts/alchemy.js'];
const fixed=Object.fromEntries(files.map(path=>[path,source('dd',path)]));
const ctx=createContext({
 document:{getElementById:()=>({style:{},textContent:'',innerHTML:'',disabled:false}),
 getElementsByClassName:()=>Array.from({length:32},()=>({style:{},textContent:'',innerHTML:'',disabled:false}))},
 format:x=>String(x)
});
for(const path of files)runInContext(fixed[path].text,ctx,{timeout:5000});
function experiment(){
 const scenarios=[
  {id:'hidden-direct-vs-max',unlocks:2,magic7:false,magic10:false,initialLevel7:0},
  {id:'unlocked-without-magic10',unlocks:10,magic7:false,magic10:false,initialLevel7:9},
  {id:'direct-crosses-soft-ui-limit',unlocks:10,magic7:false,magic10:false,initialLevel7:10},
  {id:'unlocked-magic10',unlocks:10,magic7:false,magic10:true,initialLevel7:9},
  {id:'magic7-unlocks-max',unlocks:2,magic7:true,magic10:false,initialLevel7:0}
 ];
 function prep(s){
  const levels=[20,20,1,5,1,4,s.initialLevel7,5,5];
  game={platinum:new Decimal(3e7),platinumUpgradesBought:levels,magicUpgradesBought:Array(20).fill(false),
   unlocks:s.unlocks,miners:new Decimal(12),minerCost:new Decimal(64)};
  game.magicUpgradesBought[7]=s.magic7;game.magicUpgradesBought[10]=s.magic10;
 }
 return scenarios.map(s=>{
  prep(s);buyPlatinumUpgrade(7);
  const direct={level:game.platinumUpgradesBought[6],platinum:game.platinum.toString()};
  prep(s);platinumMaxAll();
  const max={level:game.platinumUpgradesBought[6],platinum:game.platinum.toString()};
  return {scenario:s,direct,max};
 });
}
const results=JSON.parse(runInContext('JSON.stringify(('+experiment.toString()+')())',ctx,{timeout:30000}));
assert.deepEqual(results.map(x=>[x.scenario.id,x.direct.level,x.max.level]),[
 ['hidden-direct-vs-max',1,0],
 ['unlocked-without-magic10',10,10],
 ['direct-crosses-soft-ui-limit',11,10],
 ['unlocked-magic10',10,20],
 ['magic7-unlocks-max',1,10]
]);
assert.equal(results[0].direct.platinum,'29000000');
assert.equal(results[0].max.platinum,'30000000');
const output={game_id:'dd',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(files.map(path=>[path,fixed[path].expected.sha256])),
 scope:'source native direct upgrade7 versus platinumMaxAll in injected states; UI itself not loaded',
 model_level:'M1',normal_play_verified:false,automatic_balance_ready:false,results};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./platinum-maxall-gate-samples.json'));
console.log('DD_PLATINUM_MAXALL_GATES='+JSON.stringify(output));
