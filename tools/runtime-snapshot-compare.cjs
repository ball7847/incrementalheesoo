'use strict';
const assert = require('node:assert/strict');

// Strict structural comparison. Only low-order mantissa differences in an
// already tagged Decimal representation are accepted; exponent and other
// data must remain identical. Never use JS Number for full massive values.
function decimalNear(a, b, relativeTolerance = 1e-8) {
  if (a === b) return true;
  const pattern = /^([+-]?)(\d+(?:\.\d+)?)(?:e([+-]?\d+))?$/i;
  const x = pattern.exec(a);
  const y = pattern.exec(b);
  if (!x || !y || x[1] !== y[1]) return false;
  // BigInt handles large exponent strings without loss of precision.
  if (BigInt(x[3] || '0') !== BigInt(y[3] || '0')) return false;
  const u = Number(x[2]), v = Number(y[2]);
  return Number.isFinite(u) && Number.isFinite(v)
    && Math.abs(u - v) <= relativeTolerance * Math.max(1, Math.abs(u), Math.abs(v));
}

function compareSnapshots(actual, expected, options = {}) {
  const exceptional = options.exceptionalDecimalPaths || new Set();
  let exceptionalDrifts = 0;
  let softened = 0;
  const differences = [];
  function visit(a, b, path) {
    if (a === b) return;
    if (a && b && typeof a === 'object' && typeof b === 'object') {
      if (Array.isArray(a) || Array.isArray(b)) {
        if (!Array.isArray(a) || !Array.isArray(b) || a.length !== b.length) {
          differences.push({ path, actual: Array.isArray(a) ? a.length : typeof a,
            expected: Array.isArray(b) ? b.length : typeof b }); return;
        }
        for (let i = 0; i < a.length; i++) visit(a[i], b[i], `${path}[${i}]`);
        return;
      }
      const keysA = Object.keys(a).sort(), keysB = Object.keys(b).sort();
      if (JSON.stringify(keysA) !== JSON.stringify(keysB)) {
        differences.push({ path, actualKeys: keysA, expectedKeys: keysB }); return;
      }
      for (const key of keysA) {
        if (key === 'value' && a.type === 'decimal' && b.type === 'decimal'
            && typeof a.value === 'string' && typeof b.value === 'string') {
          const valuePath = `${path}.value`;
          if (decimalNear(a.value, b.value)) {
            if (a.value !== b.value) softened++;
            continue;
          }
          if (exceptional.has(valuePath) && decimalNear(a.value, b.value, 0.015)) {
            exceptionalDrifts++;
            continue;
          }
        }
        visit(a[key], b[key], `${path}.${key}`);
      }
      return;
    }
    if ((path.endsWith('.actual') || path.endsWith('.expected')) && path.includes('.data.verification.cases[')
        && typeof a === 'number' && typeof b === 'number'
        && Number.isFinite(a) && Number.isFinite(b)
        && Math.abs(a - b) <= 1e-10 * Math.max(1, Math.abs(a), Math.abs(b))) {
      softened++;
      return;
    }
    differences.push({ path, actual: a, expected: b });
  }
  visit(actual, expected, '$');
  assert.deepEqual(differences.slice(0, 8), [], `structural changes in pinned snapshots: ${differences.length}`);
  if (differences.length) throw new Error(`Found ${differences.length} structural mismatches`);
  return { toleratedDecimalMantissaDifferences: softened, explicitlyExcludedDecimalDrifts: exceptionalDrifts };
}

module.exports = { decimalNear, compareSnapshots };
