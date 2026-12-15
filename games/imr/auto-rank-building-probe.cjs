'use strict';
const assert = require('node:assert/strict');
const {boot} = require('../shark-imr.cjs');
const {evaluate:ev} = boot('imr');
const cases = [];
function fresh() {
  ev('player=getPlayerData(); resetTemp(); tmp.el=new Proxy({}, {get:()=>new Proxy({}, {get:()=>()=>{}})}); for(let i=0;i<4;i++)updateTemp()');
}
function snapshot() {
  return JSON.parse(ev('JSON.stringify({mass:player.mass.toString(),rank:player.ranks.rank.toString(),muscler:player.build.mass_1.amt.toString(),auto:!!player.build.mass_1.auto})'));
}
for (const [name,setup,expected] of [
 ['initial','', [false,false,false,false,true]],
 ['rp5','player.mainUpg.rp=[5]',[true,false,false,false,true]],
 ['rp6','player.mainUpg.rp=[6]',[false,true,false,false,true]],
 ['atom5','player.mainUpg.atom=[5]',[false,false,true,false,true]],
 ['infinity','tmp.inf_unl=true',[true,true,true,true,true]]
]) {
 fresh(); ev(setup);
 const actual=JSON.parse(ev('JSON.stringify(RANKS.names.map(x=>!!RANKS.autoUnl[x]()))'));
 assert.deepEqual(actual,expected,name);
 cases.push({name,actual});
}
const ranks=[];
for(const keep of [false,true]){
 fresh();
 ev('player.mass=E(100); player.build.mass_1.amt=E(2); player.build.mass_1.auto=true; player.mainUpg.rp='+JSON.stringify(keep?[4,5]:[5])+'; updateTemp()');
 const before=snapshot();
 assert.equal(ev('tmp.ranks.rank.can'),true);
 ev('RANKS.bulk("rank")');
 const after=snapshot();
 assert.ok(ev('player.ranks.rank.gt(0)'));
 assert.equal(after.mass,keep?'100':'0');
 assert.equal(after.muscler,keep?'2':'0');
 assert.equal(after.auto,true);
 ranks.push({keep,before,after});
}
const buildings=[];
for(const [name,rank,upgrades,auto,noSpend,expected] of [
 ['locked',0,[3],true,false,false],
 ['no_auto_unlock',1,[],true,false,false],
 ['toggle_off',1,[3],false,false,false],
 ['paid',1,[3],true,false,true],
 ['free',1,[3],true,true,true]
]){
 fresh();
 ev('player.ranks.rank=E('+rank+'); player.mass=E(100); player.mainUpg.rp='+JSON.stringify(upgrades)+'; player.mainUpg.bh='+JSON.stringify(noSpend?[1]:[])+'; player.build.mass_1.auto='+auto+'; updateTemp()');
 const before=snapshot();
 ev('BUILDINGS.tick()');
 const after=snapshot();
 assert.equal(ev('player.build.mass_1.amt.gt(0)'),expected,name);
 if(!expected||noSpend)assert.equal(after.mass,before.mass,name);
 if(expected&&!noSpend)assert.ok(Number(after.mass)<Number(before.mass),name);
 buildings.push({name,before,after});
}
console.log('IMR_AUTO_RANK_REPORT='+JSON.stringify({game_id:'imr',source_commit:'be018c7d0864c3a9710724ee287075b9a479a822',rank_unlock_cases:cases,rank_bulk_cases:ranks,building_tick_cases:buildings,normal_play_verified:false,automatic_balance_ready:false}));
