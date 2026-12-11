'use strict';
// Source-native 42s level/s1 policy transitions, not first Prestige or browser timing.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const inventory=require('./inventory.json');
const STRATEGIES=['level-only','level-and-s1','level-and-one-s1'];
const seconds=42;
function experiment(){
 const strategy=selectedPolicy,horizon=42,events=[],points=[],balanceAtTicks=[];
 let lvlPurchases=0,s1Purchases=0;
 for(let tick=1;tick<=horizon*FPS;tick++){
  updateTemp();calc(1/FPS);
  if(player.fish.gte(SHARK.cost())){
   upgradeShark(false);lvlPurchases++;
   if(events.length<160)events.push({kind:'shark-level',seconds:tick/FPS,level:player.shark_level.toString()});
  }
  if(strategy!=='level-only' &&
   (strategy==='level-and-s1'||player.shark_upg.s1.eq(0))&&canAffordSharkUpgrade('s1')){
   buySharkUpgrade('s1');s1Purchases++;
   if(events.length<160)events.push({kind:'s1',seconds:tick/FPS,level:player.shark_upg.s1.toString()});
  }
  balanceAtTicks.push(player.fish.toNumber());
  if(tick%FPS===0)points.push({seconds:tick/FPS,fish:player.fish.toString(),
   fish_gain:tmp.currency_gain.fish.toString(),shark_level:player.shark_level.toString(),
   s1:player.shark_upg.s1.toString()});
 }
 return {strategy,seconds:horizon,first_level3:events.find(x=>x.kind==='shark-level'&&x.level==='3')?.seconds??null,
  first_s1:events.find(x=>x.kind==='s1')?.seconds??null,lvlPurchases,s1Purchases,
  events,points,balanceAtTicks};
}
function play(strategy){
 const {evaluate}=boot('shark');
 evaluate('var selectedPolicy = '+JSON.stringify(strategy));
 const result=JSON.parse(evaluate('JSON.stringify(('+experiment.toString()+')())','shark-42s-native-trajectory',180000));
 assert.equal(result.points.length,seconds);
 assert.equal(result.balanceAtTicks.length,seconds*30);
 assert.equal(result.points.at(-1).seconds,seconds);
 return result;
}
const all=STRATEGIES.map(play);
const base=all[0];
assert.ok(base.first_level3!==null);
assert.equal(base.first_s1,null);
for(const s of all){
 assert.equal(s.first_level3,base.first_level3,'identical pre-s1 purchase first level3');
 if(s.strategy!=='level-only')assert.ok(s.first_s1!==null,'s1 never purchased');
}
function crossing(s){
 if(s.strategy==='level-only')return null;
 const startTick=Math.ceil(s.first_s1*30);
 for(let i=startTick;i<s.balanceAtTicks.length;i++){
  if(s.balanceAtTicks[i]>=base.balanceAtTicks[i])return (i+1)/30;
 }
 return null;
}
const output={
 game_id:'shark',version_id:inventory.version_id,
 scope:'42s original Shark VM three active action policies, native updateTemp/calc and Shark level/s1 purchase',
 game_time_seconds:seconds,frames_per_second:30,
 origin:'frozen 2026-12-10 pinned-deployment boot; original getPlayerData+temp refresh; no full browser timers',
 assumptions:['one possible Shark-level purchase decision per tick','s1 decision after level purchase in same tick',
  'one s1 policy buys once, one buys whenever affordable','other upgrade/prestige decisions excluded'],
 independent_browser_crosscheck:false,normal_play_verified:false,
 summary:all.map(s=>({
  strategy:s.strategy,first_level3:s.first_level3,first_s1:s.first_s1,
  level_purchase_count:s.lvlPurchases,s1_purchase_count:s.s1Purchases,
  fish_balance_crossover_against_level_only_seconds:crossing(s),
  final:s.points.at(-1)})),
 trajectories:all.map(s=>({strategy:s.strategy,first_level3:s.first_level3,first_s1:s.first_s1,
  level_purchase_count:s.lvlPurchases,s1_purchase_count:s.s1Purchases,
  events:s.events,checkpoints:s.points}))
};
assert.equal(output.summary.length,3);
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./early-s1-extended-samples.json'),'Shark native 42s policy outputs diverged');
 console.log(JSON.stringify({verified_shark_native_policies:3,seconds,summary:output.summary}));
}else console.log(JSON.stringify(output));
