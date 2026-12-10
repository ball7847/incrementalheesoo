'use strict';

const {createContext, runInContext} = require('node:vm');
const {source} = require('./source-audit.cjs');

function simulate({strategy = 'immediate', horizon = 15, dt = 0.05} = {}) {
    if (!['immediate', 'delayed', 'idle'].includes(strategy) || !Number.isFinite(horizon) ||
        !Number.isFinite(dt) || horizon < 0 || dt <= 0 || horizon / dt > 1e6) {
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
        if (strategy !== 'idle' && points.gte(10) && resets < 2 && (strategy !== 'delayed' || t >= 5)) {
            const gain = points.div(10).sqrt().floor();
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
        samples.push({t, points: points.toString(), prestige: prestige.toString(), point_rate: begin ? 1 : 0});
        points = points.add(begin ? dt : 0);
    }
    return {game_id: 'tpt', version_id: '1.3.1', strategy, offline: false,
        horizon_seconds: horizon, dt, events, samples};
}

if (require.main === module) {
    const {strategy, horizon, dt} = JSON.parse(process.argv[2] ?? '{}');
    console.log(JSON.stringify(simulate({strategy, horizon, dt}), null, 2));
}
module.exports = simulate;
