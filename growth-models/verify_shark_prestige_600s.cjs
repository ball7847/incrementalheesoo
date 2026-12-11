'use strict';
// Compare newly generated full native Chromium timeline to frozen original
// 600s checkpoints. The historical artifact checksum is provenance, not a
// substitute for the direct source reproduction of all checkpoints here.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const crypto=require('node:crypto');
const path=require('node:path');
const baseline=require('../games/shark/first-prestige-7200-pacing-checkpoints.json');
const currentFile=process.argv[2];
assert.ok(currentFile&&fs.existsSync(currentFile),'new original Chromium full JSON required');
const raw=fs.readFileSync(currentFile);
const observed=JSON.parse(raw);
assert.equal(baseline.game_id,'shark');
assert.equal(observed.version_id,baseline.version_id);
assert.equal(observed.policy,baseline.policy);
assert.equal(observed.horizonSeconds,baseline.source_horizon_seconds);
assert.equal(observed.firstPrestigeReady,baseline.first_prestige_ready_seconds);
assert.equal(observed.resetAt,baseline.prestige_reset_seconds);
assert.equal(observed.initial.fish,'1');
assert.equal(observed.initial.totalFish,'0');
assert.equal(observed.initial.prestigeTimes,0);
assert.equal(observed.final.prestigeTimes,1);
assert.equal(observed.final.prestigeShards,'1');
assert.equal(observed.firstS2,501.4);
const checkpoints=observed.checkpoints.filter(x=>x.seconds>=600&&x.seconds%600===0);
assert.equal(checkpoints.length,10,'expected 10 equally spaced original checkpoints before reset');
const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
const rows=[];
let previous=null;
for(let i=0;i<checkpoints.length;i++){
 const now=checkpoints[i],expected=baseline.checkpoints[i];
 assert.equal(now.seconds,expected.seconds);
 assert.equal(now.seconds,(i+1)*baseline.checkpoint_period_seconds);
 for(const key of ['sharkLevel','s1','s2','s3'])assert.equal(now[key],expected[key],key+' at '+now.seconds);
 assert.equal(now.prestigeReady,false,'first Prestige happened before 6387 at '+now.seconds);
 for(const key of ['totalFish','fishRate'])assert.ok(rel(now[key],expected[key])<=1e-8,'original source drift in '+key+' at '+now.seconds);
 rows.push({seconds:now.seconds,sharkLevel:now.sharkLevel,s1:now.s1,s2:now.s2,s3:now.s3,
   totalFish:now.totalFish,fishRate:now.fishRate,
   fishRateMultiplierFromPrevious600s:previous===null?null:Number(now.fishRate)/Number(previous.fishRate),
   totalFishMultiplierFromPrevious600s:previous===null?null:Number(now.totalFish)/Number(previous.totalFish)});
 previous=now;
}
const rateBelowTwo=rows.filter(x=>x.fishRateMultiplierFromPrevious600s!==null&&x.fishRateMultiplierFromPrevious600s<2).map(x=>x.seconds);
const output={game_id:'shark',version_id:baseline.version_id,
 reference_artifact_sha256:baseline.source_artifact_json_sha256,
 current_reproduction_sha256:crypto.createHash('sha256').update(raw).digest('hex'),
 source_checkpoints_compared:checkpoints.length,threshold:1e-8,
 first_s2_seconds:observed.firstS2,first_prestige_ready_seconds:observed.firstPrestigeReady,
 native_prestige_reset_seconds:observed.resetAt,
 under_2x_fish_rate_growth_600s_endpoints:rateBelowTwo,
 rates:rows.map(x=>({seconds:x.seconds,multiplier:x.fishRateMultiplierFromPrevious600s}))};
console.log('SHARK_PRESTIGE_600S_PACING='+JSON.stringify(output));
console.log('SHARK_PRESTIGE_SOURCE_CHECKPOINTS_OK');
