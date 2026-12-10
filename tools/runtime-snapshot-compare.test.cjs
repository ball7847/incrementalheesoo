'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const { decimalNear, compareSnapshots } = require('./runtime-snapshot-compare.cjs');

test('low-order Decimal mantissa drift only at the same exact exponent', () => {
  assert.ok(decimalNear('1.539926526059492e340000000000000',
                        '1.5399265260594919e340000000000000'));
  assert.equal(decimalNear('1.2e340000000000000', '1.2e340000000000001'), false);
  assert.equal(decimalNear('(e^Infinity)Infinity', '1e100'), false);
  assert.equal(decimalNear('ee200', 'ee201'), false);
  assert.ok(decimalNear('1.036632928437698e28000000000000',
                        '1.0273507681793026e28000000000000', 0.015));
  assert.equal(decimalNear('1.036632928437698e28000000000000',
                           '1.0273507681793026e28000000000000'), false);
});

test('strict snapshot prohibits structural, id and exponent changes', () => {
  assert.throws(() => compareSnapshots({id:'a'}, {id:'b'}));
  assert.throws(() => compareSnapshots(
    {type:'decimal',value:'1e12345'}, {type:'decimal',value:'1e12346'}));
  assert.throws(() => compareSnapshots([{id:'a'}], [{id:'a'},{id:'b'}]));
});

test('known IMR outliers must be explicitly whitelisted', () => {
  const a = {candidates:[{fields:{cost:{type:'decimal',value:'1.036632928437698e28000000000000'}}}]};
  const b = {candidates:[{fields:{cost:{type:'decimal',value:'1.0273507681793026e28000000000000'}}}]};
  assert.throws(() => compareSnapshots(a,b));
  const result = compareSnapshots(a,b,{
    exceptionalDecimalPaths:new Set(['$.candidates[0].fields.cost.value'])
  });
  assert.equal(result.explicitlyExcludedDecimalDrifts,1);
  assert.throws(() => compareSnapshots(a,b,{
    exceptionalDecimalPaths:new Set(['$.candidates[1].fields.cost.value'])
  }));
});

test('formula checkpoint float noise tolerated, other real numbers are strict', () => {
  const a = [{data:{verification:{cases:[{actual:71.99999999999979}]}}}];
  const b = [{data:{verification:{cases:[{actual:71.99999999999983}]}}}];
  assert.equal(compareSnapshots(a,b).toleratedDecimalMantissaDifferences,1);
  assert.throws(() => compareSnapshots({value:1},{value:1.0000000000001}));
});
