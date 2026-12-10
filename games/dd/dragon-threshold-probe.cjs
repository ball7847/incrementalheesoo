'use strict';
// Source-pinned DodecaDragons dragon/fire stage price boundaries.
// Calls original handlers with mocked DOM and addUnlock UI side effect.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const sourceFiles=['scripts/break_eternity.js','scripts/constants.js','scripts/dragon.js','scripts/fire.js'];
const ctx=createContext({
 document:{getElementById:()=>({style:{},innerHTML:'',textContent:'',disabled:false,src:''}),
  getElementsByClassName:()=>Array.from({length:32},()=>({style:{},innerHTML:'',textContent:'',src:''}))},
 format:x=>String(x),addUnlock:()=>{ctx.game.unlocks+=1;}
});
for(const file of sourceFiles)runInContext(source('dd',file).text,ctx,{timeout:5000});
const thresholds=[
 {x:1,cost:'2500000'},{x:2,cost:'1e12'},{x:3,cost:'1e25'},
 {x:4,cost:'1e150'},{x:5,cost:'e1.5e11'},{x:6,cost:'e1e55'},
 {x:7,cost:'e1e200'},{x:8,cost:'ee35000'},{x:9,cost:'ee1.75e6'},
 {x:10,cost:'ee1.5e9'}
];
const result=JSON.parse(runInContext(`JSON.stringify((()=>{
 function start(gold,stage){
  game={gold:new Decimal(gold),dragonStage:stage,unlocks:0,
   dragonTimeSpent:new Decimal(0),dragonTimeCooldown:0,
   dragonTimeEffect:new Decimal(1),dragonFood:new Decimal(0),
   dragonFeedCost:new Decimal(10000)};
 }
 const cases=[];
 for(const item of ${JSON.stringify(thresholds)}){
  for(const state of ['below','equal','above']){
   const cost=new Decimal(item.cost);
   const gold=state==='below'?cost.pow(0.5):state==='equal'?cost:cost.mul(2);
   start(gold,item.x);
   const before=game.gold.toString(),oldStage=game.dragonStage;
   upgradeDragon(item.x);
   const after=game.gold.toString();
   cases.push({action:'upgradeDragon',upgrade:item.x,threshold:item.cost,state,before,after,
    oldStage,newStage:game.dragonStage,unlocks:game.unlocks,
    spent:!game.gold.eq(before)});
  }
 }
 for(const action of ['unlockDragon','buyFireUpgrades']){
  const cost=action==='unlockDragon'?new Decimal(200):new Decimal(5000);
  for(const state of ['below','equal','above']){
   const gold=state==='below'?cost.sub(1):state==='equal'?cost:cost.mul(2);
   start(gold,0);
   const before=game.gold.toString();
   if(action==='unlockDragon')unlockDragon();else buyFireUpgrades();
   cases.push({action,threshold:cost.toString(),state,before,after:game.gold.toString(),
     oldStage:0,newStage:game.dragonStage,unlocks:game.unlocks,
     spent:!game.gold.eq(before)});
  }
 }
 // Direct source function invocation without its normal UI visibility/hotkey gating.
 start(new Decimal(2500000),0);upgradeDragon(1);
 cases.push({action:'direct_call_out_of_order',upgrade:1,threshold:'2500000',
  oldStage:0,newStage:game.dragonStage,unlocks:game.unlocks,
  spent:game.gold.eq(0)});
 return cases;
})())`,ctx,{timeout:60000}));
assert.equal(result.length,37);
for(const d of result){
 if(d.action==='upgradeDragon'){
  const expected=d.state!=='below';
  assert.equal(d.newStage,d.oldStage+(expected?1:0),d.action+'/'+d.upgrade+'/'+d.state);
  assert.equal(d.spent,expected&&d.upgrade<=4,'spend '+d.upgrade+'/'+d.state);
  assert.equal(d.unlocks,0,'stage-upgrades do not call addUnlock');
 }else if(d.action==='unlockDragon'||d.action==='buyFireUpgrades'){
  assert.equal(d.unlocks,Number(d.state!=='below'));
  assert.equal(d.spent,d.state!=='below');
 }else{
  assert.equal(d.newStage,2,'direct upgradeDragon(1) lacks stage gate');
  assert.equal(d.spent,true);
 }
}
const report={game_id:'dd',source_reference:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(sourceFiles.map(p=>[p,source('dd',p).expected.sha256])),
 scope:'native dragon/fire unlock 3-way thresholds 10+2 actions, plus 1 bypass direct call; injected states, DOM/addUnlock stub',
 samples:result.length,thresholds,results:result};
if(process.argv.includes('--check')){
 const saved=require('./dragon-threshold-samples.json');
 assert.deepEqual(report,saved,'original Dragon unlock thresholds changed');
 console.log(JSON.stringify({verified:report.samples,dragon_stages:thresholds.length,
  stage_charges:result.filter(x=>x.action==='upgradeDragon'&&x.state==='equal'&&x.spent).length,
  stage_free_unlocks:result.filter(x=>x.action==='upgradeDragon'&&x.state==='equal'&&!x.spent).length}));
}else console.log(JSON.stringify(report));
