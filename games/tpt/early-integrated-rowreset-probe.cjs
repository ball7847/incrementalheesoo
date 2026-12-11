'use strict';
// Eight source-declared early layer reset handlers run through original game.rowReset,
// game.layerDataReset, game.resetBuyables and utils/mod initializers.
// Deliberately NOT full doReset/canReset/normal play; starting states are injected.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,topLevelFunction,properties,key,literal}=require('./source-audit.cjs');
const from={
 game:source('tpt','js/game.js'),
 layers:source('tpt','js/layers.js'),
 utils:source('tpt','js/utils.js'),
 mod:source('tpt','js/mod.js')
};
const D=source('tpt','js/technical/break_eternity.js');
const defs=from.layers.tree.body.filter(n=>n.type==='ExpressionStatement'&&
 n.expression?.type==='CallExpression'&&n.expression.callee.name==='addLayer')
 .map(node=>{
  const [id,object]=node.expression.arguments,p=properties(object);
  function method(name){const f=p.find(x=>key(x)===name);return f?from.layers.text.slice(f.start,f.end):null;}
  function ids(name){const f=p.find(x=>key(x)===name);
   return properties(f?.value).map(key).filter(x=>/^\d+$/.test(x));}
  return {id:literal(id),row:literal(p.find(x=>key(x)==='row')?.value),
   startData:method('startData'),doReset:method('doReset'),
   buyableIds:ids('buyables'),challengeIds:ids('challenges'),clickableIds:ids('clickables')};
 });
const early=defs.filter(x=>typeof x.row==='number'&&x.row<=2&&x.doReset);
assert.deepEqual(early.map(x=>x.id),['p','b','g','t','e','s','sb','sg']);
const rows=[0,1,2],resetters=['t','q','h','ma'],cases=[
 {id:'none',milestones:[],achievements:[]},
 {id:'q0',milestones:['q:0'],achievements:[]},
 {id:'q2',milestones:['q:2'],achievements:[]},
 {id:'q0_q2',milestones:['q:0','q:2'],achievements:[]},
 {id:'a41_a64',milestones:[],achievements:['a:41','a:64']},
 {id:'all',milestones:['q:0','q:2','t:1','b:0','g:0'],achievements:['a:41','a:64']}
];
const ctx=createContext({});
const run=s=>runInContext(s,ctx,{timeout:5000});
run(D.text);
for(const [f,names] of [[from.game,['rowReset','layerDataReset','resetBuyables']],
 [from.utils,['layOver','getStartBuyables','getStartChallenges','getStartClickables']]]){
 for(const name of names)run(topLevelFunction(f,name));
}
const keepDeclaration=from.mod.text.split('\n').find(x=>x.trim().startsWith('var alwaysKeepTheseVariables ='));
assert.ok(keepDeclaration);
run(keepDeclaration);
ctx.layers={};ctx.ROW_LAYERS={0:{},1:{},2:{}};
for(const def of defs){
 if(typeof def.row==='number')ctx.layers[def.id]={layer:def.id,row:def.row};
 if(!early.includes(def))continue;
 ctx.ROW_LAYERS[def.row][def.id]=true;
 run('Object.assign(layers['+JSON.stringify(def.id)+'],({'+def.startData+','+def.doReset+'}))');
 const src=ctx.layers[def.id];
 src.buyables=Object.fromEntries(def.buyableIds.map(id=>[id,{}]));
 src.challenges=Object.fromEntries(def.challengeIds.map(id=>[id,{}]));
 src.clickables=Object.fromEntries(def.clickableIds.map(id=>[id,{}]));
}
const scenarios=[];
const decimal=x=>run('new Decimal('+JSON.stringify(x)+')');
function inspect(){
 return Object.fromEntries(early.map(def=>{
  const p=ctx.player[def.id];
  return [def.id,{unlocked:p.unlocked,first:p.first,
   points:p.points.toString(),best:p.best.toString(),
   upgrades:[...p.upgrades],milestones:[...p.milestones],activeChallenge:p.activeChallenge,
   buyable11:p.buyables?.[11]?.toString()??null,
   spent:p.spent?.toString()??null,
   spentOnBuyables:p.spentOnBuyables?.toString()??null,
   auto:p.auto??null,
   pseudoUpgs:Array.isArray(p.pseudoUpgs)?[...p.pseudoUpgs]:null,
   power:p.power?.toString()??null
  }];
 }));
}
for(const resetter of resetters)for(const cond of cases){
 ctx.hasMilestone=(id,n)=>cond.milestones.includes(id+':'+n);
 ctx.hasAchievement=(id,n)=>cond.achievements.includes(id+':'+n);
 ctx.player={};
 for(const def of early){
  const p=ctx.layers[def.id].startData();
  Object.assign(p,{unlocked:true,first:123,points:decimal(99),best:decimal(199),
   upgrades:[11,12],milestones:[0,1],activeChallenge:31,
   spentOnBuyables:decimal(8)});
  if('auto' in p)p.auto=true;
  if(Array.isArray(p.pseudoUpgs))p.pseudoUpgs=[77];
  if(def.buyableIds.length)p.buyables=Object.fromEntries(def.buyableIds.map(id=>[id,decimal(3)]));
  if(def.id==='s')p.spent=decimal(15);
  if(def.id==='g')p.power=decimal(27);
  ctx.player[def.id]=p;
 }
 const before=inspect(),calls=[],order=[];
 // Observe original layerDataReset effects, not substitute a spy for the operation.
 const originalReset=run('layerDataReset');
 ctx.layerDataReset=function(layer,keep=[]){calls.push({layer,keep:Array.from(keep)});
  return originalReset(layer,keep);};
 for(const def of early){
  const layer=ctx.layers[def.id],originalFn=layer.doReset;
  layer.doReset=function(resetterId){order.push(def.id);return originalFn.call(layer,resetterId);};
 }
 const sourceRow=ctx.layers[resetter].row;
 for(let row=Math.min(2,sourceRow);row>=0;row--)run('rowReset('+row+','+JSON.stringify(resetter)+')');
 const after=inspect();
 const expectedOrder=early.filter(d=>d.row<=sourceRow).sort((a,b)=>b.row-a.row).map(d=>d.id);
 assert.deepEqual(order,expectedOrder,'source row callback sequence');
 const expectedReset=early.filter(d=>d.row<sourceRow).length;
 assert.equal(calls.length,expectedReset,'source lower-row reset count');
 for(const id of order)assert.equal(after[id].activeChallenge,null,id+' active challenge');
 assert.equal(after.g.power,'0','Generator power directly reset');
 assert.equal(after.p.first,123);
 assert.equal(after.p.unlocked,true);
 assert.deepEqual(after.p.pseudoUpgs,[77]);
 if(sourceRow>2){
  assert.deepEqual(after.p.upgrades,cond.achievements.includes('a:41')?[11,12]:[]);
  assert.deepEqual(after.s.upgrades,
   cond.milestones.includes('q:2')||cond.achievements.includes('a:64')?[11,12]:[]);
  assert.deepEqual(after.s.milestones,cond.milestones.includes('q:0')?[0,1]:[]);
  const keepsSpace=cond.milestones.includes('q:2')&&['q','h'].includes(resetter);
  assert.equal(after.s.spent,keepsSpace?'15':'0');
  assert.equal(after.s.buyable11,keepsSpace?'3':'0');
  assert.equal(after.s.spentOnBuyables,'0');
  assert.equal(after.s.auto,true);
 }else{
  assert.deepEqual(after.s.upgrades,[11,12]);
  assert.equal(after.s.spent,'15');
  assert.equal(after.s.spentOnBuyables,'8');
 }
 scenarios.push({resetter,resetter_row:sourceRow,condition:cond.id,order,source_reset_calls:calls,
  before,after});
 // Restore original callbacks before next scenario.
 for(const def of early){const layer=ctx.layers[def.id];layer.doReset=Object.getPrototypeOf(layer).doReset??layer.doReset;}
 // All definitions recreated from source on next iteration to avoid spy nesting.
 for(const def of early)
  run('Object.assign(layers['+JSON.stringify(def.id)+'],({'+def.startData+','+def.doReset+'}))');
 ctx.layerDataReset=originalReset;
}
assert.equal(scenarios.length,24);
const summary={scenarios:scenarios.length,original_rowReset_invocations:scenarios.reduce((n,x)=>n+Math.min(3,x.resetter_row+1),0),
 original_doReset_invocations:scenarios.reduce((n,x)=>n+x.order.length,0),
 original_layerDataReset_invocations:scenarios.reduce((n,x)=>n+x.source_reset_calls.length,0)};
const out={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(Object.entries(from).map(([k,f])=>[k,f.expected.sha256])),
 numeric_engine_sha256:D.expected.sha256,
 scope:'original rowReset + eight source doReset + original layerDataReset/resetBuyables/layOver/initializers, injected states and source-derived early buyable registry',
 non_goals:['normal play achievement path','full doReset','rowReset side row','full layer registration','UI','save migration'],
 source_rows:rows,resetters,condition_vectors:cases,summary,scenarios};
if(process.argv.includes('--check')){
 assert.deepEqual(out,require('./early-integrated-rowreset-samples.json'),'source rowReset cascade output diverged');
 console.log(JSON.stringify({verified:summary}));
}else console.log(JSON.stringify(out));
