'use strict';
// Native full calcAll trajectory after a conditional Quantum payout.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {boot}=require('./runtime.cjs');
const previous=require('./quantum-postreset-speed-samples.json');
const results=[];
for(const prior of previous.cases)for(const hz of [10,30]){
 const {run,advance}=boot();
 const p=prior.policy;
 run('game.money=D('+JSON.stringify(p.money)+');game.researchPoint=D('+JSON.stringify(p.rp)+');game.quantumUpgradeBought='+JSON.stringify(p.q36?['36']:[])+';');
 run(p.action+'()');
 const snap=()=>JSON.parse(run('JSON.stringify({labs:game.quantumLab.toString(),qubit:game.qubit.toString(),progress:game.qubitProgress.toString(),rate:calcQubitSpeed().toString(),money:game.money.toString(),rp:game.researchPoint.toString(),number:game.number.toString(),upgrades:game.quantumUpgradeBought.slice(),achievements:game.achievements.slice()})'));
 const initial=snap();
 assert.equal(initial.labs,prior.after.labs);
 assert.equal(initial.rate,prior.after.qubitsPerSecond);
 const checkpoints=[],events=[];
 let last=initial,ms=0;
 for(let i=1;i<=60*hz;i++){
  const next=Math.round(i*1000/hz),dt=(next-ms)/1000;
  advance(next-ms);ms=next;
  run('game.tLast=Date.now();calcAll('+dt+'*game.gameSpeed)');
  const state=snap();
  for(const k of ['qubit','progress','rate','money','rp','number'])assert.ok(Number.isFinite(Number(state[k]))&&Number(state[k])>=0,k+' invalid');
  assert.equal(state.labs,initial.labs);
  assert.deepEqual(state.upgrades,initial.upgrades);
  assert.ok(Number(state.qubit)>=Number(last.qubit),'Qubit decreased');
  assert.ok(Number(state.progress)>=Number(last.progress),'Qubit progress decreased');
  if(state.qubit!==last.qubit)events.push({ms,from:last.qubit,to:state.qubit});
  if(i%hz===0)checkpoints.push({ms,...state});
  last=state;
 }
 results.push({policy:p.id,hz,initial,events,checkpoints,final:last});
}
const output={game_id:'ce',version_id:'1.1.37-web',model_level:'M2',evidence_level:'E3',normal_play_verified:false,automatic_balance_ready:false,start_state_provenance:'injected Money/RP/q36, original quantum or reset-only, no subsequent state injection',scope:'60 seconds source calcAll, integer ms 10/30Hz, no purchases, VM UI stubs',results};
const summary={game_id:'ce',version_id:'1.1.37-web',start_state_provenance:'original quantum payout from injected prerequisites',time_basis:'60 seconds; integer-ms 10/30Hz calcAll',model_level:'M2',normal_play_verified:false,automatic_balance_ready:false,results:results.map(({policy,hz,initial,events,final})=>({policy,hz,initial,events,final}))};
if(process.argv.includes('--check'))assert.deepEqual(summary,require('./quantum-accrual-summary.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/quantum-accrual-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('CE_QUANTUM_ACCRUAL_SUMMARY='+JSON.stringify(results.map(({policy,hz,initial,events,final})=>({policy,hz,initial,events,final}))));
console.log('CE_QUANTUM_ACCRUAL_OK');
