'use strict';

const {createContext, runInContext} = require('node:vm');
const {source} = require('../tpt/source-audit.cjs');

function simulate({strategy = 'manual', horizon = 60, clickInterval = 1, costScale = 1, growthBase = 1.1} = {}) {
    if (!['manual', 'idle'].includes(strategy) || ![horizon, clickInterval, costScale, growthBase].every(Number.isFinite) ||
        horizon < 0 || clickInterval <= 0 || costScale <= 0 || growthBase < 1 || horizon / clickInterval > 1e5 ||
        horizon > 5e4) {
        throw new Error('Expected a known policy and finite, bounded simulation parameters');
    }
    const context = createContext();
    runInContext(source('dd', 'scripts/break_eternity.js').text, context, {timeout: 2000});
    const Decimal = runInContext('Decimal', context);
    let gold = new Decimal(0);
    let miners = 0;
    let nextClick = clickInterval;
    let nextTick = 0.5;
    const events = [];
    const samples = [{t: 0, gold: '0', miners, gold_rate: 0}];
    const cost = () => new Decimal(growthBase).pow(miners).times(20 * costScale).floor();

    while (Math.min(nextTick, strategy === 'manual' ? nextClick : Infinity) <= horizon) {
        const time = Math.min(nextTick, strategy === 'manual' ? nextClick : Infinity);
        if (time === nextTick) {
            gold = gold.add(miners * 0.5);
            nextTick += 0.5;
        }
        if (strategy === 'manual' && time === nextClick) {
            gold = gold.add(1);
            nextClick += clickInterval;
        }
        if (strategy === 'manual' && gold.gte(cost())) {
            const paid = cost();
            gold = gold.sub(paid);
            miners++;
            events.push({t: time, event: 'miner', count: miners, cost: paid.toString()});
        }
        samples.push({t: time, gold: gold.toString(), miners, gold_rate: miners});
    }
    return {game_id: 'dd', version_id: 'web-1.0.0-2026-12-10', strategy, offline: false,
        horizon_seconds: horizon, clickInterval, costScale, growthBase, events, samples};
}

if (require.main === module) console.log(JSON.stringify(simulate(JSON.parse(process.argv[2] ?? '{}')), null, 2));
module.exports = simulate;
