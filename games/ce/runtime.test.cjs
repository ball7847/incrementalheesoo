const assert = require('node:assert/strict');
const test = require('node:test');
const { boot } = require('./runtime.cjs');

const string = (run, expression) => run(`(${expression}).toString()`);
test('CPU 비용과 상점 할인', () => {
  const { run } = boot();
  assert.equal(string(run, 'calcShopCost(5,0)'), '0.02');
  assert.equal(string(run, 'calcShopCost(0,0)'), '0.03');
  run('game.achievements=[4,21]');
  assert.equal(string(run, 'calcShopCost(5,0)'), '0.0019');
  assert.equal(string(run, 'calcShopCost(0,0)'), '0.00285');
});
test('Reboot 보상 경계 및 연구 순서', () => {
  const { run } = boot();
  run('game.rebootNum=D(63999998)');
  assert.equal(string(run, 'calcRPGain()'), '0');
  run('game.rebootNum=D(63999999); game.researchLevel[6]=2');
  assert.equal(string(run, 'calcRPGain()'), '4');
});
test('Quantum Lab 경계와 bulk', () => {
  const { run } = boot();
  run('game.money=D("1e100"); game.researchPoint=D("1e11")');
  assert.equal(string(run, 'calcQuantumLabGain()'), '1');
  run('game.researchPoint=D("9e10")');
  assert.equal(string(run, 'calcQuantumLabGain()'), '0');
  run('game.money=D("1e120"); game.researchPoint=D("1e13")');
  assert.equal(string(run, 'calcQuantumLabGain()'), '1');
  run('game.quantumUpgradeBought=["36"]');
  assert.equal(string(run, 'calcQuantumLabGain()'), '3');
});
test('Singularity 계단 및 승수', () => {
  const { run } = boot();
  for (const [labs, gain] of [[79,0],[80,1],[89,3],[90,3],[100,6]]) {
    assert.equal(string(run, `calcSingularityPowerGain(0,D(${labs}))`), String(gain));
  }
  run('game.achievements=[34]');
  assert.equal(string(run, 'calcSingularityPowerGain(0,D(90))'), '12');
});
test('Infinity 보상과 할당 승수', () => {
  const { run } = boot();
  for (const [elapsed, gain] of [[21600000,6],[10800000,9],[0,Infinity]]) {
    assert.equal(string(run, `calcIpGain(${elapsed})`), String(gain));
  }
  run('game.infinityUpgradeSpent[4]=D(10)');
  assert.equal(string(run, 'calcIpGain(21600000)'), '12');
});
test('Wormhole 도전 경계, 할인, 상한', () => {
  const { run } = boot();
  for (const [level, goal] of [[4,17],[5,26],[9,165],[10,Infinity]]) {
    assert.equal(string(run, `calcChallengeGoal(0,${level})`), String(goal));
  }
  run('game.achievements=[29]');
  assert.equal(string(run, 'calcChallengeGoal(0,0)'), '1');
  assert.equal(string(run, 'calcChallengeGoal(0,5)'), '24');
});
test('Mine 통화 효과 및 표시 차이', () => {
  const { run } = boot();
  run('game.number=D(30000); game.achievements=[13]');
  assert.equal(string(run, 'calcMoneyGain()'), '50');
  run('game.achievements=[15]');
  assert.equal(string(run, 'calcMoneyGain()'), '1');
  run('game.quantumUpgradeBought=["14"];game.quantumLab=D(2);game.qubit=D(0)');
  assert.equal(string(run, 'calcCPU()'), '81');
});
test('초대형 수, cap 순서 및 Reboot 유지', () => {
  const { run } = boot();
  assert.equal(string(run, 'D("1e1000000").mul(10)'), '1e+1000001');
  run('game.challengeEntered=1;game.researchLevel[2]=30;singularityBoosts.DigitBoost=D(3)');
  assert.equal(string(run, 'calcMaxDigit()'), '23');
  run(`game.base=D(10);game.digits=D(3);game.number=D(34);game.money=D(5);
    game.programActive[4]=true;game.shopBought[2]=2;game.shopBought[5]=4;rebootReset()`);
  assert.equal(run('[game.base,game.digits,game.number,game.money,game.shopBought[5]].join(",")'), '10,3,34,0,0');
});
test('연구 시작·비정의 유형 비용', () => {
  const { run } = boot();
  const rp = ['1','1','25','4000','3000','1000000','100000000','1000000000','Infinity'];
  const money = ['0','90000000000','10000000000000000','1e+32','1e+30','1e+76','1e+80','1e+90','Infinity'];
  for (const [type, results] of [[0,rp],[1,money]]) {
    for (const [index, expected] of results.entries()) {
      assert.equal(string(run, `calcResearchCost(${index},${type},0)`), expected);
    }
  }
});
test('연구 진행 분모 및 팩토리얼 전환', () => {
  const { run } = boot();
  assert.equal(string(run, 'calcResearchDivide(1,1)'), '40');
  assert.equal(string(run, 'calcResearchDivide(2,2)'), '4800');
  assert.equal(run('D(factorial(29)).mul(30).gt(factorial(30))'), true);
  assert.equal(run('D(factorial(29)).mul(30).mul(0.99).lt(factorial(30))'), true);
});
test('Qubit 생산의 기준·성취 승수', () => {
  const { run } = boot();
  assert.equal(string(run, 'calcQubitSpeed()'), '0');
  run('game.quantumLab=D(1)');
  assert.equal(string(run, 'calcQubitSpeed()'), '7.2');
  run('game.quantumUpgradeBought=["31"];game.achievements=[18,19]');
  assert.equal(string(run, 'calcQubitSpeed()'), '3240');
});
test('Singularity 프로세스 경계 및 가산', () => {
  const { run } = boot();
  for (const [sp, expected] of [[0,1],[6.25,26],[6.5,27],[7.25,28]]) {
    assert.equal(run(`game.singularityPower=D(${sp});calcMultiProcess()`), expected);
  }
  run('game.achievements=[7,34];game.ipPassiveBought=6');
  assert.equal(run('calcMultiProcess()'), 289);
});
