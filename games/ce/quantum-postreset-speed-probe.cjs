'use strict';
// Real original quantum() payout followed by native Qubit/s rate evaluation.
// This does NOT claim real fresh game progression or player action times.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {boot}=require('./runtime.cjs');
const cases=[
 {id:'raw-reset-only',money:'1e100',rp:'1e11',q36:false,action:'quantumReset'},
 {id:'first-native-quantum',money:'1e100',rp:'1e11',q36:false,action:'quantum'},
 {id:'bulk-native-q36',money:'1e120',rp:'1e13',q36:true,action:'quantum'},
];
function experiment(config){
 const {run}=boot();
 const s=x=>run('('+x+').toString()');
 run('game.money=D('+JSON.stringify(config.money)+');game.researchPoint=D('+JSON.stringify(config.rp)+');game.quantumUpgradeBought='+JSON.stringify(config.q36?['36']:[])+';');
 const before={gain:s('calcQuantumLabGain()'),labs:s('game.quantumLab'),qubitsPerSecond:s('calcQubitSpeed()')};
 assert.equal(run('typeof '+config.action),'function');
 run(config.action+'()');
 const after={labs:s('game.quantumLab'),qubitsPerSecond:s('calcQubitSpeed()'),money:s('game.money'),rp:s('game.researchPoint'),q36:run('game.quantumUpgradeBought.includes("36")')};
 assert.equal(after.money,'0');assert.equal(after.rp,'0');
 assert.equal(after.q36,config.q36);
 return {policy:config,before,after};
}
const results=cases.map(experiment);
assert.equal(results[0].before.gain,'1');
assert.deepEqual(results.map(x=>x.after.labs),['0','1','3']);
assert.equal(results[0].after.qubitsPerSecond,'0','reset-only state must not gain Qubits');
const d=results.map(x=>Number(x.after.qubitsPerSecond));
assert.ok(d.every(x=>Number.isFinite(x)&&x>=0));
assert.ok(d[2]>d[1]&&d[1]>d[0],'quantum grants must have strictly ordered initial native Qubit speed in tested cases');
const output={game_id:'ce',version_id:'1.1.37-web',source:'SHA-256 checked original CE 1.1.37 js via games/ce/runtime.cjs',scope:'conditional injected Money/RP and q36; actual quantum() vs quantumReset(); native calcQubitSpeed before/after, not full time progression',model_level:'M2',normal_play_verified:false,automatic_balance_ready:false,cases:results,
 interpretation:{qubitRateRatioBulkToFirst:d[1]>0?d[2]/d[1]:null}};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./quantum-postreset-speed-samples.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/quantum-postreset-speed-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('CE_QUANTUM_POSTRESET_SPEED='+JSON.stringify(output));
