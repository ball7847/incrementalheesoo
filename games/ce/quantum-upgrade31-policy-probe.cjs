'use strict';
// CE 1.1.37 original quantum() payout -> natural Qubit generation -> native
// buyQuantumUpgrade(2) (31, Quantum I x100 Qubit/s) vs save/no purchase.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {boot}=require('./runtime.cjs');
const policies=[
 {id:'save',purchaseAtQubits:null},
 {id:'buy31-at-2',purchaseAtQubits:2},
 {id:'buy31-at-5',purchaseAtQubits:5},
];
const rows=[];
for(const policy of policies)for(const hz of [10,30]){
 const {run,advance}=boot();
 const val=x=>run('('+x+').toString()');
 // The exact original boot IIFE initializes qUpgradeData; do not inject
 // upgrade costs. Only replace rendering absent in the VM harness.
 assert.equal(run('getQuantumUpgradeCost(2)'),2);
 assert.equal(run('qUpgradeData.count'),49);
 run('renderQunatum=()=>{};game.money=D("1e100");game.researchPoint=D("1e11");');
 assert.equal(val('calcQuantumLabGain()'),'1');
 run('quantum()');
 assert.equal(val('game.quantumLab'),'1');
 assert.equal(val('calcQubitSpeed()'),'7.2');
 assert.equal(run('game.quantumUpgradeBought.includes("31")'),false);
 const snapshot=()=>JSON.parse(run('JSON.stringify({qubit:game.qubit.toString(),available:game.qubit.sub(calcUsedQubit()).toString(),progress:game.qubitProgress.toString(),speed:calcQubitSpeed().toString(),bought:game.quantumUpgradeBought.slice(),lab:game.quantumLab.toString(),achievements:game.achievements.slice()})'));
 const initial=snapshot(), checkpoints=[],events=[];let ms=0,purchasedAt=null,first5=null,first10=null;
 for(let i=1;i<=60*hz;i++){
  const next=Math.round(i*1000/hz),dt=(next-ms)/1000;advance(next-ms);ms=next;
  run('game.tLast=Date.now();calcAll('+dt+'*game.gameSpeed)');
  let s=snapshot();
  if(first5===null&&Number(s.qubit)>=5)first5=ms;
  if(first10===null&&Number(s.qubit)>=10)first10=ms;
  if(purchasedAt===null&&policy.purchaseAtQubits!==null && Number(s.qubit)>=policy.purchaseAtQubits){
   const before=s;
   run('buyQuantumUpgrade(2)');
   s=snapshot();
   assert.equal(s.bought.includes('31'),true);
   assert.equal(Number(s.available),Number(s.qubit)-2,'Qubit cost is reserved/allocated, not subtracted from cumulative total');
   assert.equal(s.speed,'720');
   purchasedAt=ms;
   events.push({ms,type:'buy31',before,after:s});
  }
  if(i%hz===0)checkpoints.push({ms,...s});
  for(const key of ['qubit','available','progress','speed'])assert.ok(Number.isFinite(Number(s[key]))&&Number(s[key])>=0,key+' invalid');
  assert.equal(s.lab,'1');
 }
 if(policy.purchaseAtQubits===null)assert.equal(purchasedAt,null);
 if(policy.purchaseAtQubits!==null)assert.notEqual(purchasedAt,null);
 rows.push({policy:policy.id,hz,initial,purchasedAt,first5,first10,checkpoints,events,final:snapshot()});
}
const output={game_id:'ce',version_id:'1.1.37-web',scope:'one injected prerequisite then original quantum payout; actual 60s calcAll and buyQuantumUpgrade(2) at a Qubit threshold',time_basis:'integer-ms synthetic 10/30Hz',action_set:['original quantum()','original calcAll(dt)','original buyQuantumUpgrade(2)'],start_state_provenance:'injected prerequisite Money/RP, real native payout after it',model_level:'M2',normal_play_verified:false,automatic_balance_ready:false,rows};
const summary={game_id:'ce',version_id:output.version_id,model_level:'M2',normal_play_verified:false,automatic_balance_ready:false,rows:rows.map(({policy,hz,initial,purchasedAt,first5,first10,final})=>({policy,hz,initial,purchasedAt,first5,first10,final}))};
if(process.argv.includes('--check'))assert.deepEqual(summary,require('./quantum-upgrade31-policy-summary.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/quantum-upgrade31-policy-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('CE_Q31_POLICY_SUMMARY='+JSON.stringify(summary));
