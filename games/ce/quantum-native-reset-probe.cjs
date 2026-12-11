'use strict';
// Conditional CE Quantum reset integration from injected Money + RP; original runtime only.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {boot}=require('./runtime.cjs');
const cases=[
 {id:'underfunded-rp',money:'1e100',rp:'9e10',q36:false,invoke:null},
 {id:'reset-only',money:'1e100',rp:'1e11',q36:false,invoke:'reset'},
 {id:'first-quantum-action',money:'1e100',rp:'1e11',q36:false,invoke:'quantum'},
 {id:'quantum36-action',money:'1e120',rp:'1e13',q36:true,invoke:'quantum'},
];
function runCase(config){
 const {run}=boot();
 run('game.money=D('+JSON.stringify(config.money)+');game.researchPoint=D('+JSON.stringify(config.rp)+');game.quantumUpgradeBought='+JSON.stringify(config.q36?['36']:[])+';');
 const before=JSON.parse(run('JSON.stringify({money:game.money.toString(),researchPoint:game.researchPoint.toString(),quantumLab:game.quantumLab.toString(),qubit:game.qubit.toString(),number:game.number.toString(),quantumUpgrades:game.quantumUpgradeBought.slice()})'));
 const gain=run('calcQuantumLabGain().toString()');
 if(config.invoke){
  assert.ok(Number(gain)>0,'reset requires positive original Quantum lab gain');
  const fn=config.invoke==='reset'?'quantumReset':'quantum';
  assert.equal(run('typeof '+fn),'function');
  run(fn+'()');
 }
 const after=JSON.parse(run('JSON.stringify({money:game.money.toString(),researchPoint:game.researchPoint.toString(),quantumLab:game.quantumLab.toString(),qubit:game.qubit.toString(),number:game.number.toString(),quantumUpgrades:game.quantumUpgradeBought.slice()})'));
 if(!config.invoke)assert.deepEqual(after,before);
 return {policy:config,labGainBeforeReset:gain,before,after,calledOriginalAction:config.invoke};
}
const results=cases.map(runCase);
assert.deepEqual(results.map(x=>x.labGainBeforeReset),['0','1','1','3']);
assert.equal(results[1].after.quantumLab,'0','raw reset should not be mistaken for Lab grant');
assert.equal(results[2].after.quantumLab,'1','source quantum() must grant one Lab');
assert.equal(results[3].after.quantumLab,'3','source quantum() must grant q36 bulk Labs');
for(const x of results.slice(1)){
 assert.equal(x.after.money,'0');assert.equal(x.after.researchPoint,'0');
 assert.deepEqual(x.after.quantumUpgrades,x.before.quantumUpgrades);
}
const output={game_id:'ce',version_id:'1.1.37-web',source_reference:'source hash verified games/ce/runtime.cjs, original calcQuantumLabGain and quantumReset',scope:'injected Money/RP/q36; compare raw quantumReset with original quantum() action and underfunded no-action; browser UI and normal progression omitted',model_level:'M2',normal_play_verified:false,automatic_balance_ready:false,results};
console.log('CE_NATIVE_QUANTUM_RESET='+JSON.stringify(output));
if(process.argv.includes('--check'))assert.deepEqual(output,require('./quantum-native-reset-samples.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/quantum-native-reset-samples.json',JSON.stringify(output,null,2)+'\n');
