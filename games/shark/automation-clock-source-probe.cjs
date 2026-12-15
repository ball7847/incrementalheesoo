'use strict';
/**
 * Executes the exact SHA-pinned js/calc.js automation-clock statement inside
 * the original initialized Shark VM, but without the surrounding full calc.
 * This is a source-fragment clock probe, NOT an entire game replay.
 */
const assert = require('node:assert/strict');
const {boot} = require('../shark-imr.cjs');
const {evaluate, read} = boot('shark');

const calc = read('js/calc.js');
const automation = read('js/features/automation.js');
const start = '        if (!player.omni.god) for (let [i,v] of Object.entries(AUTOMATION)) {';
const marker = '\n        if (player.omni.god) {';
const from = calc.indexOf(start);
const to = calc.indexOf(marker, from);
assert.ok(from >= 0 && to > from, 'Original automation scheduler not found');
const sourceLine = calc.slice(0, from).split('\n').length;
const fragment = calc.slice(from, to).trimEnd();
assert.ok(fragment.includes('auto_time[i] + dt'));
assert.ok(fragment.includes('t %= s'));
assert.ok(fragment.includes('v.trigger()'));
assert.ok(fragment.includes('else auto_time[i] = 0'));
assert.ok(automation.includes('AUTO_MIN_INTERVAL = 1/FPS'));
const row = require('../../sources/deployment-evidence.json');
const sourceEvidence = path => row.find(x => x.game_id === 'shark' && x.repository_path === path);
assert.equal(sourceEvidence('js/calc.js').sha256,
  '21366147ac1f8345d17457b417189506eb104f6e3b35125c5ccb88f817ae3850');
assert.equal(sourceEvidence('js/features/automation.js').sha256,
  'b50cb7bc3628b409c95c92536f0c12aff324aa1b54baade4d7b08b9093486a7b');

const tests = [];
function near(actual, expected, label) {
  assert.ok(Math.abs(actual - expected) < 1e-9,
    label + ': got ' + actual + ', expected ' + expected);
}
function probe(name, steps, setup = '') {
  const payload = JSON.parse(evaluate(`JSON.stringify((()=>{
    player=getPlayerData();
    reloadTemp();
    for(let i=0;i<4;i++)updateTemp();
    player.feature=2;
    player.auto.shark[0]=0;
    player.auto.shark[1]=true;
    player.omni.god=false;
    auto_time.shark=0;
    ${setup}
    let count=0;
    const oldTrigger=AUTOMATION.shark.trigger;
    AUTOMATION.shark.trigger=()=>{count++};
    const step=(dt)=>{${fragment}};
    const trace=[];
    for(const item of ${JSON.stringify(steps)}) {
      if('enabled' in item)player.auto.shark[1]=item.enabled;
      if('feature' in item)player.feature=item.feature;
      if('god' in item)player.omni.god=item.god;
      if('level' in item)player.auto.shark[0]=item.level;
      step(item.dt);
      trace.push({dt:item.dt,trigger_count:count,
        accumulated_seconds:auto_time.shark,
        enabled:player.auto.shark[1],feature:player.feature});
    }
    AUTOMATION.shark.trigger=oldTrigger;
    return trace;
  })())`, 'shark-native-auto-clock-'+name, 20000));
  assert.equal(payload.length, steps.length, name + ' missing samples');
  tests.push({name, trace:payload});
  return payload;
}

const normal = probe('normal_tick_accumulation',
  [{dt:0.5},{dt:0.6},{dt:0.3},{dt:0.7}]);
assert.deepEqual(normal.map(x=>x.trigger_count), [0,1,1,2]);
near(normal[1].accumulated_seconds, 0.1, 'normal carry after first trigger');
near(normal[3].accumulated_seconds, 0.1, 'normal carry after second trigger');

const large = probe('single_large_dt_only_one_trigger',
  [{dt:2.6},{dt:0.5}]);
assert.deepEqual(large.map(x=>x.trigger_count),[1,2]);
near(large[0].accumulated_seconds,0.6,'large-dt retains remainder');

const toggled = probe('disable_clears_clock_and_reenable_starts_zero',
  [{dt:0.8},{dt:0.25,enabled:false},{dt:0.3,enabled:true},{dt:0.7}]);
assert.deepEqual(toggled.map(x=>x.trigger_count),[0,0,0,1]);
near(toggled[1].accumulated_seconds,0,'disable drops saved remainder');

const lost = probe('unlock_condition_lost_resets_clock',
  [{dt:0.8},{dt:0.25,feature:1},{dt:0.3,feature:2},{dt:0.7}]);
assert.deepEqual(lost.map(x=>x.trigger_count),[0,0,0,1]);
near(lost[1].accumulated_seconds,0,'loss of unlock drops saved remainder');

const upgraded = probe('level_one_shortens_interval',
  [{dt:0.6,level:1},{dt:0.4}]);
assert.deepEqual(upgraded.map(x=>x.trigger_count),[0,1]);
near(upgraded[1].accumulated_seconds,0.1,'0.9s first interval');

const frozen = probe('omni_god_skips_automation_clock',
  [{dt:0.7},{dt:10,god:true},{dt:0.4,god:false}]);
assert.deepEqual(frozen.map(x=>x.trigger_count),[0,0,1]);
near(frozen[1].accumulated_seconds,0.7,'omni.god retains clock');

const result = {
  game_id:'shark',
  original_commit:'7c4003568bc62e070cb35e612674efce9ee2ef90',
  status:'source_fragment_executed_in_original_vm',
  source:{path:'js/calc.js', sha256:sourceEvidence('js/calc.js').sha256,
          start_line:sourceLine, marker:'if (!player.omni.god) for (...AUTOMATION)'},
  automation_definition:{
    path:'js/features/automation.js',
    sha256:sourceEvidence('js/features/automation.js').sha256,
    interval_formula:'max(1/FPS, I * D ** level)',
  },
  original_clock_test_cases:tests.length,
  executed_original_clock_steps:tests.reduce((sum,x)=>sum+x.trace.length,0),
  comparison_basis:'exact_original_source_statement, VM source initialization, injected player state',
  normal_play_reachability_proven:false,
  first_automation_unlock_time_seconds:null,
  offline_time_source_parity_proven:false,
  generic_automation_runtime_parity_proven:false,
  core_observations:{
    excess_dt_triggers_only_once_per_calc:true,
    disabled_or_locked_resets_clock:true,
    interval_upgrade_changes_clock_threshold:true,
    omni_god_skips_entire_clock_loop:true,
  },
  traces:tests,
};
console.log(JSON.stringify(result));
