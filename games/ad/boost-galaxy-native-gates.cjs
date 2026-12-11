'use strict';
// Original pinned Antimatter Dimensions source-natively evaluated isolated progression gates.
// No partial/two-tier simulator masquerades as a normal route to Boost/Galaxy.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const acorn=require('acorn');
const vm=require('node:vm');
const Decimal=require('break_infinity.js');
const inventory=require('./inventory.json');
const root=process.argv.find(x=>!x.startsWith('--')&&x!==process.argv[0]&&x!==process.argv[1]);
if(!root)throw Error('Usage: node games/ad/boost-galaxy-native-gates.cjs SOURCE_DIRECTORY [--check] [--write]');
assert.equal(inventory.reference_commit,'0b70035ab849f3d79c3a873e94171c62b3d08cf5');
assert.equal(require('break_infinity.js/package.json').version,'2.0.0');
const sources=['src/core/dimboost.js','src/core/galaxy.js'];
const input={};const hashes={};
for(const p of sources){
 const source=fs.readFileSync(path.join(root,p),'utf8');
 const sha=crypto.createHash('sha256').update(source).digest('hex');
 const reference=inventory.file_index.find(f=>f.path===p);
 assert.ok(reference&&sha===reference.sha256,'pinned source mismatch: '+p);
 const ast=acorn.parse(source,{ecmaVersion:'latest',sourceType:'module'});
 input[p]={text:source,ast};hashes[p]=sha;
}
function declaration(file,name){
 const s=input[file];
 const n=s.ast.body.map(x=>x.declaration??x).find(x=>x.id?.name===name);
 assert.ok(n,'missing native '+name);
 return s.text.slice(n.start,n.end);
}
const modes=[
 {id:'plain',nc10:false,nc8:false,ec5:false,ec6:false,ic1:false,ic5:false,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'normal-challenge-10',nc10:true,nc8:false,ec5:false,ec6:false,ic1:false,ic5:false,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'eternity-challenge-5',nc10:false,nc8:false,ec5:true,ec6:false,ic1:false,ic5:false,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'infinity-challenge-5-completed',nc10:false,nc8:false,ec5:false,ec6:false,ic1:false,ic5:true,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'normal-challenge-8',nc10:false,nc8:true,ec5:false,ec6:false,ic1:false,ic5:false,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'eternity-challenge-6',nc10:false,nc8:false,ec5:false,ec6:true,ic1:false,ic5:false,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'infinity-challenge-7',nc10:false,nc8:false,ec5:false,ec6:false,ic1:false,ic5:false,ic7:true,ra:false,afterInfinityGoal:false},
 {id:'infinity-challenge-1',nc10:false,nc8:false,ec5:false,ec6:false,ic1:true,ic5:false,ic7:false,ra:false,afterInfinityGoal:false},
 {id:'ra-running',nc10:false,nc8:false,ec5:false,ec6:false,ic1:false,ic5:false,ic7:false,ra:true,afterInfinityGoal:false},
 {id:'infinity-goal-exceeded',nc10:false,nc8:false,ec5:false,ec6:false,ic1:false,ic5:false,ic7:false,ra:false,afterInfinityGoal:true}
];
const dimCounts=[0,1,2,3,4,5,6,7,8,10,20];
const galaxyCounts=[0,1,2,98,99,100,101,799,800,801,1000];
function evaluateMode(mode){
 let dimAmounts=Array.from({length:8},()=>new Decimal(0));
 const context=vm.createContext({
  Decimal,Math:Object.assign(Object.create(Math),{clampMin:(v,n)=>Math.max(v,n)}),
  player:{dimensionBoosts:0,galaxies:0,break:false,
   records:{thisInfinity:{maxAM:new Decimal(mode.afterInfinityGoal?'1e400':0)}}},
  Player:{infinityGoal:new Decimal('1e308'),isInAntimatterChallenge:false},
  NormalChallenge:id=>({isRunning:id===10?mode.nc10:id===8?mode.nc8:false}),
  InfinityChallenge:id=>({isRunning:id===1?mode.ic1:id===7?mode.ic7:false,isCompleted:id===5?mode.ic5:false}),
  EternityChallenge:id=>({isRunning:id===5?mode.ec5:id===6?mode.ec6:false,reward:0}),
  Effects:{sum:()=>0,min:v=>v},InfinityUpgrade:{resetBoost:{chargedEffect:{effectOrDefault:x=>x}}},TimeStudy:()=>({effectOrDefault:x=>x}),
  RealityUpgrade:()=>({effectOrDefault:x=>x}),
  GlyphSacrifice:{power:0},GlyphAlteration:{isAdded:()=>false},
  Ra:{isRunning:mode.ra},Enslaved:{isRunning:false},
  AntimatterDimension:tier=>({get totalAmount(){return dimAmounts[tier-1]}}),
 });
 vm.runInContext('const GALAXY_TYPE={NORMAL:0,DISTANT:1,REMOTE:2};\n'+
  declaration('src/core/dimboost.js','DimBoostRequirement')+'\n'+
  declaration('src/core/galaxy.js','GalaxyRequirement')+'\n'+
  declaration('src/core/dimboost.js','DimBoost')+'\n'+
  declaration('src/core/galaxy.js','Galaxy')+'\n'+
  'globalThis.audit={DimBoost,Galaxy}',context,{timeout:5000});
 const dimensionRows=[];
 for(const boosts of dimCounts){
  context.player.dimensionBoosts=boosts;
  const req=context.audit.DimBoost.requirement;
  const canBeBought=context.audit.DimBoost.canBeBought;
  for(const offset of [-1,0,1]){
   dimAmounts[req.tier-1]=new Decimal(req.amount+offset);
   const satisfied=req.isSatisfied;
   assert.equal(satisfied,offset>=0,'DimBoost native Decimal requirement boundary');
   dimensionRows.push({boosts,tier:req.tier,requiredAmount:req.amount,
    ownedDimensionAmount:req.amount+offset,requirementSatisfied:satisfied,canBeBought});
  }
 }
 const galaxyRows=[];
 for(const galaxies of galaxyCounts){
  context.player.galaxies=galaxies;
  const req=context.audit.Galaxy.requirement;
  const type=context.audit.Galaxy.type;
  const canBeBought=context.audit.Galaxy.canBeBought;
  for(const offset of [-1,0,1]){
   dimAmounts[req.tier-1]=new Decimal(req.amount+offset);
   const satisfied=req.isSatisfied;
   assert.equal(satisfied,offset>=0,'Galaxy native Decimal requirement boundary');
   galaxyRows.push({galaxies,tier:req.tier,requiredAmount:req.amount,
    galaxyType:type,ownedDimensionAmount:req.amount+offset,
    requirementSatisfied:satisfied,canBeBought});
  }
 }
 return {mode:mode.id,dimensionRows,galaxyRows};
}
const results=modes.map(evaluateMode);
assert.equal(results.length,10);
assert.equal(results.reduce((n,r)=>n+r.dimensionRows.length,0),330);
assert.equal(results.reduce((n,r)=>n+r.galaxyRows.length,0),330);
const plain=results[0];
assert.deepEqual(plain.dimensionRows.filter(x=>x.ownedDimensionAmount===x.requiredAmount).slice(0,7).map(x=>[x.tier,x.requiredAmount]),[[4,20],[5,20],[6,20],[7,20],[8,20],[8,35],[8,50]]);
assert.deepEqual(plain.galaxyRows.filter(x=>x.ownedDimensionAmount===x.requiredAmount).slice(0,3).map(x=>x.requiredAmount),[80,140,200]);
assert.ok(results.find(x=>x.mode==='normal-challenge-8').galaxyRows.every(x=>!x.canBeBought));
assert.ok(results.find(x=>x.mode==='eternity-challenge-6').galaxyRows.every(x=>!x.canBeBought));
assert.ok(results.find(x=>x.mode==='ra-running').dimensionRows.every(x=>!x.canBeBought));
const output={game_id:'ad',version_id:inventory.reference_commit,
 source_sha256:hashes,model_level:'M1',evidence_level:'E2',
 scope:'isolated original class getters DimBoost/Galaxy requirements, Decimal thresholds, canBeBought flags in synthetic challenge contexts; NOT source game progress, reset effects or UI',
 normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,
 input:{dimensionBoostCounts:dimCounts,galaxyCounts,modes:modes.map(x=>x.id),offsets:[-1,0,1]},
 cases:660,results};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./boost-galaxy-native-gates-samples.json'),'AD native requirement changes');
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/boost-galaxy-native-gates-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('AD_BOOST_GALAXY_NATIVE_GATES='+JSON.stringify({
 cases:output.cases,plain:{
  dim:plain.dimensionRows.filter(x=>x.ownedDimensionAmount===x.requiredAmount).map(x=>[x.boosts,x.tier,x.requiredAmount,x.canBeBought]),
  galaxy:plain.galaxyRows.filter(x=>x.ownedDimensionAmount===x.requiredAmount).map(x=>[x.galaxies,x.tier,x.requiredAmount,x.galaxyType,x.canBeBought])
 },modes:results.map(r=>({mode:r.mode,canBoost:r.dimensionRows.filter(x=>x.canBeBought).length,
 canGalaxy:r.galaxyRows.filter(x=>x.canBeBought).length}))}));
if(process.argv.includes('--emit-json')){
 console.log('AD_BOOST_GALAXY_META='+JSON.stringify({...output,results:undefined}));
 for(const row of output.results)console.log('AD_BOOST_GALAXY_MODE='+JSON.stringify(row));
}
