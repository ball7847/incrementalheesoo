'use strict';
const assert = require('node:assert/strict');
const { createContext, runInContext } = require('node:vm');
const { source } = require('../tpt/source-audit.cjs');

// Pinned official JavaScript, checked against recorded SHA-256 by source().
const context = createContext({
  document: {
    getElementById: () => ({ textContent: '', style: {} }),
    getElementsByClassName: () => Array.from({length: 128}, () => ({textContent: '', style: {}})),
  },
  format: value => String(value),
});
for (const file of ['scripts/break_eternity.js', 'scripts/gold.js']) {
  runInContext(source('dd', file).text, context, { timeout: 5000 });
}
const run = code => runInContext(code, context, { timeout: 5000 });

function scenario(gold, platinum = 0, bulk = false) {
  run(`game = {
    gold: new Decimal(${gold}),
    goldPerClick: new Decimal(1),
    miners: new Decimal(0),
    minerCost: new Decimal(20),
    platinumUpgradesBought: [0, 0, 0, ${platinum}],
    fire: new Decimal(0)
  }`);
  if (bulk) {
    run('buyMaxMiners()');
  } else {
    for (let i = 0; i < 100; i++) {
      const before = run('game.miners.toNumber()');
      run('buyMiner()');
      if (run('game.miners.toNumber()') === before) break;
    }
  }
  return {
    miners: run('game.miners.toNumber()'),
    remainingGold: run('game.gold.toNumber()'),
    nextCost: run('game.minerCost.toNumber()'),
  };
}

const report = [];
for (const level of [0, 1, 2]) {
  let differences = 0;
  const first = [];
  for (let gold = 0; gold <= 500; gold++) {
    const single = scenario(gold, level, false);
    const bulk = scenario(gold, level, true);
    // Both functions are observed, not expected to be economically equivalent.
    assert.ok(single.miners >= 0 && bulk.miners >= 0);
    assert.ok(single.remainingGold >= 0 && bulk.remainingGold >= 0);
    if (single.miners !== bulk.miners) {
      differences++;
      if (first.length < 6) first.push({gold, single, bulk});
    }
  }
  report.push({platinumUpgradeIndex3: level, goldRange: [0, 500],
    sampledStates: 501, differingPurchaseCounts: differences, examples: first});
}

const saved = require('./miner-bulk-sweep-summary.json');
assert.deepEqual(report.map(row => ({
  platinumUpgradeIndex3: row.platinumUpgradeIndex3,
  sampledStates: row.sampledStates,
  differingPurchaseCounts: row.differingPurchaseCounts,
  firstMismatch: row.examples[0],
})), saved.results, 'pinned original purchase sweep differs from committed reference');
const example = report[0];
assert.ok(example.differingPurchaseCounts > 0, 'pinned original should differ on some prices');
assert.equal(scenario(66, 0, false).miners, 3);
assert.equal(scenario(66, 0, true).miners, 2);
console.log(JSON.stringify({
  method: 'original pinned gold.js isolated VM, no offline or UI time',
  results: report,
}, null, 2));
