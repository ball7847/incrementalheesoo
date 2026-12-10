"use strict";

const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const acorn = require("acorn");
const Decimal = require("break_infinity.js");
const { exponentialCost, infinityPoints, eternityPoints, ipUpgradeCost, replicatedGalaxyCapCost, dilationPenalty, imaginaryGain, tick, simulate } = require("./model.cjs");

const root = process.argv[2];
if (!root) throw new Error("Usage: node verify.cjs SOURCE_DIRECTORY");
assert.equal(require("break_infinity.js/package.json").version, "2.0.0");

function extract(file, findNode) {
  const source = fs.readFileSync(path.join(root, file), "utf8");
  const ast = acorn.parse(source, { sourceType: "module", ecmaVersion: "latest" });
  const node = findNode(ast.body.map(statement => statement.declaration ?? statement));
  assert(node, `Missing source declaration in ${file}`);
  return source.slice(node.start, node.end);
}

function fn(name) {
  return extract("src/game.js", nodes => nodes.find(node => node.id?.name === name));
}

function sameDecimal(actual, expected, label) {
  if (actual.eq(expected)) return;
  assert(actual.gt(0) && expected.gt(0) &&
    Math.abs(actual.log10() - expected.log10()) < 1e-10,
  `${label}: ${actual} != ${expected}`);
}

const DC = { D0: new Decimal(0), E1: new Decimal(10), D5: new Decimal(5) };
const context = vm.createContext({ Decimal, DC });
const scaling = extract("src/core/math.js",
  nodes => nodes.find(node => node.expression?.left?.property?.name === "ExponentialCostScaling")?.expression.right);
const NativeCost = vm.runInContext(`(${scaling})`, context);

let costChecks = 0;
for (const [base, increase] of [[10, 1000], [100, 10000], [1e24, 1e15], [2500, 18000]]) {
  for (const scale of [3, 10]) {
    const args = { baseCost: base, baseIncrease: increase, costScale: scale, scalingCostThreshold: Number.MAX_VALUE };
    const instance = new NativeCost(args);
    const boundary = instance._purchasesBeforeScaling;
    for (const group of [0, 1, boundary - 1, boundary, boundary + 1, boundary + 4, 500]) {
      const expected = instance.calculateCost(group);
      sameDecimal(exponentialCost(group, base, increase, scale), expected, "Cost");
      costChecks++;
    }
  }
}

const inactive = () => ({ isRunning: false });
Object.assign(context, {
  Effects: { min: (base, a, b) => Math.min(base, a ?? Infinity, b ?? Infinity) },
  Achievement: () => context.achievementDivisor,
  TimeStudy: () => context.studyDivisor,
  Pelle: { isDisabled: () => false },
  PelleRifts: { recursion: { effectValue: new Decimal(0) } },
  Effarig: { isRunning: false },
  Teresa: { isRunning: false },
  V: { isRunning: false },
  Laitela: { isRunning: false },
  GlyphAlteration: { isAdded: () => false },
  GameCache: { totalIPMult: { value: new Decimal(1) } },
  player: {
    records: {
      thisInfinity: { maxAM: new Decimal(Number.MAX_VALUE) },
      thisEternity: { maxIP: new Decimal(0) },
    },
  },
  totalEPMult: () => context.epMultiplier,
});
vm.runInContext(`${fn("gainedInfinityPoints")}\n${fn("gainedEternityPoints")}`, context);
let prestigeChecks = 0;
for (const isBroken of [false, true]) {
  for (const achievementDivisor of [undefined, 307.8]) {
    for (const studyDivisor of [undefined, 285]) {
      for (const maxAM of [new Decimal(Number.MAX_VALUE), new Decimal("1e10000")]) {
        context.player.break = isBroken;
        context.achievementDivisor = achievementDivisor;
        context.studyDivisor = studyDivisor;
        context.player.records.thisInfinity.maxAM = maxAM;
        context.GameCache.totalIPMult.value = new Decimal(2.75);
        const divisor = Math.min(308, achievementDivisor ?? Infinity, studyDivisor ?? Infinity);
        const predictedIP = infinityPoints(maxAM, divisor, isBroken, new Decimal(2.75));
        sameDecimal(predictedIP, vm.runInContext("gainedInfinityPoints()", context), "IP");
        prestigeChecks++;
        for (const maxIP of [new Decimal(Number.MAX_VALUE), new Decimal("1e10000")]) {
          context.player.records.thisEternity.maxIP = maxIP;
          context.epMultiplier = new Decimal(3);
          sameDecimal(eternityPoints(maxIP, predictedIP, context.epMultiplier),
            vm.runInContext("gainedEternityPoints()", context), "EP");
          prestigeChecks++;
        }
      }
    }
  }
}

const dimFile = "src/core/dimensions/antimatter-dimension.js";
const dimTick = extract(dimFile, nodes => nodes
  .flatMap(node => node.declarations ?? [])
  .find(node => node.id?.name === "AntimatterDimensions")
  ?.init.properties.find(property => property.key?.name === "tick"));
const dimensionSource = extract("src/core/dimensions/dimension.js", nodes =>
  nodes.find(node => node.id?.name === "DimensionState"));
const NativeDimension = vm.runInContext(`(${dimensionSource})`, context);
let tickChecks = 0;
for (const counts of [[0, 0], [1, 0], [9, 1], [10, 10], [12, 5]]) {
  const reference = Array.from({ length: 8 }, (_, index) => ({
    amount: new Decimal(counts[index] ?? 0), bought: counts[index] ?? 0,
  }));
  const dimensions = reference.map((_, index) => new class extends NativeDimension {
    get productionPerSecond() { return this.amount.times(Decimal.pow(2, Math.floor(this.bought / 10))); }
  }(() => reference, index + 1));
  const model = { antimatter: new Decimal(10), amount: reference.slice(0, 2).map(row => row.amount), bought: counts };
  const currency = {
    value: new Decimal(10),
    add(value) { this.value = this.value.plus(value); },
    gte(value) { return this.value.gte(value); },
    dropTo(value) { this.value = this.value.min(value); },
  };
  Object.assign(context, {
    player: { break: false, requirementChecks: { eternity: {} } },
    Player: { isInAntimatterChallenge: false, infinityGoal: new Decimal(Number.MAX_VALUE) },
    Currency: { antimatter: currency }, AntimatterDimension: tier => dimensions[tier - 1],
    EternityChallenge: inactive, NormalChallenge: inactive,
  });
  const nativeTick = vm.runInContext(`({${dimTick}}).tick`, context);
  for (const ms of [33, 50, 250, 1000, 5000]) {
    nativeTick(ms);
    tick(model, ms / 1000);
    sameDecimal(model.amount[0], reference[0].amount, "Dimension tick");
    sameDecimal(model.antimatter, currency.value, "Antimatter tick");
    tickChecks += 2;
  }
}
const sourceDilation = extract("src/core/dilation.js", nodes =>
  nodes.find(node => node.id?.name === "dilatedValueOf"));
const sourceMachines = extract("src/core/machines.js", nodes =>
  nodes.flatMap(node => node.declarations ?? []).find(node => node.id?.name === "MachineHandler")?.init);
context.Effects.product = value => value;
context.DilationUpgrade = { dilationPenalty: 1 };
vm.runInContext(sourceDilation, context);
let limitChecks = 0;
for (const effect of [1, 1.05]) {
  context.DilationUpgrade.dilationPenalty = effect;
  for (const value of ["0.00005", "1", "1e1000", "1e10000000000000"]) {
    const decimal = new Decimal(value);
    sameDecimal(dilationPenalty(decimal, effect), context.dilatedValueOf(decimal), "Dilation");
    limitChecks++;
  }
}
context.Currency.imaginaryMachines = { value: 20 };
const nativeMachines = vm.runInContext(`(${sourceMachines})`, context);
for (const cap of [20, 100, 1000]) {
  for (const halfLife of [10, 60, 120]) {
    for (const ms of [0, 33, halfLife * 1000, 60_000_000]) {
      const expected = nativeMachines.gainedImaginaryMachines.call({ currentIMCap: cap, scaleTimeForIM: halfLife }, ms);
      const actual = imaginaryGain(cap, 20, ms, halfLife);
      assert(Math.abs(actual - expected) < 1e-10);
      limitChecks++;
    }
  }
}
const sourceIPUpgrade = extract("src/core/infinity-upgrades.js", nodes =>
  nodes.find(node => node.id?.name === "InfinityIPMultUpgrade"));
context.GameMechanicState = class {
  constructor(config) { this.config = config; }
};
const NativeIPUpgrade = vm.runInContext(`(${sourceIPUpgrade})`, context);
const nativeIPUpgrade = new NativeIPUpgrade({ costIncreaseThreshold: new Decimal("1e3000000"), costCap: new Decimal("1e6000000") });
let upgradeChecks = 0;
for (const count of [0, 1, 2_999_998, 2_999_999, 3_000_000, 3_299_998, 3_299_999, 3_300_000]) {
  context.player.IPMultPurchases = count;
  sameDecimal(ipUpgradeCost(count), nativeIPUpgrade.cost, "IP Multiplier Cost");
  assert.equal(nativeIPUpgrade.isCapped, count >= 3_299_999);
  upgradeChecks += 2;
}
const sourceReplicantiUpgrade = extract("src/core/replicanti.js", nodes =>
  nodes.flatMap(node => node.declarations ?? [])
    .find(node => node.id?.name === "ReplicantiUpgrade").init);
context.ReplicantiUpgradeState = class {};
const nativeReplicanti = vm.runInContext(`(${sourceReplicantiUpgrade})`, context);
for (const ec6 of [true, false]) {
  context.EternityChallenge = id => ({ isRunning: ec6 && id === 6 });
  for (const sacrifice of [0, 42]) {
    context.GlyphSacrifice = { replication: sacrifice };
    context.Effects.sum = effect => effect;
    for (const count of [0, 1, 99 + sacrifice, 100 + sacrifice, 101 + sacrifice, 999 + sacrifice, 1000 + sacrifice, 1001 + sacrifice]) {
      sameDecimal(replicatedGalaxyCapCost(count, ec6, sacrifice),
        nativeReplicanti.galaxies.baseCostAfterCount(count), "Replicanti Galaxy Cap Cost");
      upgradeChecks++;
    }
  }
}
assert.deepEqual(simulate("idle", 2).firstPurchaseMs, [null, null]);
assert.deepEqual(simulate("tier2-priority", 300).firstPurchaseMs, [0, 33363]);
assert.deepEqual(simulate("tier2-priority", 300, 33, { costFactor: 1.1 }).firstPurchaseMs, [null, null]);
console.log(JSON.stringify({ costChecks, prestigeChecks, tickChecks, limitChecks, upgradeChecks, policyChecks: 3 }));
