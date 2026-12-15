'use strict';
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const files=['scripts/break_eternity.js','scripts/constants.js','scripts/magic.js'];
const fixed=Object.fromEntries(files.map(p=>[p,source('dd',p)]));
const dom=()=>({style:{},textContent:'',innerHTML:'',disabled:false});
const ctx=createContext({document:{getElementById:dom,getElementsByClassName:()=>Array.from({length:64},dom)},format:String});
for(const p of files)runInContext(fixed[p].text,ctx,{timeout:5000});
function experiment(){
 const cases=[];
 for(const layer of ['magic','sigil','holyPolyhedron']){
  const [achievement,threshold]={magic:[3,5],sigil:[7,3],holyPolyhedron:[20,2]}[layer];
  for(const level of [threshold-1,threshold]){
   for(const minerAchievement of [8,9]){
    game={gold:new Decimal(100),miners:new Decimal(10),minerCost:new Decimal(100),fire:new Decimal(100),platinum:new Decimal(100),bestPlatinumToGet:new Decimal(200),platinumUpgradesBought:[1,2,1,3,1,4,5,2,3],magic:new Decimal(20),magicToGet:new Decimal(7),unlockedAchievements:Array(32).fill(0),tomeUpgradesBought:Array(20).fill(false),minerAutoBuyMax:true};
    game.unlockedAchievements[achievement]=level;game.unlockedAchievements[0]=minerAchievement;
    for(let n=1;n<=6;n++){game['fireUpgrade'+n+'Bought']=new Decimal(2);game['fireUpgrade'+n+'Cost']=new Decimal(1000)}
    magicReset(layer);
    cases.push({layer,level,threshold,minerAchievement,after:{gold:game.gold.toString(),miners:game.miners.toString(),minerCost:game.minerCost.toString(),fire:game.fire.toString(),platinum:game.platinum.toString(),bestPlatinum:game.bestPlatinumToGet.toString(),platinumUpgrades:game.platinumUpgradesBought.slice(),magic:game.magic.toString(),minerAutoBuyMax:game.minerAutoBuyMax,fireLevels:Array.from({length:6},(_,i)=>game['fireUpgrade'+(i+1)+'Bought'].toString())}});
   }
  }
 }
 return cases;
}
const results=JSON.parse(runInContext('JSON.stringify(('+experiment.toString()+')())',ctx,{timeout:30000}));
assert.equal(results.length,12);
for(const r of results){
 const a=r.after;
 assert.equal(a.gold,'0');assert.equal(a.fire,'0');assert.equal(a.platinum,'0');assert.equal(a.bestPlatinum,'0');
 assert.equal(a.miners,r.minerAchievement>8?'1':'0');assert.equal(a.minerCost,'20');assert.equal(a.magic,'27');
 assert.equal(a.minerAutoBuyMax,true);assert.deepEqual(a.fireLevels,Array(6).fill('0'));
 assert.deepEqual(a.platinumUpgrades,r.level>=r.threshold?[1,2,1,3,1,4,5,2,3]:[0,0,1,0,0,0,5,0,0]);
}
console.log('DD_MAGIC_RESET_RETENTION='+JSON.stringify({game_id:'dd',version_id:require('./inventory.json').version_id,source_sha256:Object.fromEntries(files.map(p=>[p,fixed[p].expected.sha256])),scope:'direct magicReset callback only, not outer sigil or holyPolyhedron reset',normal_play_verified:false,automatic_balance_ready:false,results}));
