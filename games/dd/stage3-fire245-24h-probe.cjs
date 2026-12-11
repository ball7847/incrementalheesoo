'use strict';
// Extend a recorded 4h source-native DD Stage2 state through source fire2/4/5
// and original adult->elder upgrade. This is a checkpoint-injected partial
// production scheduler, NOT actual 24h browser gameplay or optimal control.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const names=['scripts/break_eternity.js','scripts/constants.js',
 'scripts/gold.js','scripts/fire.js','scripts/dragon.js','scripts/script.js'];
const from=Object.fromEntries(names.map(n=>[n,source('dd',n)]));
const deployed=from['scripts/script.js'].text;
const expr={
 goldBase:'game.goldPerSecond = game.miners.mul(game.fire.div(10).add(1).log10().mul(2).add(1))',
 goldFire2:'game.goldPerSecond = game.goldPerSecond.mul(new Decimal(1.25).pow(game.fireUpgrade2Bought.pow(0.8)))',
 goldFire4:'game.goldPerSecond = game.goldPerSecond.mul(game.fireUpgrade4Bought.pow(1.5).mul(game.miners).div(50).add(1))',
 fireBase:'game.firePerSecond = new Decimal(2).pow(game.fireUpgrade1Bought.pow(0.6))',
 fireFire5:'game.firePerSecond = game.firePerSecond.mul(game.fireUpgrade5Bought.pow(1.5).mul(game.gold.add(1).log10()).div(5).add(1))',
 fireAdult:'game.firePerSecond = game.firePerSecond.mul(100)',
 fireElder:'game.firePerSecond = game.firePerSecond.mul(10000)',
 goldAccrual:'game.gold = game.gold.add(game.goldPerSecond.div(timeDivider))',
 fireAccrual:'game.fire = game.fire.add(game.firePerSecond.div(timeDivider))'
};
for(const [k,v] of Object.entries(expr))
 assert.ok(deployed.includes(v),'deployed source expression changed: '+k);
const existing=require('./adult-dragon-savings-samples.json');
const original=existing.scenarios.find(r=>r.config.minerPolicy==='single'&&r.config.fireUpgrades);
assert.ok(original&&original.final.dragonStage===2);
const init=original.final;
const cfgs=['none','fire2-only','fire4-only','fire5-only','balanced','fire2-first'];
const ctx=createContext({document:{
 getElementById:()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}),
 getElementsByClassName:()=>Array.from({length:45},()=>({textContent:'',innerHTML:'',style:{}}))
},format:x=>String(x)});
const run=s=>runInContext(s,ctx,{timeout:5000});
for(const n of names.slice(0,5))run(from[n].text);
run('function recomputeRates(){'+expr.goldBase+';'+expr.goldFire2+';'+expr.goldFire4+';'+
 expr.fireBase+';'+expr.fireFire5+';if(game.dragonStage===3){'+expr.fireElder+';}else if(game.dragonStage===2){'+expr.fireAdult+';}}');
Object.assign(ctx,{cfgs,init,expr});
function model(){
 const records=[];
 for(const mode of cfgs){
  game={gold:new Decimal(init.gold),fire:new Decimal(init.fire),miners:new Decimal(init.miners),
   goldPerClick:new Decimal(1),goldPerSecond:new Decimal(0),firePerSecond:new Decimal(0),
   unlocks:2,dragonStage:2,platinumUpgradesBought:Array(12).fill(0),
   magicUpgradesBought:Array(20).fill(false),darkMagicUpgradesBought:Array(20).fill(false),
   fireUpgrade1Bought:new Decimal(init.fireUpgrade1),fireUpgrade1Cost:new Decimal(50),
   fireUpgrade2Bought:new Decimal(0),fireUpgrade2Cost:new Decimal(100),
   fireUpgrade4Bought:new Decimal(0),fireUpgrade4Cost:new Decimal(500),
   fireUpgrade5Bought:new Decimal(0),fireUpgrade5Cost:new Decimal(500)};
  let firstStage3=null,firstFire2=null,firstFire4=null,firstFire5=null,cycle=0;
  const checkpoints=[],events=[],hours=24;
  for(let tick=1;tick<=hours*3600*2;tick++){
   const t=14400+tick/2,timeDivider=2;
   recomputeRates();
   eval(expr.goldAccrual);eval(expr.fireAccrual);
   if(tick%2===0)produceGold();
   if(game.dragonStage===2&&game.gold.gte(1e12)){
    const goldBefore=game.gold.toString();
    upgradeDragon(2);
    assert(game.dragonStage===3,'original Stage3 purchase did not commit');
    firstStage3=t;
    events.push({action:'elderDragon',at:t,goldBefore,goldAfter:game.gold.toString()});
   }
   // Original buyFireUpgrade callback is not UI gated. Prevent non-UI
   // actions at cost>=1e9, matching original fire buttons enabled check.
   let options=[];
   if(mode==='fire2-only')options=[2];
   else if(mode==='fire4-only')options=[4];
   else if(mode==='fire5-only')options=[5];
   else if(mode==='balanced')options=[2,4,5];
   else if(mode==='fire2-first')options=[2,4,5];
   if(mode==='balanced')options=[...options.slice(cycle),...options.slice(0,cycle)];
   for(const id of options){
    const cost=game['fireUpgrade'+id+'Cost'];
    if(!cost.lt('e1e9')||!game.fire.gte(cost))continue;
    const old=game['fireUpgrade'+id+'Bought'].toNumber();
    buyFireUpgrade(id);
    assert.equal(game['fireUpgrade'+id+'Bought'].toNumber(),old+1);
    if(id===2&&firstFire2===null)firstFire2=t;
    if(id===4&&firstFire4===null)firstFire4=t;
    if(id===5&&firstFire5===null)firstFire5=t;
    if(events.filter(x=>x.action==='fire'+id).length<5)
     events.push({action:'fire'+id,at:t,level:old+1});
    if(mode==='balanced')cycle=(cycle+1)%3;
    break;
   }
   if(tick%7200===0||firstStage3!==null){
    checkpoints.push({at:t,stage:game.dragonStage,gold:game.gold.toString(),
     fire:game.fire.toString(),goldPerSecond:game.goldPerSecond.toString(),
     firePerSecond:game.firePerSecond.toString(),
     fire2:game.fireUpgrade2Bought.toString(),fire4:game.fireUpgrade4Bought.toString(),
     fire5:game.fireUpgrade5Bought.toString()});
   }
   if(firstStage3!==null)break;
  }
  recomputeRates();
  records.push({mode,firstStage3,firstFire2,firstFire4,firstFire5,
   checkpoints,events,
   final:{at:checkpoints.at(-1).at,stage:game.dragonStage,gold:game.gold.toString(),
    fire:game.fire.toString(),goldPerSecond:game.goldPerSecond.toString(),
    firePerSecond:game.firePerSecond.toString(),
    fire2:game.fireUpgrade2Bought.toString(),fire4:game.fireUpgrade4Bought.toString(),
    fire5:game.fireUpgrade5Bought.toString()}});
 }
 return records;
}
const observed=JSON.parse(runInContext('JSON.stringify(('+model.toString()+')())',
 ctx,{timeout:200000}));
assert.equal(observed.length,6);
for(const s of observed){
 assert.ok(s.final.at>14400&&s.final.at<=100800);
 if(s.firstStage3!==null)assert.equal(s.final.stage,3);
 if(s.mode==='none'){
  assert.equal(s.final.fire2,'0');assert.equal(s.final.fire4,'0');
  assert.equal(s.final.fire5,'0');
 }
}
const out={game_id:'dd',source_reference:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(names.map(n=>[n,from[n].expected.sha256])),
 start_state_provenance:'injected from previous 14400s original-callback partial growth trace, not independent normal-play save',
 source_checkpoint:{original_scope:existing.scope,
  cfg:original.config,at:14400,state:init},
 scope:'source native fire2/4/5 single buy + original Dragon Stage3 purchase, 24h post-4h Stage2 checkpoint',
 model_level:'M2',normal_play_reference:false,
 scheduler:'500ms recalc and accrual (original base expressions anchored); 1 original click/s; at most one fire purchase per half-second, UI cost<1e9 gate; stop at Stage3 or 24h horizon',
 omitted:['full 150ms updateSmall','other gold/fire multipliers','UI frames and autoplay',
  'full game initial unlock path','save/offline','platinum/magic later systems'],
 formula_source_text:expr,policies:observed};
if(process.argv.includes('--check')){
 assert.deepEqual(out,require('./stage3-fire245-24h-samples.json'),'source Stage3 fire growth divergence');
 console.log(JSON.stringify({scenarios:observed.length,
  stage3:observed.map(s=>({mode:s.mode,stage3:s.firstStage3,
   gold:s.final.gold,fire2:s.final.fire2,fire4:s.final.fire4,fire5:s.final.fire5}))}));
}else console.log(JSON.stringify(out));
