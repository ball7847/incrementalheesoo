const assert = require('node:assert/strict');
const tpt = require('../games/tpt/simulate.cjs');
const dd = require('../games/dd/simulate.cjs');
const ce = require('../games/ce/sensitivity.json');
const ad = require('../games/ad/sensitivity.json');
const imrTrace = require('../games/imr/simulation.json');
const sharkTrace = require('../games/shark/simulation.json');

function factorial(costFactor, rateFactor, calculate) {
  const rows = [
    [1,1],[costFactor,1],[1,rateFactor],[costFactor,rateFactor],
  ].map(([cost, rate]) => ({ cost, rate, elapsed_s: calculate(cost,rate) }));
  const [base, cost, rate, combined] = rows.map(row => row.elapsed_s);
  return { rows, interaction_seconds: [base,cost,rate,combined].every(Number.isFinite)
    ? Number((combined - cost - rate + base).toFixed(9)) : null };
}

function linearEvent({ cost, rate, ticksPerSecond, at, observed }, costFactor, rateFactor) {
  const ticks = Math.ceil(cost * costFactor / (rate * rateFactor) * ticksPerSecond - 1e-9);
  const estimate = at + ticks / ticksPerSecond;
  if (costFactor === 1 && rateFactor === 1) {
    assert.ok(Math.abs(estimate - observed) <= 1 / ticksPerSecond + 1e-9);
  }
  return estimate;
}

const rank = imrTrace.strategies.find(row => row.strategy === 'first-rank-and-muscler').events[0];
const sharkLevels = sharkTrace.strategies.find(row => row.strategy === 'level-only').events;
const session = {
  imr: { cost: 10, rate: 2, ticksPerSecond: 20, at: 0, observed: rank.seconds },
  shark: { cost: 10, rate: 2, ticksPerSecond: 30, at: sharkLevels[0].seconds, observed: sharkLevels[1].seconds },
};
const result = {
  ce: { method: '해시 고정 원본 틱의 격리 변경', event: 'first CPU', results: ce.outcomes },
  ad: { method: '2티어 축소 모형', event: 'first second-tier purchase',
    results: ad.rows.map(row => ({cost:row.costFactor, production:row.productionFactor, elapsed_ms:row.first_purchase_ms[1]})) },
  tpt: { method: '시작 10 Points, 초기 즉시 리셋 정책, 30초', event: 'second prestige',
    results: factorial(1.1,1.1,(cost,rate) => tpt({horizon:30,prestigeRequirement:10*cost,pointRate:rate})
      .events.filter(e=>e.event==='prestige')[1]?.t ?? null) },
  dd: { method: '60초 초기 Miner 구매 모형; rate 열은 가격 성장 밑의 승수', event: 'third miner',
    results: factorial(1.1,1.1,(cost,rate) => dd({costScale:cost,growthBase:1.1*rate}).events[2]?.t ?? null) },
  imr: { method: '고정 생산의 구매 전 한 구간 근사, 원본 기본값 비교 허용오차 1틱',
    event: 'first Rank', inputs: session.imr, results: factorial(1.1,1.1,(cost,rate)=>linearEvent(session.imr,cost,rate)) },
  shark: { method: '첫 레벨 구매 완료 이후 고정 생산 구간 근사, 원본 기본값 비교 허용오차 1틱',
    event: 'second Shark level', inputs: session.shark, results: factorial(1.1,1.1,(cost,rate)=>linearEvent(session.shark,cost,rate)) },
};
assert.equal(result.tpt.results.rows[0].elapsed_s, 10);
assert.equal(result.tpt.results.rows[1].elapsed_s, null);
assert.equal(result.dd.results.rows[0].elapsed_s, 39);
console.log(JSON.stringify(result,null,2));
