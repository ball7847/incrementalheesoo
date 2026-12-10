"use strict";

const Decimal = require("break_infinity.js");

const costs = ["10", "100"];
const multipliers = [1000, 10000];

function exponentialCost(group, base, increase, scale, threshold = Number.MAX_VALUE) {
  const boundary = Math.ceil((Math.log10(threshold) - Math.log10(base)) / Math.log10(increase));
  const scaledGroups = Math.max(group - boundary, 0);
  return new Decimal(base).times(Decimal.pow(increase, group))
    .times(Decimal.pow(scale, scaledGroups * (scaledGroups + 1) / 2));
}

function infinityPoints(maxAM, divisor, isBroken, multiplier) {
  const base = isBroken ? Decimal.pow10(maxAM.log10() / divisor - 0.75) : new Decimal(308 / divisor);
  return base.times(multiplier).floor();
}

function eternityPoints(maxIP, pendingIP, multiplier, divisor = 308) {
  const exponent = maxIP.plus(pendingIP).log10() / divisor - 0.7;
  return Decimal.pow(5, exponent).times(multiplier).floor();
}

function ipUpgradeCost(purchases) {
  const threshold = 2_999_999;
  const exponent = purchases < threshold ? purchases + 1 : 3_000_000 + 10 * (purchases - threshold);
  return Decimal.pow10(exponent);
}

function replicatedGalaxyCapCost(count, ec6 = false, sacrifice = 0) {
  const distant = Math.max(0, count - 100 - sacrifice);
  const remote = Math.max(0, count - 1000 - sacrifice);
  const base = 170 + count * (ec6 ? 2 : 25) + count * (count - 1) / 2 * (ec6 ? 2 : 5);
  return Decimal.pow10(base + 25 * distant * (distant + 9) +
    5 * remote * (remote + 1) * (2 * remote + 1) / 6);
}

function dilationPenalty(value, effect = 1) {
  const log = value.log10();
  return Decimal.pow10(Math.sign(log) * Math.abs(log) ** (0.75 * effect));
}

function imaginaryGain(cap, current, milliseconds, halfLifeSeconds) {
  return (cap - current) * -Math.expm1(-Math.LN2 * milliseconds / 1000 / halfLifeSeconds);
}

function tick(state, seconds, productionFactor = 1) {
  const output = state.amount.map((amount, index) => amount.times(Decimal.pow(2, Math.floor(state.bought[index] / 10))));
  state.amount[0] = state.amount[0].plus(output[1].times(seconds * productionFactor / 10));
  const updatedFirstOutput = state.amount[0].times(Decimal.pow(2, Math.floor(state.bought[0] / 10)));
  state.antimatter = state.antimatter.plus(updatedFirstOutput.times(seconds * productionFactor)).min(Number.MAX_VALUE);
}

function purchase(state, index, costFactor = 1) {
  if (index === 1 && state.amount[0].lte(0)) return false;
  const cost = exponentialCost(Math.floor(state.bought[index] / 10), Number(costs[index]) * costFactor, multipliers[index], 10);
  if (cost.gt(Number.MAX_VALUE) || state.antimatter.lt(cost)) return false;
  state.antimatter = state.antimatter.minus(cost);
  state.amount[index] = state.amount[index].plus(1);
  state.bought[index]++;
  return true;
}

function simulate(strategy, seconds = 300, updateMs = 33, factors = {}) {
  if (!["idle", "tier1", "tier2-priority"].includes(strategy)) throw new RangeError("Invalid strategy");
  if (!Number.isFinite(seconds) || seconds < 0 || !Number.isInteger(updateMs) || updateMs < 1) {
    throw new RangeError("Invalid duration or update interval");
  }
  const { costFactor = 1, productionFactor = 1 } = factors;
  if (![costFactor, productionFactor].every(factor => Number.isFinite(factor) && factor > 0)) {
    throw new RangeError("Invalid sensitivity factor");
  }
  const state = { antimatter: new Decimal(10), amount: [new Decimal(0), new Decimal(0)], bought: [0, 0] };
  const firstPurchaseMs = [null, null];
  const policy = strategy === "tier2-priority" ? [1, 0] : strategy === "tier1" ? [0] : [];
  const samples = [];
  let timeMs = 0;
  const durationMs = Math.round(seconds * 1000);
  let nextSample = 0;
  while (true) {
    for (const index of policy) {
      if (purchase(state, index, costFactor)) firstPurchaseMs[index] ??= timeMs;
    }
    if (timeMs >= nextSample || timeMs === durationMs) {
      samples.push({
        time_ms: timeMs,
        antimatter: state.antimatter.toString(),
        first_tier_amount: state.amount[0].toString(),
        second_tier_amount: state.amount[1].toString(),
        bought: [...state.bought],
        antimatter_per_second: state.amount[0].times(Decimal.pow(2, Math.floor(state.bought[0] / 10))).times(productionFactor).toString(),
      });
      nextSample += 30_000;
    }
    if (timeMs === durationMs) break;
    const elapsedMs = Math.min(updateMs, durationMs - timeMs);
    tick(state, elapsedMs / 1000, productionFactor);
    timeMs += elapsedMs;
  }
  return { strategy, updateMs, factors: { costFactor, productionFactor }, firstPurchaseMs, samples };
}

function sensitivity() {
  const factors = [0.9, 1, 1.1];
  const rows = factors.flatMap(costFactor => factors.map(productionFactor => {
    const result = simulate("tier2-priority", 300, 33, { costFactor, productionFactor });
    return { ...result.factors, first_purchase_ms: result.firstPurchaseMs, final: result.samples.at(-1) };
  }));
  return { game_id: "ad", strategy: "tier2-priority", duration_ms: 300000, update_ms: 33, rows };
}

if (require.main === module) {
  const strategies = ["idle", "tier1", "tier2-priority"];
  const result = process.argv[2] === "--sensitivity" ? sensitivity() : strategies.map(policy => simulate(policy));
  process.stdout.write(JSON.stringify(result, null, 2) + "\n");
}

module.exports = { exponentialCost, infinityPoints, eternityPoints, ipUpgradeCost, replicatedGalaxyCapCost, dilationPenalty, imaginaryGain, tick, purchase, simulate };
