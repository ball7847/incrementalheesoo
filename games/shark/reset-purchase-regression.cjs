'use strict';
const assert = require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate:run}=boot('shark');
const cases=[];
function test(name, code, expected) {
  const actual=JSON.parse(run('JSON.stringify((()=>{'+code+'})())'));
  assert.deepEqual(actual,expected,name);
  cases.push(name);
}
const reset = 'player=getPlayerData(); reloadTemp(); for(let i=0;i<4;i++) updateTemp();';
const seed = reset + `
 player.fish=E(123); player.total_fish=E('1e36'); player.shark_level=E(7);
 player.prestige.shards=E(4); player.prestige.total=E(9); player.prestige.times=2;
 player.feature=0;
 for(const id of ['s1','s2','s3','s4','s5','p1','p2','p3']) player.shark_upg[id]=E(2);
 tmp.currency_gain.prestige=E(3);
`;
const snapshot=`
 return {fish:player.fish.toString(),totalFish:player.total_fish.toString(),
 level:player.shark_level.toString(),shards:player.prestige.shards.toString(),
 totalShards:player.prestige.total.toString(),times:player.prestige.times,feature:player.feature,
 upgs:['s1','s2','s3','s4','s5','p1','p2','p3'].map(id=>player.shark_upg[id].toString())};
`;
const common={fish:'1',totalFish:'0',level:'0',upgs:['0','0','0','0','2','2','2','2']};
test('Prestige normal reset credits both balances and advances feature',
 seed+'RESETS.prestige.reset(false);'+snapshot,
 {...common,shards:'7',totalShards:'12',times:3,feature:1});
test('Prestige forced reset preserves payout and feature state',
 seed+'RESETS.prestige.reset(true);'+snapshot,
 {...common,shards:'4',totalShards:'9',times:2,feature:0});
test('Prestige gate uses cumulative rather than current Fish',
 reset+`player.fish=E('1e40');player.total_fish=E('1e35');
 const a=RESETS.prestige.require;player.fish=E(1);player.total_fish=E('1e36');
 return [a,RESETS.prestige.require];`,[false,true]);
test('p1 nonzero-level cost and bulk debit',
 reset+`player.prestige.times=1;player.prestige.shards=E(10);
 player.shark_upg.p1=E(1);updateTemp();
 const c=SHARK_UPGRADES.p1.cost(E(1)).toString();
 const target=SHARK_UPGRADES.p1.bulk(E(10));
 const cost=SHARK_UPGRADES.p1.cost(target.sub(1));
 const expected=E(10).sub(cost).max(0);
 buyMaxSharkUpgrade('p1');
 return {c,target:target.toString(),reached:player.shark_upg.p1.eq(target),
 debit:player.prestige.shards.eq(expected)};`,
 {c:'2',target:'3',reached:true,debit:true});
test('Fish free purchase still requires affordability',
 reset+`player.shark_level=E(3);player.research.p2=E(1);player.fish=E(99);
 updateTemp();const free=!!tmp.su_el.fish,allowed=canAffordSharkUpgrade('s1');
 buySharkUpgrade('s1');const l=player.shark_upg.s1.toString();
 player.fish=E(100);buySharkUpgrade('s1');
 return {free,allowed,l,level:player.shark_upg.s1.toString(),fish:player.fish.toString()};`,
 {free:true,allowed:false,l:'0',level:'1',fish:'100'});
test('Prestige free purchase uses Ice depth milestone',
 reset+`player.prestige.times=1;player.prestige.shards=E(1);player.explore.unl=2;
 player.explore.depth[1]=E(1000);for(let i=0;i<4;i++)updateTemp();
 const free=!!tmp.su_el.prestige;buySharkUpgrade('p1');
 return {free,level:player.shark_upg.p1.toString(),shards:player.prestige.shards.toString()};`,
 {free:true,level:'1',shards:'1'});
console.log(JSON.stringify({verified:cases.length,cases}));
