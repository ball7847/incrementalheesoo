'use strict';

const {source, functions, properties, key, literal, unknown, group} = require('../tpt/source-audit.cjs');

function inventory() {
    const constants = source('dd', 'scripts/constants.js');
    const script = source('dd', 'scripts/script.js');
    const files = [
        'achievements', 'alchemy', 'blood', 'dragon', 'essence', 'fire', 'gold', 'holyPolyhedrons',
        'knowledge', 'magic', 'magicChallenges', 'nuclearPasta', 'plague', 'planets', 'sigils',
    ];
    const rows = [];
    const definitions = new Map(constants.tree.body.filter(node => node.type === 'VariableDeclaration')
        .flatMap(node => node.declarations).map(node => [node.id.name, node.init]));

    function add(id, kind, name, node, values, from) {
        const row = group(id, kind, name, node, [], from);
        row.data = values;
        rows.push(row);
    }
    for (const [name, node] of definitions) {
        if (node?.type !== 'ArrayExpression') continue;
        const kind = /Upgrade.*Costs$/.test(name) ? 'upgrade' :
            name === 'hypergodDefeatCosts' || name === 'hellLayerNames' ? 'challenge' : null;
        if (!kind) continue;
        const bases = name.endsWith('InitialCosts') ? definitions.get(name.replace(/InitialCosts$/, 'Base')) : null;
        for (const [index, child] of node.elements.entries()) {
            if (child === null || (bases && index === 0)) continue;
            const value = literal(child);
            const base = literal(bases?.elements[index]);
            const data = {array: name, index};
            if (value !== unknown) data[name.endsWith('Names') ? 'label' : 'cost_constant'] = value;
            if (base !== unknown) data.cost_base = base;
            add('dd/table/' + name + '/' + index, kind, name + '[' + index + ']', child, data, constants);
        }
    }
    const names = definitions.get('achievementNames');
    const requirements = definitions.get('achievementRequirements');
    for (const [category, items] of names.elements.entries()) {
        if (items?.type !== 'ArrayExpression') continue;
        for (const [index, node] of items.elements.entries()) {
            if (node === null) continue;
            const title = literal(node);
            if (typeof title !== 'string' || !title) continue;
            const threshold = literal(requirements.elements[category]?.elements?.[index]);
            add('dd/achievement/' + category + '/' + index, 'achievement', title, node,
                {category, index, ...(threshold !== unknown ? {requirement_constant: threshold} : {})}, constants);
        }
    }
    const reset = functions(script).find(node => node.id.name === 'reset');
    const startData = reset.body.body.find(node => node.expression?.left?.name === 'game').expression.right;
    for (const field of properties(startData)) {
        const value = literal(field.value);
        add('dd/state/' + key(field), 'game_specific', key(field), field,
            value === unknown ? {dynamic: true} : {initial_value: value}, script);
    }
    for (const name of [...files, 'script']) {
        const from = name === 'script' ? script : source('dd', 'scripts/' + name + '.js');
        for (const fn of functions(from)) {
            if (!/reset|buy|max|gain|convert|unlock|achiev|challenge|effect|production|offline|update|auto|stage/i.test(fn.id.name)) continue;
            add('dd/function/' + name + '/' + fn.id.name, 'game_specific', fn.id.name, fn,
                {parameters: fn.params.map(param => param.name ?? param.left?.name ?? param.type)}, from);
        }
    }
    return {game_id: 'dd', version_id: 'web-1.0.0-2026-12-10', coverage_complete: false,
        discovered_count: rows.length, total_content: null, completion_rate: null, candidates: rows};
}

if (require.main === module) process.stdout.write(JSON.stringify(inventory(), null, 2) + '\n');
module.exports = inventory;
