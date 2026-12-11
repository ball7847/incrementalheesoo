'use strict';
// Pinned original Shark VM, experimental 10Hz player decisions, 240 game seconds.
// Compare repeat s1 purchases against exactly one s2 purchase when available.
// Never claim native browser 30FPS timing or first-Prestige completion.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const inventory=require('./inventory.json');
const prior=require('./prestige-continuation-120s-samples.json');
const HORIZON=240, FPS_EXPERIMENT=10;
const policies=[
 {id:'repeat-s1-only',buyS2:false},
 {id:'repeat-s1-first-s2',buyS2:true}
];
function experiment(){
 const p=policy,events=[],checkpoints=[];
 let s1Purchases=0,s2Purchases=0,levelPurchases=0;
 const first={level3:null,level5:null,level7:null,level10:null,s2:null,prestigeReady:null};
 const mark=(event,t,detail={})=>{events.push({event,seconds:t,...detail});};
 for(let tick=1;tick<=horizon*fps;tick++){
  const t=tick/fps;
  updateTemp();calc(1/fps);
  if(player.fish.gte(SHARK.cost())){
   const old=player.shark_level.toString();
   upgradeShark(false);levelPurchases++;
   for(const n of [3,5,7,10])if(player.shark_level.eq(n)&&first['level'+n]===null)
      first['level'+n]=t,mark('shark-level-'+n,t,{from:old});
  }
  if(canAffordSharkUpgrade('s1')){
    buySharkUpgrade('s1');s1Purchases++;
    if(s1Purchases===1)mark('first-s1',t);
  }
  if(p.buyS2&&s2Purchases===0&&canAffordSharkUpgrade('s2')){
    const before=player.fish.toString(),price=SHARK_UPGRADES.s2.cost(E(0)).toString();
    buySharkUpgrade('s2');s2Purchases++;
    first.s2=t;mark('first-s2',t,{level:player.shark_level.toString(),price,
      fishBefore:before,fishAfter:player.fish.toString()});
  }
  if(RESETS.prestige.require&&first.prestigeReady===null){
    first.prestigeReady=t;mark('prestige-gate',t,{totalFish:player.total_fish.toString()});
  }
  if(tick===1||tick%(fps*10)===0||tick===horizon*fps){
    checkpoints.push({seconds:t,fish:player.fish.toString(),
      totalFish:player.total_fish.toString(),sharkLevel:player.shark_level.toString(),
      s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),
      fishRate:tmp.currency_gain.fish.toString(),
      prestigeReady:RESETS.prestige.require});
  }
 }
 return {policy:p.id,first,actions:{level:levelPurchases,s1:s1Purchases,s2:s2Purchases},
  events,checkpoints,final:checkpoints.at(-1)};
}
function play(p){
 const {evaluate}=boot('shark');
 evaluate('var policy='+JSON.stringify(p)+'; var horizon='+HORIZON+'; var fps='+FPS_EXPERIMENT);
 const result=JSON.parse(evaluate('JSON.stringify(('+experiment.toString()+')())','shark-native-first-s2-240s',210000));
 assert.equal(result.checkpoints.length,25);
 return result;
}
const scenarios=policies.map(play);
const base=scenarios[0],variant=scenarios[1];
assert.equal(base.first.level3,variant.first.level3);
assert.equal(base.first.level5,variant.first.level5);
assert.equal(base.first.level7,variant.first.level7);
assert.equal(base.actions.s2,0);
assert.ok(variant.actions.s2<=1);
if(variant.first.s2!==null){
 assert.equal(variant.actions.s2,1);
 assert.ok(variant.first.level7!==null);
 assert.ok(variant.first.s2>=variant.first.level7);
 const p=variant.events.find(x=>x.event==='first-s2');
 assert.ok(p && Number(p.fishBefore)>=Number(p.price));
}
const ref=prior.policies.find(x=>x.id==='s1-repeat').final;
const checkpoint=base.checkpoints.find(x=>x.seconds===120);
assert.ok(ref&&checkpoint);
const output={game_id:'shark',version_id:inventory.version_id,
 source_reference:'SHA-pinned original updateTemp/calc/upgradeShark/buySharkUpgrade/RESETS.prestige.require',
 scope:'240 game seconds, two constrained 10Hz source-native purchase policies; second policy buys first s2 when affordable',
 start_state_provenance:'game_initialization',model_level:'M2',
 scheduler:{fps:FPS_EXPERIMENT,horizonSeconds:HORIZON,purchasesPerTick:'1 Shark level, 1 s1, optionally first s2'},
 excluded:['normal browser 30FPS tick','other early upgrades and research','automatic purchases','offline/save','Prestige payout and reset'],
 independent_reference_crosscheck:false,normal_play_verified:false,automatic_balance_ready:false,
 calibration:{
  reference:'games/shark/prestige-continuation-120s-samples.json',
  referenceFps:30,experimentalFps:FPS_EXPERIMENT,seconds:120,
  referenceFish:ref.fish,coarseFish:checkpoint.fish,
  referenceLevel:ref.level,coarseLevel:checkpoint.sharkLevel,
  referenceS1:ref.s1,coarseS1:checkpoint.s1,
  note:'cross-scheduler sensitivity only; not an independent reference trace'},
 policies:scenarios};
console.log('SHARK_S2_240S_SUMMARY='+JSON.stringify({calibration:output.calibration,
 summary:scenarios.map(s=>({policy:s.policy,first:s.first,actions:s.actions,final:s.final}))}));
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./first-s2-240s-10hz-samples.json'));
 console.log('SHARK_S2_240S_CHECK_OK');
}else if(process.argv.includes('--emit-json')){
 console.log('SHARK_S2_240S_NATIVE_JSON='+JSON.stringify(output));
}
