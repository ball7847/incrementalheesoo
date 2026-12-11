'use strict'

const assert = require('node:assert/strict')
const crypto = require('node:crypto')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const project = path.join(__dirname, '..')
const defaultCache = path.resolve(project, '../work')
const evidence = JSON.parse(fs.readFileSync(path.join(project, 'sources/deployment-evidence.json')))
const games = JSON.parse(fs.readFileSync(path.join(project, 'sources/games.json')))
const source = (id, repositoryPath) => evidence.find(
    row => row.game_id === id && row.repository_path === repositoryPath
)

function boot(game, cache = defaultCache, { directGlobals = false } = {}) {
    const read = repositoryPath => {
        const entry = source(game, repositoryPath)
        assert.ok(entry?.sha256, `Missing baseline for ${game} ${repositoryPath}`)
        const bytes = fs.readFileSync(path.join(cache, `${game}-live-${repositoryPath.replaceAll('/', '_')}`))
        assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'), entry.sha256, repositoryPath)
        return bytes.toString('utf8')
    }

    const noop = () => {}
    const observationTime = Date.parse('2026-12-10T00:00:00Z')
    class FrozenDate extends Date {
        constructor(...args) {
            super(...(args.length ? args : [observationTime]))
        }
        static now() { return observationTime }
    }
    const globals = {
        console: { log: noop, warn: noop, error: noop },
        Date: FrozenDate,
        window: { addEventListener: noop },
        document: { body: { style: {} }, addEventListener: noop },
        setTimeout: noop,
        setInterval: noop,
    }
    // Opt-in standard V8 global object: original scripts and isolation unchanged.
    // Avoid the contextified global proxy cost in long source-reference runs.
    const context = directGlobals
        ? Object.assign(vm.createContext(vm.constants.DONT_CONTEXTIFY), globals)
        : vm.createContext(globals)
    const evaluate = (expression, filename = 'research-harness', timeout = 5000) => vm.runInContext(
        expression, context, { timeout, filename }
    )
    const scripts = read('index.html').matchAll(/<script src="([^"]+\.js)"/g)
    for (const [, repositoryPath] of scripts) {
        if (!repositoryPath.startsWith('js/') || repositoryPath === 'js/iconify-icon.min.js') continue
        evaluate(read(repositoryPath), repositoryPath)
    }

    if (game === 'shark') {
        evaluate('player = getPlayerData(); reloadTemp(); setupLanguage("EN"); setupCurrencies()')
    } else {
        evaluate(`player = getPlayerData(); resetTemp();
            tmp.el = new Proxy({}, {get: () => new Proxy({}, {get: () => () => {}})});`)
    }
    evaluate('for (let i = 0; i < 4; i++) updateTemp()')
    return { evaluate, read }
}

function descriptorSnapshot(value) {
    if (value === null || typeof value !== 'object') return { value: encodeValue(value) }
    if (Array.isArray(value)) return { tuple: Array.from(value, entry => encodeValue(entry, 2)) }
    const fields = {}
    for (const [field, descriptor] of Object.entries(Object.getOwnPropertyDescriptors(value))) {
        if (descriptor.get || descriptor.set) {
            fields[field] = { type: 'accessor', read: Boolean(descriptor.get), write: Boolean(descriptor.set) }
        } else if (typeof descriptor.value === 'string' && /^(desc|description|effDesc)$/i.test(field)) {
            fields[field] = { type: 'display_text' }
        } else {
            fields[field] = encodeValue(descriptor.value, 2)
        }
    }
    return fields
}

function encodeValue(value, depth = 0) {
    if (typeof value === 'function') return { type: 'function' }
    if (value && typeof value === 'object') {
        if (typeof value.layer === 'number' && typeof value.mag === 'number') {
            return { type: 'decimal', value: value.toString() }
        }
        if (Array.isArray(value)) {
            const result = { type: 'array', length: value.length }
            if (depth > 0) result.entries = Array.from(value, entry => encodeValue(entry, depth - 1))
            return result
        }
        return { type: 'object', keys: Object.keys(value) }
    }
    if (typeof value === 'number' && !Number.isFinite(value)) return { type: 'number', value: String(value) }
    if (value === undefined) return { type: 'undefined' }
    return value
}

function collect(game, groups, runtime) {
    const { evaluate, read } = runtime
    const gameSource = games.find(entry => entry.id === game)
    const candidates = []
    for (const [kind, file, expression, filter] of groups) {
        const recordEvidence = source(game, file)
        assert.ok(recordEvidence, file)
        const rootSymbol = /[\w$]+/.exec(expression)[0]
        const locator = expression
        const sourceLines = read(file).split(/\r?\n/)
        const line = sourceLines.findIndex(text => new RegExp(`\\b${rootSymbol}\\b`).test(text)) + 1
        assert.ok(line, `${file}: ${rootSymbol}`)
        const registry = evaluate(expression)
        for (const [key, descriptor] of Object.entries(Object.getOwnPropertyDescriptors(registry))) {
            if (key === 'length' || (filter && !filter(key, descriptor))) continue
            const value = descriptor.value
            if (value === null || value === undefined && !descriptor.get) continue
            const snapshot = descriptor.get ? { value: { type: 'computed_getter' } } : descriptorSnapshot(value)
            const symbol = `${expression}[${JSON.stringify(key)}]`
            const label = typeof snapshot.name === 'string' ? snapshot.name : typeof snapshot.title === 'string'
                ? snapshot.title : symbol
            candidates.push({
                id: `${game}/inventory/${expression.replaceAll(/[^\w.-]/g, '_')}/${encodeURIComponent(key)}`,
                game_id: game, version_id: gameSource.source_reference_commit, kind,
                name: { original: label }, symbol, path: file,
                locator: `${locator} (registry anchor L${line})`,
                status: 'VERIFIED', coverage: 'registry_entry', fields: snapshot,
                evidence: [{ url: recordEvidence.url, sha256: recordEvidence.sha256,
                    commit: gameSource.source_reference_commit, path: file,
                    locator: `${symbol} (runtime own property)`, method: 'runtime_observation' }],
            })
        }
    }
    assert.equal(new Set(candidates.map(row => row.id)).size, candidates.length)
    return {
        game_id: game, version_id: gameSource.source_reference_commit,
        observed_on: '2026-12-10', candidates,
        observed_candidates: candidates.length, population_total: null,
        coverage_note: '등록 객체의 원시값과 필드 타입을 확인했다. 동적 진입 경로, 실제 비용·효과 분기 및 후보의 의미상 중복은 후속 감사 대상이다.',
    }
}

function check(test, actual, expected) {
    const equal = typeof actual === 'number'
        ? typeof expected === 'number' && Math.abs(actual - expected) <= 1e-9 * Math.max(Math.abs(expected), 1)
        : typeof actual === 'object' ? JSON.stringify(actual) === JSON.stringify(expected) : actual === expected
    assert.ok(equal, `${test}: ${JSON.stringify(actual)} != ${JSON.stringify(expected)}`)
    return { test, actual, expected, status: 'passed' }
}

function formula(game, id, label, file, locator, data, tests) {
    const entry = source(game, file)
    assert.ok(entry, file)
    return {
        id: `${game}/formula/${id}`, game_id: game, version_id: entry.comparison_commit,
        kind: 'formula', name: { original: label }, status: 'VERIFIED', basis: 'runtime',
        observed_on: '2026-12-10',
        evidence: [{ url: entry.url, method: 'runtime_observation', commit: entry.comparison_commit,
            sha256: entry.sha256, path: file, locator }],
        data: { ...data, number_engine: 'break_eternity.js (배포 사본)', verification: { cases: tests } },
    }
}

function generate(game, inventory, records, simulation, write) {
    const output = { 'inventory.json': inventory, 'records.json': records, 'simulation.json': simulation }
    for (const [name, value] of Object.entries(output)) {
        const target = path.join(__dirname, game, name)
        const rendered = JSON.stringify(value, null, 2) + '\n'
        if (write) fs.writeFileSync(target, rendered)
        else assert.equal(fs.readFileSync(target, 'utf8'), rendered, target)
    }
    console.log(`${game}: ${inventory.observed_candidates} registry entries, ${records.length} formulas, ${simulation.strategies.length} trajectories`)
}

module.exports = { boot, collect, check, formula, generate }
