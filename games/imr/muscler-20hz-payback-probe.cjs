'use strict';
// Exact 20Hz comparison of original IMR Rank/Muscler policies on equal Rank start.
// Separates payoff AFTER finishing optional purchases from earlier temporary leads.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const crypto=require('node:crypto');
const {boot}=require('../shark-imr.cjs');
const baseline=require('./rank-muscler-investment-180s-samples.json');
const candidates=[0,1,2,3,5],fps=20,horizon=180;
function nativePolicy(){
 const ms=selectedMaxMuscler,events=[],points=[],balances=[];
 player.quotes.push(1);
 for(let i=1;i<=horizon*fps;i++){
  updateTemp();calc(1/fps);
  const t=i/fps;
  updateRanksTemp();
  if(player.ranks.rank.lt(1)&&tmp.ranks.rank.can){
   RANKS.reset('rank');
   events.push({kind:'rank',seconds:t,rank:player.ranks.rank.toString()});
  }
  if(ms>0&&BUILDINGS_DATA.mass_1.isUnlocked&&player.build.mass_1.amt.lt(ms)&&
      player.mass.gte(BUILDINGS_DATA.mass_1.cost())){
   BUILDINGS.buy('mass_1');
   events.push({kind:'muscler',seconds:t,level:player.build.mass_1.amt.toString()});
  }
  balances.push(player.mass.toNumber());
  if(i%(fps*10)===0)points.push({
   seconds:t,mass:player.mass.toString(),mass_gain:tmp.massGain.toString(),
   rank:player.ranks.rank.toString(),muscler:player.build.mass_1.amt.toString()
  });
 }
 return {events,points,balances};
}
const rows=candidates.map(maxMuscler=>{
 const {evaluate}=boot('imr');
 evaluate('var selectedMaxMuscler='+maxMuscler+';var horizon=180;var fps=20;');
 const x=JSON.parse(evaluate('JSON.stringify(('+nativePolicy.toString()+')())','imr-native-20hz-'+maxMuscler,210000));
 const id=maxMuscler===0?'rank-only':'rank-'+['one','two','three','','five'][maxMuscler-1]+'-muscler';
 const frozen=baseline.policies.find(r=>r.config.maxMuscler===maxMuscler&&r.config.rankAt===0&&r.config.name===id);
 assert.ok(frozen,'same-start policy not found '+id);
 assert.deepEqual(x.events,frozen.events,'source event prefix drift '+id);
 assert.deepEqual(x.points,frozen.checkpoints,'source checkpoint drift '+id);
 assert.equal(x.balances.length,horizon*fps);
 assert.ok(x.balances.every(b=>Number.isFinite(b)&&b>=0));
 return {policy:id,maxMuscler,...x,sha256:crypto.createHash('sha256').update(JSON.stringify(x.balances)).digest('hex')};
});
const comparisons=[];
for(let i=0;i<rows.length;i++)for(let j=i+1;j<rows.length;j++){
 const a=rows[i],b=rows[j];
 const lastBuy=Math.max(0,...b.events.filter(e=>e.kind==='muscler').map(e=>e.seconds));
 const start=Math.max(1,Math.ceil(lastBuy*fps));
 let crossover=null;
 for(let tick=start;tick<=horizon*fps;tick++){
  if(b.balances[tick-1]-a.balances[tick-1]>1e-9){crossover=tick/fps;break;}
 }
 comparisons.push({base:a.policy,candidate:b.policy,
  full_candidate_last_purchase_seconds:lastBuy,
  first_net_balance_overtake_after_full_purchase_seconds:crossover,
  compared_currency:'Mass',comparison_horizon_seconds:horizon,
  final_base_mass:a.points.at(-1).mass,final_candidate_mass:b.points.at(-1).mass});
}
const regimes=[];
for(let tick=1;tick<=horizon*fps;tick++){
 const ranked=rows.map(x=>({policy:x.policy,maxMuscler:x.maxMuscler,mass:x.balances[tick-1]}))
   .sort((a,b)=>b.mass-a.mass||a.maxMuscler-b.maxMuscler);
 const winner=ranked[0],t=tick/fps,prev=regimes.at(-1);
 if(prev&&prev.policy===winner.policy)prev.end_seconds=t;
 else regimes.push({start_seconds:t,end_seconds:t,policy:winner.policy});
}
const output={game_id:'imr',version_id:baseline.version_id,
 source:'games/imr/rank-muscler-investment-180s-samples.json',
 start_provenance:'getPlayerData() plus quote 1; same fresh 20Hz first Rank at 5.05s',
 model_level:'M2',normal_play_verified:false,automatic_balance_ready:false,
 experimental_clock_hz:fps,horizon_seconds:horizon,
 objective:'unspent Mass at identical game time with Rank at 5.05s in all cohorts',
 crossover_definition:'first 0.05s source tick after candidate has completed all intended Muscler purchases and its unspent Mass strictly exceeds baseline by >1e-9',
 policy_traces:rows.map(x=>({policy:x.policy,maxMuscler:x.maxMuscler,
  events:x.events,checkpoint_count:x.points.length,
  full_tick_count:x.balances.length,trace_sha256:x.sha256,final_mass:x.points.at(-1).mass})),
 pairwise:comparisons,regimes};
assert.equal(output.pairwise.length,10);
assert.ok(output.regimes.length>1);
if(process.argv.includes('--check'))assert.deepEqual(output,require('./muscler-20hz-payback-samples.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/muscler-20hz-payback-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('IMR_20HZ_PAYBACK_RESULT='+JSON.stringify(output));
