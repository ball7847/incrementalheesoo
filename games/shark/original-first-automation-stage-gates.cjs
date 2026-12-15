'use strict';
/**
 * Native source-VM Shark automation stage gate, with injected states.
 * This DOES NOT reconstruct first unlock/purchase/execution timestamps
 * from normal gameplay. The scheduler is an exact pinned source fragment.
 */
const assert = require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate,read}=boot('shark');
const original=require('../../sources/deployment-evidence.json');
const lookup=path=>original.find(x=>x.game_id==='shark'&&x.repository_path===path);
const auto=read('js/features/automation.js');
const calc=read('js/calc.js');
assert.equal(lookup('js/features/automation.js').sha256,
 'b50cb7bc3628b409c95c92536f0c12aff324aa1b54baade4d7b08b9093486a7b');
assert.equal(lookup('js/calc.js').sha256,
 '21366147ac1f8345d17457b417189506eb104f6e3b35125c5ccb88f817ae3850');
const start='        if (!player.omni.god) for (let [i,v] of Object.entries(AUTOMATION)) {';
const marker='\n        if (player.omni.god) {';
const from=calc.indexOf(start),to=calc.indexOf(marker,from);
assert.ok(from>=0&&to>from,'Shark scheduler original statement changed');
const fragment=calc.slice(from,to).trimEnd();
assert.ok(fragment.includes('auto_time[i] + dt'));
assert.ok(fragment.includes('v.trigger()'));
assert.ok(auto.includes('AUTO_MIN_INTERVAL = 1/FPS'));
const prestige=require('./first-prestige-7200-dom-reset-summary.json');
assert.equal(prestige.afterReset.feature,1);
assert.equal(prestige.afterReset.prestigeShards,'1');
assert.equal(prestige.afterReset.prestigeTimes,1);
assert.equal(prestige.time_basis,'synthetic_game_seconds');

function examine(name,setup,action){
  return JSON.parse(evaluate(`JSON.stringify((()=>{
    player=getPlayerData();
    reloadTemp();for(let i=0;i<4;i++)updateTemp();
    ${setup}
    updateTemp();
    const initial={
      feature:player.feature,
      shards:player.prestige.shards.toString(),
      source_unlock:!!AUTOMATION.shark.unl(),
      speed_level:player.auto.shark[0],
      enabled:player.auto.shark[1],
      declared_first_cost:AUTOMATION.shark.cost(0).toString(),
    };
    ${action}
    return {initial,after:{
      shards:player.prestige.shards.toString(),
      speed_level:player.auto.shark[0],
      enabled:player.auto.shark[1],
      source_unlock:!!AUTOMATION.shark.unl()
    }};
  })())`, 'original-shark-auto-gate-'+name,20000));
}
const atPrestige=examine('prestige-boundary',
  'player.feature=1;player.prestige.shards=E(1);',
  "buyAutomation('shark');toggleAutomation('shark');");
assert.equal(atPrestige.initial.source_unlock,false);
assert.deepEqual([atPrestige.after.speed_level,atPrestige.after.enabled,
                  atPrestige.after.shards],[0,false,'1']);
const lockedEvenRich=examine('feature1-even-rich',
  'player.feature=1;player.prestige.shards=E(1000);',
  "buyAutomation('shark');");
assert.equal(lockedEvenRich.initial.source_unlock,false);
assert.equal(lockedEvenRich.after.speed_level,0);
const poor=examine('feature2-poor',
  'player.feature=2;player.prestige.shards=E(999);',
  "buyAutomation('shark');");
assert.equal(poor.initial.source_unlock,true);
assert.equal(poor.initial.declared_first_cost,'1000');
assert.equal(poor.after.speed_level,0);
assert.equal(poor.after.shards,'999');
const paid=examine('feature2-exact-cost',
  'player.feature=2;player.prestige.shards=E(1000);',
  "buyAutomation('shark');");
assert.equal(paid.initial.source_unlock,true);
assert.deepEqual([paid.after.speed_level,paid.after.enabled,
                  paid.after.shards],[1,false,'0']);
const enabled=examine('feature2-paid-and-toggled',
  'player.feature=2;player.prestige.shards=E(1000);',
  "buyAutomation('shark');toggleAutomation('shark');");
assert.deepEqual([enabled.after.speed_level,enabled.after.enabled],[1,true]);

const dispatch=JSON.parse(evaluate(`JSON.stringify((()=>{
  player=getPlayerData();reloadTemp();for(let i=0;i<4;i++)updateTemp();
  player.feature=2;player.prestige.shards=E(1000);
  buyAutomation('shark');toggleAutomation('shark');
  player.fish=E('1e9');player.shark_level=E(0);
  updateTemp();auto_time.shark=0;
  let triggerCount=0;
  const originalTrigger=AUTOMATION.shark.trigger;
  AUTOMATION.shark.trigger=function(...args){
    triggerCount++;
    return originalTrigger.apply(this,args);
  };
  const before={
    shark_level:player.shark_level.toString(),
    fish:player.fish.toString(),
    unlocked:!!AUTOMATION.shark.unl(),
    active:player.auto.shark[1],
    level:player.auto.shark[0],
  };
  const tick=(dt)=>{${fragment}};
  tick(1);
  AUTOMATION.shark.trigger=originalTrigger;
  return {before,after:{
    shark_level:player.shark_level.toString(),
    fish:player.fish.toString(),
    clock_remainder_seconds:auto_time.shark,
    trigger_calls:triggerCount,
  }};
})())`,'original-shark-auto-stage-dispatch',25000));
assert.equal(dispatch.before.unlocked,true);
assert.equal(dispatch.before.active,true);
assert.equal(dispatch.before.level,1);
assert.equal(dispatch.after.trigger_calls,1);
assert.ok(Number(dispatch.after.shark_level)>0,
 'Injected source scheduler did not produce a real Shark level purchase');
assert.ok(Number(dispatch.after.fish)<Number(dispatch.before.fish),
 'Native triggered upgrade must spend fish');
assert.ok(dispatch.after.clock_remainder_seconds>=0);

const output={
  game_id:'shark',
  status:'original_vm_injected_automation_unlock_purchase_activation_dispatch_boundary',
  original_commit:'7c4003568bc62e070cb35e612674efce9ee2ef90',
  source_automation_sha256:lookup('js/features/automation.js').sha256,
  source_scheduler_sha256:lookup('js/calc.js').sha256,
  cross_checked_native_prestige_dom_snapshot:true,
  native_prestige_feature_after_reset:prestige.afterReset.feature,
  native_prestige_shards_after_reset:prestige.afterReset.prestigeShards,
  injected_source_gate_case_count:5,
  cases:[
    {name:'after_real_first_prestige_snapshot_injected',...atPrestige},
    {name:'feature_one_with_1000_shards_injected',...lockedEvenRich},
    {name:'feature_two_with_999_shards_injected',...poor},
    {name:'feature_two_with_exact_1000_shards_injected',...paid},
    {name:'feature_two_exact_purchase_then_toggle_injected',...enabled},
  ],
  source_clock_segment:{injected_start_seconds:0,delta_seconds:1,
                        real_original_trigger_body_executed:true,
                        original_full_calc_executed:false,...dispatch},
  first_source_gameplay_unlock_time_verified:false,
  first_source_gameplay_purchase_time_verified:false,
  first_source_gameplay_activation_time_verified:false,
  first_source_gameplay_execution_time_verified:false,
  normal_play_reachability_of_feature_two_and_1000_shards_verified:false,
  manual_click_savings_verified:false,
  original_full_game_parity_verified:false,
  automatic_balance_ready:false,
};
if(process.argv.includes('--check')){
  const frozen=require('./original-first-automation-stage-gates-samples.json');
  assert.deepEqual(output,frozen,
    'Pinned original Shark automation injected stage evidence changed');
  console.log(JSON.stringify({status:output.status,
    verified_source_cases:output.injected_source_gate_case_count,
    original_first_execution_time_verified:output.first_source_gameplay_execution_time_verified}));
}else console.log(JSON.stringify(output));
