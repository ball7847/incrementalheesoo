'use strict';
// Follow the original 240s 10Hz Shark baseline with explicit s1 stop-and-save
// strategies. Source-native *partial* VM; never a browser-play 30FPS claim.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const inventory=require('./inventory.json');
const predecessor=require('./first-s2-240s-10hz-samples.json');
const FPS_EXPERIMENT=10,HORIZON=320;
const policies=[
 {id:'s1-forever',stopS1At:null,buyS2:false},
 {id:'s1-stop120-s2once',stopS1At:120,buyS2:true},
 {id:'s1-stop240-s2once',stopS1At:240,buyS2:true}
];
function experiment(){
 const p=chosen,events=[],checkpoints=[];
 let levelBuys=0,s1Buys=0,s2Buys=0;
 const first={level5:null,level6:null,level7:null,s2:null,prestigeReady:null};
 for(let tick=1;tick<=maxSeconds*fps;tick++){
  const t=tick/fps;
  updateTemp();calc(1/fps);
  if(player.fish.gte(SHARK.cost())){
   upgradeShark(false);levelBuys++;
   for(const v of [5,6,7])if(player.shark_level.eq(v)&&first['level'+v]===null){
    first['level'+v]=t;
    events.push({at:t,type:'level'+v});
   }
  }
  if((p.stopS1At===null||t<=p.stopS1At)&&canAffordSharkUpgrade('s1')){
   buySharkUpgrade('s1');s1Buys++;
  }
  if(p.buyS2&&s2Buys===0&&canAffordSharkUpgrade('s2')){
   const before=player.fish.toString(),level=player.shark_level.toString(),
     price=SHARK_UPGRADES.s2.cost(E(0)).toString();
   buySharkUpgrade('s2');s2Buys++;
   first.s2=t;
   events.push({at:t,type:'first-s2',before,level,price,after:player.fish.toString()});
  }
  if(RESETS.prestige.require&&first.prestigeReady===null){
   first.prestigeReady=t;
   events.push({at:t,type:'prestige-ready',totalFish:player.total_fish.toString()});
  }
  if(tick===1||tick%(10*fps)===0){
   checkpoints.push({seconds:t,fish:player.fish.toString(),
    totalFish:player.total_fish.toString(),sharkLevel:player.shark_level.toString(),
    s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),
    fishRate:tmp.currency_gain.fish.toString(),prestigeReady:RESETS.prestige.require});
  }
 }
 return {policy:p.id,stopS1At:p.stopS1At,first,
  actions:{levelBuys,s1Buys,s2Buys},events,checkpoints,final:checkpoints.at(-1)};
}
const results=policies.map(p=>{
 const {evaluate}=boot('shark');
 evaluate('var chosen='+JSON.stringify(p)+';var maxSeconds='+HORIZON+';var fps='+FPS_EXPERIMENT);
 const x=JSON.parse(evaluate('JSON.stringify(('+experiment.toString()+')())','shark-s2-reserve-320s',210000));
 assert.equal(x.checkpoints.length,33);
 return x;
});
const reference=predecessor.policies[0].checkpoints.find(x=>x.seconds===240);
assert.ok(reference);
for(const r of results){
 const at120=r.checkpoints.find(x=>x.seconds===120);
 assert.ok(at120);
}
for(const name of ['s1-forever','s1-stop240-s2once']){
 const r=results.find(x=>x.policy===name);
 const at240=r.checkpoints.find(x=>x.seconds===240);
 assert.deepEqual(at240,reference,'240s original source start drift: '+name);
}
for(const r of results){
 const event=r.events.find(e=>e.type==='first-s2');
 assert.equal(r.actions.s2Buys,event?1:0);
 if(event){
  assert.ok(r.first.level7!==null&&r.first.s2>=r.first.level7);
  assert.ok(Number(event.before)>=Number(event.price));
  assert.ok(Number(event.level)>=7);
 }
}
const output={
 game_id:'shark',version_id:inventory.version_id,
 scope:'320 game seconds, 10Hz source-native policy decisions with s1 reserve strategies and first s2 original purchase',
 start_state_provenance:'game_initialization',model_level:'M2',
 source_reference:'pinned original Shark getPlayerData/updateTemp/calc/Shark/s1/s2/Prestige gate',
 scheduler:{Hz:FPS_EXPERIMENT,seconds:HORIZON,levelBuyPerTick:1,s1BuyPerTick:1,firstS2BuyPerTick:1},
 normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,
 omitted:['full browser 30FPS','manual actions and human reaction','other upgrades/research','full automation','offline and save','Prestige reset'],
 regression_reference:'games/shark/first-s2-240s-10hz-samples.json',
 policies:results};
console.log('SHARK_S2_RESERVE_320S_SUMMARY='+JSON.stringify(results.map(r=>({policy:r.policy,
 first:r.first,actions:r.actions,final:r.final}))));
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./first-s2-reserve-320s-10hz-samples.json'));
 console.log('SHARK_S2_RESERVE_320S_CHECK_OK');
}else if(process.argv.includes('--emit-json')){
 console.log('SHARK_S2_RESERVE_320S_NATIVE_JSON='+JSON.stringify(output));
}
