'use strict'

const { boot, collect, check, formula, generate } = require('../shark-imr.cjs')
const game = 'shark'
const sourceArgument = process.argv[2] === '--write' ? process.argv[3] : process.argv[2]
const runtime = boot(game, sourceArgument?.startsWith('--') ? undefined : sourceArgument)
const { evaluate } = runtime
const me = file => `js/modules/${file}.js`
const feature = file => `js/features/${file}.js`
const groups = [
    ['currency', me('currency'), 'CURRENCIES'],
    ['upgrade', feature('shark'), 'SHARK_UPGRADES'],
    ['research', feature('research'), 'RESEARCH'],
    ['prestige', feature('resets'), 'RESETS'],
    ['automation', feature('automation'), 'AUTOMATION'],
    ['time', feature('offline'), 'offline'],
    ['limiter', me('scalings'), 'SCALINGS'],
    ['unlock', 'js/main.js', 'PROGRESS'],
    ['milestone', feature('shark'), 'SHARK.bonuses'],
    ['milestone', feature('shark'), 'SHARK.rank.bonuses'],
    ['milestone', feature('shark'), 'SHARK.tier.bonuses'],
    ['generator', feature('core-assembler'), 'CORE_ASSEMBLER'],
    ['upgrade', feature('core-reactor'), 'CORE_REACTOR'],
    ['upgrade', feature('core-radiation'), 'CORE_RAD.boosts'],
    ['game_specific', feature('cultivation'), 'ORES'],
    ['challenge', feature('explore'), 'EXPLORE'],
    ...[0, 1, 2, 3, 4].map(index => ['milestone', feature('explore'), `EXPLORE[${index}].milestone`]),
    ['research', feature('evolution'), 'EVOLUTION_TREE.effect'],
    ['research', feature('evolution'), 'EVOLUTION_TREE.charged_effect'],
    ['milestone', feature('evolution'), 'EVOLUTION_GOAL'],
    ['upgrade', feature('forge'), 'FORGE'],
    ['upgrade', feature('particle-accel'), 'PARTICLE_ACCELERATOR'],
    ['milestone', feature('singularity'), 'S_MILESTONES'],
    ['upgrade', feature('singularity'), 'REMNANT_UPGS'],
    ['upgrade', feature('solar-system'), 'ROCKET_PARTS.costs'],
    ['challenge', feature('solar-system'), 'SOLAR_SYSTEM'],
    ['upgrade', feature('solar-system'), 'SPACEBASE_UPGS'],
    ['milestone', feature('solar-system'), 'EXPERIMENT_TIER.boosts'],
    ['milestone', feature('constellation'), 'CONSTELLATION.boosts'],
    ['game_specific', feature('hadron/hadron'), 'NUCLEOBASES.ctn'],
    ['milestone', feature('hadron/hadron'), 'STARTER_UPGRADES_ON_PURCHASE'],
    ['milestone', feature('hadron/dna'), 'DNA.milestones'],
    ['challenge', feature('hadron/gal-explore'), 'GALACTIC_EXPLORE'],
    ['unlock', feature('omni/omni'), 'OMNI.goals'],
    ['milestone', feature('omni/omni'), 'OMNI.rewards'],
    ['generator', feature('omni/omni'), 'OMNI.condensers'],
    ['upgrade', feature('omni/undead'), 'UNDEAD.upgrades'],
    ['game_specific', feature('omni/decay-series'), 'DECAY_CHAIN'],
    ['milestone', feature('omni/decay-series'), 'DECAY_PARTICLES_EFFECT'],
    ['game_specific', feature('omni/isotopes'), 'ISOTOPES.ctn'],
    ['generator', feature('omni/rune'), 'RUNES'],
    ['upgrade', feature('omni/rune'), 'RUNE_UPGS'],
    ['prestige', feature('omni/rune'), 'RUNE_SACRIFICE', key => key === 'enter'],
    ['prestige', feature('loop/rebirth'), 'REBIRTH', key => key === 'reset'],
    ['upgrade', feature('loop/rebirth'), 'REBIRTH.upgrades'],
]
const inventory = collect(game, groups, runtime)
const records = []
function add(id, name, file, lines, expression, symbol, inputs, output, domain, order, cases) {
    records.push(formula(game, id, name, file, lines, {
        expression, original_symbol: symbol, inputs, output, domain, order,
    }, cases.map(([test, code, expected]) => check(test, evaluate(code), expected))))
}

add('shark-level-cost', 'Shark level cost and bulk', feature('shark'), 'SHARK.cost and SHARK.bulk L1–3; upgradeShark L673–684',
    'C(l) = root_r(b ^ S(l × m)); bulk(x) = floor(S^-1(log_b(x^r))/m)+1.',
    'SHARK.cost; SHARK.bulk', ['current level l', 'Fish x', 'cost base b', 'Core Reactor 3 r', 'exploration strength m', 'scaling S'],
    'cost and affordable target level', 'l≥0, x>0, b>1, positive m and r; tests use default b=10, m=r=1',
    ['multiply level by scaling strength', 'scale', 'raise base and root', 'reverse operations in bulk', 'auto purchase reprices last level'], [
        ['First purchase', 'SHARK.cost(E(0)).toNumber()', 1],
        ['Unscaled level 3', 'SHARK.cost(E(3)).toNumber()', 1000],
        ['Scaling begins at 10', 'SHARK.cost(E(10)).log10().toNumber()', 10],
        ['Scaled level 20', 'SHARK.cost(E(20)).log10().toNumber()', 10 * (20 / 10) ** 2],
        ['Reverse scaled level 20', 'SHARK.bulk(E("1e40")).toNumber()', 21],
    ])

add('shark-s1-cost', 'Shark upgrade s1 cost and bulk', feature('shark'), 'SHARK_UPGRADES.s1 L122–132; buyMaxSharkUpgrade L514–531',
    'C(l)=100×1.1^l; bulk(x)=floor(log_1.1(x/100))+1; effect=(l+1)^effect(s3).',
    'SHARK_UPGRADES.s1', ['current l', 'Fish x', 'effective s3 exponent'], 'cost, affordable target or multiplier',
    'l≥0; game purchase requires Shark level ≥3 and non-Omni state',
    ['evaluate threshold and affordability first', 'apply core-level multiplier before effect in updateSharkTemp', 'bulk charges price of last completed level unless free purchase unlocked'], [
        ['Base', 'SHARK_UPGRADES.s1.cost(E(0)).toNumber()', 100],
        ['Level 10', 'SHARK_UPGRADES.s1.cost(E(10)).toNumber()', 100 * 1.1 ** 10],
        ['Target level', 'SHARK_UPGRADES.s1.bulk(E(146)).toNumber()', 4],
        ['No additional s3 levels', 'SHARK_UPGRADES.s1.effect(E(4)).toNumber()', 5],
    ])

add('prestige-base', 'Prestige Shard base and reset', me('currency'), 'CURRENCIES.prestige L69–114; first reset at js/features/resets.js L2–19',
    'In the base branch, floor(10^((log10(x/1e36)+1)^0.5−1)); gain 0 for x<1e36.',
    'CURRENCIES.prestige.gain; RESETS.prestige.reset', ['total Fish x', 'research', 'exploration', 'reactors', 'black hole', 'constellation', 'Galactic Exploration'],
    'Prestige Shards', 'normal fresh state, none of the optional modifiers unlocked in cases; Omni and h13 override',
    ['threshold and expPow', 'multipliers then powers', 'later expPow modifiers', 'floor', 'reset credits gain then resets Fish, Shark level and early upgrades'], [
        ['Below cutoff', 'player.total_fish=E("1e35"); updateTemp(); CURRENCIES.prestige.gain.toNumber()', 0],
        ['At cutoff', 'player.total_fish=E("1e36"); updateTemp(); CURRENCIES.prestige.gain.toNumber()', 1],
        ['Above cutoff', 'player.total_fish=E("1e40"); updateTemp(); CURRENCIES.prestige.gain.toNumber()', Math.floor(10 ** (Math.sqrt(5) - 1))],
        ['Reset state and payout', 'RESETS.prestige.reset(false); [player.prestige.shards.toNumber(),player.prestige.times,player.fish.toNumber(),player.total_fish.toNumber(),player.shark_level.toNumber()]', [17, 1, 1, 0, 0]],
    ])

add('fish-gain-prestige-free', 'Early Fish gain', me('currency'), 'CURRENCIES.fish.gain L9–67; level bonus in js/features/shark.js L5–6',
    'For early level l≥1 with neutral modifiers, (2+s2)^l × l × effect(s1). Deployed engine applies a final tetrate10(slog10(x)), so finite-precision round-trip may perturb exact values and zero.',
    'CURRENCIES.fish.gain', ['level l', 's1 and s2', 'other modifiers'], 'Fish per second',
    'tested in standard non-Omni fresh-state at levels 1 and 3',
    ['apply Fish bonus, global and upgrade multipliers', 'ordinary powers and contextual roots', 'expPow chain and overflows', 'slog adjustments and cap', 'tetrate and hard cap when DNA milestone 1 absent'], [
        ['First level', 'player.shark_level=E(1); player.shark_upg.s1=E(0); updateTemp(); CURRENCIES.fish.gain.toNumber()', 2],
        ['Third level without upgrades', 'player.shark_level=E(3); updateTemp(); CURRENCIES.fish.gain.toNumber()', 24],
        ['Ordinary multiplier before exponents', 'player.shark_upg.s1=E(2); updateTemp(); CURRENCIES.fish.gain.toNumber()', 72],
        ['Omni override', 'player.omni.active=true; const ret=CURRENCIES.fish.gain.toNumber(); player.omni.active=false; ret', 0],
    ])

add('softcap', 'Softcap', me('formulas'), 'Decimal.prototype.softcap L47–56',
    'At x≥start and not disabled: pow → start × max(1,x/start)^power; mul → start+(x−start)/power; exp → start×expPow(x/start,power); log → start×(1+log_power(x/start)).',
    'Decimal.prototype.softcap', ['x', 'start', 'power', 'mode', 'dis'], 'modified x',
    'tests use x≥0, positive start and mode-appropriate positive power',
    ['check disable and boundary', 'apply one mode'], [
        ['Before threshold', 'E(9).softcap(10,0.5,"pow").toNumber()', 9],
        ['Threshold invariant', 'E(10).softcap(10,0.5,"pow").toNumber()', 10],
        ['Pow', 'E(40).softcap(10,0.5,"pow").toNumber()', 20],
        ['Mul', 'E(40).softcap(10,2,"mul").toNumber()', 25],
        ['Log', 'E(1000).softcap(10,10,"log").toNumber()', 30],
        ['Disabled', 'E(1000).softcap(10,0.5,"pow",true).toNumber()', 1000],
    ])

add('overflow', 'Iterated logarithm overflow', me('formulas'), 'overflow L58–68',
    's=max(start, iteratedexp10(meta−1,1.0001)); if x≥s, return E_meta((L_meta(x)/L_meta(s))^power × L_meta(s)); else x.',
    'overflow', ['x', 'start', 'power', 'meta'], 'modified x',
    'tested with positive x and meta 1 or 2', ['NaN mag → 0', 'normalize threshold', 'compress ratio in iterated-log space', 'restore via iterated exponentiation'], [
        ['Before start', 'overflow(E("1e99"),E("1e100"),0.5,1).log10().toNumber()', 99],
        ['At start', 'overflow(E("1e100"),E("1e100"),0.5,1).log10().toNumber()', 100],
        ['One iteration', 'overflow(E("1e400"),E("1e100"),0.5,1).log10().toNumber()', 200],
        ['Two iterations', 'overflow(E("ee400"),E("ee100"),0.5,2).iteratedlog(10,2).toNumber()', 200],
    ])

add('scaling', 'Scaling and inverse', me('scalings'), 'Decimal.prototype.scale and scaleAll L269–318',
    'Above start, L:(x−s)p+s; P:s(x/s)^p; E1:s p^(x−s); E2:max(x,s p^(x/s−1)); ME1:x p^(x−s); ME2:x p^(x/s−1); D:10^[log10(s)(log10(x)/log10(s))^p].',
    'Decimal.prototype.scale; Decimal.prototype.scaleAll', ['x','s','p','mode','rev','excluded stages'],
    'scaled value or inverse', 'positive x, s, p; non-degenerate log bases and valid branch domains', ['inverse handling varies by mode', 'ME branches use Lambert W', 'forward applies last-to-first, reverse applies first-to-last', 'skip excluded stages'], [
        ['Scale threshold', 'E(10).scale(10,2,"P").toNumber()', 10],
        ['Polynomial scaling', 'E(20).scale(10,2,"P").toNumber()', 40],
        ['E2 scaling', 'E(30).scale(10,3,"E2").toNumber()', 90],
        ['ME2 inverse', 'E(30).scale(10,3,"ME2").scale(10,3,"ME2",true).toNumber()', 30],
        ['Stacked scale inverse', 'E(101).scaleAll("shark_level").scaleAll("shark_level",true).toNumber()', 101],
    ])


if (process.argv.includes('--verify-source')) {
  const { compareSnapshots } = require('../../tools/runtime-snapshot-compare.cjs');
  const candidateResult = compareSnapshots(inventory, require('./inventory.json'));
  const formulaResult = compareSnapshots(records, require('./records.json'));
  console.log(JSON.stringify({
    game, source: 'SHA-256 pinned deployed runtime',
    candidateCount: inventory.candidates.length, formulas: records.length,
    candidateDecimalNoise: candidateResult.toleratedDecimalMantissaDifferences,
    formulaDecimalNoise: formulaResult.toleratedDecimalMantissaDifferences,
    simulation: 'not run in this CI mode',
  }));
  process.exit(0);
}

function trajectory(strategy) {
    const { evaluate: run } = boot(game)
    return JSON.parse(run(`JSON.stringify((() => {
        const strategy = ${JSON.stringify(strategy)}, points = [], events = [];
        for (let tick = 1; tick <= 720; tick++) {
            updateTemp(); calc(1/FPS);
            if (strategy !== 'idle' && player.fish.gte(SHARK.cost())) {
                upgradeShark(false);
                events.push({kind:"shark-level",seconds:tick/FPS,level:player.shark_level.toString()});
            }
            if (strategy === 'level-and-s1' && canAffordSharkUpgrade('s1')) {
                buySharkUpgrade('s1');
                events.push({kind:"s1",seconds:tick/FPS,level:player.shark_upg.s1.toString()});
            }
            if (tick % (FPS*4) === 0) points.push({
                seconds:tick/FPS,fish:player.fish.toString(),fish_gain:tmp.currency_gain.fish.toString(),
                shark_level:player.shark_level.toString(),s1:player.shark_upg.s1.toString()
            });
        }
        return {strategy,points,events};
    })())`, 'shark-trajectory', 90000))
}
const simulation = {
    mode: 'partial_upstream_vm', game_id: game, version_id: inventory.version_id,
    assumptions: { initial_state: 'getPlayerData + four temp refreshes', ticks_per_second: 30, seconds: 24, offline: false,
        policy: '매 틱마다 방치, 레벨 1회 구매, 레벨 구매 후 s1 1회 구매의 세 정책. 플레이 타이밍 추정에는 반응시간이 포함되지 않는다.' },
    strategies: ['idle', 'level-only', 'level-and-s1'].map(trajectory),
}
check('Idle level', simulation.strategies[0].points.at(-1).shark_level, '0')
check('First manual level', simulation.strategies[1].events[0].level, '1')
generate(game, inventory, records, simulation, process.argv[2] === '--write')
