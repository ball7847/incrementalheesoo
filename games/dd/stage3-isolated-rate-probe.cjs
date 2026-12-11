'use strict';
// Pinned DD original rate blocks at one *identical* state with only Dragon stage toggled.
// Isolated function comparison, never a new gameplay path or transition.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const paths=['scripts/break_eternity.js','scripts/constants.js','scripts/gold.js','scripts/fire.js','scripts/dragon.js','scripts/script.js'];
const files=Object.fromEntries(paths.map(p=>[p,source('dd',p)]));
const script=files['scripts/script.js'].text;
const expectedGold='game.goldPerSecond = game.miners.mul(game.fire.div(10).add(1).log10().mul(2).add(1))';
const expectedFire='if (game.voidMagicUpgradesBought[5]) {game.firePerSecond = game.gold}';
const goldStart=script.indexOf(expectedGold),goldEnd=script.indexOf('if (game.unlocks >= 3) game.goldPerSecond',goldStart);
const fireStart=script.indexOf(expectedFire),fireEnd=script.indexOf('document.getElementById("fire").textContent =',fireStart);
assert.ok(goldStart>=0&&goldEnd>goldStart&&fireStart>=0&&fireEnd>fireStart);
const originalGoldRateBlock=script.slice(goldStart,goldEnd);
const originalFireRateBlock=script.slice(fireStart,fireEnd);
assert.ok(originalFireRateBlock.includes('else if (game.dragonStage == 2) game.firePerSecond = game.firePerSecond.mul(100)'));
assert.ok(originalFireRateBlock.includes('else if (game.dragonStage == 3) game.firePerSecond = game.firePerSecond.mul(10000)'));
const source48=require('./stage3-48h-native-samples.json');
const reference=source48.scenarios[0];
const point=reference.checkpoints.find(x=>x.seconds_from_4h===118800);
assert.ok(point&&point.dragonStage===2);
const start=source48.source_initials[0].final;
const ctx=createContext({document:{
 getElementById:()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}),
 getElementsByClassName:()=>Array.from({length:32},()=>({textContent:'',innerHTML:'',style:{},disabled:false,src:''}))
},format:x=>String(x)});
for(const p of paths.slice(0,5))runInContext(files[p].text,ctx,{timeout:5000});
ctx.point=point;ctx.start=start;ctx.originalGoldRateBlock=originalGoldRateBlock;ctx.originalFireRateBlock=originalFireRateBlock;
const value=JSON.parse(runInContext(`(function(){
const D=Decimal;
game={gold:new D(point.gold),goldPerClick:new D(1),goldPerSecond:new D(point.goldPerSecond),
 fire:new D(point.fire),firePerSecond:new D(point.firePerSecond),
 miners:new D(start.miners),minerCost:new D(20),
 fireUpgrade1Bought:new D(start.fireUpgrade1),
 platinumUpgradesBought:Array(12).fill(0),magicUpgradesBought:Array(20).fill(false),
 darkMagicUpgradesBought:Array(20).fill(false),voidMagicUpgradesBought:Array(20).fill(false),
 holyTetrahedronUpgradesBought:Array(16).fill(false),
 challengesActive:false,selectedChallenges:[],inHell:false,unlocks:2,
 dragonStage:2,dragonTimeSpent:new D(0),dragonTimeCooldown:0,
 dragonTimeEffect:new D(1),dragonFood:new D(0),dragonFeedCost:new D(10000)};
for(const id of [2,3,4,5,6])game['fireUpgrade'+id+'Bought']=new D(
 [2,4,5].includes(id)?point['fire'+id]:0);
function rateAt(stage){
 game.dragonStage=stage;
 eval(originalGoldRateBlock);eval(originalFireRateBlock);
 return {dragonStage:stage,firePerSecond:game.firePerSecond.toString(),
   goldPerSecond:game.goldPerSecond.toString()};
}
return JSON.stringify({stage2:rateAt(2),stage3:rateAt(3),
 ratio:game.firePerSecond.toString()});
})()`,ctx,{timeout:12000}));
const stage2=Number(value.stage2.firePerSecond),stage3=Number(value.stage3.firePerSecond);
const ratio=stage3/stage2;
assert.ok(Number.isFinite(ratio)&&Math.abs(ratio-100)<=1e-10,'source-native Stage3 base rate multiplier changed');
const goldRel=Math.abs(Number(value.stage3.goldPerSecond)-Number(value.stage2.goldPerSecond))/
 Math.max(1,Number(value.stage2.goldPerSecond));
assert.ok(goldRel<=1e-12,'same-state Gold source block should not change with DragonStage alone');
const output={game_id:'dd',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(paths.map(p=>[p,files[p].expected.sha256])),
 provenance:'same recorded 118800s partial model checkpoint; no purchases/time/ticks in this experiment',
 experiment:'original source Gold/Fire rate expressions with only dragonStage toggled 2 vs 3',
 model_level:'M1',evidence_level:'E2',normal_play_verified:false,automatic_balance_ready:false,
 stage2:value.stage2,stage3:value.stage3,fireRateRatio:ratio,goldRateRelativeDifference:goldRel};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./stage3-isolated-rate-samples.json'));
if(process.argv.includes('--write'))require('node:fs').writeFileSync(__dirname+'/stage3-isolated-rate-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('DD_STAGE3_RATE_ISOLATION='+JSON.stringify(output));
