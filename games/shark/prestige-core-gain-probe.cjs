'use strict';
/* Fixed-upstream real currency gain functions; isolated states, not player trajectories. */
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate:run}=boot('shark');
const fishExps=[35,36,37,38,39,40,41,42,45,50,60,70,80,100,150,200];
const coreExps=[449,450,451,455,459,460,470,500,550,650];
const cases=[];
function sample(kind,exponent,variant){
 const expression=kind==='prestige'? `
   player.total_fish=E('1e${exponent}');`:`
   player.prestige.total=E('1e${exponent}');`;
 const effect=variant==='p4'?'player.research.p4=E(1);':
 variant==='shark20'?'player.shark_level=E(20);':'';
 const result=run(`(() => {
   player=getPlayerData();reloadTemp();for(let i=0;i<4;i++)updateTemp();
   ${expression} ${effect}
   updateTemp();
   return {amount:CURRENCIES[${JSON.stringify(kind)}].gain.toString(),
     unlocked:RESETS[${JSON.stringify(kind)}].require};
 })()`);
 return {kind,exponent,variant,...JSON.parse(JSON.stringify(result))};
}
for(const exponent of fishExps)for(const variant of ['base','p4','shark20'])
 cases.push(sample('prestige',exponent,variant));
for(const exponent of coreExps)cases.push(sample('core',exponent,'base'));
assert.equal(cases.length,58);
for(const kind of ['prestige','core']){
 for(const variant of (kind==='prestige'?['base','p4','shark20']:['base'])){
   const rows=cases.filter(x=>x.kind===kind&&x.variant===variant);
   for(let i=1;i<rows.length;i++)
    assert.ok(Number(rows[i].amount)>=Number(rows[i-1].amount),`monotonic: ${kind}/${variant}/${rows[i].exponent}`);
   const cutoff=kind==='prestige'?36:450;
   for(const row of rows){
    assert.equal(row.unlocked,row.exponent>=cutoff,`gate ${kind} ${row.exponent}`);
    if(row.exponent<cutoff)assert.equal(row.amount,'0',`below cutoff ${kind}`);
   }
 }
}
const report={game_id:'shark',version_id:require('./inventory.json').version_id,
 scope:'fresh_state_injected_currency_gain_prestige_core_only_no_longitudinal_play',
 fishExps,coreExps,cases};
if(process.argv.includes('--check')){
 const stored=require('./prestige-core-gain-samples.json');
 const {decimalNear}=require('../../tools/runtime-snapshot-compare.cjs');
 assert.equal(report.cases.length,stored.cases.length);
 assert.deepEqual(report.fishExps,stored.fishExps);
 assert.deepEqual(report.coreExps,stored.coreExps);
 for(let i=0;i<report.cases.length;i++){
  const a=report.cases[i],b=stored.cases[i];
  for(const k of ['kind','exponent','variant','unlocked'])assert.equal(a[k],b[k]);
  assert.ok(decimalNear(a.amount,b.amount),`gain ${a.kind}/${a.exponent}/${a.variant}`);
 }
 console.log(JSON.stringify({verified_gains:report.cases.length,prestige:48,core:10}));
}else console.log(JSON.stringify(report));
