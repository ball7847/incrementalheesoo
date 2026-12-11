'use strict';
// Scope-limited original pinned TPT M3: fresh 10 Points -> first Prestige UI
// -> p11 Begin UI buy -> second Prestige UI. Independent original full-HTML
// Chromium with source direct API actions must agree on all common checkpoints.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const pinnedUI=require('../games/tpt/tpt-native-ui-two-prestige-summary.json');
const pinnedRef=require('../games/tpt/first-p11-browser-summary.json');
const sourceSHA='cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const target=(arg)=>process.argv.find(x=>x.startsWith(arg+'='))?.slice(arg.length+1);
const uiPath=target('--ui'),refPath=target('--reference');
assert.ok(uiPath&&refPath,'fresh independently run original Chromium UI and direct source reference JSON files required');
const ui=JSON.parse(fs.readFileSync(uiPath,'utf8'));
const ref=JSON.parse(fs.readFileSync(refPath,'utf8'));
assert.equal(ui.source_commit,sourceSHA);
assert.equal(ref.source_commit,sourceSHA);
assert.equal(ui.source_match_count,13);
assert.equal(ui.source_exception.length,1);
assert.equal(ui.source_exception[0].path,'index.html');
assert.equal(ui.source_exception[0].pinned,'5264d5f5849befaaa4cccf1a5de4230a57934fd833dcdc1d2732ebda4bf7d4b4');
assert.equal(ui.source_exception[0].deployed,'7b9354798edd239ec7f9e0feae73cf0e630a98e5c537382c704bcedffd3f994c');
assert.deepEqual(ui.source_exception.map(x=>({path:x.path,live_sha256:x.deployed,github_pinned_sha256:x.pinned})),pinnedUI.source_exception,'original index SHA exception mapping differs');
assert.equal(ref.source_files_sha_checked,14);
assert.equal(ui.original_html_vue_interface,true);
assert.equal(ui.source_native_50ms,true);
assert.equal(ui.normal_human_play_verified,false);
assert.equal(ui.automatic_balance_ready,false);
assert.equal(ref.automatic_balance_ready,false);
assert.equal(ui.policies.length,3);
assert.equal(ref.results.length,3);
assert.equal(pinnedUI.policies.length,3);
assert.equal(pinnedRef.policies.length,3);
const mapping=[['buy-now','first0-buy0',0,10.05],['buy-at2','first0-buy2',2,12.05],['no-p11','first0-no-p11',null,null]];
let checked=0,maxRelativeError=0;
const policyChecks=[];
const isClose=(a,b)=>Math.abs(Number(a)-Number(b))<=1e-8*Math.max(1,Math.abs(Number(b)));
for(let i=0;i<mapping.length;i++){
 const [name,referenceName,boughtAt,readyAt]=mapping[i];
 const actual=ui.policies[i],source=ref.results[i],expected=pinnedUI.policies[i],sourceExpected=pinnedRef.policies[i];
 assert.equal(actual.policy,name);
 assert.equal(source.policy,referenceName);
 assert.equal(expected.policy,name);
 assert.equal(sourceExpected.policy,referenceName);
 assert.deepEqual(actual.start,source.initial,'not same official fresh initial state '+name);
 assert.deepEqual(actual.first,source.firstPrestige,'different first native Prestige source reset '+name);
 assert.equal(actual.start.points,'10');
 assert.equal(actual.start.p,'0');
 assert.equal(actual.first.points,'0');
 assert.equal(actual.first.p,'1');
 assert.equal(actual.boughtAt,boughtAt);
 assert.equal(actual.readyAt,readyAt);
 assert.equal(actual.secondClickedAt,readyAt);
 assert.equal(source.purchasedAt,boughtAt);
 assert.equal(source.secondPrestigeAvailableAt,readyAt);
 assert.equal(actual.secondClickedAt===null,actual.policy==='no-p11');
 assert.equal(actual.checkpoints.length,readyAt===null?25:Math.floor(readyAt));
 assert.equal(source.checkpoints.length,25);
 assert.equal(actual.checkpoints.length,readyAt===null?25:boughtAt===0?10:12);
 for(let j=0;j<actual.checkpoints.length;j++){
  const a=actual.checkpoints[j],b=source.checkpoints[j];
  assert.equal(a.seconds,j+1);
  assert.equal(a.seconds,b.seconds);
  for(const key of ['p','p11','canReset','rate'])assert.equal(a[key],b[key],name+' '+key+' at '+a.seconds);
  const pointRel=Math.abs(Number(a.points)-Number(b.points))/Math.max(1,Math.abs(Number(b.points)));
  maxRelativeError=Math.max(maxRelativeError,pointRel);
  assert.ok(isClose(a.points,b.points),name+' points at '+a.seconds);
  checked++;
 }
 assert.equal(actual.final.points,expected.final.points);
 assert.equal(actual.final.p,expected.final.p);
 assert.equal(actual.final.p11,expected.final.p11);
 assert.equal(actual.final.canReset,expected.final.canReset);
 assert.equal(actual.final.rate,expected.final.rate);
 assert.equal(actual.final.seconds,expected.final.seconds);
 if(readyAt!==null){
  assert.equal(actual.final.points,'0','native second UI reset did not zero Points');
  assert.equal(actual.final.p,'1','second UI Prestige did not award P');
  assert.equal(actual.final.p11,true,'p11 unexpectedly reset by own-row Prestige');
 }else{
  assert.equal(actual.final.points,'0');
  assert.equal(actual.final.p,'1');
  assert.equal(actual.final.p11,false);
  assert.equal(actual.readyAt,null);
 }
 policyChecks.push({policy:name,first_prestige_ui_seconds:0,p11_purchase_ui_seconds:boughtAt,
   second_prestige_ui_seconds:readyAt,
   second_prestige_missing_reason:readyAt===null?'not_observed_within_25_game_seconds':null,
   source_reference_checkpoints_matched:actual.checkpoints.length,
   second_reset_source_p_balance:actual.final.p,
   second_reset_source_points_balance:actual.final.points});
}
assert.equal(checked,47);
const result={
 segment_id:'tpt-fresh-start-p11-second-prestige-25s',
 game_id:'tpt',version_id:'1.3.1',source_commit:sourceSHA,
 status:'SCOPED_ORIGINAL_GITHUB_SOURCE_UI_REFERENCE_VERIFIED',
 evidence_level:'E4',model_level:'M3',
 source_files_checked:14,source_files_matching_deployed:13,
 source_html_deployment_exception:ui.source_exception[0],
 source_start:'fresh official getStartPlayer initial Points 10, no injected player fields',
 first_event:'first original prestige UI reset at 0 game seconds',
 goal_event:'second original Prestige UI reset after p11 original Vue Begin purchase',
 time_basis:'synthetic 50ms source loop, not real-human elapsed wall-clock',
 original_reference:'same source pinned Chromium, direct original doReset and buyUpg with same clock, distinct from native Vue UI click action',
 source_execution:'full original GitHub HTML/JS engine, original Vue 2.6.12, native tree/Prestige/p11/Prestige buttons',
 policies:policyChecks,source_reference_checkpoints_matched:checked,source_checkpoint_max_relative_error:maxRelativeError,
 source_artifacts:['games/tpt/tpt-native-ui-prestige.cjs','games/tpt/tpt-native-ui-two-prestige-summary.json','games/tpt/first-p11-browser.cjs','games/tpt/first-p11-browser-summary.json'],
 original_deployed_index_html_byte_equal:false,
 source_pinned_original_index_html_verified:true,
 human_wall_clock_play_verified:false,offline_verified:false,save_restore_verified:false,
 other_layer_unlocks_verified:false,all_policy_optimality_verified:false,
 automatic_balance_ready:false,numeric_simulation_ready_for_user_game:false,
 limitations:'Only pinned official GitHub source version with documented deployed index.html mismatch; first two P UI resets under immediate, 2s, no p11 actions; other layers and actual human time excluded.'
};
const filepath=path.join(__dirname,'tpt-scoped-two-prestige-m3-evidence.json');
if(process.argv.includes('--check'))assert.deepEqual(result,JSON.parse(fs.readFileSync(filepath,'utf8')),'frozen TPT M3 source reference drift');
if(process.argv.includes('--write'))fs.writeFileSync(filepath,JSON.stringify(result,null,2)+'\n');
console.log('TPT_SCOPED_TWO_PRESTIGE_M3='+JSON.stringify(result));
