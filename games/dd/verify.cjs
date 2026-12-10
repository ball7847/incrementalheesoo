'use strict';

const assert = require('node:assert/strict');
const {createContext, runInContext} = require('node:vm');
const {source, functions, topLevelFunction} = require('../tpt/source-audit.cjs');

function verify() {
    const context = createContext({
        document: {getElementById: () => ({}), getElementsByClassName: () => [{}, {style: {}}]},
        format: value => String(value),
    });
    const run = code => runInContext(code, context, {timeout: 2000});
    run(source('dd', 'scripts/break_eternity.js').text);
    run(source('dd', 'scripts/gold.js').text);
    const script = source('dd', 'scripts/script.js');
    const updateSmall = functions(script).find(node => node.id.name === 'updateSmall');
    function snippet(node) {
        assert.ok(node, 'pinned AST fragment is present');
        return script.text.slice(node.start, node.end);
    }
    const goldProduction = updateSmall.body.body.find(node => node.expression?.left?.property?.name === 'goldPerSecond');
    const magicScore = updateSmall.body.body.find(node => node.type === 'IfStatement' &&
        node.consequent?.body?.some(step => step.expression?.left?.property?.name === 'magicScoreToGet'));
    const indigo = magicScore.consequent.body.find(node => node.type === 'IfStatement' &&
        node.test.left?.property?.name === 'unlocks' && node.test.right?.value === 12 &&
        snippet(node).includes('game.indigoSigils'));
    const results = [];
    function check(name, expression) {
        assert.equal(run(expression), true, name);
        results.push(name);
    }
    run(`
        function start(gold = 0, upgrade = 0) {
            game = {gold: new Decimal(gold), goldPerClick: new Decimal(1), miners: new Decimal(0),
                minerCost: new Decimal(20), platinumUpgradesBought: [0, 0, 0, upgrade], fire: new Decimal(0)};
        }
    `);
    check('manual gold and price boundary', `
        start(18);
        produceGold();
        buyMiner();
        const below = game.gold.eq(19) && game.miners.eq(0);
        produceGold();
        buyMiner();
        below && game.gold.eq(0) && game.miners.eq(1) && game.minerCost.eq(22)
    `);
    check('platinum index 3 reduces growth base', `
        start(20, 2);
        buyMiner();
        game.minerCost.eq(21)
    `);
    check('floored individual costs and geometric bulk costs differ', `
        start(66);
        buyMiner();
        buyMiner();
        buyMiner();
        const single = game.miners.eq(3) && game.gold.eq(0);
        start(66);
        buyMaxMiners();
        single && game.miners.eq(2) && game.gold.eq_tolerance(24, 1e-12)
    `);
    check('Gold/second base is one per miner at zero fire', `
        start(66);
        buyMiner(); buyMiner(); buyMiner();
        ${snippet(goldProduction)}
        game.goldPerSecond.eq(3)
    `);
    check('fire applies logarithmic base production multiplier', `
        game.fire = new Decimal(90);
        ${snippet(goldProduction)}
        game.goldPerSecond.eq(9)
    `);
    check('deployed Indigo Sigils branch at unlock 12', `
        game.indigoSigils = new Decimal(2);
        game.magicScoreToGet = new Decimal(10);
        game.unlocks = 11;
        ${snippet(indigo)}
        const before = game.magicScoreToGet.eq(10);
        game.unlocks = 12;
        ${snippet(indigo)}
        before && game.magicScoreToGet.eq(810)
    `);
    const essence = source('dd', 'scripts/essence.js');
    for (const name of ['gainFinalityCube', 'gainMaxFinalityCubes']) {
        run(topLevelFunction(essence, name));
    }
    run(`
        function finality(gold) {
            game = {gold: new Decimal(gold), finalityCubes: new Decimal(0),
                finalityCubeCost: new Decimal('ee7.5e9')};
        }
    `);
    check('Finality threshold, no gold consumption and next threshold', `
        finality('ee7.4e9');
        gainFinalityCube();
        const belowCube = game.finalityCubes.eq(0);
        finality('ee7.5e9');
        gainFinalityCube();
        belowCube && game.finalityCubes.eq(1) && game.finalityCubeCost.eq_tolerance('ee1e10', 1e-12)
            && game.gold.eq('ee7.5e9')
    `);
    check('Finality bulk equals sequential acquisitions on a representative double exponent', `
        finality('ee1.26e10');
        for (let i = 0; i < 4; i++) gainFinalityCube();
        const individual = game.finalityCubes;
        finality('ee1.26e10');
        gainMaxFinalityCubes();
        game.finalityCubes.eq(3) && game.finalityCubes.eq(individual)
            && game.finalityCubeCost.eq_tolerance('ee1.5e10', 1e-12)
    `);
    return results;
}

if (require.main === module) console.log(JSON.stringify(verify(), null, 2));
module.exports = verify;
