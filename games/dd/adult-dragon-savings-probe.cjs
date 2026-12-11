'use strict';
// Partial 4h savings path to adult Dragon with source-anchored Gold/Fire production.
// Time schedule and order are experimental, not entire browser updateSmall/updateLarge.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const files=['scripts/break_eternity.js','scripts/constants.js','scripts/gold.js','scripts/fire.js','scripts/dragon.js','scripts/script.js'];
const from=Object.fromEntries(files.map(p=>[p,source('dd',p)]));
const script=from['scripts/script.js'].text;
const goldRate='game.goldPerSecond = game.miners.mul(game.fire.div(10).add(1).log10().mul(2).add(1))';
const fireRate='game.firePerSecond = new Decimal(2).pow(game.fireUpgrade1Bought.pow(0.6))';
const adultFire='if (game.dragonStage == 2) game.firePerSecond = game.firePerSecond.mul(100)';
const goldAccrual='game.gold = game.gold.add(game.goldPerSecond.div(timeDivider))';
const fireAccrual='if (game.unlocks >= 1) game.fire = game.fire.add(game.firePerSecond.div(timeDivider))';
for(const [k,v] of Object.entries({goldRate,fireRate,adultFire,goldAccrual,fireAccrual}))
 assert.ok(script.includes(v),'source early production changed: '+k);
const ctx=createContext({
 document:{getElementById:()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}),
  getElementsByClassName:()=>Array.from({length:32},()=>({textContent:'',innerHTML:'',style:{}}))},
 format:x=>String(x)
});
ctx.addUnlock=()=>{ctx.game.unlocks+=1;};
for(const file of files.slice(0,5))runInContext(from[file].text,ctx,{timeout:5000});
const options=[];
for(const minerPolicy of ['single','bulk'])
 for(const fireUpgrades of [false,true])
  options.push({minerPolicy,fireUpgrades,adultDragon:true});
Object.assign(ctx,{options,goldRate,fireRate,adultFire,goldAccrual,fireAccrual});
function experiment(){
 const scenarios=[];
 for(const cfg of options){
  game={gold:new Decimal(0),goldPerClick:new Decimal(1),goldPerSecond:new Decimal(0),
   fire:new Decimal(0),firePerSecond:new Decimal(0),miners:new Decimal(0),minerCost:new Decimal(20),
   platinumUpgradesBought:Array(12).fill(0),magicUpgradesBought:Array(20).fill(false),
   fireUpgrade1Bought:new Decimal(0),fireUpgrade1Cost:new Decimal(50),dragonStage:1,unlocks:0};
  const events=[],checkpoints=[],first={dragon:null,fireTab:null,adult:null,fire1:null,miner10:null,miner50:null};
  for(let ms=50;ms<=14400000;ms+=50){
   if(ms%150===0){
    eval(goldRate);eval(fireRate);
    if(game.dragonStage===2)eval(adultFire);
   }
   if(ms%500!==0)continue;
   const second=ms/1000,timeDivider=2;
   eval(goldAccrual);eval(fireAccrual);
   if(ms%1000===0)produceGold();
   // Unlock first, upgrades second, and purchase Miner last. Explicit experiment policy.
   if(game.unlocks===0&&game.gold.gte(200)){
    unlockDragon();first.dragon=second;events.push({seconds:second,action:'unlockDragon'});
   }
   if(game.unlocks===1&&game.gold.gte(5000)){
    buyFireUpgrades();first.fireTab=second;events.push({seconds:second,action:'buyFireUpgrades'});
   }
   if(cfg.adultDragon&&game.unlocks>=2&&game.dragonStage===1&&game.gold.gte(2500000)){
    upgradeDragon(1);first.adult=second;events.push({seconds:second,action:'adultDragon'});
   }
   if(cfg.fireUpgrades&&game.unlocks>=2&&game.fire.gte(game.fireUpgrade1Cost)){
    const before=game.fireUpgrade1Bought.toNumber();buyFireUpgrade(1);
    if(first.fire1===null)first.fire1=second;
    if(before!==game.fireUpgrade1Bought.toNumber()&&events.filter(e=>e.action==='fireUpgrade1').length<10)
     events.push({seconds:second,action:'fireUpgrade1',level:game.fireUpgrade1Bought.toNumber()});
   }
   if(game.unlocks<2){if(cfg.minerPolicy==='single')buyMiner();else buyMaxMiners();}
   if(first.miner10===null&&game.miners.gte(10))first.miner10=second;
   if(first.miner50===null&&game.miners.gte(50))first.miner50=second;
   if(ms%120000===0)checkpoints.push({seconds:second,unlocks:game.unlocks,dragonStage:game.dragonStage,
    gold:game.gold.toString(),miners:game.miners.toString(),fire:game.fire.toString(),
    fireUpgrade1:game.fireUpgrade1Bought.toString(),goldPerSecond:game.goldPerSecond.toString(),
    firePerSecond:game.firePerSecond.toString()});
  }
  scenarios.push({config:cfg,first,final:checkpoints[checkpoints.length-1],checkpoints,events});
 }
 return scenarios;
}
const observed=JSON.parse(runInContext('JSON.stringify(('+experiment.toString()+')())',ctx,{timeout:180000}));
assert.equal(observed.length,4);
for(const row of observed){
 assert.equal(row.checkpoints.length,120);
 assert.equal(row.final.seconds,14400);
 assert.ok(row.first.adult!==null,'adult Dragon not reached in savings path');
 assert.equal(row.final.dragonStage,2);
 assert.ok(Number(row.final.miners)>=10);
 if(!row.config.fireUpgrades)assert.equal(row.final.fireUpgrade1,'0');
 
}
const result={game_id:'dd',source_reference:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(files.map(p=>[p,from[p].expected.sha256])),
 scope:'four_14400s_source_native_save_after_fire_tab_adult_dragon_trajectories',
 methodology:'150ms base Gold/Fire cache, 500ms accrual, manual click 1s; Miner single/bulk purchases stop immediately after Fire tab unlock (unlocks=2); optional Fire upgrade1; adult Dragon purchased as soon as Gold >=2500000. Other modifiers and complete UI excluded.',
 model_assumptions:{goldClickPerSecond:1,minerPurchasesEveryMsBeforeFireTab:500,stopMinerPurchasesAtUnlocks:2,fireUpgrade1EnabledByUnlocks:2,adultDragonEnabledByUnlocks:2},
 scenarios:observed};
if(process.argv.includes('--check')){
 const pinned=require('./adult-dragon-savings-samples.json');
 assert.deepEqual(result,pinned,'source-based 14400s savings paths diverged');
 console.log(JSON.stringify({scenarios:4,checkpoints:480,endings:observed.map(x=>({
 config:x.config,first:x.first,unlocks:x.final.unlocks,dragon:x.final.dragonStage,miners:x.final.miners,fireUpgrade1:x.final.fireUpgrade1}))}));
}else console.log(JSON.stringify(result));
