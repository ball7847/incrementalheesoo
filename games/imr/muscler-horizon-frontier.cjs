'use strict';
// Derived one-second goal horizon frontier from frozen original 20Hz trajectories.
// No original game re-execution or browser-level validation is claimed.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const source=require('./rank-muscler-investment-90s-samples.json');
const names=['rank-only','rank-one-muscler','rank-three-muscler'];
function analyze(data){
 assert.equal(data.game_id,'imr');assert.equal(data.fps,20);
 assert.equal(data.game_seconds,90);assert.equal(data.model_level,'M2');
 const cohort=names.map(name=>{
  const p=data.policies.find(x=>x.config.name===name);
  const s=data.summary.find(x=>x.policy===name);
  assert.ok(p&&s,'policy absent '+name);
  assert.equal(s.first_rank,5.05);
  assert.equal(p.events.find(x=>x.kind==='rank')?.seconds,5.05);
  assert.equal(p.checkpoints.length,90);
  return {name,p,s,purchases:p.events.filter(e=>e.kind==='muscler').length};
 });
 const winnerAt=t=>{
  const x=cohort.map(({name,p,purchases})=>({policy:name,mass:Number(p.checkpoints[t-1].mass),purchases}));
  for(const v of x)assert.ok(Number.isFinite(v.mass)&&v.mass>=0);
  x.sort((a,b)=>b.mass-a.mass||a.purchases-b.purchases||names.indexOf(a.policy)-names.indexOf(b.policy));
  return {second:t,policy:x[0].policy,mass:x[0].mass,balances:Object.fromEntries(x.map(y=>[y.policy,y.mass]))};
 };
 const winners=Array.from({length:90},(_,i)=>winnerAt(i+1));
 const regimes=[];
 for(const w of winners){
  const prev=regimes.at(-1);
  if(prev&&prev.policy===w.policy)prev.endSecond=w.second;
  else regimes.push({startSecond:w.second,endSecond:w.second,policy:w.policy});
 }
 const cross=(a,b)=>{
  const ta=cohort.find(x=>x.name===a),tb=cohort.find(x=>x.name===b);
  assert.ok(ta&&tb);
  const buy=Math.max(...tb.p.events.filter(x=>x.kind==='muscler').map(x=>x.seconds),0);
  for(let t=Math.max(1,Math.ceil(buy));t<=90;t++){
   const delta=Number(tb.p.checkpoints[t-1].mass)-Number(ta.p.checkpoints[t-1].mass);
   if(delta>1e-9)return t;
  }
  return null;
 };
 const comparisons=[
  {baseline:'rank-only',candidate:'rank-one-muscler',candidateOvertakesAtSecond:cross('rank-only','rank-one-muscler')},
  {baseline:'rank-only',candidate:'rank-three-muscler',candidateOvertakesAtSecond:cross('rank-only','rank-three-muscler')},
  {baseline:'rank-one-muscler',candidate:'rank-three-muscler',candidateOvertakesAtSecond:cross('rank-one-muscler','rank-three-muscler')}
 ];
 return {game_id:data.game_id,version_id:data.version_id,
  source:'rank-muscler-investment-90s-samples.json',sourceModelLevel:data.model_level,
  derived_only:true,normal_browser_crosscheck:false,timeBasis:'1-second observations; original policies use 20Hz ticks',
  cohort:'same getPlayerData/quote condition and first Rank at 5.05s; exclude idle and delayed Rank',
  objective:'maximum unspent Mass at an explicitly selected one-second horizon; not full-game utility',
  tieBreak:'lower actual Muscler purchase count, then listed policy order',
  horizonSeconds:90,policies:cohort.map(({name,purchases,s})=>({policy:name,musclerPurchases:purchases,firstRank:s.first_rank,firstMuscler:s.first_muscler,firstLevel3:s.muscler_level_3})),
  regimes,comparisons,
  milestones:[15,25,26,38,39,45,46,60,90].map(winnerAt)};
}
const result=analyze(source);
assert.deepEqual(result.regimes,[
 {startSecond:1,endSecond:25,policy:'rank-only'},
 {startSecond:26,endSecond:45,policy:'rank-one-muscler'},
 {startSecond:46,endSecond:90,policy:'rank-three-muscler'}]);
assert.deepEqual(result.comparisons.map(x=>x.candidateOvertakesAtSecond),[26,39,46]);
if(process.argv.includes('--check'))assert.deepEqual(result,require('./muscler-horizon-frontier.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/muscler-horizon-frontier.json',JSON.stringify(result,null,2)+'\n');
console.log('IMR_MUSCLER_HORIZON_FRONTIER='+JSON.stringify({cohort:result.cohort,regimes:result.regimes,comparisons:result.comparisons}));
module.exports={analyze};
