'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {analyze}=require('./muscler-horizon-frontier.cjs');
const source=require('./rank-muscler-investment-90s-samples.json');
test('same Rank timing is required for a valid cohort',()=>{
 const altered=structuredClone(source);
 altered.summary.find(x=>x.policy==='rank-one-muscler').first_rank=10;
 assert.throws(()=>analyze(altered),/10/);
});
test('each policy has all 90 original one-second observations',()=>{
 const altered=structuredClone(source);
 altered.policies.find(x=>x.config.name==='rank-three-muscler').checkpoints.pop();
 assert.throws(()=>analyze(altered));
});
test('30Hz or unverified M3 evidence cannot be mislabeled as current source',()=>{
 for(const patch of [{fps:30},{model_level:'M3'},{game_seconds:91}]){
  assert.throws(()=>analyze({...source,...patch}));
 }
});
