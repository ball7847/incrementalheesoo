const { boot } = require('./runtime.cjs');

const strategies = {
  idle: { memoryAtCap: false, buyCPU: false },
  manual: { memoryAtCap: true, buyCPU: false },
  cpu_first: { memoryAtCap: true, buyCPU: true },
};

function simulate(strategy, seconds = 180, dtMs = 33, changes = {}) {
  const policy = strategies[strategy];
  if (!policy || !Number.isFinite(seconds) || seconds <= 0 || !Number.isInteger(dtMs) || dtMs <= 0) {
    throw new Error('전략, 양의 시간, 정수 ms 틱을 지정해야 한다');
  }
  const { run, advance } = boot();
  const { production = 1, cpuCost = 1 } = changes;
  if (![production, cpuCost].every(value => Number.isFinite(value) && value > 0)) {
    throw new Error('실험 승수는 유한한 양수여야 한다');
  }
  if (production !== 1 || cpuCost !== 1) {
    run(`const originalMineGain = calcMoneyGain, originalShopCost = calcShopCost;
      calcMoneyGain = () => originalMineGain().mul(${production});
      calcShopCost = (idx, level) => originalShopCost(idx,level).mul(idx===5 ? ${cpuCost} : 1)`);
  }
  run('game.programActive[0]=true; tickDone=0');
  const events = {};
  const samples = [];
  let tick = 0;
  for (let elapsed = dtMs; elapsed <= seconds * 1000; elapsed += dtMs) {
    ++tick;
    advance(dtMs);
    run(`game.tLast=Date.now();tickDone=${tick};calcAll(${dtMs/1000})`);
    if (run('game.number.gte(game.base.pow(game.digits).sub(1)) && game.programActive[0]')) {
      events.first_number_cap_ms ??= elapsed;
      const canExtend = run('game.digits.lt(game.mDigits)');
      run(`game.programActive.fill(0);
        game.programActive[${policy.memoryAtCap && canExtend ? 2 : 1}]=true`);
    } else if (run('game.programActive[2]')) {
      run('game.programActive.fill(0);game.programActive[0]=true');
    }
    if (run('game.money.gte(calcShopCost(5, game.shopBought[5]))')) {
      events.first_cpu_affordable_ms ??= elapsed;
      if (policy.buyCPU) {
        run('shopBuy(5)');
        events.first_cpu_purchased_ms ??= elapsed;
      }
    }
    if (run('game.money.gte(calcShopCost(0,game.shopBought[0]))')) events.first_base_upgrade_affordable_ms ??= elapsed;
    if (tick === 1 || Math.floor(elapsed/10000) > Math.floor((elapsed-dtMs)/10000)) {
      samples.push({
        elapsed_ms: elapsed, money: run('game.money.toString()'), number: run('game.number.toString()'),
        digits: run('game.digits.toString()'), cpu_level: run('game.shopBought[5]'),
        money_per_second: run('(game.programActive[1] ? calcMoneyGain() : D(0)).toString()'),
      });
    }
  }
  return { game: 'ce', version: '1.1.37-web', strategy, seconds, dt_ms: dtMs, start: 'fresh', offline: false, changes: {production,cpuCost}, events, samples };
}

if (require.main === module) {
  console.log(JSON.stringify(Object.keys(strategies).map(policy => simulate(
    policy, Number(process.argv[2] ?? 180), Number(process.argv[3] ?? 33),
  )), null, 2));
}
module.exports = { simulate };
