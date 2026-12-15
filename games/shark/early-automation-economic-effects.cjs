'use strict';
/* Pinned original VM: exercise actual early automation *economic* trigger functions. */
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate,read}=boot('shark');
const automationSource=read('js/features/automation.js');
const sharkSource=read('js/features/shark.js');
assert.ok(automationSource.includes('upgradeShark(true)'));
assert.ok(sharkSource.includes('function upgradeShark(auto)'));
assert.ok(sharkSource.includes('function buyAllSharkUpgrades(ii=[])'));

const scenarios=[
 {label:'shark_initial_fish_zero', auto:'shark', setup:"player.fish=E(0);player.shark_level=E(0);player.feature=2;"},
 {label:'shark_available_fish', auto:'shark', setup:"player.fish=E('1e9');player.shark_level=E(0);player.feature=2;"},
 {label:'su_available_fish',auto:'su',setup:"player.fish=E('1e9');player.shark_level=E(3);player.feature=2;"},
];
function execute(row, viaTrigger) {
  const callback=viaTrigger
    ? `AUTOMATION[${JSON.stringify(row.auto)}].trigger();`
    : (row.auto==='shark' ? 'upgradeShark(true);'
       : "buyAllSharkUpgrades(['s5','s4','s3','s2','s1']);");
  return JSON.parse(evaluate(`JSON.stringify((()=>{
    player=getPlayerData();reloadTemp();for(let i=0;i<4;i++)updateTemp();
    ${row.setup}
    updateTemp();
    const before={
      fish:player.fish.toString(),
      shark_level:player.shark_level.toString(),
      s1:player.shark_upg.s1.toString(),
      auto_speed_level:player.auto[${JSON.stringify(row.auto)}][0],
      auto_enabled:player.auto[${JSON.stringify(row.auto)}][1],
    };
    ${callback}
    const after={
      fish:player.fish.toString(),
      shark_level:player.shark_level.toString(),
      s1:player.shark_upg.s1.toString(),
      auto_speed_level:player.auto[${JSON.stringify(row.auto)}][0],
      auto_enabled:player.auto[${JSON.stringify(row.auto)}][1],
    };
    return {before,after,
      fish_not_increased:player.fish.lte(E(before.fish)),
      has_valid_fish:player.fish.gte(0),
      shark_level_positive:player.shark_level.gt(0),
      s1_positive:player.shark_upg.s1.gt(0)};
  })())`,'shark-source-economic-trigger-'+row.label,20000));
}
const results=[];
for(const row of scenarios){
  const triggered=execute(row,true);
  const direct=execute(row,false);
  assert.deepEqual(triggered,direct,
    row.label+': original auto trigger did not match its actual downstream source effect');
  assert.equal(triggered.after.auto_speed_level,triggered.before.auto_speed_level);
  assert.equal(triggered.after.auto_enabled,triggered.before.auto_enabled);
  assert.equal(triggered.fish_not_increased,true);
  assert.equal(triggered.has_valid_fish,true);
  results.push({label:row.label,automation_id:row.auto,...triggered});
}
assert.equal(results[0].after.shark_level,'0','no Fish should not upgrade Shark');
assert.equal(results[1].shark_level_positive,true,'resource-rich auto Shark must level');
assert.equal(results[2].s1_positive,true,'resource-rich auto SU must buy s1');
const evidence=require('../../sources/deployment-evidence.json');
function hash(path) {
  return evidence.find(x=>x.game_id==='shark'&&x.repository_path===path).sha256;
}
const report={
 game_id:'shark',
 status:'pinned_original_vm_early_automation_real_economic_transitions',
 original_commit:'7c4003568bc62e070cb35e612674efce9ee2ef90',
 source_files:[
  {path:'js/features/automation.js',sha256:hash('js/features/automation.js')},
  {path:'js/features/shark.js',sha256:hash('js/features/shark.js')},
 ],
 original_automation_economic_cases:results.length,
 native_trigger_bodies_executed:true,
 downstream_purchase_functions_stubs_used:false,
 full_calc_scheduler_executed:false,
 unknown_source_first_activation_time:true,
 full_original_game_parity_certified:false,
 automatic_balance_ready:false,
 cases:results,
};
console.log(JSON.stringify(report));
