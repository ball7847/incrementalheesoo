'use strict';
const { boot } = require('../shark-imr.cjs');
const { evaluate: run } = boot('shark');

function scenario(fish, sharkLevel, bulk) {
  const state = run(`(() => {
    player.shark_upg.s1 = E(0);
    player.shark_level = E(${sharkLevel});
    CURRENCIES.fish.amount = E(${fish});
    updateTemp();
    const before = {
      canAfford:canAffordSharkUpgrade('s1'),
      fish: CURRENCIES.fish.amount.toString(),
      level:player.shark_upg.s1.toString(),
      cost:SHARK_UPGRADES.s1.cost(player.shark_upg.s1).toString(),
      free:!!tmp.su_el.fish,
      locked:!!tmp.su_locked.fish,
    };
    ${bulk?'buyMaxSharkUpgrade':'buySharkUpgrade'}('s1');
    return {before, after: {
      fish: CURRENCIES.fish.amount.toString(),
      level:player.shark_upg.s1.toString(),
    }};
  })()`);
  return {initial_fish:fish,shark_level:sharkLevel,buy_mode:bulk?'max':'single',...JSON.parse(JSON.stringify(state))};
}

const cases=[
  scenario(99,2,false),scenario(100,2,false),
  scenario(99,3,false),scenario(100,3,false),
  scenario(1000,3,false),scenario(1000,3,true),
  scenario(10000,3,false),scenario(10000,3,true),
];

const report={
  game_id:'shark',
  version_id:require('./inventory.json').version_id,
  source:'SHA-256 verified original js/features/shark.js buySharkUpgrade/buyMaxSharkUpgrade',
  scope:'s1 purchase behavior on fresh sandbox states, not broader game progression',
  cases,
};
if(process.argv.includes('--check')){
  const assert=require('node:assert/strict');
  const pinned=require('./purchase-s1-cases.json');
  assert.deepEqual(report,pinned);
  console.log(JSON.stringify({verified_purchase_scenarios:cases.length,
    note:'single and bulk follow distinct original cost deduction rules'}));
}else{
  console.log(JSON.stringify(report,null,2));
}
