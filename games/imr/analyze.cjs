'use strict'

const { boot, collect, check, formula, generate } = require('../shark-imr.cjs')
const game = 'imr'
const sourceArgument = process.argv[2] === '--write' ? process.argv[3] : process.argv[2]
const runtime = boot(game, sourceArgument?.startsWith('--') ? undefined : sourceArgument)
const { evaluate } = runtime
const indexed = key => /^\d+$/.test(key)
const positive = key => indexed(key) && Number(key) > 0
const groups = [
    ['currency', 'js/resources.js', 'RESOURCES_DIS'],
    ['generator', 'js/buildings.js', 'BUILDINGS_DATA'],
    ['upgrade', 'js/upgrades.js', 'UPGS.mass', positive],
    ...[1, 2, 3, 4].map(index => ['upgrade', 'js/upgrades.js', `UPGS.main[${index}]`, positive]),
    ['challenge', 'js/challenges.js', 'CHALS', positive],
    ['prestige', 'js/ranks.js', 'RANKS.names'],
    ['prestige', 'js/ranks.js', 'PRESTIGES.names'],
    ['prestige', 'js/ascensions.js', 'ASCENSIONS.names'],
    ['prestige', 'js/confirm.js', 'CONFIRMS_FUNCTION', key => !['switchF', 'enterQC', 't_switch'].includes(key)],
    ...[0, 1].map(index => ['milestone', 'js/ascensions.js', `ASCENSIONS.rewards[${index}]`]),
    ['interaction', 'js/ranks.js', 'BEYOND_RANKS'],
    ['interaction', 'js/ranks.js', 'GAL_PRESTIGE'],
    ...['rank', 'tier', 'tetr', 'pent', 'hex'].map(rank => ['milestone', 'js/ranks.js', `RANKS.desc.${rank}`]),
    ...[0, 1, 2, 3, 4].map(index => ['milestone', 'js/ranks.js', `PRESTIGES.rewards[${index}]`]),
    ['upgrade', 'js/elemental.js', 'ELEMENTS.upgs', positive],
    ['upgrade', 'js/darkness/exotic_atoms.js', 'MUONIC_ELEM.upgs', positive],
    ['upgrade', 'js/md.js', 'MASS_DILATION.upgs.ids'],
    ['upgrade', 'js/md.js', 'MASS_DILATION.break.upgs.ids'],
    ['research', 'js/supernova/tree.js', 'TREE_UPGS.ids'],
    ['upgrade', 'js/supernova/bosons.js', 'BOSONS.upgs.photon'],
    ['upgrade', 'js/supernova/bosons.js', 'BOSONS.upgs.gluon'],
    ['generator', 'js/supernova/radiation.js', 'RADIATION.names'],
    ['upgrade', 'js/supernova/radiation.js', 'RADIATION.boosts'],
    ...[0, 1].map(index => ['game_specific', 'js/supernova/fermions.js', `FERMIONS.types[${index}]`]),
    ['challenge', 'js/quantum/qc.js', 'QCs.ctn'],
    ['milestone', 'js/quantum/quantum.js', 'QUANTUM.mils'],
    ['game_specific', 'js/quantum/primordium.js', 'PRIM.particle'],
    ['currency', 'js/quantum/chroma.js', 'CHROMA.names'],
    ['milestone', 'js/quantum/entropy.js', 'ENTROPY.rewards'],
    ['game_specific', 'js/darkness/dark.js', 'DARK'],
    ['game_specific', 'js/darkness/matter.js', 'MATTERS'],
    ['currency', 'js/darkness/dark_run.js', 'DARK_RUN.mass_glyph_name'],
    ['upgrade', 'js/darkness/dark_run.js', 'DARK_RUN.upg'],
    ['upgrade', 'js/darkness/c16.js', 'CHARGERS'],
    ['milestone', 'js/darkness/exotic_atoms.js', 'EXOTIC_ATOM.milestones'],
    ['upgrade', 'js/infinity/inf.js', 'INF.upgs'],
    ['game_specific', 'js/infinity/corrupted_star.js', 'CORRUPTED_STAR'],
    ...['super', 'hyper', 'ultra', 'meta', 'exotic', 'supercritical', 'instant', 'mega'].flatMap(tier => [
        ['limiter', 'js/scaling.js', `SCALE_START.${tier}`],
        ['limiter', 'js/scaling.js', `SCALE_POWER.${tier}`],
    ]),
]
const inventory = collect(game, groups, runtime)
const records = []
function add(id, name, file, lines, expression, symbol, inputs, output, domain, order, cases) {
    records.push(formula(game, id, name, file, lines, {
        expression, original_symbol: symbol, inputs, output, domain, order,
    }, cases.map(([test, code, expected]) => check(test, evaluate(code), expected))))
}

add('mass-upgrade-cost', 'Mass upgrade cost', 'js/buildings.js', 'getMassUpgradeCost L908–928',
    'i≤3: start_i × inc_i^S_massUpg(level/fp). i=4: 10^(start_4 × inc_4^(S_massUpg4(level)^1.5)).',
    'getMassUpgradeCost', ['i', 'level', 'tmp.massFP', 'rank', 'tier', 'Infinity upgrade 2', 'scaling state'],
    'mass cost', 'i=1..4, level≥0, positive fp; cases cover fresh-state levels below scaling',
    ['rank and Tier 3 each adjust inc by a power of 0.8 where applicable', 'divide level by fp, then scale (i≤3)', 'exponentiate, then multiply start for i≤3; for i=4 use exponent chain'], [
        ['Muscler initial cost', 'getMassUpgradeCost(1,E(0)).toNumber()', 10],
        ['Muscler level 2 exponent', 'getMassUpgradeCost(1,E(2)).toNumber()', 10 * 1.5 ** 2],
        ['Booster level 2 exponent', 'getMassUpgradeCost(2,E(2)).toNumber()', 100 * 4 ** 2],
        ['Rank 2 discount', '(() => { player.ranks.rank=E(2); const x=getMassUpgradeCost(1,E(2)); player.ranks.rank=E(0); return x.toNumber() })()', 10 * 1.5 ** 1.6],
        ['Mass upgrade 4 tower baseline', 'getMassUpgradeCost(4,E(0)).eq("ee100")', true],
    ])

add('mass-upgrade-bulk', 'Mass upgrade bulk', 'js/buildings.js', 'getMassUpgradeBulk L930–951',
    'i≤3 and mass≥start: floor(1 + fp × S_massUpg^-1(log_inc(max(1,mass/start)))); below start: 0. i=4 inverses log10, start division, log_inc, 1.5 power and scaling before rounding.',
    'getMassUpgradeBulk', ['i', 'player.mass', 'tmp.massFP', 'rank', 'tier', 'scaling state'], 'affordable target level',
    'i=1..4, non-negative mass', ['check minimum cost', 'apply inverse in reverse order', 'offset +1 and floor; the target is used to derive the last price, not a geometric sum'], [
        ['Below starting cost', 'player.mass=E(9); getMassUpgradeBulk(1).toNumber()', 0],
        ['At starting cost', 'player.mass=E(10); getMassUpgradeBulk(1).toNumber()', 1],
        ['Within fourth price', 'player.mass=E(34); getMassUpgradeBulk(1).toNumber()', 4],
        ['Hyper-value starting cost', 'player.mass=E("ee100"); getMassUpgradeBulk(4).toNumber()', 1],
    ])

add('exact-price-purchase', 'Building purchase charging', 'js/buildings.js', 'BUILDINGS.buy L832–851',
    'Reject resource<cost; increase level (or target bulk). Subtract price iff noSpend is false and resource>price.',
    'BUILDINGS.buy', ['existing resource', 'building price', 'bulk', 'noSpend', 'allowPurchase'], 'building level and resource',
    'Unlocked Muscler with no noSpend upgrade in cases', ['check first cost', 'update levels', 'for bulk reprice at last acquired level', 'apply strict > before subtraction'], [
        ['Exact price remains in resource', 'player.ranks.rank=E(1); player.mass=E(10); BUILDINGS.buy("mass_1"); [player.mass.toNumber(),player.build.mass_1.amt.toNumber()]', [10, 1]],
        ['Above price subtracts price', 'player.mass=E(16); BUILDINGS.buy("mass_1"); [player.mass.toNumber(),player.build.mass_1.amt.toNumber()]', [1, 2]],
    ])

add('rank-cost', 'Rank requirement', 'js/ranks.js', 'updateRanksTemp L623–643',
    '10 × 10^((S_rank(rank/ffp2)^rooted_fp / fp)^1.15). Affordability additionally rejects specified challenges/Fermion.',
    'updateRanksTemp', ['current rank', 'fragment factors', 'Galaxy Prestige effect 3', 'mass', 'challenge'],
    'next rank mass requirement and can', 'rank≥0; unmodified and pre-scaling in cases', ['normalize rank and apply scaleEvery', 'Galaxy Prestige exponent, divide fp', 'use 1.15 exponent then exponential'], [
        ['First Rank not affordable below 10', 'player.ranks.rank=E(0); player.mass=E(9); updateRanksTemp(); [tmp.ranks.rank.req.toNumber(),tmp.ranks.rank.can]', [10, false]],
        ['First Rank threshold', 'player.mass=E(10); updateRanksTemp(); [tmp.ranks.rank.req.toNumber(),tmp.ranks.rank.can]', [10, true]],
        ['Third Rank threshold formula', 'player.ranks.rank=E(2); updateRanksTemp(); tmp.ranks.rank.req.toNumber()', 10 * 10 ** (2 ** 1.15)],
    ])

add('rage-power-base', 'Rage Power gain', 'js/main.js', 'FORMS.rp.gain L385–412',
    'Rage base is (mass/1e15)^(1/3); floor after modifiers. Under 1e15 or in C16, C7 or C10, return 0.',
    'FORMS.rp.gain', ['player.mass', 'Rank', 'Tier', 'particles', 'elements', 'challenge', 'darkness'],
    'integer Rage Power gain', 'tested with fresh modifiers except explicit Rank 14', ['cutoff', 'multipliers including Rank 14 ×2', 'effects may switch from multiply to power', 'challenge/primordium and dilation transforms', 'floor'], [
        ['Below threshold', 'player.ranks.rank=E(0); player.mass=E(9e14); updateTemp(); FORMS.rp.gain().toNumber()', 0],
        ['Threshold', 'player.mass=E(1e15); updateTemp(); FORMS.rp.gain().toNumber()', 1],
        ['Decimal rounding at exactly eight times threshold', 'player.mass=E(8e15); updateTemp(); FORMS.rp.gain().toNumber()', 1],
        ['Above rounded boundary', 'player.mass=E(8.1e15); updateTemp(); FORMS.rp.gain().toNumber()', 2],
        ['Rank 14 multiplier', 'player.ranks.rank=E(14); updateTemp(); FORMS.rp.gain().toNumber()', 4],
    ])

add('overflow', 'Iterated logarithm overflow', 'js/saves.js', 'overflow L636–646',
    's=max(start, iteratedexp10(meta−1,1.0001)); if x≥s, return E_meta((L_meta(x)/L_meta(s))^power × L_meta(s)); else x.',
    'overflow', ['x', 'start', 'power', 'meta'], 'adjusted value', 'tested with positive x and meta 1 or 2', ['NaN mag → 0', 'normalize threshold', 'compress ratio in iterated-log space', 'reconstruct via iterated exponentiation'], [
        ['Just below threshold', 'overflow(E("1e99"),E("1e100"),0.5,1).log10().toNumber()', 99],
        ['At threshold', 'overflow(E("1e100"),E("1e100"),0.5,1).log10().toNumber()', 100],
        ['Power in log space', 'overflow(E("1e400"),E("1e100"),0.5,1).log10().toNumber()', 200],
        ['Power in two-fold log space', 'overflow(E("ee400"),E("ee100"),0.5,2).iteratedlog(10,2).toNumber()', 200],
    ])

add('rank-scaling', 'Scaling order and inverse', 'js/saves.js', 'Decimal.prototype.scale, scaleName, scaleEvery L28–69',
    'At x≥s, power mode gives s(x/s)^p; exp gives s p^(x−s); dil gives 10^[log10(s)(log10(x)/log10(s))^p]; alt_exp gives s p^(x/s−1). Runtime applies strongest listed tier first; reverse visits tiers in ascending order.',
    'Decimal.prototype.scaleEvery', ['x', 'resource', 'start table', 'power table', 'exclusion state', 'per-stage factors'],
    'scaled value or inverse', 'positive fixed factors; source picks the mode from tier index',
    ['read thresholds from tmp', 'effective exponent = baseExponent ^ modifier', 'apply stage and divide its factor', 'inverse multiplies factor before undoing stage'], [
        ['Just before Rank Super', 'E(49).scaleEvery("rank").toNumber()', 49],
        ['Rank Super threshold', 'E(50).scaleEvery("rank").toNumber()', 50],
        ['Rank Super power', 'E(100).scaleEvery("rank").toNumber()', 50 * 2 ** 1.5],
        ['Multi-tier inverse', 'E(150).scaleEvery("rank").scaleEvery("rank",true).toNumber()', 150],
    ])


if (process.argv.includes('--verify-source')) {
  const { compareSnapshots, decimalNear } = require('../../tools/runtime-snapshot-compare.cjs');
  const priorInventory = require('./inventory.json');
  const priorRecords = require('./records.json');
  const knownVolatileIndexes = new Set([398, 400, 427, 574]);
  const inventoryResult = compareSnapshots(inventory, priorInventory, {
    exceptionalDecimalPaths: new Set([...knownVolatileIndexes].map(
      index => `$.candidates[${index}].fields.cost.value`)),
  });
  const formulasResult = compareSnapshots(records, priorRecords);
  const normalizedCosts = new Map(require('./cost-records.json').map(row => [row.id, row]));
  let checked = 0;
  let tolerated = 0;
  for (const candidate of inventory.candidates) {
    if (candidate.fields?.cost?.type !== 'decimal') continue;
    const reference = normalizedCosts.get(candidate.id);
    if (!reference) throw new Error('Missing normalized cost ' + candidate.id);
    const live = candidate.fields.cost.value, pinned = reference.data.cost_decimal;
    const position = inventory.candidates.indexOf(candidate);
    const isKnownUnstable = knownVolatileIndexes.has(position);
    if (!decimalNear(live, pinned)
        && !(isKnownUnstable && decimalNear(live, pinned, 0.015))) {
      throw new Error('Cost value not equivalent: ' + candidate.id + ' ' + live + ' / ' + pinned);
    }
    if (live !== pinned) tolerated++;
    checked++;
  }
  if (checked !== 955 || normalizedCosts.size !== 955) throw new Error('Cost cardinality drift');
  console.log(JSON.stringify({
    game, source: 'SHA-256 pinned deployed runtime',
    candidateCount: inventory.candidates.length,
    formulas: records.length, comparedCosts: checked,
    candidateDecimalNoise: inventoryResult.toleratedDecimalMantissaDifferences,
    formulaDecimalNoise: formulasResult.toleratedDecimalMantissaDifferences,
    costDecimalNoise: tolerated,
    knownVolatileCostIds: [...knownVolatileIndexes].map(i => inventory.candidates[i].id),
    excludedLargerDecimalDrifts: inventoryResult.explicitlyExcludedDecimalDrifts,
    simulation: 'not run in this CI mode',
  }));
  process.exit(0);
}

function trajectory(strategy) {
    const { evaluate: run } = boot(game)
    return JSON.parse(run(`JSON.stringify((() => {
        const strategy = ${JSON.stringify(strategy)};
        const points = [], events = [];
        player.quotes.push(1);
        for (let tick = 1; tick <= 1200; tick++) {
            updateTemp(); calc(1/FPS);
            if (strategy !== 'idle') {
                updateRanksTemp();
                if (player.ranks.rank.lt(1) && tmp.ranks.rank.can) {
                    RANKS.reset("rank");
                    events.push({kind:"rank",seconds:tick/FPS});
                }
                if (BUILDINGS_DATA.mass_1.isUnlocked && player.build.mass_1.amt.lt(3)
                    && player.mass.gte(BUILDINGS_DATA.mass_1.cost())) {
                    BUILDINGS.buy("mass_1");
                    events.push({kind:"muscler",seconds:tick/FPS, level:player.build.mass_1.amt.toString()});
                }
            }
            if (tick % FPS === 0 && tick % (FPS*5) === 0) points.push({
                seconds:tick/FPS,mass:player.mass.toString(),mass_gain:tmp.massGain.toString(),rank:player.ranks.rank.toString()
            });
        }
        return {strategy,points,events};
    })())`, "imr-trajectory", 60000))
}
const simulation = {
    mode: 'partial_upstream_vm', game_id: game, version_id: inventory.version_id,
    assumptions: { initial_state: 'getPlayerData + four temp refreshes', ticks_per_second: 20, seconds: 60, offline: false,
        policy: 'idle 또는 첫 Rank 이후 Muscler 3회까지 단일 구매. 장기 전이는 지원 범위 밖이다.' },
    strategies: ['idle', 'first-rank-and-muscler'].map(trajectory),
}
check('Idle 60s mass', Number(simulation.strategies[0].points.at(-1).mass), 120)
assertGraph(simulation.strategies[1])
generate(game, inventory, records, simulation, process.argv[2] === '--write')

function assertGraph(active) {
    check('Rank event order', active.events.map(event => event.kind), ['rank', 'muscler', 'muscler', 'muscler'])
}
