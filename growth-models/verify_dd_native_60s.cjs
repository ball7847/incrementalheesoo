'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const actualPath=process.argv[2];
assert.ok(actualPath&&fs.existsSync(actualPath),'fresh original Chromium result required');
const original=JSON.parse(fs.readFileSync(actualPath,'utf8'));
const frozen=require('../games/dd/fresh-miner-dragon-60s-checkpoints.json');
assert.equal(original.game_id,'dd');
assert.equal(original.source_commit,frozen.source_commit);
assert.equal(original.source_first_party_files_sha256_verified,20,'verified SHA-matched deployed assets changed');
assert.deepEqual(original.source_git_original_html_sha256_exception,frozen.source_deployment_differences||[
 {path:'index.html',git_original_sha256:'c9a1f3c77dcc22813365a1bfa545cedfa9eaafbb050126728d6755c294b93208',deployed_sha256:'9cb061ffb924578034e6bf8c0e0d7d905fbb3ad6b75825546213c07e87de6cbd',manifest_status:'CONFLICT'},
 {path:'scripts/script.js',git_original_sha256:'19986f6bd02ccfbfbf8ccfa43ee457565239eb67b2ad57a3ff5264ce5b441b35',deployed_sha256:'98e504f52209ab05ebf98949c277fc97798b665426ec19dc05a7897631aeebf0',manifest_status:'CONFLICT'}]);
assert.equal(original.synthetic_game_seconds,600);
assert.equal(original.policy_count,5);
const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
let compared=0;
assert.equal(frozen.sample_count,50);
for(let i=0;i<5;i++){
 const a=original.policies[i],b=frozen.policies[i];
 assert.equal(a.policy,b.policy);
 assert.equal(a.checkpoints.length,600);
 assert.equal(b.snapshots.length,10);
 for(let j=0;j<10;j++){
  const t=(j+1)*60;
  const x=a.checkpoints[t-1],y=b.snapshots[j];
  assert.equal(x.seconds,t);
  assert.equal(y.seconds,t);
  for(const k of ['miners','unlocks','dragonStage'])assert.equal(x[k],y[k],a.policy+' '+t+' '+k);
  for(const k of ['gold','goldPerSecond','goldPerClick','minerCost','fire'])
   assert.ok(rel(x[k],y[k])<=1e-8,a.policy+' '+t+' '+k);
  compared++;
 }
 assert.deepEqual(a.checkpoints.at(-1),b.snapshots.at(-1),'original final state drift');
}
assert.equal(compared,50);
const by=Object.fromEntries(frozen.policies.map(p=>[p.policy,p.snapshots]));
const comparisons=[];
for(let i=0;i<10;i++){
 const minerOne=by['miner-one'][i],reinvest=by['miner-reinvest'][i],bulk=by['miner-buy-max'][i];
 comparisons.push({seconds:minerOne.seconds,
    miner_one_gold:minerOne.gold,
    reinvest_gold:reinvest.gold,
    bulk_gold:bulk.gold,
    reinvest_above_miner_one:Number(reinvest.gold)>Number(minerOne.gold),
    reinvest_above_bulk:Number(reinvest.gold)>Number(bulk.gold)});
}
const flipped=comparisons.filter(x=>x.reinvest_above_miner_one).map(x=>x.seconds);
assert.deepEqual(flipped,[120,240,360,420,480,540,600],
 'observed short-term liquidity crossover changed');
assert.ok(comparisons[4].reinvest_above_miner_one===false,
 '300s investment spending temporarily reduced balance, not captured');
console.log('DD_NATIVE_60S_SOURCE_CHECKPOINTS='+JSON.stringify({source_runs:5,source_samples:compared,
 growth_crossovers_reinvest_vs_one:flipped,short_term_reversal_at_seconds:300,comparisons}));
console.log('DD_NATIVE_60S_SOURCE_CHECKPOINTS_OK');
