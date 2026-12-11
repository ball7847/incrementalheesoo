'use strict';
// Native VM sparse-event audit. Original calc/updates/purchases/reset,
// aggregated dt between conservative candidate boundaries. NOT browser replay.
// No fixture is certified until this probe has executed successfully.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const projection=require('./prestige-projection-samples.json');
const prefix=require('./first-s2-reserve-320s-10hz-samples.json').policies.find(p=>p.policy==='s1-stop120-s2once');
function experiment(config){
 const fps=10,end=7200*fps,split=320*fps;
 const checkpoints=[],first={level15:null,firstS3:null,prestigeReady:null};
 const actions={level:0,s1:0,s2:0,s3:0};
 let tick=0,steps=0,previousIdleRate=null;
 const prefixPolicy={s1Cap:null,stopS1At:120,s2Cap:1,s3Cap:0};
 const allows=(v,cap)=>cap===null||v.lt(cap);
 const currentPolicy=(t)=>t<=320?prefixPolicy:config;
 const cap1=p=>player.shark_upg.s3.gt(0)&&Object.hasOwn(p,'s1AfterS3Cap')?p.s1AfterS3Cap:p.s1Cap;
 const snap=(t)=>({seconds:t,fish:player.fish.toString(),totalFish:player.total_fish.toString(),
  sharkLevel:player.shark_level.toString(),s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),
  s3:player.shark_upg.s3.toString(),fishRate:tmp.currency_gain.fish.toString(),prestigeReady:RESETS.prestige.require});
 const cp=new Set([1,...Array.from({length:32},(_,i)=>(i+1)*100)]);
 const later=[...cp].sort((a,b)=>a-b);
 const eligible=(id,p,t)=>{
  const u=SHARK_UPGRADES[id],v=player.shark_upg[id];
  if(tmp.su_locked[u.curr]||u.unl&&!u.unl()||u.req&&!u.req())return false;
  if(id==='s1')return allows(v,cap1(p))&&(p.stopS1At===null||t<=p.stopS1At);
  return allows(v,p[id+'Cap']);
 };
 while(tick<end){
  updateTemp();
  if(player.feature!==0||player.prestige.times!==0||!player.shark_rank.eq(0)||
    !player.shark_upg.s4.eq(0)||Object.values(player.auto).some(a=>a[1])||
    Object.values(player.research).some(x=>!Decimal.eq(x,0))||tmp.pass>0)
    throw Error('outside audited pre-Prestige scope');
  if(previousIdleRate!==null&&!tmp.currency_gain.fish.eq(previousIdleRate))
    throw Error('native idle rate changed across a sparse step');
  const p=currentPolicy((tick+1)/fps),rate=tmp.currency_gain.fish.toNumber(),balance=player.fish.toNumber(),total=player.total_fish.toNumber();
  // Stop conservatively before predicted affordability; native Decimal
  // purchase functions, not the estimate, decide each actual transition.
  const candidate=(cost,amount)=>cost<=amount?1:rate>0?Math.max(1,Math.floor((cost-amount)/rate*fps)-1):Infinity;
  let jump=Math.min(end-tick, candidate(SHARK.cost().toNumber(),balance),candidate(1e36,total));
  if(tick<split)jump=Math.min(jump,split-tick);
  const cpNext=later.find(x=>x>tick);
  if(cpNext!==undefined)jump=Math.min(jump,cpNext-tick);
  for(const id of ['s1','s2','s3'])if(eligible(id,p,(tick+1)/fps))
    jump=Math.min(jump,candidate(SHARK_UPGRADES[id].cost(player.shark_upg[id]).toNumber(),balance));
  if(!Number.isSafeInteger(jump)||jump<1)throw Error('invalid sparse jump');
  const oldRate=tmp.currency_gain.fish.toString();
  calc(jump/fps);tick+=jump;steps++;
  const t=tick/fps,q=currentPolicy(t);
  let changed=false;
  if(player.fish.gte(SHARK.cost())){
   const before=player.shark_level;
   upgradeShark(false);
   if(!player.shark_level.eq(before.add(1)))throw Error('native level purchase did not increment');
   changed=true;if(tick>split)actions.level++;
   if(player.shark_level.eq(15)&&first.level15===null)first.level15=t;
  }
  for(const id of ['s1','s2','s3'])if(eligible(id,q,t)&&canAffordSharkUpgrade(id)){
   const before=player.shark_upg[id];buySharkUpgrade(id);
   if(!player.shark_upg[id].eq(before.add(1)))throw Error('native '+id+' purchase did not increment');
   changed=true;if(tick>split)actions[id]++;
   if(id==='s3'&&first.firstS3===null)first.firstS3=t;
  }
  if(cp.has(tick))checkpoints.push(snap(t));
  previousIdleRate=changed?null:oldRate;
  if(RESETS.prestige.require){first.prestigeReady=t;break;}
 }
 const final=snap(tick/fps);
 let reset=null;
 if(first.prestigeReady!==null){
  updateTemp();const reward=tmp.currency_gain.prestige.toString();
  RESETS.prestige.reset(false);updateTemp();
  const beforeP1={fish:player.fish.toString(),totalFish:player.total_fish.toString(),level:player.shark_level.toString(),
   s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),s3:player.shark_upg.s3.toString(),s4:player.shark_upg.s4.toString(),
   shards:player.prestige.shards.toString(),totalShards:player.prestige.total.toString(),times:player.prestige.times,
   feature:player.feature,p1Affordable:canAffordSharkUpgrade('p1')};
  if(beforeP1.p1Affordable)buySharkUpgrade('p1');
  updateTemp();
  reset={reward,beforeP1,afterP1:{shards:player.prestige.shards.toString(),level:player.shark_upg.p1.toString(),effect:sharkUpgEffect('p1').toString()}};
 }
 return {policy:config.id,first,actions,final,checkpoints,steps,reset};
}
const ids=process.argv.includes('--all')?['fixed-300','fixed-400','fixed-600','resume-after-s3-300']:['fixed-600'];
const results=[];
const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
for(const id of ids){
 const p=projection.sweepPolicies.find(x=>x.id===id);
 const expected=projection.sweepResults.find(x=>x.policy===id&&x.hz===10&&x.decisionHz===10);
 const {evaluate}=boot('shark');
 const actual=JSON.parse(evaluate('JSON.stringify(('+experiment.toString()+')('+JSON.stringify(p)+'))','shark-native-sparse-'+id,210000));
 assert.equal(actual.checkpoints.length,prefix.checkpoints.length);
 let maxFish=0,maxTotal=0,maxRate=0,mismatches=0;
 for(let i=0;i<prefix.checkpoints.length;i++){
  const a=actual.checkpoints[i],b=prefix.checkpoints[i];
  if(a.seconds!==b.seconds||a.sharkLevel!==b.sharkLevel||a.s1!==b.s1||a.s2!==b.s2||a.prestigeReady!==b.prestigeReady)mismatches++;
  maxFish=Math.max(maxFish,rel(a.fish,b.fish));maxTotal=Math.max(maxTotal,rel(a.totalFish,b.totalFish));maxRate=Math.max(maxRate,rel(a.fishRate,b.fishRate));
 }
 const comparison={stateMismatches:mismatches,maxRelativeFish:maxFish,maxRelativeTotal:maxTotal,maxRelativeRate:maxRate,
  prefixPass:mismatches===0&&Math.max(maxFish,maxTotal,maxRate)<=1e-8,
  goalDeltas:Object.fromEntries(Object.keys(actual.first).map(k=>[k,actual.first[k]===null||expected.first[k]===null?null:actual.first[k]-expected.first[k]])),
  reachabilityMatches:Object.keys(actual.first).every(k=>(actual.first[k]===null)===(expected.first[k]===null))};
 if(actual.reset){
  const r=actual.reset.beforeP1;
  assert.equal(r.fish,'1');assert.equal(r.totalFish,'0');assert.equal(r.level,'0');
  for(const k of ['s1','s2','s3','s4'])assert.equal(r[k],'0');
  assert.equal(r.times,1);assert.equal(r.feature,1);assert.ok(Number(r.shards)>=1);
  assert.equal(r.p1Affordable,true);assert.equal(actual.reset.afterP1.level,'1');
  assert.ok(rel(actual.reset.afterP1.effect,3)<=1e-9);
 }
 results.push({actual,comparison,projectedFirst:expected.first});
}
const output={game_id:'shark',version_id:projection.version_id,scope:'original source VM with sparse aggregated calc dt, fresh initial state and explicit prefix/continuation policy',normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,model_level:'M2',results};
console.log('SHARK_NATIVE_SPARSE_RESULT='+JSON.stringify(output));
// A failed prefix or material goal divergence is a finding, not a passing reference.
for(const x of results){
 assert.equal(x.comparison.prefixPass,true,'sparse prefix differs from original 10Hz native reference');
 assert.equal(x.comparison.reachabilityMatches,true,'projection reachability differs');
 for(const [k,v] of Object.entries(x.comparison.goalDeltas))if(v!==null)assert.ok(Math.abs(v)<=0.2,'projected '+k+' differs by more than two 10Hz ticks');
}
console.log('SHARK_NATIVE_SPARSE_AUDIT_OK');
