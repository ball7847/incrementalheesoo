'use strict';
const assert = require('node:assert/strict');
const { boot } = require('../shark-imr.cjs');

const inventory = require('./inventory.json');
const expected = require('./cost-records.json');
const runtime = boot('imr');
const { evaluate } = runtime;
const costEntries = inventory.candidates.filter(
    candidate => candidate.fields?.cost?.type === 'decimal');
const functionCosts = inventory.candidates.filter(
    candidate => candidate.fields?.cost?.type === 'function');

assert.equal(costEntries.length, 955, 'snapshot cost population changed');
assert.equal(functionCosts.length, 58, 'dynamic cost population changed');
assert.equal(expected.length, costEntries.length);
const records = new Map(expected.map(record => [record.id, record]));
assert.equal(records.size, 955, 'duplicate normalized cost ID');
const counts = { standard_numeric: 0, layered_exponent: 0, nonfinite_engine_output: 0 };

for (const candidate of costEntries) {
    const record = records.get(candidate.id);
    assert.ok(record, `missing normalized record ${candidate.id}`);
    const liveType = evaluate(`typeof (${candidate.symbol}).cost`);
    assert.equal(liveType, 'object', `${candidate.id}: registered cost type`);
    const live = evaluate(`(${candidate.symbol}).cost.toString()`);
    const observed = candidate.fields.cost.value;
    assert.equal(live, observed, `${candidate.id}: original runtime vs inventory snapshot`);
    assert.equal(record.data.cost_decimal, live, `${candidate.id}: normalized vs runtime`);
    const kind = live.includes('Infinity') ? 'nonfinite_engine_output'
        : live.toLowerCase().includes('ee') ? 'layered_exponent' : 'standard_numeric';
    assert.equal(record.data.cost_value_class, kind, `${candidate.id}: cost classification`);
    counts[kind]++;
}
for (const candidate of functionCosts) {
    assert.equal(evaluate(`typeof (${candidate.symbol}).cost`), 'function',
        `${candidate.id}: deferred cost should not have been treated as static`);
}
assert.deepEqual(counts, {
    standard_numeric: 445, layered_exponent: 142, nonfinite_engine_output: 368,
});
console.log(JSON.stringify({
    source: 'pinned IMR original runtime',
    fixed_costs_compared: costEntries.length,
    dynamic_cost_functions_not_executed: functionCosts.length,
    counts,
}));
