'use strict';
// Pinned Antimatter Dimensions original requestDimensionBoost/requestGalaxyReset
// and softReset/galaxyReset execution, with explicit neutral external stubs.
// Synthetic holdings: NEVER a normal-play path or browser evidence.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const acorn=require('acorn');
const vm=require('node:vm');
const Decimal=require('break_infinity.js');
const inventory=require('./inventory.json');
const root=process.argv.find(x=>!x.startsWith('--')&&x!==process.argv[0]&&x!==process.argv[1]);
if(!root)throw Error('Usage: node games/ad/boost-galaxy-native-reset.cjs SOURCE_DIRECTORY [--check] [--write]');
assert.equal(inventory.reference_commit,'0b70035ab849f3d79c3a873e94171c62b3d08cf5');
assert.equal(require('break_infinity.js/package.json').version,'2.0.0');
const filenames=['src/core/dimboost.js','src/core/galaxy.js'];
const contents={};const hashes={};
for(const name of filenames){
 const str=fs.readFileSync(path.join(root,name),'utf8');
 const sha=crypto.createHash('sha256').update(str).digest('hex');
 const ref=inventory.file_index.find(x=>x.path===name);
 assert.ok(ref&&sha===ref.sha256,'pinned source hash changed: '+name);
 hashes[name]=sha;contents[name]={str,ast:acorn.parse(str,{sourceType:'module',ecmaVersion:'latest'})};
}
function nativeDecl(filename,name){
 const src=contents[filename];
 const x=src.ast.body.map(a=>a.declaration??a).find(a=>a.id?.name===name);
 assert.ok(x,'pinned source declaration absent: '+name);
 return src.str.slice(x.start,x.end);
}
const nativeCode=[
 'const GALAXY_TYPE={NORMAL:0,DISTANT:1,REMOTE:2}',
 nativeDecl(filenames[0],'DimBoostRequirement'),nativeDecl(filenames[1],'GalaxyRequirement'),
 nativeDecl(filenames[0],'DimBoost'),nativeDecl(filenames[1],'Galaxy'),
 nativeDecl(filenames[0],'softReset'),nativeDecl(filenames[0],'skipResetsIfPossible'),
 nativeDecl(filenames[0],'requestDimensionBoost'),
 nativeDecl(filenames[1],'galaxyReset'),nativeDecl(filenames[1],'requestGalaxyReset'),
 'globalThis.audit={DimBoost,Galaxy,softReset,requestDimensionBoost,requestGalaxyReset}'
].join(';\n');
function auditCase({id,kind,owned,boosts=0,galaxies=0,nc8=false,ra=false}){
 const dimAmounts=Array.from({length:8},()=>new Decimal(0));
 const calls={antimatterReset:0,dimensionsReset:0,tickspeedReset:0,challengeReset:0,events:[],tutorial:[]};
 let antimatter=new Decimal(1e12);
 const noBonus={isBought:false,canBeApplied:false};
 const zeroUpgrade={...noBonus,chargedEffect:{effectOrDefault:v=>v}};
 const math=Object.assign(Object.create(Math),{clampMin:(v,n)=>Math.max(v,n),clampMax:(v,n)=>Math.min(v,n)});
 const ctx=vm.createContext({
  Decimal,DC:{D0:new Decimal(0)},Math:math,player:{dimensionBoosts:boosts,galaxies,break:false,
   records:{thisInfinity:{maxAM:new Decimal(0)}},sacrificed:new Decimal(0),
   requirementChecks:{infinity:{noSacrifice:false},permanent:{emojiGalaxies:0}}},
  Player:{infinityGoal:new Decimal('1e308'),infinityLimit:new Decimal('1e308'),isInAntimatterChallenge:false},
  NormalChallenge:n=>({isRunning:n===8&&nc8}),
  InfinityChallenge:()=>({isRunning:false,isCompleted:false,reward:0}),
  EternityChallenge:()=>({isRunning:false,reward:0}),
  Effects:{sum:()=>0,min:v=>v},
  InfinityUpgrade:{resetBoost:zeroUpgrade,skipReset1:noBonus,skipReset2:noBonus,
   skipReset3:noBonus,skipResetGalaxy:noBonus},
  TimeStudy:()=>({effectOrDefault:v=>v}),
  RealityUpgrade:()=>({effectOrDefault:v=>v,isLockingMechanics:false}),
  GlyphAlteration:{isAdded:()=>false},GlyphSacrifice:{power:0},
  Ra:{isRunning:ra},Enslaved:{isRunning:false},
  AntimatterDimension:tier=>({get totalAmount(){return dimAmounts[tier-1]}}),
  AntimatterDimensions:{reset:()=>{calls.dimensionsReset++;dimAmounts.fill(new Decimal(0));}},
  Currency:{antimatter:{
   gt:n=>antimatter.gt(n),
   reset:()=>{calls.antimatterReset++;antimatter=new Decimal(10);},
   bumpTo:n=>{if(antimatter.lt(n))antimatter=new Decimal(n);},
   startingValue:new Decimal(10)
  }},
  EventHub:{dispatch:(...args)=>calls.events.push(args[0])},
  GAME_EVENT:{DIMBOOST_BEFORE:'DIMBOOST_BEFORE',DIMBOOST_AFTER:'DIMBOOST_AFTER',
   GALAXY_RESET_BEFORE:'GALAXY_RESET_BEFORE',GALAXY_RESET_AFTER:'GALAXY_RESET_AFTER'},
  resetChallengeStuff:()=>{calls.challengeReset++;},
  resetTickspeed:()=>{calls.tickspeedReset++;},
  Pelle:{isDoomed:false},PelleUpgrade:{dimBoostResetsNothing:noBonus,galaxyNoResetDimboost:noBonus},
  Perk:{antimatterNoReset:noBonus},
  Achievement:()=>({isUnlocked:false,canBeApplied:false}),
  BreakInfinityUpgrade:{autobuyMaxDimboosts:noBonus},
  RealityMilestone:{},EternityMilestone:{autobuyMaxGalaxies:{isReached:false}},
  Tutorial:{turnOffEffect:n=>calls.tutorial.push(n)},
  TUTORIAL_STATE:{DIMBOOST:'DIMBOOST',GALAXY:'GALAXY'},
  Notations:{current:'standard'},Notation:{emoji:'emoji'}
 });
 vm.runInContext(nativeCode,ctx,{timeout:5000});
 const requested=kind==='boost'?ctx.audit.DimBoost.requirement:ctx.audit.Galaxy.requirement;
 dimAmounts[requested.tier-1]=new Decimal(owned);
 const satisfied=requested.isSatisfied;
 const allowed=kind==='boost'?ctx.audit.DimBoost.canBeBought:ctx.audit.Galaxy.canBeBought;
 const before={boosts:ctx.player.dimensionBoosts,galaxies:ctx.player.galaxies,
  antimatter:antimatter.toString(),tier:requested.tier,
  required:requested.amount,owned,requirementSatisfied:satisfied,canBeBought:allowed};
 const result=kind==='boost'?
  ctx.audit.requestDimensionBoost(false):ctx.audit.requestGalaxyReset(false);
 const after={boosts:ctx.player.dimensionBoosts,galaxies:ctx.player.galaxies,
  antimatter:antimatter.toString(),tierOwned:dimAmounts[requested.tier-1].toString(),
  noSacrifice:ctx.player.requirementChecks.infinity.noSacrifice,
  sacrificed:ctx.player.sacrificed.toString()};
 return {id,kind,before,returned:result===undefined?'undefined':result,after,calls};
}
const cases=[
 {id:'boost-below-requirement',kind:'boost',owned:19},
 {id:'boost-exact-requirement',kind:'boost',owned:20},
 {id:'boost-above-requirement',kind:'boost',owned:21},
 {id:'boost-blocked-ra',kind:'boost',owned:20,ra:true},
 {id:'galaxy-below-requirement',kind:'galaxy',owned:79},
 {id:'galaxy-exact-requirement',kind:'galaxy',owned:80},
 {id:'galaxy-resets-existing-boosts',kind:'galaxy',owned:80,boosts:4},
 {id:'galaxy-blocked-nc8',kind:'galaxy',owned:80,nc8:true}
];
const results=cases.map(auditCase);
const get=id=>results.find(x=>x.id===id);
for(const id of ['boost-below-requirement','boost-blocked-ra','galaxy-below-requirement','galaxy-blocked-nc8']){
 const r=get(id);
 assert.equal(r.calls.dimensionsReset,0,'blocked reset had side effects '+id);
 assert.equal(r.calls.antimatterReset,0);
 assert.equal(r.before.boosts,r.after.boosts);
 assert.equal(r.before.galaxies,r.after.galaxies);
}
for(const id of ['boost-exact-requirement','boost-above-requirement']){
 const r=get(id);
 assert.equal(r.before.required,20);
 assert.equal(r.before.tier,4);
 assert.equal(r.after.boosts,1);
 assert.equal(r.after.galaxies,0);
 assert.equal(r.after.antimatter,'10');
 assert.equal(r.calls.dimensionsReset,1);
 assert.equal(r.calls.tickspeedReset,1);
 assert.equal(r.calls.antimatterReset,1);
 assert.deepEqual(r.calls.events,['DIMBOOST_BEFORE','DIMBOOST_AFTER']);
}
for(const id of ['galaxy-exact-requirement','galaxy-resets-existing-boosts']){
 const r=get(id);
 assert.equal(r.before.required,80);
 assert.equal(r.before.tier,8);
 assert.equal(r.after.boosts,0);
 assert.equal(r.after.galaxies,1);
 assert.equal(r.after.antimatter,'10');
 assert.equal(r.after.noSacrifice,true);
 assert.equal(r.calls.dimensionsReset,1);
 assert.equal(r.calls.antimatterReset,1);
 assert.equal(r.calls.tickspeedReset,1);
 assert.deepEqual(r.calls.events,['GALAXY_RESET_BEFORE','DIMBOOST_BEFORE','DIMBOOST_AFTER','GALAXY_RESET_AFTER']);
}
const output={game_id:'ad',version_id:inventory.reference_commit,source_sha256:hashes,
 model_level:'M1',evidence_level:'E3',normal_play_verified:false,automatic_balance_ready:false,
 scope:'original pinned requestDimensionBoost/requestGalaxyReset -> softReset/galaxyReset at injected dimension amounts, neutral external implementations mocked; not full engine / human time',
 source_functions:['DimBoost.requirement','Galaxy.requirement','requestDimensionBoost',
  'requestGalaxyReset','softReset','skipResetsIfPossible','galaxyReset'],
 external_mocks:['AntimatterDimensions.reset','Currency.antimatter','resetTickspeed',
  'resetChallengeStuff','EventHub','Tutorial','challenge/perk/achievement bonuses'],
 cases:results};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./boost-galaxy-native-reset-samples.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/boost-galaxy-native-reset-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('AD_BOOST_GALAXY_NATIVE_RESET='+JSON.stringify(output));
