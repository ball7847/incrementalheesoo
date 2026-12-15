'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm'),acorn=require('acorn');
const root=process.argv[2];
if(!root)throw Error('SOURCE_DIRECTORY required');
const inventory=require('./inventory.json');
assert.equal(inventory.reference_commit,'0b70035ab849f3d79c3a873e94171c62b3d08cf5');
const files=['autobuyer','dimboost-autobuyer','galaxy-autobuyer'];
const hashes={}, declarations=[];
for(const file of files){
 const p='src/core/autobuyers/'+file+'.js',s=fs.readFileSync(path.join(root,p),'utf8');
 const hash=crypto.createHash('sha256').update(s).digest('hex');
 assert.equal(hash,inventory.file_index.find(x=>x.path===p).sha256);
 hashes[p]=hash;
 for(const node of acorn.parse(s,{sourceType:'module',ecmaVersion:'latest'}).body){
  if(node.declaration?.type==='ClassDeclaration')declarations.push(s.slice(node.declaration.start,node.declaration.end));
 }
}
const events=[], state={money:100,fast:false,keep:false,blocked:false,challenge:true};
const context=vm.createContext({
 player:{auto:{autobuyersOn:true,dimBoost:{isActive:true,interval:1000,cost:1,lastTick:0},galaxy:{isActive:true,interval:1000,cost:1,lastTick:0}},records:{realTimePlayed:0},galaxies:0},
 Player:{defaultStart:{auto:{dimBoost:{interval:1000},galaxy:{interval:1000}}}},
 Pelle:{isDisabled:()=>state.blocked},NormalChallenge:()=>({isCompleted:state.challenge}),
 BreakInfinityUpgrade:{autobuyerSpeed:{get isBought(){return state.fast}},autobuyMaxDimboosts:{isBought:false}},
 EternityMilestone:{keepAutobuyers:{get isReached(){return state.keep}},autobuyMaxGalaxies:{isReached:false}},
 PelleUpgrade:{keepAutobuyers:{canBeApplied:false}},
 Currency:{infinityPoints:{purchase:n=>{if(state.money<n)return false;state.money-=n;return true}}},
 Achievement:()=>({tryUnlock(){}}),GameUI:{update(){}},
 DimBoost:{canBeBought:true,requirement:{isSatisfied:true},purchasedBoosts:0},Galaxy:{canBeBought:true,requirement:{isSatisfied:true}},
 PRESTIGE_EVENT:{ANTIMATTER_GALAXY:1,INFINITY:2},requestDimensionBoost:v=>events.push(['boost',v]),requestGalaxyReset:(v,n)=>events.push(['galaxy',v,n])
});
const run=s=>vm.runInContext(s,context,{timeout:5000});
run('Math.clampMin=(a,b)=>Math.max(a,b);'+declarations.join('\n')+'\nvar boost=new DimBoostAutobuyerState(), galaxy=new GalaxyAutobuyerState();');
const cases=[];
for(const [time,expected] of [[999,false],[1000,true],[1001,true]]){
 run('player.records.realTimePlayed='+time);assert.equal(run('Boolean(boost.canTick)'),expected);cases.push({time,expected});
}
run('player.records.realTimePlayed=1000;boost.limitDimBoosts=false;boost.tick()');
assert.equal(run('boost.data.lastTick'),1000);assert.deepEqual(events,[['boost',false]]);
assert.equal(run('Boolean(boost.canTick)'),false);
state.challenge=false;run('player.records.realTimePlayed=3000');assert.equal(run('Boolean(boost.canTick)'),false);
state.challenge=true;state.blocked=true;assert.equal(run('Boolean(boost.canTick)'),false);
state.blocked=false;run('player.auto.autobuyersOn=false');assert.equal(run('Boolean(boost.canTick)'),false);
run('player.auto.autobuyersOn=true;boost.isActive=false');assert.equal(run('Boolean(boost.canTick)'),false);
run('boost.isActive=true');assert.equal(run('Boolean(boost.canTick)'),true);
const upgrade=[];
for(let i=0;i<6;i++){
 run('boost.upgradeInterval(false)');upgrade.push({interval:run('boost.data.interval'),cost:run('boost.data.cost'),remaining:state.money});
}
assert.deepEqual(upgrade.map(x=>x.interval),[600,360,216,129.6,100,100]);
assert.deepEqual(upgrade.map(x=>x.cost),[2,4,8,16,32,32]);
assert.equal(state.money,69);
state.fast=true;assert.equal(run('boost.interval'),50);
state.keep=true;run('boost.reset()');assert.equal(run('boost.data.interval'),100);
state.keep=false;run('boost.reset()');assert.equal(run('boost.data.interval'),1000);assert.equal(run('boost.data.cost'),1);
run('boost.data.lastTick=123;boost.resetTick(PRESTIGE_EVENT.ANTIMATTER_GALAXY)');assert.equal(run('boost.data.lastTick'),0);
run('galaxy.data.lastTick=123;galaxy.resetTick(PRESTIGE_EVENT.ANTIMATTER_GALAXY)');assert.equal(run('galaxy.data.lastTick'),123);
run('galaxy.resetTick(PRESTIGE_EVENT.INFINITY)');assert.equal(run('galaxy.data.lastTick'),0);
console.log('AD_AUTOBUYER_CLOCK='+JSON.stringify({game_id:'ad',source_sha256:hashes,clock_cases:cases,upgrade,events,scope:'isolated original classes with external state and purchase/reset stubs',normal_play_verified:false,automatic_balance_ready:false}));
