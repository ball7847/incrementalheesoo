'use strict';

const assert = require('node:assert/strict');
const {createContext, runInContext} = require('node:vm');
const {source, topLevelFunction} = require('./source-audit.cjs');

function verify() {
    const context = createContext({
        isFunction: value => typeof value === 'function',
        hasUpgrade: () => false, hasAchievement: () => false, inChallenge: () => false,
    });
    for (const path of ['js/technical/break_eternity.js', 'js/sc.js', 'js/mod.js']) {
        runInContext(source('tpt', path).text, context, {timeout: 2000});
    }
    const game = source('tpt', 'js/game.js');
    for (const name of ['getResetGain', 'getNextAt']) {
        runInContext(topLevelFunction(game, name), context, {timeout: 2000});
    }

    const run = code => runInContext(code, context, {timeout: 2000});
    const results = [];
    function check(name, expression) {
        assert.equal(run(expression), true, name);
        results.push(name);
    }
    run(`
        var player = {p: {points: new Decimal(0)}, b: {}, g: {}, t: {}, s: {}, h: {}, q: {}};
        var tmp = {ma: {}};
        function configure(type, x, requirement, exponent) {
            tmp.p = {type, row: 0, baseAmount: new Decimal(x),
                requires: new Decimal(requirement), exponent: new Decimal(exponent), base: new Decimal(2),
                gainMult: new Decimal(1), gainExp: new Decimal(1), canBuyMax: true};
            tmp.p.resetGain = getResetGain('p');
        }
    `);
    check('initial points', 'getStartPoints().eq(10)');
    check('no generation before Begin', 'getPointGen().eq(0)');
    run('hasUpgrade = (layer, id) => layer === "p" && id === 11');
    check('Begin enables one point per second', 'getPointGen().eq(1)');
    check('normal requirement boundary', `
        configure('normal', 9, 10, 0.5);
        const below = getResetGain('p').eq(0);
        configure('normal', 10, 10, 0.5);
        below && getResetGain('p').eq(1) && getNextAt('p').eq(40)
    `);
    check('normal multiplier and power order', `
        configure('normal', 90, 10, 0.5);
        tmp.p.gainMult = new Decimal(2);
        tmp.p.gainExp = new Decimal(2);
        getResetGain('p').eq(36)
    `);
    check('static affordability and bulk gain', `
        configure('static', 32, 10, 1);
        player.p.points = new Decimal(1);
        getNextAt('p').eq(20) && getResetGain('p').eq(1)
    `);
    check('root softcap boundary and inverse', `
        const a = getSoftcapData('normal_layers', 'start');
        const hi = a.pow(3);
        softcap('normal_layers', a).eq_tolerance(a, 1e-12)
            && softcap('normal_layers', hi).eq_tolerance(a.pow(2), 1e-12)
            && reverse_softcap('normal_layers', softcap('normal_layers', hi)).eq_tolerance(hi, 1e-12)
    `);
    check('exponent-root softcap and inverse', `
        const b = getSoftcapData('normal_layers_2', 'start');
        const hi2 = b.pow(4);
        softcap('normal_layers_2', hi2).eq_tolerance(b.pow(2), 1e-12)
            && reverse_softcap('normal_layers_2', softcap('normal_layers_2', hi2)).eq_tolerance(hi2, 1e-12)
    `);
    check('log softcap continuity and inverse', `
        const c = getSoftcapData('p12', 'start');
        softcap('p12', c).eq_tolerance(c, 1e-12)
            && softcap('p12', c.pow(2)).eq_tolerance(c.times(2), 1e-12)
            && reverse_softcap('p12', softcap('p12', c.pow(2))).eq_tolerance(c.pow(2), 1e-12)
    `);
    check('row 0 static scaling order and inverse', `
        const quantity = new Decimal(1250);
        const scaled = scaleStaticCost(quantity, 0);
        const desired = quantity.pow(10).div(Decimal.pow(1225, 9)).pow(2).div(12);
        scaled.eq_tolerance(desired, 1e-12)
            && softcapStaticGain(scaled, 0).eq_tolerance(quantity, 1e-12)
    `);
    const tick = game.tree.body.find(node => node.declarations?.some(declaration =>
        declaration.init?.callee?.name === 'setInterval' && declaration.init.arguments[1]?.value === 50));
    assert.ok(tick, 'pinned timer registration is present');
    run(`
        var ticking = false, gameEnded = false, needCanvasUpdate = false, appliedDiff = 0;
        var tick;
        function setInterval(callback) { tick = callback; }
        function gameLoop(diff) { appliedDiff = diff; }
        function updateTemp() {}
        function fixNaNs() {}
        Date = {now: () => 7200000};
        player = {time: 7199950, offlineProd: true, offTime: {remain: 7200}};
    `);
    run(game.text.slice(tick.start, tick.end));
    check('offline remainder in seconds exceeds advertised one-hour limit', `
        tick();
        appliedDiff === 720.05 && player.offTime.remain === 6480
    `);
    return results;
}

if (require.main === module) console.log(JSON.stringify(verify(), null, 2));
module.exports = verify;
