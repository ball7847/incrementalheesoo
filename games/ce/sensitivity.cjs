const { simulate } = require('./simulate.cjs');
const changes = [
  { production: 1, cpuCost: 1 }, { production: 1.1, cpuCost: 1 },
  { production: 1, cpuCost: 0.9 }, { production: 1.1, cpuCost: 0.9 },
];
const outcomes = changes.map(change => {
  const { events } = simulate('cpu_first', 150, 33, change);
  return { change, events };
});
function interaction(event) {
  const [baseline, production, cost, combined] = outcomes.map(result => result.events[event]);
  return [baseline, production, cost, combined].every(Number.isFinite)
    ? combined - production - cost + baseline : null;
}
console.log(JSON.stringify({
  game: 'ce', version: '1.1.37-web', policy: 'cpu_first', horizon_ms: 150000, dt_ms: 33,
  input_changes: '실험 전용으로 Mine 생산 ×1.1 및 CPU 비용 ×0.9; 원본과 개별·결합 실험 비교',
  outcomes, interaction_ms: {
    first_cpu_purchased_ms: interaction('first_cpu_purchased_ms'),
    first_base_upgrade_affordable_ms: interaction('first_base_upgrade_affordable_ms'),
  },
},null,2));
