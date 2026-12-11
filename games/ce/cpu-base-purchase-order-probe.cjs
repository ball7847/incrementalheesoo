'use strict';
// Source-native CE shopBuy(0)/(5) and calcAll, fresh original start.
// Experimental 33ms memory/mine scheduler as in games/ce/simulate.cjs.
const assert=require('node:assert/strict');
const {boot}=require('./runtime.cjs');
const policies=[
 {id:'cpu-first',order:[5,0]},
 {id:'base-first',order:[0,5]},
 {id:'cpu-only',order:[5]},
 {id:'base-only',order:[0]},
 {id:'no-buy',order:[]}
];
const seconds=240,stepMs=33;
function experiment(config){
 const {run,advance}=boot();
 run('game.programActive[0]=true;tickDone=0');
 const events=[],checkpoints=[],first={numberCap:null,cpuAffordable:null,baseAffordable:null,cpuBought:null,baseBought:null};
 const buys={cpu:0,base:0};
 let tick=0;
 for(let ms=stepMs;ms<=seconds*1000;ms+=stepMs){
  tick++;advance(stepMs);
  run('game.tLast=Date.now();tickDone='+tick+';calcAll('+stepMs/1000+')');
  if(run('game.number.gte(game.base.pow(game.digits).sub(1)) && game.programActive[0]')){
   if(first.numberCap===null)first.numberCap=ms;
   const canExtend=run('game.digits.lt(game.mDigits)');
   run('game.programActive.fill(0);game.programActive['+(canExtend?2:1)+']=true');
  }else if(run('game.programActive[2]')){
   run('game.programActive.fill(0);game.programActive[0]=true');
  }
  for(const [id,name] of [[5,'cpu'],[0,'base']]){
   if(run('game.money.gte(calcShopCost('+id+',game.shopBought['+id+']))')){
    if(first[name+'Affordable']===null)first[name+'Affordable']=ms;
   }
  }
  for(const id of config.order){
   const name=id===5?'cpu':'base';
   if(buys[name]!==0)continue;
   // Reserve money for the earlier policy target; do not buy a later target first.
   if(!run('game.money.gte(calcShopCost('+id+',game.shopBought['+id+']))'))break;
   const before=run('game.money.toString()');
   const beforeLevel=run('game.shopBought['+id+']');
   run('shopBuy('+id+')');
   const afterLevel=run('game.shopBought['+id+']');
   assert.ok(afterLevel>beforeLevel,'native purchase did not change '+name);
   buys[name]++;
   first[name+'Bought']=ms;
   events.push({at_ms:ms,name:'shopBuy',item:name,from_level:beforeLevel,to_level:afterLevel,
    money_before:before,money_after:run('game.money.toString()')});
  }
  if(tick===1 || Math.floor(ms/5000)>Math.floor((ms-stepMs)/5000) || ms+stepMs>seconds*1000){
   checkpoints.push({elapsed_ms:ms,money:run('game.money.toString()'),
    number:run('game.number.toString()'),digits:run('game.digits.toString()'),
    cpu_level:run('game.shopBought[5]'),base_level:run('game.shopBought[0]'),
    active_program:run('game.programActive.findIndex(x=>x)'),
    money_per_second:run('(game.programActive[1]?calcMoneyGain():D(0)).toString()')});
  }
 }
 return {policy:config.id,order:config.order,first,buys,events,checkpoints,final:checkpoints.at(-1)};
}
const scenarios=policies.map(experiment);
assert.equal(scenarios.length,5);
for(const row of scenarios){
 assert.equal(row.final.elapsed_ms<=240000,true);
 assert.equal(row.buys.cpu,row.order.includes(5)?1:0);
 assert.equal(row.buys.base,row.order.includes(0)?1:0);
 assert.ok(row.first.numberCap!==null);
}
const base=scenarios.find(x=>x.policy==='cpu-first');
assert.equal(base.first.cpuBought,129822,'source initial CPU purchase drift');
const idle=scenarios.find(x=>x.policy==='no-buy');
assert.equal(idle.first.cpuBought,null);
assert.equal(idle.first.baseBought,null);
const output={game_id:'ce',version_id:'1.1.37-web',
 source_reference:'games/ce/runtime.cjs SHA-verified deployed source scripts',
 scope:'fresh source CE calcAll and shopBuy(0,5) 240s five policies, partial experimental Memory/Mine switching; no late-game Reboot/Quantum',
 start_state_provenance:'game_initialization',
 scheduler:{step_ms:stepMs,horizon_ms:seconds*1000,policy_decision:'if initial Number cap, switch to Memory when available; otherwise Mine; reserve funds for first unbought item in policy ordering, then next item; one each'},
 included_actions:['original game calcAll','original shopBuy(0)','original shopBuy(5)','original calcShopCost','original Memory/Mine programme state'],
 excluded:['full UI and human action latency','Reboot/Quantum','manual programme optimization','offline/save'],
 normal_play_verified:false,independent_reference_crosscheck:false,model_level:'M2',
 summary:scenarios.map(s=>({policy:s.policy,first:s.first,buys:s.buys,final:s.final})),
 scenarios};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./cpu-base-purchase-order-samples.json'),'CE source-native CPU/Base trajectories changed');
 console.log(JSON.stringify({verified:'ce source CPU/Base order',summary:output.summary}));
}else console.log(JSON.stringify(output));
