'use strict';
// Original DD Fire2/4/5 purchase commands and exact pinned-script early modifiers
// on an injected prior 4h source-partial trajectory. Not full updateSmall/updateLarge.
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
const starts=require('./adult-dragon-savings-samples.json').scenarios.filter(x=>x.config.minerPolicy==='single'&&x.config.fireUpgrades===true);
assert.equal(starts.length,1);
for(const s of starts)assert.equal(s.final.dragonStage,2);
const ctx=createContext({document:{
 getElementById:()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}),
 getElementsByClassName:()=>Array.from({length:32},()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}))
},format:x=>String(x)});
for(const p of paths.slice(0,5))runInContext(files[p].text,ctx,{timeout:5000});
const strategies=[{id:'2-4-5',order:[2,4,5]}];
ctx.rules=rules;ctx.originalGoldRateBlock=originalGoldRateBlock;ctx.originalFireRateBlock=originalFireRateBlock;
ctx.strategies=strategies;ctx.starts=starts.map(x=>({
 fire1:x.config.fireUpgrades,start:x.final}));
const baseline=require('./stage3-long-horizon-samples.json');
const extendedSeconds=48*3600;
function experiment(){
 const scenarios=[];
 for(const initial of starts)for(const cfg of strategies){
  const sourceInitial=initial.start,D=Decimal;
  game={gold:new D(sourceInitial.gold),goldPerClick:new D(1),goldPerSecond:new D(0),
   fire:new D(sourceInitial.fire),firePerSecond:new D(0),
   miners:new D(sourceInitial.miners),minerCost:new D(20),
   fireUpgrade1Bought:new D(sourceInitial.fireUpgrade1),
   platinumUpgradesBought:Array(12).fill(0),magicUpgradesBought:Array(20).fill(false),
   darkMagicUpgradesBought:Array(20).fill(false),voidMagicUpgradesBought:Array(20).fill(false),
   holyTetrahedronUpgradesBought:Array(16).fill(false),
   challengesActive:false,selectedChallenges:[],inHell:false,
   dragonStage:2,unlocks:2,dragonTimeSpent:new D(0),dragonTimeCooldown:0,
   dragonTimeEffect:new D(1),dragonFood:new D(0),dragonFeedCost:new D(10000)};
  for(let x=1;x<=6;x++){
   if(x!==1)game['fireUpgrade'+x+'Bought']=new D(0);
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
   const seconds=ms/1000,timeDivider=2;
   eval(rules.goldAccrual);eval(rules.fireAccrual);
   if(ms%1000===0)produceGold();
   recordMilestones(seconds);
   if(game.dragonStage===2&&game.gold.gte('1e12')){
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
const observations=JSON.parse(runInContext('JSON.stringify(('+experiment.toString()+')())',ctx,{timeout:1200000}));
assert.equal(observations.length,1);
assert.equal(observations[0].first.dragonStage3,119709,'source Stage3 first reachability drift');
const stage3Event=observations[0].events.filter(e=>e.action==='upgradeDragon2');
assert.equal(stage3Event.length,1,'expected exactly one real Stage3 transition');
assert.equal(stage3Event[0].seconds,119709);
assert.ok(Math.abs((Number(stage3Event[0].before)-1e12)-Number(stage3Event[0].after))<0.01,'Stage3 Gold debit differs from original source');
for(const x of observations){
 assert.equal(x.checkpoints.length,96);
 assert.equal(x.final.seconds_from_4h,172800);
 assert.equal(x.final.dragonStage,3,'source Dragon Stage3 must persist');
 const previous=baseline.scenarios.find(b=>b.prior_model_fire1===x.prior_model_fire1&&b.policy===x.policy);
 assert.ok(previous);
 for(const earlier of previous.checkpoints){
   if(earlier.seconds_from_4h%1800!==0)continue;
   const again=x.checkpoints.find(c=>c.seconds_from_4h===earlier.seconds_from_4h);
   assert.deepEqual(again,earlier,'prior 4h pinned source prefix drift '+x.policy+' fire1='+x.prior_model_fire1);
 }
 for(const event of previous.events)assert.deepEqual(x.events.find(e=>e.seconds===event.seconds&&e.action===event.action&&e.id===event.id),event,'source purchase event changed');
 for(const id of [2,4,5])if(!x.priority.includes(id))assert.equal(x.purchaseCounts[id],0);
 if(x.first.dragonStage3!==null)assert.equal(x.final.dragonStage,3);
 else assert.equal(x.final.dragonStage,2);
}
const output={game_id:'dd',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(paths.map(p=>[p,files[p].expected.sha256])),
 prior_model_reference:'games/dd/adult-dragon-savings-samples.json',
 scope:'single partial source-native 48h post-adult Dragon trajectory; original Fire2/4/5 and native Stage3 transition if reachable, pinned 16h source prefix compared against 4-policy reference',
 start_state_provenance:'injected_from_14400s_partial_model',
 model_level:'M2',normal_play_verified:false,independent_browser_reference:false,
 constraints:{
  inheritedInitialPolicy:'single Miner purchases until Fire tab; no further Miner buys after Fire tab',
  startOriginalElapsedSeconds:14400,continuationSeconds:172800,
  scheduler:'150ms source-pinned base-rate cache; 500ms original accrual, 1 source click/s; one Fire purchase per 500ms per prioritized upgrade',
  firePurchaseUiLimit:'cost < 1e9 per pinned Fire UI, while direct native function would accept larger values',
  omitted:['whole source updateSmall/updateLarge','all non-baseline modifiers','alchemy and platinum progression','Magic','save/offline','browser UI timers'],
  goldMilestones:['2e7','1e9','1e12'],adultDragonAlreadyPurchased:true
 },
 rulesSource:rules,source_rate_block_lengths:{gold:originalGoldRateBlock.length,fire:originalFireRateBlock.length},source_initials:starts.map(x=>({fire1:x.config.fireUpgrades,final:x.final})),
 scenario_count:observations.length,checkpoints:observations.reduce((n,x)=>n+x.checkpoints.length,0),
 scenarios:observations};
if(process.argv.includes('--write'))require('node:fs').writeFileSync(__dirname+'/stage3-48h-native-samples.json',JSON.stringify(output,null,2)+'\n');
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./stage3-48h-native-samples.json'),'stage3 48h pinned source regression changed');
 console.log(JSON.stringify({scenarios:output.scenario_count,checkpoints:output.checkpoints,
  outcomes:observations.map(x=>({fire1:x.prior_model_fire1,policy:x.policy,
   first:x.first,levels:x.purchaseCounts,stage:x.final.dragonStage,
   gold:x.final.gold,fire:x.final.fire}))}));
}else console.log(JSON.stringify(output));
