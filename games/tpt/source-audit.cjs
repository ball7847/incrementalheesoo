'use strict';

const {createHash} = require('node:crypto');
const {readFileSync} = require('node:fs');
const {resolve} = require('node:path');
const acorn = require('internal/deps/acorn/acorn/dist/acorn');

const root = resolve(__dirname, '../..');
const sourceDir = resolve(process.env.MINING_SOURCE_DIR ?? resolve(root, '../work'));
const deployment = JSON.parse(readFileSync(resolve(root, 'sources/deployment-evidence.json')));
const unknown = Symbol('dynamic');

function source(game, path) {
    const cachedName = game + '-live-' + path.replaceAll('/', '_');
    const text = readFileSync(resolve(sourceDir, cachedName), 'utf8');
    const expected = deployment.find(row => row.game_id === game && row.repository_path === path);
    if (!expected || createHash('sha256').update(text).digest('hex') !== expected.sha256) {
        throw new Error('Source digest mismatch for ' + path);
    }
    return {text, tree: acorn.parse(text, {ecmaVersion: 'latest', locations: true}), expected};
}

function properties(object) {
    return (object?.type === 'ObjectExpression' ? object.properties : [])
        .filter(property => property.type === 'Property' && !property.computed);
}

function key(property) {
    return String(property.key.name ?? property.key.value);
}

function property(object, name) {
    return properties(object).find(candidate => key(candidate) === name);
}

function literal(node) {
    if (!node) return unknown;
    if (node.type === 'Literal' && typeof node.value !== 'bigint' && !(node.value instanceof RegExp)) {
        return node.value;
    }
    if (node.type === 'UnaryExpression' && node.operator === '-' && typeof literal(node.argument) === 'number') {
        return -literal(node.argument);
    }
    if (node.type === 'NewExpression' && node.callee.name === 'Decimal' && node.arguments.length === 1) {
        const value = literal(node.arguments[0]);
        if (typeof value === 'number' || typeof value === 'string') return {decimal: String(value)};
    }
    if (node.type === 'ArrayExpression') {
        const items = node.elements.map(literal);
        if (!items.includes(unknown)) return items;
    }
    return unknown;
}

function group(id, kind, name, node, fields, from) {
    const data = {};
    const dynamic = [];
    for (const field of fields) {
        const definition = property(node, field);
        if (!definition) continue;
        const constant = literal(definition.value);
        if (constant === unknown) dynamic.push(field);
        else data[field] = constant;
    }
    return {
        id, kind, name, data, dynamic, status: 'identified',
        source: {
            path: from.expected.repository_path,
            line: node.loc.start.line,
            end_line: node.loc.end.line,
            sha256: from.expected.sha256,
            url: from.expected.url,
        },
    };
}

function functions(from) {
    return from.tree.body.filter(node => node.type === 'FunctionDeclaration');
}

function nameFrom(node, fallback) {
    for (const field of ['title', 'name', 'resource']) {
        const name = literal(property(node, field)?.value);
        if (typeof name === 'string') return name;
    }
    return fallback;
}

function topLevelFunction(from, name) {
    const node = functions(from).find(node => node.id.name === name);
    if (!node) throw new Error('Missing function ' + name);
    return from.text.slice(node.start, node.end);
}


function inventory() {
    const layersSource = source('tpt', 'js/layers.js');
    const caps = source('tpt', 'js/sc.js');
    const layers = layersSource.tree.body
        .filter(node => node.type === 'ExpressionStatement' && node.expression.type === 'CallExpression'
            && node.expression.callee.name === 'addLayer')
        .map(node => node.expression.arguments);
    const rows = [];
    const categories = {
        upgrades: 'upgrade', buyables: 'generator', milestones: 'milestone',
        challenges: 'challenge', achievements: 'achievement', clickables: 'game_specific',
        bars: 'game_specific', infoboxes: 'game_specific',
    };
    const layerFields = ['name', 'symbol', 'resource', 'baseResource', 'baseAmount', 'requires', 'type',
        'row', 'branches', 'startData', 'gainMult', 'gainExp', 'exponent', 'base', 'effect', 'canReset',
        'getResetGain', 'getNextAt', 'canBuyMax', 'autoPrestige', 'automate', 'passiveGeneration',
        'increaseUnlockOrder', 'doReset', 'resetsNothing', 'layerShown', 'onPrestige', 'update'];
    const childFields = ['title', 'name', 'cost', 'effect', 'goal',
        'completionLimit', 'currencyInternalName', 'currencyDisplayName', 'currencyLayer',
        'rewardEffect', 'done', 'unlocked', 'canAfford', 'fullDisplay', 'onPurchase', 'onClick'];
    for (const [idNode, object] of layers) {
        const id = literal(idNode);
        const prefix = 'tpt/layer/' + id;
        const type = literal(property(object, 'type')?.value);
        const kind = typeof type === 'string' && type !== 'none' ? 'prestige' : 'game_specific';
        rows.push(group(prefix, kind, nameFrom(object, id), object, layerFields, layersSource));
        for (const [section, kind] of Object.entries(categories)) {
            for (const entry of properties(property(object, section)?.value)) {
                if (entry.value.type !== 'ObjectExpression') continue;
                const entryId = key(entry);
                rows.push(group(prefix + '/' + section + '/' + entryId, kind,
                    nameFrom(entry.value, entryId), entry.value, childFields, layersSource));
            }
        }
    }
    const definitions = new Map(caps.tree.body.filter(node => node.type === 'VariableDeclaration')
        .flatMap(node => node.declarations).map(node => [node.id.name, node.init]));
    for (const cap of properties(definitions.get('SOFTCAPS'))) {
        rows.push(group('tpt/softcap/' + key(cap), 'limiter', nameFrom(cap.value, key(cap)),
            cap.value, ['type', 'start', 'mag', 'exp', 'display'], caps));
    }
    for (const [index, scale] of definitions.get('STATIC_SCALE_DATA').elements.entries()) {
        rows.push(group('tpt/static-scale/' + index, 'limiter', 'Static scaling ' + index,
            scale, ['start', 'exp', 'start_adj', 'exp_adj'], caps));
    }
    return {game_id: 'tpt', version_id: '1.3.1', coverage_complete: false,
        discovered_count: rows.length, total_content: null, completion_rate: null, candidates: rows};
}

if (require.main === module) process.stdout.write(JSON.stringify(inventory(), null, 2) + '\n');
module.exports = {source, functions, properties, key, literal, property, unknown, group, topLevelFunction, inventory};
