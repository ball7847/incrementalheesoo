'use strict';
// Pinned deployed CE source. Dispatch probes replace downstream operations;
// economic and reset probes below use actual original functions.
const assert = require('node:assert/strict');
const {boot} = require('./runtime.cjs');
const contract = require('./quantum-automation-dispatch.json');
const evidence = require('../../sources/deployment-evidence.json');
const source = evidence.find(x => x.game_id === 'ce' && x.repository_path === contract.source.path);
assert.equal(source.sha256, contract.source.sha256);
assert.equal(source.comparison_commit, contract.comparison_commit);

const allIds = contract.rules.map(r => r.upgrade);
const allOn = Array(7).fill(1);
const expected = (tick, owned, toggles) => contract.rules.flatMap(r =>
  owned.includes(r.upgrade) && toggles[r.toggle_index] &&
  (tick + r.phase) % r.period_ticks === 0
    ? r.arguments.map(arg => [r.operation, arg]) : []);
const {run: dispatch} = boot();
dispatch(`
  var observedCalls = [];
  shopBuy = i => observedCalls.push(['shopBuy', i]);
  researchBuy = i => observedCalls.push(['researchBuy', i]);
  reboot = () => observedCalls.push(['reboot', null]);
  quantum = () => observedCalls.push(['quantum', null]);
  singularity = () => observedCalls.push(['singularity', null]);
`);
function dispatchCase(tick, owned, toggles) {
  const actual = JSON.parse(dispatch(`
    observedCalls = [];
    tickDone = ${tick};
    game.quantumUpgradeBought = ${JSON.stringify(owned)};
    game.quantumAutomateToggle = ${JSON.stringify(toggles)};
    calcQuantumAuto();
    JSON.stringify(observedCalls)
  `));
  assert.deepEqual(actual, expected(tick, owned, toggles));
  return {tick, owned, toggles, calls:actual};
}
const phaseCases = Array.from({length:20}, (_, i) => dispatchCase(i, allIds, allOn));
const gateCases = [];
for (const rule of contract.rules) {
  const tick = (rule.period_ticks - rule.phase) % rule.period_ticks;
  gateCases.push(dispatchCase(tick, [rule.upgrade], allOn));
  gateCases.push(dispatchCase(tick, [], allOn));
  const off = allOn.slice(); off[rule.toggle_index] = 0;
  gateCases.push(dispatchCase(tick, [rule.upgrade], off));
}
// Counterexample: real downstream resets can change ownership during the
// very same calcQuantumAuto. Frozen pre-call flags are not a full interpreter.
dispatch(`reboot = () => {
  observedCalls.push(['reboot', null]);
  game.quantumUpgradeBought = [];
};`);
const mutable = JSON.parse(dispatch(`
  observedCalls = []; tickDone = 0;
  game.quantumUpgradeBought = ${JSON.stringify(allIds)};
  game.quantumAutomateToggle = ${JSON.stringify(allOn)};
  calcQuantumAuto(); JSON.stringify(observedCalls)
`));
assert.deepEqual(mutable, [['shopBuy',0],['shopBuy',1],['shopBuy',2],
  ['shopBuy',3],['shopBuy',4],['reboot',null]]);
assert.notDeepEqual(mutable, expected(0, allIds, allOn));

const {run: costs} = boot();
const costCases = [];
for (const rule of contract.rules) {
  for (const challenge of [-1,3,7]) {
    costs('game.challengeEntered='+challenge);
    const actual = costs('getQuantumUpgradeCost('+rule.index+')');
    assert.equal(actual, rule.base_capacity * (challenge === -1 ? 1 : 2));
    costCases.push({upgrade:rule.upgrade, challenge, capacity:actual});
  }
}
costs('game.challengeEntered=-1; game.qubit=D(0)');
const toggleCases = [];
for (const rule of contract.rules) {
  costs('game.quantumUpgradeBought=[]; game.quantumAutomateToggle.fill(1)');
  costs('buyQuantumUpgrade('+rule.index+')');
  assert.equal(costs('game.quantumUpgradeBought.length'),0);
  assert.equal(costs('game.quantumAutomateToggle['+rule.toggle_index+']'),1);
  costs('game.quantumUpgradeBought='+JSON.stringify([rule.upgrade]));
  costs('buyQuantumUpgrade('+rule.index+')');
  assert.equal(costs('game.quantumAutomateToggle['+rule.toggle_index+']'),0);
  costs('buyQuantumUpgrade('+rule.index+')');
  assert.equal(costs('game.quantumAutomateToggle['+rule.toggle_index+']'),1);
  toggleCases.push({upgrade:rule.upgrade, unowned_not_toggled:true,
    purchased_toggle_sequence:[1,0,1]});
}

// Actual q51 purchase with the source capacity ledger; only UI render stubbed.
const {run: purchase} = boot();
purchase(`
  game.quantumLab=D(1); game.qubitProgress=D(3).pow(10);
  game.qubit=D(10); game.money=D(0); tickDone=0;
  renderQunatum=()=>{};
  buyQuantumUpgrade(4);
`);
assert.equal(purchase("game.quantumUpgradeBought.includes('51')"),true);
assert.equal(purchase('game.qubit.toString()'),'10');
assert.equal(purchase('calcUsedQubit().toString()'),'1');
assert.equal(purchase('game.qubit.sub(calcUsedQubit()).toString()'),'9');
const capacityPurchase = {upgrade:'51', total_before:'10', total_after:'10',
  used_after:'1', free_after:'9', original_purchase_function_executed:true};

const {run: activation} = boot();
activation('activeProgram(5)');
assert.equal(activation('Boolean(game.programActive[5])'),false);
activation('game.shopBought[3]=1; game.programActive[1]=true; activeProgram(5)');
assert.equal(activation('Boolean(game.programActive[5])'),true);
assert.equal(activation('Boolean(game.programActive[1])'),false);
activation('activeProgram(5)');
assert.equal(activation('Boolean(game.programActive[5])'),false);

function programEconomic(calls, dt, direct=false, enabled=true) {
  const {run} = boot();
  run('game.money=D(100); game.shopBought[3]=1');
  if (enabled) run('activeProgram(5)');
  const before = JSON.parse(run('JSON.stringify({money:game.money.toString(),cpu:game.shopBought[5]})'));
  for(let i=0;i<calls;i++) run(direct ? 'shopBuy(5)' : 'calcProgram('+dt+')');
  const after = JSON.parse(run('JSON.stringify({money:game.money.toString(),cpu:game.shopBought[5]})'));
  return {calls, dt, enabled, before, after};
}
const zero = programEconomic(1,0);
const one = programEconomic(1,1);
const ten = programEconomic(10,0.1);
const off = programEconomic(10,0.1,false,false);
assert.equal(zero.after.cpu,1);
assert.deepEqual(zero.after,one.after);
assert.equal(one.after.cpu,1);
assert.ok(ten.after.cpu>one.after.cpu);
assert.deepEqual(ten.after,programEconomic(10,0,true).after);
assert.deepEqual(off.before,off.after);

// Direct isolated reset callbacks, not normal play or reset eligibility tests.
function resetCase(kind, holder, holderLevel, upgrades) {
  const {run} = boot();
  run(`
    game.money=D(5); game.shopBought[3]=1; game.shopBought[2]=${holderLevel};
    game.shopBought[5]=4; game.programActive[5]=true;
    game.programActive[4]=${holder}; game.researchLevel[1]=1;
    game.quantumUpgradeBought=${JSON.stringify(upgrades)};
  `);
  run(kind+'Reset()');
  const after = JSON.parse(run(`JSON.stringify({
    money:game.money.toString(), cpu:game.shopBought[5],
    auto_shop_level:game.shopBought[3], active:Boolean(game.programActive[5]),
    holder_active:Boolean(game.programActive[4]), research:game.researchLevel[1]
  })`));
  return {kind, holder, holderLevel, upgrades, after};
}
const resets = [
  resetCase('reboot',false,0,[]),
  resetCase('reboot',true,2,[]),
  resetCase('reboot',true,3,[]),
  resetCase('quantum',true,3,['61']),
  resetCase('quantum',true,3,['65']),
  resetCase('quantum',true,3,['65','66']),
];
assert.deepEqual(resets.map(x => [x.after.auto_shop_level,x.after.active,x.after.cpu,x.after.money]), [
  [1,false,0,'0'], [1,true,0,'0'], [1,true,4,'5'],
  [1,false,0,'0'], [0,true,0,'5'], [1,true,4,'5'],
]);
console.log('CE_AUTOMATION_SOURCE_REPORT='+JSON.stringify({
  game_id:'ce', version_id:contract.version_id, comparison_commit:contract.comparison_commit,
  source_sha256:contract.source.sha256,
  source_files:evidence.filter(x=>x.game_id==='ce' &&
    ['scripts/progress/game.js','scripts/progress/quantum.js','scripts/reset.js'].includes(x.repository_path))
    .map(x=>({path:x.repository_path,sha256:x.sha256})),
  phase_cases:phaseCases, gate_cases:gateCases, mutable_guard_counterexample:mutable,
  cost_cases:costCases, toggle_cases:toggleCases, capacity_purchase:capacityPurchase,
  actual_program_economic_cases:[zero,one,ten,off], actual_reset_cases:resets,
  downstream_dispatch_operations_stubbed:true,
  original_program_purchase_and_reset_functions_executed:true,
  normal_play_verified:false, original_full_game_parity_verified:false,
  automatic_balance_ready:false
}));
