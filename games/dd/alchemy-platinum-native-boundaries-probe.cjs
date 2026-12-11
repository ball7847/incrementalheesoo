'use strict';
// Pinned deployed Alchemy/Platinum functions: unlock, conversion, purchase & level cap.
// Injected funds and mocked DOM, NOT proof of full normal Alchemy/Platinum progression.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const files=['scripts/break_eternity.js','scripts/constants.js','scripts/alchemy.js'];
const fixed=Object.fromEntries(files.map(path=>[path,source('dd',path)]));
const ctx=createContext({
 document:{
  getElementById:()=>({style:{},textContent:'',innerHTML:'',disabled:false}),
  getElementsByClassName:()=>Array.from({length:32},()=>({style:{},textContent:'',innerHTML:'',disabled:false}))
 },format:x=>String(x)
});
for(const path of files)runInContext(fixed[path].text,ctx,{timeout:5000});
ctx.addUnlock=()=>{ctx.game.unlocks+=1;};
const costs={1:'200',2:'500',3:'750',4:'1500',5:'2000',6:'15000',7:'1000000',8:'1e22',9:'1e30'};
const limits={1:20,2:20,3:1,4:5,5:1,6:4,7:20,8:5,9:5};
ctx.costs=costs;ctx.limits=limits;
function experiment(){
 const D=Decimal,rows=[],make=x=>new D(x);
 function reset(gold,platinum,levels){
  game={gold:make(gold),platinum:make(platinum),platinumUpgradesBought:Array(9).fill(0),
   unlocks:2,miners:make(12),minerCost:make(64),
   magicUpgradesBought:Array(20).fill(false),
   platinumConvertCooldown:0,platinumToGet:make(0)};
  if(levels)game.platinumUpgradesBought=levels.slice();
 }
 for(const variant of ['below','equal','above']){
  const money=variant==='below'?'19999999':variant==='equal'?'20000000':'40000000';
  reset(money,0);
  const before=game.gold.toString();
  unlockAlchemy();
  rows.push({kind:'unlock',variant,input_gold:money,before,
   after_gold:game.gold.toString(),unlocks:game.unlocks});
 }
 for(const cfg of [
  {id:'normal',cooldown:0,toGet:'10',platinum:'2',gold:'999'},
  {id:'cooldown',cooldown:1,toGet:'10',platinum:'2',gold:'999'},
  {id:'zeroPayout',cooldown:0,toGet:'0',platinum:'2',gold:'999'},
  {id:'bulkPayout',cooldown:0,toGet:'12345',platinum:'2',gold:'999'}
 ]){
  reset(cfg.gold,cfg.platinum);
  game.platinumConvertCooldown=cfg.cooldown;
  game.platinumToGet=make(cfg.toGet);
  platinumConvert();
  rows.push({kind:'convert',policy:cfg.id,initial:cfg,
   gold:game.gold.toString(),platinum:game.platinum.toString(),
   cooldown:game.platinumConvertCooldown});
 }
 for(let x=1;x<=9;x++)for(const variant of ['below','equal','above','level_cap']){
  const cost=make(costs[x]),funds=variant==='below'?cost.mul(0.9):
    variant==='above'?cost.mul(2):cost;
  const levels=Array(9).fill(0);
  if(variant==='level_cap')levels[x-1]=limits[x];
  reset('1000000',funds.toString(),levels);
  const oldPlatinum=game.platinum.toString(),oldLevel=game.platinumUpgradesBought[x-1];
  buyPlatinumUpgrade(x);
  rows.push({kind:'platinum_upgrade',upgrade:x,variant,price:costs[x],
   startPlatinum:oldPlatinum,endPlatinum:game.platinum.toString(),
   levelBefore:oldLevel,levelAfter:game.platinumUpgradesBought[x-1],
   miners:game.miners.toString(),minerCost:game.minerCost.toString()});
 }
 return rows;
}
const results=JSON.parse(runInContext('JSON.stringify(('+experiment.toString()+')())',ctx,{timeout:30000}));
const unlock=results.filter(x=>x.kind==='unlock'),convert=results.filter(x=>x.kind==='convert'),
 upgrades=results.filter(x=>x.kind==='platinum_upgrade');
assert.equal(unlock.length,3);assert.equal(convert.length,4);assert.equal(upgrades.length,36);
for(const x of unlock){
 assert.equal(x.unlocks,x.variant==='below'?2:3);
 assert.equal(x.after_gold,x.variant==='below'?x.before:
   x.variant==='equal'?'0':'20000000');
}
assert.deepEqual(convert.map(x=>[x.policy,x.gold,x.platinum,x.cooldown]),[
 ['normal','0','12',3],['cooldown','999','2',1],
 ['zeroPayout','999','2',0],['bulkPayout','0','12347',3]
]);
for(const x of upgrades){
 const purchased=(x.variant==='equal'||x.variant==='above');
 assert.equal(x.levelAfter,x.levelBefore+(purchased?1:0),
  'platinum source level '+x.upgrade+'/'+x.variant);
 if(x.variant==='below'||x.variant==='level_cap')assert.equal(x.endPlatinum,x.startPlatinum);
 else assert.ok(new Number(x.levelAfter)>0);
 if(x.upgrade===4&&purchased)assert.notEqual(x.minerCost,'64');
}
const output={game_id:'dd',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(files.map(path=>[path,fixed[path].expected.sha256])),
 scope:'real source unlockAlchemy/platinumConvert/buyPlatinumUpgrade on 43 controlled injected states with no full UI/normal progression',
 start_state_provenance:'injected',independent_browser_crosscheck:false,
 included_original_calls:['unlockAlchemy','platinumConvert','buyPlatinumUpgrade(1..9)','Decimal'],
 excluded:['real Platinum yield computation','Alchemy full game unlock UI condition','platinumMaxAll','actual browser timers','save/offline','normal progression'],
 cases:results.length,summary:{unlock:unlock.length,convert:convert.length,individual_upgrade:upgrades.length},
 costs,limits,results};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./alchemy-platinum-native-boundaries-samples.json'),
  'original Alchemy/Platinum purchase boundaries diverged');
 console.log(JSON.stringify({verified:output.summary,cases:output.cases}));
}else console.log(JSON.stringify(output));
