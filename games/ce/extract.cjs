const fs = require('node:fs');
const path = require('node:path');
const { boot } = require('./runtime.cjs');
const { context: source, run } = boot();
const evidence = require('../../sources/deployment-evidence.json');
const directory = process.env.CE_SOURCE || path.resolve(__dirname, '../../../work');
const read = key => fs.readFileSync(path.join(directory, `ce-live-${key}`), 'utf8');
const html = read('index.html');
const strip = text => text.replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' ').trim();
const records = [];
const candidates = [];
const script = name => `scripts_progress_${name}.js`;
const entry = (key, locator) => {
  const { url, sha256, repository_path: file } = evidence.find(row => row.id === `ce/${key}`);
  const lines = read(key).split('\n');
  const index = lines.findIndex(line => line.includes(locator));
  if (index < 0) throw new Error(`위치 확인 실패 ${key} ${locator}`);
  return { url, sha256, path: file, locator: `L${index + 1} ${locator}`, method: 'source_review' };
};
const ref = (relation, key, condition) => ({ relation, target_id: `ce/${key}`, ...(condition ? { condition } : {}) });
function record(kind, key, name, files, data, detail = 'partial', links = []) {
  const id = `ce/${key}`;
  records.push({
    id, kind, game_id: 'ce', version_id: '1.1.37-web', name: { original: name },
    status: 'VERIFIED', basis: 'deployed_code', observed_on: '2026-12-10',
    evidence: files.map(([file, locator]) => entry(file, locator)), data, links,
  });
  candidates.push({ id, kind, name, detail });
}
const formula = (name, file, expression, inputs, output, domain, order, testCase) => record(
  'formula', `formula/${name}`, name, [[file, `function ${name}(`]],
  { expression, original_symbol: name, inputs, output, domain, order,
    number_engine: 'decimal.js 10.2.1 / 원본 JS Number 피연산자 포함',
    verification: { command: 'node --test games/ce/runtime.test.cjs', case: testCase } },
  'runtime_sample',
);

source.shopItems.forEach((tiers, family) => tiers.forEach((item, level) =>
  record('upgrade', `shop/${family}/${level + 1}`, item.itemName,
    [[script('game'), item.itemName], [script('game'), 'function shopBuy(']],
    { family, level: level + 1, base_cost_money: item.itemCost, effect_display: item.itemDesc,
      cost_modifiers: ['achievement 4 ×0.95', 'achievement 21 ÷10'], current_level_required: level },
    'partial', [ref('consumes', 'currency/money'), ref('uses_formula', 'formula/calcShopCost')])));

record('upgrade', 'shop/cpu', 'CPU upgrade', [[script('game'), 'function calcShopCost(']],
  { family: 5, level_cap: '1e15', currency: 'Money', cost: '(3 + n/9)^n / 50 before achievement discounts',
    bulk_method: 'Quantum 42: debit highest level price from original bounded search' },
  'partial', [ref('consumes', 'currency/money'), ref('uses_formula', 'formula/calcShopCost')]);

source.achievementName.forEach((name, index) => record(
  'achievement', `achievement/${index}`, strip(name.replace(/\*/g, '')),
  [['scripts_achievement.js', 'achievementName ='], ['scripts_achievement.js', 'achievementGoalFunc =']],
  { index, condition: source.achievementGoalFunc[index], has_display_reward: name.includes('*'),
    ...(index === 13 ? { observed_reward: 'Money ×5 then ×10 (both branches use index 13)' } : {}),
    ...(index === 15 ? { observed_reward: 'Money ×10 is displayed here but calculation uses index 13' } : {}) },
));

source.quantumUpgradeNames.forEach((group, row) => source.quantumUpgradeDesc[row].forEach((description, col) => {
  const upgrade = `${row+1}${col+1}`;
  record(row === 4 ? 'automation' : 'upgrade', `quantum/${upgrade}`, `${group} ${col+1}`,
    [[script('quantum'), 'qUpgradeData ='], [script('quantum'), 'function getQuantumUpgradeCost(']],
    { index: col*7+row, upgrade_id: upgrade, base_cost_qubit_capacity: String(run(`getQuantumUpgradeCost(${col*7+row})`)),
      display_reward_text: strip(description.split('${')[0]), challenge_double_cost: [3, 7],
      ...(row === 5 ? { free_when: `calcMilestoneDone() > ${col}` } : {}),
      ...(upgrade === '77' ? { free_when: 'ipPassiveBought >= 4' } : {}),
      ...(upgrade === '14' ? { code_effect: 'CPU ×9^Quantum Labs', displayed_base: '27' } : {}) },
    'partial', [ref('consumes', 'currency/qubit', '구매 비용은 보유량 차감 대신 사용량으로 집계')]);
}));

const researchEffects = ['CPU 지수 +레벨, Quantum 13이면 +2/레벨', '프로세스 용량 +레벨',
  'Digit 상한 +레벨', 'Overclock 기본값 10·2^레벨', '내구도 감소 분모 1.1^레벨',
  '리셋 시 내구도 1+레벨', 'RP 보상 ×2^레벨', 'Reboot 냉각시간 ×(2/3)^레벨'];
const researchRpCost = [
  'floor((10+sqrt(n))^(n/1.2)/(n+1))', '(10+n²)^n', '25·2^n',
  '4e3·(1.3+n/15)^n', '3e3·(1.4+n/9)^n', '1e6·(3+n/5)^n',
  '1e8·(2+n)^n', '1e9·(1+n/5)^n',
];
const researchMoneyCost = [
  '(1e10·10^(n²))^(n/100+1)−1e10', '(1e10·10^(n²+1))^(n/2+1)−1e10',
  '(1e16·10^n)^(sqrt(n)/4+1)', '(1e32·10^(n^1.46))^(sqrt(n)/20+1)',
  '(1e30·10^(n^1.2))^(sqrt(n)/20+1)', '1e75·(n+10)^(3^n)',
  '(1e80·(1e10)^n)^(1+(n/10)^2)', '(1e90·(1e5)^n)^(1+(n/11)^2)',
];
const researchDivide = [
  '10·fact(L+1)', '20·fact(2.5L)', '40·fact(2L+1)', '5·fact(L)',
  '50·fact(L)', '5·fact(2L)', '50·fact(L^1.4)', '150·fact(L²/2)',
];
const researchUnlocks = [null, null, null, 'Bonus CPU ≥1', 'Bonus CPU ≥1',
  'Overclock Boost ≥1', 'Max Durability ≥1 (도전 5/7 제외)', 'RP Gain ≥1 (도전 5/7 제외)'];
[...html.matchAll(/class="researchName">\s*([^<]+)/g)].forEach(([,name], idx) => {
  const rp = [0, 1, 2].map(lv => run(`calcResearchCost(${idx},0,${lv}).toString()`));
  const money = [0, 1, 2].map(lv => run(`calcResearchCost(${idx},1,${lv}).toString()`));
  record('research', `research/${idx}`, name.trim(),
    [['index.html', name.trim()], [script('reboot'), 'function calcResearchCost('], [script('reboot'), 'function researchBuy(']],
    { index: idx, rp_cost_levels_0_to_2: rp, money_cost_levels_0_to_2: money, prerequisite: researchUnlocks[idx],
      effect: researchEffects[idx], rp_cost_formula: researchRpCost[idx], money_cost_formula: researchMoneyCost[idx],
      progress_divisor: researchDivide[idx], money_requirement_removed_by: '25',
      blocked_challenges: [4,5].includes(idx) ? [5,7] : [] },
    'partial', [ref('consumes', 'currency/rp'), ref('consumes', 'currency/money', 'Quantum 25 미보유'),
      ref('uses_formula', 'formula/calcResearchCost'), ref('uses_formula', 'formula/calcResearchDivide')]);
});

const programEffects = [
  'Number 증가', 'Money 증가', 'Number 상한 도달 시 Digit +1 및 조건부 Number 소비',
  '임계치에서 Base 증가 및 조건부 Digit·Number 초기화', 'Reboot에서 구매 등급에 따라 Run 상태 보존',
  '활성 틱마다 CPU 업그레이드 구매', 'CPU 배율 및 내구도 소비, 일부 경로에서 강제 초기화',
];
[...html.matchAll(/activeProgram\((\d+)\);[^>]*>\s*<span>[^<]+<\/span>\s*<span>([^<]+)/g)]
  .forEach(([,idx,name]) => record(
    idx === '5' ? 'automation' : 'generator', `program/${idx}`, name,
    [['index.html', `activeProgram(${idx});`], [script('game'), 'function calcProgram(']],
    { index: Number(idx), effect: programEffects[idx], activation: Number(idx) < 3 ? '초기 활성화 가능' :
      ({3: 'shopBought[0] ≥1', 4: 'shopBought[2] ≥1', 5: 'shopBought[3] ≥1', 6: 'Multi Process 연구 ≥1'})[idx] }));
source.challengeIdx.forEach((symbol, idx) => record('challenge', `challenge/${idx}`,
  `${source.singularityMachineData[symbol].name} Challenge`, [[script('singularity'), 'challengeIdx ='],
    [script('singularity'), 'function calcChallengeGoal(']],
  { index: idx, constraint: source.challengeDesc[idx], cap: 10, time_limit_seconds: 1800,
    normal_goal_ql: Array.from({length: 10}, (_, lv) => run(`calcChallengeGoal(${idx},${lv}).toString()`)),
    difficulty_power_from_completion_5: 'completion/25+0.8', goal_discount_after_achievement_29: 2 },
  'partial', [ref('uses_formula', 'formula/calcChallengeGoal')]));
source.machineIdx.forEach(symbol => {
  const { name, boostType, challengeIdx } = source.singularityMachineData[symbol];
  record('game_specific', `machine/${symbol}`, name, [[script('singularity'), 'singularityMachineData =']],
    { symbol, boost_type: boostType ?? null, challenge_index: challengeIdx ?? null,
      placement: '5 × 5 grid; 복수 타일과 방향·티어 지원' });
});
source.ipUpgradeName.forEach((name, idx) => record('upgrade', `ip/${idx}`, `IP ${name}`,
  [[script('infinity'), 'function calcIpUpgradeEffect(']],
  { spent_index: idx, currency: 'Infinity Point', effects: ['(1+x)^10','(1+x)^3','max(1,3^((6x)^0.6))','sqrt(1+x^1.1/5)+x/10','1+sqrt(x/10)'][idx] },
  'partial', [ref('consumes', 'currency/ip')]));
source.ipPassiveDesc.forEach((description, idx) => record('upgrade', `ip-passive/${idx+1}`,
  `Infinity Passive ${idx+1}`, [[script('infinity'), 'ipPassiveDesc ='], [script('infinity'), 'function calcIpPassiveCost(']],
  { level: idx+1, base_cost_ip: run(`calcIpPassiveCost(${idx}).toString()`),
    effect_display: strip(description.split('${')[0]) }, 'partial', [ref('consumes', 'currency/ip')]));
[
  ['number','Number','number','game', 'Increment program'],
  ['money','Money','money','game','Mine program'],
  ['rp','Research Point','researchPoint','reboot','Reboot and Quantum 43'],
  ['ql','Quantum Lab','quantumLab','quantum','Quantum action'],
  ['qubit','Qubit','qubit','quantum','Qubit progress and challenge completions'],
  ['sp','Singularity Power','singularityPower','singularity','Singularity action and passive gain'],
  ['ip','Infinity Point','infinityPoint','infinity','Infinity max between retained balance and current gain'],
].forEach(([key,name,field,module,sourceLabel]) => record(
  'currency', `currency/${key}`, name, [['scripts_saveload.js', `  ${field}:`], [script(module), {game:'function calcProgram(', reboot:'function reboot(', quantum:'function calcQuantum(', singularity:'function singularity(', infinity:'function infinity('}[module]]],
  { state_key: field, starting_value: String(source.game[field]), generation: sourceLabel },
));
[
  ['reboot','Reboot','calcRPGain() ≥ 1 및 비냉각 상태','rp','calcRPGain'],
  ['quantum','Quantum','calcQuantumLabGain() ≥ 1','ql','calcQuantumLabGain'],
  ['singularity','Singularity','Quantum Lab ≥ 80','sp','calcSingularityPowerGain'],
  ['infinity','Infinity','Singularity 탭 활성 및 Money 비유한','ip','calcIpGain'],
].forEach(([key,name,condition,reward,fn], idx, order) => record(
  'prestige', `prestige/${key}`, name, [[script(key), `function ${key}(`], ['scripts_reset.js', `function ${key}Reset(`]],
  { ordinal: idx + 1, requirement: condition, reward, next: order[idx+1]?.[0] ?? null,
    reset_function: `${key}Reset`, reset_rules: [
      'Reboot peak와 내구도 초기화. Holder가 없으면 프로그램과 Base 초기화. Tier 2는 Digit/Number, Tier 3은 Money/CPU를 유지.',
      'Reboot 적용. Quantum 65가 Holder를 보존. 63이 RP 보존, 업적 22가 100 RP 추가. 62가 연구 3레벨까지 보존, 66은 레벨과 상점 보존 분기에 진입. 61/64는 프로그램 등급 보존. 41은 Multi Process 하한 2.',
      'Quantum 67 부재 시 Quantum Upgrade·Qubit·QL 초기화. Quantum reset 호출과 이후 마일스톤 재지급.',
      'Quantum 업그레이드와 SP 초기화 후 Singularity reset. Passive 7/5/3은 각각 격자·도전 완료·기록을 유지. Passive 1이면 최소 Infinity 횟수만큼 SP 지급.',
    ][idx] }, 'partial', [ref('produces', `currency/${reward}`), ref('uses_formula', `formula/${fn}`)]));
[
  ['reboot','calcRPGain().gte(1)'], ['quantum','game.money.gte(1e80)'],
  ['singularity','game.quantumLab.gte(70)'], ['infinity','!game.money.isFinite() || game.t5resets.gte(1)'],
].forEach(([key,condition]) => record('unlock', `unlock/${key}`, `${key} tab`,
 [[script('game'), 'function calcToggleTabs(']], { condition, sticky: true }));
for (let idx = 0; idx < 7; idx++) {
  record('milestone', `keep/${idx+1}`, `Keep ${idx+1}`, [[script('singularity'), 'function calcMilestoneDone('],
    [script('quantum'), 'function dokeepMilestone(']],
    { singularity_power_minimum: String(2**(idx+1)), needs_achievement_30: idx === 6 },
    'partial', [ref('unlocks', `quantum/6${idx+1}`)]);
}
record('time','time/tick','Game tick',[['scripts_loop.js','var tickDone'],[script('singularity'),'function calcRealDt(']],
  { interval_seconds: '0.033', time_input: 'wall delta × gameSpeed; calcRealDt then multiplies SpeedBoost and achievement 37 ×2',
    offline: '첫 틱에 마지막 저장 시간 이후 경과를 단일 dt로 전달, 60초 이상 알림', save_interval_seconds: 20 });
record('limiter','limit/process','Singularity Process Scaling',[[script('game'),'function calcMultiProcess(']],
  { hard_branch_input: '4×SP=25', effect: 'floor(min(25,4SP)+sqrt(max(4SP-25,0)))', ordering: 'add research and fixed bonuses after SP term' });
record('limiter','limit/digit','Digit cap',[[script('game'),'function calcMaxDigit(']],
  { base: 6, challenge_cap: 20, order: ['research', 'Quantum 12 floor(Base^0.6)', 'challenge cap', 'grid bonus', 'floor'] });
record('limiter','limit/base','Base cap',[[script('game'),'function calcMaxBase(']],
  { base: 36, challenge_cap: 50, order: ['tier 3 adds digits', 'challenge cap', 'grid bonus', 'floor'] });

formula('calcShopCost',script('game'),'CPU (3+n/9)^n/50, then ×0.95 on achievement 4, then ÷10 on achievement 21',
  ['idx','lv','achievements'],'Money cost','CPU idx=5, acquired n≥0','Apply achievers in source order','CPU 비용과 상점 할인');
formula('calcRPGain',script('reboot'),'max(0,(floor((peak+2)^(1/6))-19)×2^r×M)',
  ['rebootNum','researchLevel[6]','conditional M'],'RP','peak≥0','floor before multiplication, then clamp','Reboot 보상 경계');
formula('calcQuantumLabGain',script('quantum'),
  'floor(min(min(sqrt((log10(M)/p-100)/5)+1,sqrt(2(log10(R)/q-11))+1.000004)-QL, cap)); NaN limbs become 0',
  ['Money M','RP R','getQuantumReqPow p,q','QL','Quantum 36'],'Quantum Lab gain',
  'nonnegative Money and RP, p,q>0','two branches then min/cap then floor','Quantum Lab 경계와 bulk');
formula('calcSingularityPowerGain',script('singularity'),
  'Q<80 ⇒ 0; x=(Q-70)/10, a=floor(x), base=a(a+1)/2+floor(frac(x)(x+1)); multiply upgrades and final floor',
  ['Quantum Lab Q','boost toggles','challenge records','time','IP'],'Singularity Power','reward mode calcNext=0',
  'base and clamp, then achievement 34 and upgrades 72/73/74/76, IP multiplier, floor','Singularity 계단 및 승수');
formula('calcIpGain',script('infinity'),'floor((5+(21600000/t)^2)×IP upgrade effect)',
  ['duration t in ms','IP allocation'],'Infinity points','t>0 for finite base calculation','apply IP multiplier then floor','Infinity 보상');
formula('calcChallengeGoal',script('singularity'),
  'max(1,floor(b^(lv/25+0.8 if lv≥5 else 1)-D)); lv=10 → ∞, D=2 with achievement 29',
  ['challenge index','completions lv','achievement 29'],'Quantum Lab requirement','0≤idx≤7, 0≤lv≤10',
  'challenge-specific b, scaling, discount, max and floor','Wormhole 도전 경계');
formula('calcMoneyGain',script('game'),
  'max(0,CPU×Number)/30000 × achievement factors × Miner tier factors × grid',
  ['CPU','Number','achievements','Miner tier','grid boost'],'Money/s','Number≥0 under normal play',
  'achievement 13 twice, then Miner tier modifiers and grid multiplier','Mine 통화 효과 및 표시 차이');

formula('calcResearchCost',script('reboot'),'종류별 RP 및 Money 함수는 연구 0–7 레코드 참조. 그 외 +∞.',
  ['research index','cost type','speed-purchase level n'],'cost in RP or Money','n≥0',
  '종류별 분기. 레벨 n은 연구 효과 레벨과 구분. Quantum 25는 비용 함수가 아닌 구매 경로의 Money 조건을 우회','연구 시작·비정의 유형 비용');
formula('calcResearchDivide',script('reboot'),'연구별 상수×fact(f(level)), fact는 입력 floor 후 30 이상에서 Stirling 근사',
  ['research index','research level L'],'progress divisor','L≥0',
  '종류별 산식 → 입력 내림 → 30 미만 정수 팩토리얼 또는 30 이상 근사 → 계수','연구 진행 분모 및 팩토리얼 전환');
formula('calcQubitSpeed',script('quantum'),
  '(L^sqrt(L)·(10+L²)^(L−1)−0.1)×8×M, 업적 31이면 최종값 ^(1+도전완료/200)',
  ['QL plus achievement 24 bonus','Number','Qubit','bought upgrades','grid','IP effect'],'Qubit progress/s','QL≥0',
  '업적 24로 L 조정 → 기본식 → 업적 18/19, Quantum 31/33/34/35 → ×8, 격자, IP → 업적 31 거듭제곱','Qubit 생산의 기준·성취 승수');
formula('calcMultiProcess',script('game'),'1+research[1]+floor(min(25,4SP)+sqrt(max(0,4SP−25)))+fixed bonuses',
  ['SP','Multi Process research','achievement flags','IP passive level'],'process capacity','SP≥0',
  'SP 한계 구간을 정수화한 뒤 업적 7(+1)·34(+10), IP Passive≥6(+250)','Singularity 프로세스 경계 및 가산');
const kinds = {};
for (const {kind} of records) kinds[kind] = (kinds[kind] ?? 0) + 1;
const inventory = {
  game_id: 'ce', version_id: '1.1.37-web', identified_count: candidates.length, total: null,
  extracted_count: records.length,
  runtime_sample_count: candidates.filter(row => row.detail === 'runtime_sample').length,
  coverage: { overall_content_total: null, verified_records: records.length, partial: true },
  counts_by_kind: kinds, candidates,
  caveats: ['정적 배열과 시스템 입구 중심의 인벤토리. 효과 분기와 저장 보정·고유 격자 동작의 전수 여부는 미확정.',
    'VERIFIED는 기재된 데이터가 해시 고정 소스 또는 지정 런타임 표본에 부합한다는 뜻이며 개별 콘텐츠 완료와 무관하다.'],
};
for (const [filename,data] of [['inventory.json',inventory],['records.json',records]]) {
  fs.writeFileSync(path.join(__dirname, filename), JSON.stringify(data,null,2)+'\n');
}
console.log(JSON.stringify({identified_count: candidates.length, kinds}));
