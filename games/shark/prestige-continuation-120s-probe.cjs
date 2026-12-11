'use strict';
// Extend fresh Shark VM's source-native first 42s to a bounded first-Prestige decision.
// ALL events are from original updateTemp/calc/buy/reset calls; fixed 30Hz decisions
// are experiment policies, not observed browser input or human completion time.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const pinned=require('./early-s1-extended-samples.json');
const inventory=require('./inventory.json');
const FPS_EXPERIMENT=30;
const HORIZON=120;
const POLICIES=[
 {id:'level-only',s1:'none',prestige:'never'},
 {id:'s1-once',s1:'once',prestige:'never'},
 {id:'s1-repeat',s1:'repeat',prestige:'never'},
 {id:'s1-repeat-reset-first',s1:'repeat',prestige:'first'}
];
function experiment(){
 const policy=chosenPolicy;
 const times={firstLevel3:null,firstS1:null,firstPrestigeAvailable:null,firstPrestige:null,secondPrestigeAvailable:null,secondPrestige:null};
 const checkpoints=[],events=[];
 let levelBuys=0,s1Buys=0,prestigeResets=0;
 const emit=(type,t,extra={})=>{if(events.length<200)events.push({type,t,...extra});};
 for(let tick=1;tick<=horizon*FPS;tick++){
  const t=tick/FPS;
  updateTemp();calc(1/FPS);
  if(player.fish.gte(SHARK.cost())){
   const old=player.shark_level.toString();
   upgradeShark(false);levelBuys++;
   if(player.shark_level.eq(3)&&times.firstLevel3===null)times.firstLevel3=t;
   if(levelBuys<=20)emit('level',t,{from:old,to:player.shark_level.toString()});
  }
  if(policy.s1!=='none' && (policy.s1==='repeat'||player.shark_upg.s1.eq(0)) && canAffordSharkUpgrade('s1')){
   buySharkUpgrade('s1');s1Buys++;
   if(times.firstS1===null)times.firstS1=t;
   if(s1Buys<=20)emit('s1',t,{level:player.shark_upg.s1.toString()});
  }
  // Native gate uses cumulative Fish. Only refresh derived Prestige gain
  // when the gate is actually reached, avoiding a second refresh each tick.
  if(RESETS.prestige.require){
   updateTemp();
   if(times.firstPrestigeAvailable===null)times.firstPrestigeAvailable=t;
   if(prestigeResets===1&&times.secondPrestigeAvailable===null)times.secondPrestigeAvailable=t;
   const enough=policy.prestige==='first'||(policy.prestige==='two'&&CURRENCIES.prestige.gain.gte(2));
   if(enough&&prestigeResets<2){
    const gained=CURRENCIES.prestige.gain.toString();
    const prior=player.prestige.shards.toString();
    RESETS.prestige.reset(false);
    prestigeResets++;
    if(prestigeResets===1)times.firstPrestige=t;else times.secondPrestige=t;
    emit('prestige',t,{gained,shardsBefore:prior,shardsAfter:player.prestige.shards.toString(),
      totalFishAfter:player.total_fish.toString(),levelAfter:player.shark_level.toString()});
    if(!player.total_fish.eq(0)||!player.shark_level.eq(0))throw Error('native Prestige reset did not clear Fish progress');
   }
  }
  if(tick===42*FPS || tick% (10*FPS)===0 || tick===horizon*FPS){
   checkpoints.push({seconds:t,fish:player.fish.toString(),totalFish:player.total_fish.toString(),
    fishGain:tmp.currency_gain.fish.toString(),level:player.shark_level.toString(),
    s1:player.shark_upg.s1.toString(),prestigeShards:player.prestige.shards.toString(),
    prestigeTimes:player.prestige.times,prestigeReady:RESETS.prestige.require});
  }
 }
 return {id:policy.id,times,levelBuys,s1Buys,prestigeResets,
  events,checkpoints,final:checkpoints.at(-1)};
}
function play(policy){
 const {evaluate}=boot('shark');
 evaluate('var chosenPolicy='+JSON.stringify(policy)+';var horizon='+HORIZON+';');
 const result=JSON.parse(evaluate('JSON.stringify(('+experiment.toString()+')())','shark-native-prestige-120s',210000));
 assert.equal(result.checkpoints.length,13); // 10s..120s and additional 42s
 return result;
}
const outcomes=POLICIES.map(play);
for(const s of outcomes){
 const key=s.id==='level-only'?'level-only':s.id==='s1-once'?'level-and-one-s1':'level-and-s1';
 const previous=pinned.summary.find(x=>x.strategy===key);
 const checkpoint=s.checkpoints.find(x=>x.seconds===42);
 assert.ok(checkpoint);
 // First 42 seconds must preserve previous source-native purchase decisions.
 assert.equal(s.times.firstLevel3,previous.first_level3);
 if(s.id==='level-only'||s.id==='s1-once'||s.id==='s1-repeat')assert.equal(s.times.firstS1,previous.first_s1);
 assert.equal(checkpoint.level,previous.final.shark_level);
 assert.equal(checkpoint.s1,previous.final.s1);
 assert.ok(Math.abs(Number(checkpoint.fish)-Number(previous.final.fish))
   <=1e-8*Math.max(1,Math.abs(Number(previous.final.fish))),
   '42s native Fish balance differs from pinned source observation for '+s.id);
 assert.ok(s.prestigeResets<=2);
 if(s.times.firstPrestige!==null){
  assert.ok(s.times.firstPrestigeAvailable!==null&&s.times.firstPrestige>=s.times.firstPrestigeAvailable);
  assert.equal(s.prestigeResets>0,true);
 }
 if(s.times.secondPrestige!==null)assert.ok(s.times.secondPrestige>=s.times.firstPrestige);
 if(s.id==='level-only'||s.id==='s1-once'||s.id==='s1-repeat')assert.equal(s.prestigeResets,0);
}
const output={
 game_id:'shark',version_id:inventory.version_id,scope:'first 120s source-native VM with constrained level/s1 purchases and conditional native Prestige',
 start_state_provenance:'game_initialization',model_level:'M2',
 independent_reference_crosscheck:false,normal_play_verified:false,automatic_balance_ready:false,
 scheduler:{frameRate:FPS_EXPERIMENT,seconds:HORIZON,player_decisions:'once per tick, level first, then s1, then optional Prestige'},
 omitted:['actual browser input and timer scheduling','research strategy beyond early s1','automation purchases','offline','save/load','full first-Core progression'],
 policies:outcomes};
console.log('SHARK_PRESTIGE_120S_RESULT='+JSON.stringify({game_id:output.game_id,version_id:output.version_id,
 scope:output.scope,start_state_provenance:output.start_state_provenance,model_level:output.model_level,
 normal_play_verified:false,automatic_balance_ready:false,
 summary:outcomes.map(x=>({policy:x.id,times:x.times,levelBuys:x.levelBuys,s1Buys:x.s1Buys,prestigeResets:x.prestigeResets,final:x.final}))}));
if(process.argv.includes('--emit-json'))console.log('SHARK_NATIVE_JSON='+JSON.stringify(output));
if(process.argv.includes('--check')){
 const stored=require('./prestige-continuation-120s-samples.json');
 assert.deepEqual(output,stored,'source-native 120s Prestige trajectories drifted');
 console.log('SHARK_PRESTIGE_120S_CHECK_OK');
}else if(process.argv.includes('--full'))console.log(JSON.stringify(output,null,2));
