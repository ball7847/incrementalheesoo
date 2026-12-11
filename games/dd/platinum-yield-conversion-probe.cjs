'use strict';
// Evaluate the verbatim source updateSmall Platinum yield branch for conditions
// unlocks==3, no other late-game modifiers, then native platinumConvert().
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const paths=['scripts/break_eternity.js','scripts/constants.js','scripts/script.js','scripts/alchemy.js'];
const pinned=Object.fromEntries(paths.map(path=>[path,source('dd',path)]));
const original=pinned['scripts/script.js'].text;
const start='game.platinumToGet = game.gold.add(1).log2()';
const end='game.platinumToGet = game.platinumToGet.floor()';
const i=original.indexOf(start),j=original.indexOf(end,i);
assert.ok(i>=0&&j>i,'original updateSmall yield branch missing');
assert.equal(original.indexOf(start,i+1),-1,'duplicate source yield branch');
const sourceSnippet=original.slice(i,j+end.length);
const ctx=createContext({document:{getElementById:()=>({disabled:false,innerHTML:'',textContent:''}),
 getElementsByClassName:()=>Array.from({length:32},()=>({style:{},textContent:'',innerHTML:''}))},format:x=>String(x)});
for(const path of ['scripts/break_eternity.js','scripts/constants.js','scripts/alchemy.js'])runInContext(pinned[path].text,ctx,{timeout:5000});
ctx.sourceSnippet=sourceSnippet;
const golds=['1000','1000000','20000000','1000000000','1000000000000'];
const fireLevels=[0,1,2,3];
const rows=[];
for(const gold of golds)for(const level of fireLevels){
 const config={gold,level};
 const code=`game={
 gold:new Decimal(${JSON.stringify(gold)}),
 platinum:new Decimal(0),platinumToGet:new Decimal(0),
 bestPlatinumToGet:new Decimal(0),fireUpgrade6Bought:new Decimal(${level}),
 unlocks:3,uraniumUpgradesBought:Array(5).fill(0),
 blueSigilUpgradesBought:Array.from({length:2},()=>new Decimal(0)),
 holyTetrahedronUpgradesBought:Array(5).fill(false),
 blueFireUpgradesBought:Array.from({length:3},()=>new Decimal(0)),
 darkMagicUpgradesBought:Array(13).fill(false),
 challengesActive:false,selectedChallenges:[],inHell:false,currentHellLayer:0,
 platinumConvertCooldown:0
};`;
 runInContext(code,ctx,{timeout:5000});
 runInContext(sourceSnippet,ctx,{timeout:5000});
 const before=JSON.parse(runInContext('JSON.stringify({gold:game.gold.toString(),platinumToGet:game.platinumToGet.toString(),fireUpgrade6Bought:game.fireUpgrade6Bought.toString()})',ctx));
 runInContext('platinumConvert()',ctx,{timeout:5000});
 const after=JSON.parse(runInContext('JSON.stringify({gold:game.gold.toString(),platinum:game.platinum.toString(),cooldown:game.platinumConvertCooldown})',ctx));
 assert.equal(after.gold,'0');
 assert.equal(after.platinum,before.platinumToGet);
 assert.equal(after.cooldown,3);
 rows.push({input:config,before,after});
}
for(let i=0;i<golds.length;i++){
 const group=rows.slice(i*fireLevels.length,(i+1)*fireLevels.length);
 assert.equal(new Set(group.map(x=>x.before.gold)).size,1);
 for(let k=1;k<group.length;k++)assert.ok(Number(group[k].before.platinumToGet)>Number(group[k-1].before.platinumToGet),'native increased fire6 should raise Platinum on positive gold');
}
const output={game_id:'dd',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(paths.map(path=>[path,pinned[path].expected.sha256])),
 source_execution:'exact source updateSmall Platinum yield statements extracted and evaluated with late-game modifiers disabled; original platinumConvert called',
 start_state_provenance:'injected',time_to_event_verified:false,
 model_level:'M1',normal_play_verified:false,automatic_balance_ready:false,
 golds,fireLevels,cases:rows.length,rows};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./platinum-yield-conversion-samples.json'));
console.log('DD_PLATINUM_NATIVE_YIELD='+JSON.stringify(output));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/platinum-yield-conversion-samples.json',JSON.stringify(output,null,2)+'\n');
