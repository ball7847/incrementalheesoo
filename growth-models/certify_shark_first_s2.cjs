'use strict';
// Strict evidence-gated M3 certification is scoped to fresh source initialization
// through first s2 under the named scripted 10Hz policy, NOT all Shark gameplay.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const known=require('../games/shark/browser-s2-policy-summary.json');
const sourceVM=require('../games/shark/first-s2-reserve-320s-10hz-samples.json');
const evidence=require('../sources/deployment-evidence.json').filter(x=>x.game_id==='shark');
assert.equal(known.game_id,'shark');
assert.equal(known.version_id,'7c4003568bc62e070cb35e612674efce9ee2ef90');
assert.equal(known.start_state_provenance,'fresh official getPlayerData load; no injected state');
assert.equal(known.time_basis,'synthetic_game_seconds');
assert.equal(known.action_budget_hz,10);
assert.equal(known.horizon_seconds,320);
assert.equal(known.normal_wall_clock_verified,false);
assert.equal(known.automatic_balance_ready,false);
assert.equal(evidence.length,56);
for(const entry of evidence) {
 assert.equal(entry.comparison_commit,known.version_id);
 assert.match(entry.sha256,/^[0-9a-f]{64}$/);
}
const invest=known.policies.invest_s1,baseline=known.policies.no_s1,vm=sourceVM.policies.find(x=>x.policy==='s1-stop120-s2once');
assert.ok(vm,'native source VM fixture missing');
assert.equal(vm.checkpoints.length,33);
assert.equal(invest.firstS2,188.2);
assert.equal(baseline.firstS2,null);
assert.equal(invest.actions.s2,1);
assert.equal(baseline.actions.s2,0);
assert.equal(baseline.actions.s1,0);
assert.equal(invest.final.s2,'1');
assert.equal(baseline.final.s2,'0');
assert.equal(invest.final.prestigeReady,false);
assert.equal(baseline.final.prestigeReady,false);
assert.equal(known.cadence.firstS2,invest.firstS2);
for(const key of ['sharkLevel','s1','s2','s3','prestigeReady'])assert.equal(known.cadence.final[key],invest.final[key]);
assert.deepEqual(known.vm_reference.mismatches,[]);
assert.equal(known.vm_reference.withinExistingTolerance,true);
const maxError=Math.max(known.vm_reference.maxRelativeFish,known.vm_reference.maxRelativeTotal,known.vm_reference.maxRelativeRate);
assert.ok(maxError<=1e-8,'original VM/browser discrepancy above fixed tolerance');
const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
for(const key of ['fish','totalFish','fishRate'])assert.ok(rel(known.cadence.final[key],invest.final[key])<=1e-8,'30Hz mismatch '+key);
assert.equal(vm.final.sharkLevel,invest.final.sharkLevel);
assert.equal(vm.final.s1,invest.final.s1);
assert.equal(vm.final.s2,invest.final.s2);
const latestFile=process.argv.find(x=>x.startsWith('--live='));
if(process.argv.includes('--require-live'))assert.ok(latestFile,'--live= required for source browser certification CI');
if(latestFile){
 const live=JSON.parse(fs.readFileSync(latestFile.slice('--live='.length),'utf8'));
 assert.equal(live.version_id,known.version_id);
 assert.equal(live.reference.checkpoints.length,33);
 assert.equal(live.comparison.withinExistingTolerance,true);
 assert.deepEqual(live.comparison.mismatches,[]);
 assert.equal(live.reference.firstS2,invest.firstS2);
 assert.equal(live.noS1.firstS2,null);
 assert.equal(live.reference.actions.s2,1);
 assert.equal(live.noS1.actions.s1,0);
 assert.equal(live.reference.final.s2,'1');
 for(const key of ['fish','totalFish','fishRate'])assert.ok(rel(live.reference.final[key],invest.final[key])<=1e-8,'source reference changed '+key);
}
const ratio=(a,b)=>Number(a)/Number(b);
const output={
 segment_id:'shark-fresh-start-to-first-s2-320s',game_id:'shark',version_id:known.version_id,
 status:'SCOPED_SOURCE_REFERENCE_VERIFIED',evidence_level:'E4',model_level:'M3',
 source_start:'fresh official game initialization',reference:'original official HTML/Chromium loop and native DOM click compared to pinned original source VM',
 source_artifacts:['games/shark/browser-reference.cjs','games/shark/browser-s2-policy-summary.json','games/shark/first-s2-reserve-320s-10hz-samples.json','sources/deployment-evidence.json'],
 file_count_source_sha256_checked:evidence.length,
 policy_scenario:'s1-stop120-s2once',baseline_policy:'no-s1',scheduler:'synthetic integer-ms 10Hz active actions + native 30Hz original cadence comparator',
 source_reference_checkpoints:33,source_vm_max_relative_error:maxError,tolerance:1e-8,
 time_basis:'synthetic_game_seconds',horizon_seconds:320,goal_event:'first valid native s2 purchase',goal_event_at_seconds:invest.firstS2,
 baseline_goal_event_at_seconds:null,baseline_goal_missing_reason:'not_observed_within_320_game_seconds',
 first_level5_seconds:invest.firstLevel5,baseline_first_level5_seconds:baseline.firstLevel5,
 invested_actions:invest.actions,baseline_actions:baseline.actions,
 comparison_at_320s:{invest_fish:invest.final.fish,baseline_fish:baseline.final.fish,fish_balance_ratio:ratio(invest.final.fish,baseline.final.fish),invest_fish_per_second:invest.final.fishRate,baseline_fish_per_second:baseline.final.fishRate,fish_rate_ratio:ratio(invest.final.fishRate,baseline.final.fishRate)},
 normal_source_path_verified:true,human_real_time_play_verified:false,offline_verified:false,save_restore_verified:false,
 scope_includes_prestige_reset:false,all_policy_optimality_verified:false,all_game_play_verified:false,
 automatic_balance_ready:false,numeric_simulation_ready_for_user_game:false,
 limitations:'M3 applies only to the original first-s2 goal under scripted 10Hz actions from fresh start; not actual human time, full Prestige cycles, save/offline or all policies.'
};
if(process.argv.includes('--check'))assert.deepEqual(output,require('./shark-first-s2-m3-evidence.json'));
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/shark-first-s2-m3-evidence.json',JSON.stringify(output,null,2)+'\n');
console.log('SHARK_FIRST_S2_M3='+JSON.stringify(output));
