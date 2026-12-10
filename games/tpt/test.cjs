'use strict';
const assert = require('node:assert/strict');
const inventory = require('./inventory.json');
const {inventory: assemble} = require('./source-audit.cjs');
const verify = require('./verify.cjs');
const simulate = require('./simulate.cjs');

assert.deepEqual(assemble(), inventory);
assert.equal(new Set(inventory.candidates.map(item => item.id)).size, inventory.discovered_count);
assert.equal(verify().length, 11);
assert.deepEqual(simulate().events.map(({event, t}) => [event, t]),
    [['prestige', 0], ['p11', 0], ['prestige', 10]]);
assert.deepEqual(simulate({strategy: 'delayed'}).events.map(item => item.t), [5, 5, 15]);
assert.deepEqual(simulate({strategy: 'idle'}).events, []);
console.log('TPT inventory, source checks and simulation passed');
