'use strict';
const {boot}=require('../shark-imr.cjs');
const {evaluate:run}=boot('shark');
const entries=[
 {id:'s2',currency:'fish',sharkLevel:6,prestigeTimes:0,amount:'1e6'},
 {id:'s2',currency:'fish',sharkLevel:7,prestigeTimes:0,amount:'999999'},
 {id:'s2',currency:'fish',sharkLevel:7,prestigeTimes:0,amount:'1e6'},
 {id:'s2',currency:'fish',sharkLevel:7,prestigeTimes:0,amount:'1e7'},
 {id:'p1',currency:'prestige',sharkLevel:3,prestigeTimes:0,amount:'10'},
 {id:'p1',currency:'prestige',sharkLevel:3,prestigeTimes:1,amount:'0'},
 {id:'p1',currency:'prestige',sharkLevel:3,prestigeTimes:1,amount:'1'},
 {id:'p1',currency:'prestige',sharkLevel:3,prestigeTimes:1,amount:'100'},
];
const cases=[];
for(const row of entries){
 const result=run(`(() => {
   player.shark_upg[${JSON.stringify(row.id)}]=E(0);
   player.shark_level=E(${row.sharkLevel});
   player.prestige.times=${row.prestigeTimes};
   CURRENCIES[${JSON.stringify(row.currency)}].amount=E(${JSON.stringify(row.amount)});
   updateTemp();
   const x=${JSON.stringify(row.id)};
   const resource=${JSON.stringify(row.currency)};
   const before={allowed:canAffordSharkUpgrade(x),
     cost:SHARK_UPGRADES[x].cost(player.shark_upg[x]).toString(),
     level:player.shark_upg[x].toString(),amount:CURRENCIES[resource].amount.toString()};
   buySharkUpgrade(x);
   return {before,after:{level:player.shark_upg[x].toString(),amount:CURRENCIES[resource].amount.toString()}};
 })()`);
 cases.push({...row,...JSON.parse(JSON.stringify(result))});
}
const result={game_id:'shark',version_id:require('./inventory.json').version_id,
 source:'pinned original SHARK_UPGRADES and buySharkUpgrade',scope:'isolated first-level purchase conditional states',cases};
if(process.argv.includes('--check')){
 const assert=require('node:assert/strict');
 const stored=require('./purchase-s2-p1-cases.json');
 const {decimalNear}=require('../../tools/runtime-snapshot-compare.cjs');
 assert.equal(result.cases.length,stored.cases.length);
 for(let i=0;i<result.cases.length;i++){
   const a=result.cases[i],b=stored.cases[i];
   for(const field of ['id','currency','sharkLevel','prestigeTimes','amount'])
     assert.equal(a[field],b[field]);
   assert.equal(a.before.allowed,b.before.allowed);
   for(const field of ['cost','level','amount'])
     assert.ok(decimalNear(a.before[field],b.before[field]));
   for(const field of ['level','amount'])
     assert.ok(decimalNear(a.after[field],b.after[field]));
 }
 console.log(JSON.stringify({verified_native_purchase_states:result.cases.length}));
}else console.log(JSON.stringify(result,null,2));
