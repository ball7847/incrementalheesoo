'use strict';
// Native VM audit: skip stable cache evaluations, preserve every original calc tick.
// --aggregate retains the rejected long-dt experiment only for counterexample replay.
// This is an explicit synthetic action schedule, not browser or human play.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const projection=require('./prestige-projection-samples.json');
const prefix=require('./first-s2-reserve-320s-10hz-samples.json').policies.find(p=>p.policy==='s1-stop120-s2once');
function experiment(config, fixed=false, aggregate=false, options={}){
 const fps=10,end=7200*fps,split=320*fps;
 const upgradeFirst={s1:null,s2:null,s3:null};
 const checkpoints=[],events=[],recovery={fish:null,sharkLevel:null,fishRate:null},first={level15:null,firstS3:null,prestigeReady:null};
 const actions={level:0,s1:0,s2:0,s3:0};
 let tick=0,steps=0,previousIdleRate=null,settleTicks=0;
 const prefixPolicy={s1Cap:null,stopS1At:120,s2Cap:1,s3Cap:0};
 const allows=(v,cap)=>cap===null||v.lt(cap);
 const currentPolicy=(t)=>t<=320?prefixPolicy:config;
 const cap1=p=>player.shark_upg.s3.gt(0)&&Object.hasOwn(p,'s1AfterS3Cap')?p.s1AfterS3Cap:p.s1Cap;
 const snap=(t)=>({seconds:t,fish:player.fish.toString(),totalFish:player.total_fish.toString(),
  sharkLevel:player.shark_level.toString(),s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),
  s3:player.shark_upg.s3.toString(),fishRate:tmp.currency_gain.fish.toString(),prestigeReady:RESETS.prestige.require});
 const cp=new Set([1,...Array.from({length:32},(_,i)=>(i+1)*100),...Array.from({length:72},(_,i)=>(i+1)*1000)]);
 const later=[...cp].sort((a,b)=>a-b);
 const eligible=(id,p,t)=>{
  const u=SHARK_UPGRADES[id],v=player.shark_upg[id];
  if(tmp.su_locked[u.curr]||u.unl&&!u.unl()||u.req&&!u.req())return false;
  if(id==='s1')return allows(v,cap1(p))&&(p.stopS1At===null||t<=p.stopS1At);
  return allows(v,p[id+'Cap']);
 };
 while(tick<end){
  updateTemp();
  if(player.feature!==(options.prestigeTimes?1:0)||player.prestige.times!==(options.prestigeTimes??0)||!player.shark_rank.eq(0)||
    !player.shark_upg.s4.eq(0)||Object.values(player.auto).some(a=>a[1])||
    Object.values(player.research).some(x=>!Decimal.eq(x,0))||tmp.pass>0)
    throw Error('outside audited pre-Prestige scope');
  if(previousIdleRate!==null&&!tmp.currency_gain.fish.eq(previousIdleRate))
    throw Error('native idle rate changed at tick '+tick);
  const p=currentPolicy((tick+1)/fps),rate=tmp.currency_gain.fish.toNumber(),balance=player.fish.toNumber(),total=player.total_fish.toNumber();
  // Stop conservatively before predicted affordability; native Decimal
  // purchase functions, not the estimate, decide each actual transition.
  const candidate=(cost,amount)=>cost<=amount?1:rate>0?Math.max(1,Math.floor((cost-amount)/rate*fps)-1):Infinity;
  let jump=Math.min(end-tick, candidate(SHARK.cost().toNumber(),balance),candidate(1e36,total));
  if(options.baseline){
   if(recovery.fish===null)jump=Math.min(jump,candidate(Number(options.baseline.fish),balance));
   if(recovery.fishRate===null&&tmp.currency_gain.fish.gte(options.baseline.fishRate))jump=1;
  }
  if(tick<split)jump=Math.min(jump,split-tick);
  const cpNext=later.find(x=>x>tick);
  if(cpNext!==undefined)jump=Math.min(jump,cpNext-tick);
  for(const id of ['s1','s2','s3'])if(eligible(id,p,(tick+1)/fps))
    jump=Math.min(jump,candidate(SHARK_UPGRADES[id].cost(player.shark_upg[id]).toNumber(),balance));
  if(!Number.isSafeInteger(jump)||jump<1)throw Error('invalid sparse jump');
  // Preserve the two updateTemp passes needed by s1 -> cached s3.
  if(settleTicks>0){jump=1;settleTicks--;}
  if(fixed)jump=1;
  if(![rate,balance,total].every(Number.isFinite)||rate<0||balance<0||total<0||player.shark_level.gte(100)||player.shark_upg.s3.gte(30))throw Error('invalid or unsupported numeric state');
  const oldRate=tmp.currency_gain.fish.clone();
  // Repeated Decimal additions are not associative at affordability boundaries.
  // Skip only unchanged cache evaluations, never the native calc ticks.
  if(aggregate)calc(jump/fps);
  else for(let sub=0;sub<jump;sub++)calc(1/fps);
  tick+=jump;steps++;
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
   if(upgradeFirst[id]===null)upgradeFirst[id]=t;
   if(id==='s3'&&first.firstS3===null)first.firstS3=t;
  }
  if(options.baseline){
   for(const [key,value] of [['fish',player.fish],['sharkLevel',player.shark_level],['fishRate',tmp.currency_gain.fish]])
    if(recovery[key]===null&&value.gte(options.baseline[key]))recovery[key]=t;
  }
  if(changed)events.push(snap(t));
  if(cp.has(tick)||tick>split&&tick%(100*fps)===0)checkpoints.push(snap(t));
  if(changed)settleTicks=2;
  previousIdleRate=changed||settleTicks>0?null:oldRate;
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
  if(options.buyP1!==false&&beforeP1.p1Affordable)buySharkUpgrade('p1');
  updateTemp();
  reset={reward,beforeP1,afterP1:{shards:player.prestige.shards.toString(),level:player.shark_upg.p1.toString(),effect:sharkUpgEffect('p1').toString()}};
 }
 return {policy:config.id,first,upgradeFirst,actions,final,checkpoints,events,recovery,steps,reset};
}
const compareNative=(a,b,path='root')=>{
  if(typeof a==='string'&&typeof b==='string'&&/^(fish|totalFish|fishRate)$/.test(path.split('.').at(-1))){
   const actual=Number(a),expected=Number(b),relative=Math.abs(actual-expected)/Math.max(1,Math.abs(expected));
   assert.ok(Number.isFinite(actual)&&Number.isFinite(expected)&&relative<=1e-8,JSON.stringify({path,actual:a,expected:b,relative}));return;
  }
  if(typeof a==='number'&&typeof b==='number'&&path.includes('maxRelative')){assert.ok(Number.isFinite(a)&&a<=1e-9,path);return;}
  if(a&&b&&typeof a==='object'&&typeof b==='object'){
   assert.deepEqual(Object.keys(a),Object.keys(b),path);for(const k of Object.keys(a))compareNative(a[k],b[k],path+'.'+k);return;
  }
  assert.equal(a,b,path);
 };
module.exports={experiment,compareNative};
if(require.main===module){
assert.ok(!(process.argv.includes('--aggregate')&&(process.argv.includes('--write')||process.argv.includes('--check'))),'rejected aggregation cannot produce certified fixtures');
const selected=process.argv.find(x=>x.startsWith('--policy='))?.split('=')[1];
const ids=selected?[selected]:process.argv.includes('--all')?['fixed-300','fixed-400','fixed-600','resume-after-s3-300']:['fixed-600'];
const results=[];
const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
for(const id of ids){
 const p=projection.sweepPolicies.find(x=>x.id===id);
 assert.ok(p,'unknown policy: '+id);
 const expected=projection.sweepResults.find(x=>x.policy===id&&x.hz===10&&x.decisionHz===10);
 const {evaluate}=boot('shark',undefined,{directGlobals:true});
 const actual=JSON.parse(evaluate('JSON.stringify(('+experiment.toString()+')('+JSON.stringify(p)+','+process.argv.includes('--fixed')+','+process.argv.includes('--aggregate')+'))','shark-native-sparse-'+id,process.argv.includes('--fixed')?1200000:210000));
 if(process.argv.includes('--verify')){
  const reference=boot('shark',undefined,{directGlobals:true});
  const fixed=JSON.parse(reference.evaluate('JSON.stringify(('+experiment.toString()+')('+JSON.stringify(p)+',true))','fixed-tick-reference-'+id,1200000));
  const strip=x=>{const {steps,...rest}=x;return rest;};
  assert.deepEqual(strip(actual),strip(fixed),'cache skipping differs from full fixed-tick native reference');
  console.log('SHARK_FIXED_TICK_REFERENCE_OK='+JSON.stringify({policy:id,fixedTicks:fixed.steps,cacheEvaluations:actual.steps,checkpoints:actual.checkpoints.length,purchaseEvents:actual.events.length}));
 }
 const prefixActual=actual.checkpoints.filter(c=>c.seconds<=320);
 assert.equal(prefixActual.length,prefix.checkpoints.length);
 let maxFish=0,maxTotal=0,maxRate=0,mismatches=0;
 for(let i=0;i<prefix.checkpoints.length;i++){
  const a=prefixActual[i],b=prefix.checkpoints[i];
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
const output={game_id:'shark',version_id:projection.version_id,scope:'original source VM, every 10Hz calc tick; stable cache evaluations skipped unless --fixed; fresh state and explicit action policy',normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,model_level:'M2',results};
console.log('SHARK_NATIVE_SPARSE_SUMMARY='+JSON.stringify(results.map(({actual,comparison})=>({policy:actual.policy,first:actual.first,final:actual.final,comparison}))));
if(process.argv.includes('--emit-json'))console.log('SHARK_NATIVE_SPARSE_RESULT='+JSON.stringify(output));
// A failed prefix or material goal divergence is a finding, not a passing reference.
for(const x of results){
 assert.equal(x.comparison.prefixPass,true,'sparse prefix differs from original 10Hz native reference');
 assert.equal(x.comparison.reachabilityMatches,true,'projection reachability differs');
 for(const [k,v] of Object.entries(x.comparison.goalDeltas))if(v!==null)assert.ok(Math.abs(v)<=0.2,'projected '+k+' differs by more than two 10Hz ticks');
}
if(process.argv.includes('--write')){
 assert.equal(ids.length,4,'write requires --all');
 require('node:fs').writeFileSync(__dirname+'/prestige-native-sparse-samples.json',JSON.stringify(output,null,2)+'\n');
}
if(process.argv.includes('--check')){
 const expected=require('./prestige-native-sparse-samples.json');

 for(const result of results)compareNative(result,expected.results.find(x=>x.actual.policy===result.actual.policy));
 console.log('SHARK_NATIVE_SNAPSHOT_CHECK_OK');
}
console.log('SHARK_NATIVE_SPARSE_AUDIT_OK');

}
