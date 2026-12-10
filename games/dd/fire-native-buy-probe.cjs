'use strict';
// Pinned deployed break_eternity + constants + fire.js: compare two native purchase commands.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source}=require('../tpt/source-audit.cjs');
const ctx=createContext({document:{
 getElementById:()=>({textContent:'',innerHTML:'',style:{}}),
 getElementsByClassName:()=>Array.from({length:20},()=>({style:{},innerHTML:''}))},
 format:(x)=>String(x)});
const scriptPaths=['scripts/break_eternity.js','scripts/constants.js','scripts/fire.js'];
for(const p of scriptPaths)runInContext(source('dd',p).text,ctx,{timeout:5000});
const funds=[0,49,50,99,100,149,150,499,500,999,1000,2000,10000,100000,1000000,100000000];
const data=JSON.parse(runInContext(`JSON.stringify((()=>{
 function initialize(funds){
  game={fire:new Decimal(funds),magicUpgradesBought:[]};
  for(let x=1;x<=6;x++){
   game['fireUpgrade'+x+'Bought']=new Decimal(0);
   game['fireUpgrade'+x+'Cost']=new Decimal(fireUpgradeInitialCosts[x]);
  }
 }
 const observations=[];
 for(let x=1;x<=6;x++)for(const funds of ${JSON.stringify(funds)}){
  initialize(funds);let i=0;
  for(;i<250;i++){
   const before=game['fireUpgrade'+x+'Bought'].toNumber();
   buyFireUpgrade(x);
   if(before===game['fireUpgrade'+x+'Bought'].toNumber())break;
  }
  const single={level:game['fireUpgrade'+x+'Bought'].toNumber(),
   fire:game.fire.toString(),next:game['fireUpgrade'+x+'Cost'].toString(),calls:i+1};
  initialize(funds);
  fireBuyMax(x);
  const bulk={level:game['fireUpgrade'+x+'Bought'].toNumber(),
   fire:game.fire.toString(),next:game['fireUpgrade'+x+'Cost'].toString()};
  const levelDiff=single.level-bulk.level;
  observations.push({upgrade:x,initialFire:funds,single,bulk,levelDiff});
 }
 return observations;
})())`,ctx,{timeout:180000}));
assert.equal(data.length,96);
assert.ok(data.every(x=>x.single.level>=0&&x.bulk.level>=0));
const perUpgrade=Array.from({length:6},(_,i)=>{
 const x=i+1,sub=data.filter(x1=>x1.upgrade===x);
 const divergences=sub.filter(d=>d.levelDiff!==0);
 return {upgrade:x,samples:sub.length,differentLevels:divergences.length,
  firstMismatch:divergences[0]??null,
  maxSingleMinusBulk:Math.max(...sub.map(d=>d.levelDiff)),
  minSingleMinusBulk:Math.min(...sub.map(d=>d.levelDiff))};
});
const output={game_id:'dd',source_reference:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(scriptPaths.map(p=>[p,source('dd',p).expected.sha256])),
 scope:'six native Fire upgrade buyFireUpgrade vs fireBuyMax x 16 isolated Fire balances; initial level0 and other modifiers absent',
 inputs:{funds,upgrades:[1,2,3,4,5,6]},observations:data,perUpgrade};
if(process.argv.includes('--check')){
 const pinned=require('./fire-native-buy-samples.json');
 assert.deepEqual(output,pinned,'pinned original Fire purchase behavior diverged');
 console.log(JSON.stringify({observations:data.length,divergent:data.filter(x=>x.levelDiff!==0).length,perUpgrade}));
}else console.log(JSON.stringify(output));
