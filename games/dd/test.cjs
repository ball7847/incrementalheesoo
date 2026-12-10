'use strict';
const assert = require('node:assert/strict');
const inventory = require('./inventory.json');
const assemble = require('./source-audit.cjs');
const verify = require('./verify.cjs');
const simulate = require('./simulate.cjs');

assert.deepEqual(assemble(), inventory);
assert.equal(new Set(inventory.candidates.map(item => item.id)).size, inventory.discovered_count);
assert.equal(verify().length, 8);
assert.deepEqual(simulate().events.slice(0, 3).map(item => item.t), [20, 31, 39]);
assert.deepEqual(simulate({costScale: 1.1, growthBase: 1.21}).events.slice(0, 3).map(item => item.t), [22, 35, 46]);
assert.deepEqual(simulate({strategy: 'idle'}).events, []);
console.log('DD inventory, source checks and simulation passed');
