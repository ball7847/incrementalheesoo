'use strict';

const {createContext, runInContext} = require('node:vm');
const {source} = require('./source-audit.cjs');

function simulate({strategy = 'immediate', horizon = 15, dt = 0.05, prestigeRequirement = 10, pointRate = 1} = {}) {
    if (!['immediate', 'delayed', 'idle'].includes(strategy) || !Number.isFinite(horizon) ||
        !Number.isFinite(dt) || horizon < 0 || dt <= 0 || horizon / dt > 1e6 ||
        ![prestigeRequirement, pointRate].every(value => Number.isFinite(value) && value > 0)) {
        throw new Error('Expected a known policy and finite, bounded simulation time');
    }
    const context = createContext();
    runInContext(source('tpt', 'js/technical/break_eternity.js').text, context, {timeout: 2000});
    const Decimal = runInContext('Decimal', context);
    let points = new Decimal(10);
    let prestige = new Decimal(0);
    let begin = false;
    let resets = 0;
    const events = [];
    const samples = [];

    for (let step = 0; step <= Math.floor(horizon / dt); step++) {
        const t = step * dt;
        if (strategy !== 'idle' && points.gte(prestigeRequirement) && resets < 2 && (strategy !== 'delayed' || t >= 5)) {
            const gain = points.div(prestigeRequirement).sqrt().floor();
            prestige = prestige.add(gain);
            points = new Decimal(0);
            resets++;
            events.push({t, event: 'prestige', reward: gain.toString()});
        }
        if (strategy !== 'idle' && !begin && prestige.gte(1)) {
            prestige = prestige.sub(1);
            begin = true;
            events.push({t, event: 'p11'});
        }
        samples.push({t, points: points.toString(), prestige: prestige.toString(), point_rate: begin ? pointRate : 0});
        points = points.add(begin ? dt * pointRate : 0);
    }
    return {game_id: 'tpt', version_id: '1.3.1', strategy, offline: false,
        horizon_seconds: horizon, dt, prestigeRequirement, pointRate, events, samples};
}

if (require.main === module) {
    console.log(JSON.stringify(simulate(JSON.parse(process.argv[2] ?? '{}')), null, 2));
}
module.exports = simulate;
