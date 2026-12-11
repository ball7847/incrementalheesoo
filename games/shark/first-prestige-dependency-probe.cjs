'use strict';
// Execute the pinned Shark source gate/cost/purchase functions directly.
// Injected threshold states are NOT a normal path to first Prestige.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const inventory=require('./inventory.json');
const {evaluate}=boot('shark');
const input=[
 {upgrade:'s1',levelGate:3},
 {upgrade:'s2',levelGate:7},
 {upgrade:'s3',levelGate:15}
];
const states=JSON.parse(evaluate(`JSON.stringify((()=>{
 const rows=[];
 for(const item of ${JSON.stringify(input)}){
  const upg=SHARK_UPGRADES[item.upgrade],basePrice=upg.cost(E(0));
  for(const lvl of [item.levelGate-1,item.levelGate]){
   for(const [tag,factor] of [['below',0.99],['at',1],['above',1.01]]){
    player=getPlayerData();reloadTemp();for(let n=0;n<4;n++)updateTemp();
    player.shark_level=E(lvl);
    player.fish=basePrice.mul(factor);
    updateTemp();
    const before=player.fish.toString();
    const ready=canAffordSharkUpgrade(item.upgrade);
    const req=upg.req(),unl=upg.unl();
    const price=upg.cost(player.shark_upg[item.upgrade]).toString();
    buySharkUpgrade(item.upgrade);
    rows.push({upgrade:item.upgrade,requiredSharkLevel:item.levelGate,
      sharkLevel:lvl,fundsTag:tag,initialCost:basePrice.toString(),
      price,req,unl,affordable:ready,
      levelAfter:player.shark_upg[item.upgrade].toString(),
      fishBefore:before,fishAfter:player.fish.toString()});
   }
  }
 }
 return rows;
})())`,'shark-gates-native',180000));
assert.equal(states.length,18);
for(const r of states){
 assert.equal(r.req,r.sharkLevel>=r.requiredSharkLevel);
 assert.equal(r.unl,true);
 const expected=r.req&&r.fundsTag!=='below';
 assert.equal(r.affordable,expected,`unexpected ${r.upgrade} ${r.sharkLevel} ${r.fundsTag}`);
 assert.equal(r.levelAfter,expected?'1':'0');
 if(!expected)assert.equal(r.fishAfter,r.fishBefore);
}
const prestigeThresholds=JSON.parse(evaluate(`JSON.stringify((()=>{
 const rows=[];
 for(const exponent of [35,36,37,40]){
  player=getPlayerData();reloadTemp();for(let n=0;n<4;n++)updateTemp();
  player.total_fish=E('1e'+exponent);
  updateTemp();
  rows.push({exponent,
   canPrestige:RESETS.prestige.require,
   reward:CURRENCIES.prestige.gain.toString(),
   firstPrestigeBonus:player.prestige.times});
 }
 return rows;
})())`,'shark-prestige-threshold-native',180000));
assert.equal(prestigeThresholds.length,4);
for(const r of prestigeThresholds){
 assert.equal(r.canPrestige,r.exponent>=36);
 assert.equal(r.reward==='0',r.exponent<36);
}
const output={
 game_id:'shark',version_id:inventory.version_id,
 source_reference:'pinned official Shark feature/shark.js, feature/resets.js, modules/currency.js',
 scope:'injected level/funds boundary states and cumulative Fish reward gate, original VM native calls',
 start_state_provenance:'injected',
 model_level:'M0',
 normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,
 omitted:['level 7/15 reachable progression','research and concurrent upgrade policies','time to first Prestige','browser UI','offline and save'],
 purchaseStates:states,prestigeThresholds,
 summary:{
  purchase_states:states.length,prestige_threshold_states:prestigeThresholds.length,
  upgrades:input.map(u=>({id:u.upgrade,requiredSharkLevel:u.levelGate,
    first_cost:states.find(s=>s.upgrade===u.upgrade).initialCost})),
  first_prestige_cumulative_fish:'1e36'
 }
};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./first-prestige-dependency-samples.json'),'original Shark source gates changed');
 console.log(JSON.stringify({verified:'original source s1/s2/s3 and Prestige',...output.summary}));
}else console.log('SHARK_PRESTIGE_DEPENDENCY_JSON='+JSON.stringify(output));
