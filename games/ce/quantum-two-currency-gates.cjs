'use strict';
// CE deployed SHA-verified source boot, isolated 2-currency Quantum Lab gain surface.
// This is not a source fresh-game time path or Quantum reset execution.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {boot}=require('./runtime.cjs');
const {run}=boot();
const functions=JSON.parse(run('JSON.stringify(Object.getOwnPropertyNames(globalThis).filter(x=>/quantum|qubit|lab/i.test(x)).sort())'));
assert.ok(functions.includes('calcQuantumLabGain'),'source Quantum Lab gain function absent');
const money=['0','1e80','1e90','1e99','1e100','1e110','1e120','1e140'];
const research=['0','1e9','9e10','1e11','1e12','1e13','1e15','1e20'];
const variants=[{id:'standard',q36:false},{id:'bulk-q36',q36:true}];
const results=[];
for(const variant of variants){
 const rows=[];
 for(const m of money)for(const rp of research){
  run('game.money=D('+JSON.stringify(m)+'); game.researchPoint=D('+JSON.stringify(rp)+'); game.quantumUpgradeBought='+JSON.stringify(variant.q36?['36']:[])+';');
  const gain=run('calcQuantumLabGain().toString()');
  const canGain=run('calcQuantumLabGain().gte(1)');
  rows.push({money:m,researchPoint:rp,labGain:gain,canGain});
 }
 results.push({variant:variant.id,q36:variant.q36,rows});
}
const get=(v,m,rp)=>results.find(x=>x.variant===v).rows.find(x=>x.money===m&&x.researchPoint===rp);
assert.equal(get('standard','1e100','1e11').labGain,'1');
assert.equal(get('standard','1e100','9e10').labGain,'0');
assert.equal(get('standard','1e120','1e13').labGain,'1');
assert.equal(get('bulk-q36','1e120','1e13').labGain,'3');
assert.equal(get('standard','0','0').labGain,'0');
const output={game_id:'ce',version_id:'1.1.37-web',
 source_reference:'games/ce/runtime.cjs deployed SHA-256 verified scripts/progress/quantum.js and dependencies',
 scope:'128 isolated original calcQuantumLabGain getter calls with Money/Research Point state injection and only q36 toggle; not full Quantum reset or natural resource acquisition',
 model_level:'M1',evidence_level:'E2',normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,
 dimensions:{money,researchPoint:research,quantum36:variants.map(x=>x.id)},functions,results};
assert.equal(results.reduce((n,x)=>n+x.rows.length,0),128);
if(process.argv.includes('--check'))assert.deepEqual(output,require('./quantum-two-currency-gates-samples.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/quantum-two-currency-gates-samples.json',JSON.stringify(output,null,2)+'\n');
console.log('CE_QUANTUM_GATE_SUMMARY='+JSON.stringify({cases:128,functions,
 rows:results.map(x=>({variant:x.variant,positive:x.rows.filter(y=>y.canGain).length,
 examples:[get(x.variant,'1e100','1e11'),get(x.variant,'1e120','1e13'),get(x.variant,'1e140','1e20')]}))}));
if(process.argv.includes('--emit-json')){console.log('CE_QUANTUM_GATE_META='+JSON.stringify({...output,results:undefined}));for(const result of results)console.log('CE_QUANTUM_GATE_VARIANT='+JSON.stringify(result));}
