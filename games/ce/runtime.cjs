const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const root = path.resolve(__dirname, '../..');
const evidence = require('../../sources/deployment-evidence.json');
const scripts = [
  'decimalMin', 'index', 'numberFunc', 'achievement', 'progress/game',
  'progress/reboot', 'progress/quantum', 'progress/singularity', 'progress/infinity',
  'saveload', 'reset',
];
const dom = () => ({
  classList: { add() {}, remove() {}, toggle() {} },
  style: { setProperty() {} },
  append() {}, appendChild() {}, addEventListener() {},
});

function boot(directory = process.env.CE_SOURCE || path.resolve(root, '../work')) {
  let now = 1000000000;
  const context = vm.createContext({
    document: {
      createElement: dom, querySelector: dom, getElementById: dom,
      getElementsByTagName: () => [dom()], getElementsByClassName: () => [], addEventListener() {},
    },
    window: { addEventListener() {} },
    Element: function Element() {}, NodeList: function NodeList() {}, HTMLCollection: function HTMLCollection() {},
    localStorage: {}, confirm: () => true,
    setTimeout() {}, clearTimeout() {},
    Date: class extends Date {
      constructor(...args) { super(...(args.length ? args : [now])); }
      static now() { return now; }
    },
  });
  for (const script of scripts) {
    const key = `scripts_${script.replaceAll('/', '_')}.js`;
    const source = fs.readFileSync(path.join(directory, `ce-live-${key}`));
    const expected = evidence.find(entry => entry.id === `ce/${key}`).sha256;
    const actual = crypto.createHash('sha256').update(source).digest('hex');
    if (actual !== expected) throw new Error(`공식 파일 해시 불일치 ${key}`);
    vm.runInContext(source.toString(), context, { filename: key, timeout: 5000 });
  }
  const run = code => vm.runInContext(code, context, { timeout: 5000 });
  run(`
    game = tempGame;
    rainbowEffect = delRainbowEffect = commandAppend = () => {};
    renderModule = renderShop = () => {};
  `);
  return { run, context, advance: milliseconds => { now += milliseconds; } };
}

module.exports = { boot };
