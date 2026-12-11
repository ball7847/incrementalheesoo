'use strict';
// Replay pinned DD Stage3 transition from a 118800s recorded VM checkpoint.
// Compare Stage3 buy vs hold under identical bounded source-native scheduler.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const paths=['scripts/break_eternity.js','scripts/constants.js','scripts/gold.js','scripts/fire.js','scripts/dragon.js','scripts/script.js'];
const files=Object.fromEntries(paths.map(p=>[p,source('dd',p)]));
const script=files['scripts/script.js'].text;
const rules={
 goldBase:'game.goldPerSecond = game.miners.mul(game.fire.div(10).add(1).log10().mul(2).add(1))',
 goldFire2:'else {game.goldPerSecond = game.goldPerSecond.mul(new Decimal(1.25).pow(game.fireUpgrade2Bought.pow(0.8)))}',
 goldFire4:'else {game.goldPerSecond = game.goldPerSecond.mul(game.fireUpgrade4Bought.pow(1.5).mul(game.miners).div(50).add(1))}',
 fireBase:'else {game.firePerSecond = new Decimal(2).pow(game.fireUpgrade1Bought.pow(0.6))}',
 fireFire5:'if (game.unlocks >= 2) game.firePerSecond = game.firePerSecond.mul(game.fireUpgrade5Bought.pow(1.5).mul(game.gold.add(1).log10()).div(5).add(1))',
 dragon2:'else if (game.dragonStage == 2) game.firePerSecond = game.firePerSecond.mul(100)',
 dragon3:'else if (game.dragonStage == 3) game.firePerSecond = game.firePerSecond.mul(10000)',
 goldAccrual:'game.gold = game.gold.add(game.goldPerSecond.div(timeDivider))',
 fireAccrual:'if (game.unlocks >= 1) game.fire = game.fire.add(game.firePerSecond.div(timeDivider))'
};
for(const [id,part] of Object.entries(rules))assert.ok(script.includes(part),'pinned DD script production dependency drift: '+id);
const goldStart=script.indexOf(rules.goldBase);
const goldEnd=script.indexOf('if (game.unlocks >= 3) game.goldPerSecond',goldStart);
const fireStart=script.indexOf('if (game.voidMagicUpgradesBought[5]) {game.firePerSecond = game.gold}');
const fireEnd=script.indexOf('document.getElementById("fire").textContent =',fireStart);
assert.ok(goldStart>=0&&goldEnd>goldStart&&fireStart>=0&&fireEnd>fireStart);
const originalGoldRateBlock=script.slice(goldStart,goldEnd);
const originalFireRateBlock=script.slice(fireStart,fireEnd);
assert.ok(originalGoldRateBlock.includes(rules.goldFire2));
assert.ok(originalGoldRateBlock.includes(rules.goldFire4));
assert.ok(originalFireRateBlock.includes(rules.fireFire5));
const prior=require('./stage3-48h-native-samples.json');
const original=prior.scenarios[0];
assert.equal(original.policy,'2-4-5');assert.equal(original.prior_model_fire1,true);
const resumeSecond=118800;
const checkpoint=original.checkpoints.find(x=>x.seconds_from_4h===resumeSecond);
assert.ok(checkpoint&&checkpoint.dragonStage===2);
const starts=[{config:{fireUpgrades:true},final:{...prior.source_initials[0].final,...checkpoint}}];
const ctx=createContext({document:{
 getElementById:()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}),
 getElementsByClassName:()=>Array.from({length:32},()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}))
},format:x=>String(x)});
for(const p of paths.slice(0,5))runInContext(files[p].text,ctx,{timeout:5000});
const strategies=[{id:'buy-stage3',order:[2,4,5],buyStage3:true},
 {id:'defer-stage3',order:[2,4,5],buyStage3:false}];
ctx.rules=rules;ctx.originalGoldRateBlock=originalGoldRateBlock;ctx.originalFireRateBlock=originalFireRateBlock;
ctx.strategies=strategies;ctx.starts=starts.map(x=>({
 fire1:x.config.fireUpgrades,start:x.final}));
const baseline=prior;
const extendedSeconds=3600;
function experiment(){
 const scenarios=[];
 for(const initial of starts)for(const cfg of strategies){
  const sourceInitial=initial.start,D=Decimal;
  game={gold:new D(sourceInitial.gold),goldPerClick:new D(1),goldPerSecond:new D(sourceInitial.goldPerSecond),
   fire:new D(sourceInitial.fire),firePerSecond:new D(sourceInitial.firePerSecond),
   miners:new D(sourceInitial.miners),minerCost:new D(20),
   fireUpgrade1Bought:new D(sourceInitial.fireUpgrade1),
   platinumUpgradesBought:Array(12).fill(0),magicUpgradesBought:Array(20).fill(false),
   darkMagicUpgradesBought:Array(20).fill(false),voidMagicUpgradesBought:Array(20).fill(false),
   holyTetrahedronUpgradesBought:Array(16).fill(false),
   challengesActive:false,selectedChallenges:[],inHell:false,
   dragonStage:sourceInitial.dragonStage,unlocks:2,dragonTimeSpent:new D(0),dragonTimeCooldown:0,
   dragonTimeEffect:new D(1),dragonFood:new D(0),dragonFeedCost:new D(10000)};
  for(let x=1;x<=6;x++){
   if(x!==1)game['fireUpgrade'+x+'Bought']=new D(
    [2,4,5].includes(x)?sourceInitial['fire'+x]:0);
   game['fireUpgrade'+x+'Cost']=new D(fireUpgradeBase[x]).pow(game['fireUpgrade'+x+'Bought'])
    .mul(fireUpgradeInitialCosts[x]).floor();
  }
  const first={alchemyGold20m:null,gold1e9:null,dragonStage3:null,fire2:null,fire4:null,fire5:null},
   events=[],checkpoints=[],purchaseCounts={2:0,4:0,5:0};
  function recordMilestones(seconds){
   if(first.alchemyGold20m===null&&game.gold.gte('20000000'))first.alchemyGold20m=seconds;
   if(first.gold1e9===null&&game.gold.gte('1e9'))first.gold1e9=seconds;
  }
  for(let ms=50;ms<=extendedSeconds*1000;ms+=50){
   if(ms%150===0){
    eval(originalGoldRateBlock);
    eval(originalFireRateBlock);
   }
   if(ms%500!==0)continue;
   const seconds=resumeSecond+ms/1000,timeDivider=2;
   eval(rules.goldAccrual);eval(rules.fireAccrual);
   if(ms%1000===0)produceGold();
   recordMilestones(seconds);
   if(cfg.buyStage3&&game.dragonStage===2&&game.gold.gte('1e12')){
    const before=game.gold.toString();
    upgradeDragon(2);
    assertEqualStage3();
    first.dragonStage3=seconds;
    events.push({seconds,action:'upgradeDragon2',before,after:game.gold.toString()});
   }
   for(const id of cfg.order){
    const key='fireUpgrade'+id, cost=game[key+'Cost'];
    // Source UI disables purchases for cost>=e1e9. Respect this explicit early UI boundary.
    if(cost.lt('e1e9')&&game.fire.gte(cost)){
     const before=game[key+'Bought'].toNumber();
     buyFireUpgrade(id);
     if(game[key+'Bought'].toNumber()!==before){
      purchaseCounts[id]++;
      if(first['fire'+id]===null)first['fire'+id]=seconds;
      if(events.length<24)events.push({seconds,action:'buyFireUpgrade',id,level:game[key+'Bought'].toString()});
     }
    }
   }
   if(ms%1800000===0)checkpoints.push({
    seconds_from_4h:seconds,absolute_seconds:14400+seconds,
    gold:game.gold.toString(),fire:game.fire.toString(),
    goldPerSecond:game.goldPerSecond.toString(),firePerSecond:game.firePerSecond.toString(),
    dragonStage:game.dragonStage,
    fire2:game.fireUpgrade2Bought.toString(),fire4:game.fireUpgrade4Bought.toString(),
    fire5:game.fireUpgrade5Bought.toString()
   });
  }
  scenarios.push({prior_model_fire1:initial.fire1,policy:cfg.id,priority:cfg.order,
   first,purchaseCounts,events,checkpoints,final:checkpoints.at(-1)});
 }
 function assertEqualStage3(){if(game.dragonStage!==3)throw new Error('native Dragon stage3 handler failed');}
 return scenarios;
}
ctx.extendedSeconds=extendedSeconds;
ctx.resumeSecond=resumeSecond;
const observations=JSON.parse(runInContext('JSON.stringify(('+experiment.toString()+')())',ctx,{timeout:240000}));
assert.equal(observations.length,2);
const buyer=observations.find(x=>x.policy==='buy-stage3');
const defer=observations.find(x=>x.policy==='defer-stage3');
assert.ok(buyer&&defer);
assert.equal(buyer.first.dragonStage3,119709,'Stage3 reference event time differs');
assert.equal(defer.first.dragonStage3,null);
const stage3Event=buyer.events.filter(e=>e.action==='upgradeDragon2');
const priorStage3=original.events.find(e=>e.action==='upgradeDragon2');
assert.equal(stage3Event.length,1);
assert.equal(priorStage3.seconds,stage3Event[0].seconds);
function boundedNumeric(a,b,label){
 const v=Number(a),w=Number(b),rel=Math.abs(v-w)/Math.max(1,Math.abs(w));
 assert.ok(Number.isFinite(rel)&&rel<=1e-8,label+' relative diff '+rel);
 return rel;
}
boundedNumeric(stage3Event[0].before,priorStage3.before,'Stage3 debit before');
boundedNumeric(stage3Event[0].after,priorStage3.after,'Stage3 debit after');
const checkpointDelta={};
for(const cp of buyer.checkpoints){
 const previous=original.checkpoints.find(x=>x.seconds_from_4h===cp.seconds_from_4h);
 assert.ok(previous);
 assert.equal(cp.dragonStage,previous.dragonStage);
 for(const key of ['fire2','fire4','fire5'])assert.equal(cp[key],previous[key]);
 checkpointDelta[cp.seconds_from_4h]={};
 for(const key of ['gold','fire','goldPerSecond','firePerSecond'])
  checkpointDelta[cp.seconds_from_4h][key]=boundedNumeric(cp[key],previous[key],key+' at '+cp.seconds_from_4h);
}
assert.equal(buyer.checkpoints.length,2);
assert.equal(defer.checkpoints.length,2);
assert.equal(buyer.final.dragonStage,3);
assert.equal(defer.final.dragonStage,2);
const output={game_id:'dd',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(paths.map(p=>[p,files[p].expected.sha256])),
 prior_model_reference:'games/dd/adult-dragon-savings-samples.json',
 scope:'3600s source-native Stage3 buy vs defer suffix; start reconstructed from 118800s partial source model observation',
 start_state_provenance:'reconstituted_from_118800s_checkpoint_of_injected_prior_partial_model',
 model_level:'M2',normal_play_verified:false,independent_browser_reference:false,
 constraints:{
  inheritedInitialPolicy:'single Miner purchases until Fire tab; no further Miner buys after Fire tab',
  startOriginalElapsedSeconds:14400+resumeSecond,continuationSeconds:extendedSeconds,
  scheduler:'150ms source-pinned base-rate cache; 500ms original accrual, 1 source click/s; one Fire purchase per 500ms per prioritized upgrade',
  firePurchaseUiLimit:'cost < 1e9 per pinned Fire UI, while direct native function would accept larger values',
  omitted:['whole source updateSmall/updateLarge','all non-baseline modifiers','alchemy and platinum progression','Magic','save/offline','browser UI timers'],
  goldMilestones:['2e7','1e9','1e12'],adultDragonAlreadyPurchased:true
 },
 rulesSource:rules,source_rate_block_lengths:{gold:originalGoldRateBlock.length,fire:originalFireRateBlock.length},source_initials:starts.map(x=>({fire1:x.config.fireUpgrades,final:x.final})),
 scenario_count:observations.length,checkpoints:observations.reduce((n,x)=>n+x.checkpoints.length,0),
 suffix_start:checkpoint,reference_stage3_event:priorStage3,buyer_reference_relative_differences:checkpointDelta,
 scenarios:observations};
if(process.argv.includes('--write'))require('node:fs').writeFileSync(__dirname+'/stage3-suffix-counterfactual-samples.json',JSON.stringify(output,null,2)+'\n');
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./stage3-suffix-counterfactual-samples.json'),'Stage3 suffix regression changed');
 console.log(JSON.stringify({scenarios:output.scenario_count,checkpoints:output.checkpoints,
  outcomes:observations.map(x=>({fire1:x.prior_model_fire1,policy:x.policy,
   first:x.first,levels:x.purchaseCounts,stage:x.final.dragonStage,
   gold:x.final.gold,fire:x.final.fire}))}));
}else console.log(JSON.stringify(output));
