// Synthetic demo only. These top-level literals are the ONLY verified source scope.
const BASE_RATE = 1;
const PRESTIGE_THRESHOLD = 10;
const SHARD_BOOST = 0.5;

// Actual games may have dynamic state, fees and nonlinear formulas.
// None are inferred from this file by the bounded literal source bridge.
function demoCoinsPerSecond(shards) {
  return BASE_RATE * (1 + SHARD_BOOST * shards);
}
function demoCanAscend(coins) {
  return coins >= PRESTIGE_THRESHOLD;
}
