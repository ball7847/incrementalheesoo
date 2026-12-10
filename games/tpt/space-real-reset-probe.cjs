'use strict';
// Source integrated original layer.s.doReset + layerDataReset + resetBuyables + layOver.
// Inject fresh controlled states, but load original alwaysKeep list and initializers.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,topLevelFunction,properties,key,literal}=require('./source-audit.cjs');
const game=source('tpt','js/game.js'),utils=source('tpt','js/utils.js'),layers=source('tpt','js/layers.js'),mod=source('tpt','js/mod.js');
const definitions=layers.tree.body.filter(n=>n.type==='ExpressionStatement'&&
 n.expression?.type==='CallExpression'&&n.expression.callee?.name==='addLayer');
const space=definitions.find(n=>literal(n.expression.arguments[0])==='s').expression.arguments[1];
const getMethod=name=>{
 const prop=properties(space).find(p=>key(p)===name);
 assert.ok(prop,'missing method '+name);
 return layers.text.slice(prop.start,prop.end);
};
const ctx=createContext({});
const run=s=>runInContext(s,ctx,{timeout:5000});
run(source('tpt','js/technical/break_eternity.js').text);
for(const [file,name] of [[game,'layerDataReset'],[game,'resetBuyables'],[utils,'layOver'],[utils,'getStartBuyables'],[utils,'getStartChallenges'],[utils,'getStartClickables']])
 run(topLevelFunction(file,name));
const keepDeclaration=mod.text.split(String.fromCharCode(10)).find(line=>line.trim().startsWith('var alwaysKeepTheseVariables ='));
assert.ok(keepDeclaration,'pinned alwaysKeep array not found');
run(keepDeclaration);
ctx.layers={s:{layer:'s',row:2,buyables:{11:{}},clickables:null},
 q:{row:3},h:{row:3},ma:{row:6}};
run('Object.assign(layers.s,({'+getMethod('startData')+','+getMethod('doReset')+'}))');
const cases=[
 {id:'no_milestones_q',resetter:'q'},
 {id:'q2_reset_q',resetter:'q',milestones:['q:2']},
 {id:'q2_reset_h',resetter:'h',milestones:['q:2']},
 {id:'q2_reset_ma',resetter:'ma',milestones:['q:2']},
 {id:'q0_q2_reset_q',resetter:'q',milestones:['q:0','q:2']},
 {id:'a64_reset_q',resetter:'q',achievements:['a:64']},
 {id:'q0_reset_q',resetter:'q',milestones:['q:0']},
 {id:'q2_same_row',resetter:'s',milestones:['q:2']}
];
const outputs=[];
for(const c of cases){
 ctx.hasMilestone=(id,n)=>(c.milestones??[]).includes(id+':'+n);
 ctx.hasAchievement=(id,n)=>(c.achievements??[]).includes(id+':'+n);
 const result=JSON.parse(run(`JSON.stringify((()=>{
  player={s:layers.s.startData()};
  player.s.unlocked=true;player.s.first=123;
  player.s.points=new Decimal(99);player.s.best=new Decimal(199);player.s.spent=new Decimal(15);
  player.s.buyables={11:new Decimal(3)};player.s.upgrades=[11,12];player.s.milestones=[0,1];
  player.s.spentOnBuyables=new Decimal(8);
  player.s.auto=true;player.s.autoBld=true;player.s.pseudoUpgs=[77];
  layers.s.doReset(${JSON.stringify(c.resetter)});
  return {unlocked:player.s.unlocked,first:player.s.first,
   points:player.s.points.toString(),best:player.s.best.toString(),
   spent:player.s.spent.toString(),buyable11:player.s.buyables[11].toString(),
   upgrades:player.s.upgrades,milestones:player.s.milestones,
   spentOnBuyables:player.s.spentOnBuyables.toString(),auto:player.s.auto,autoBld:player.s.autoBld,pseudoUpgs:player.s.pseudoUpgs};
 })())`));
 outputs.push({id:c.id,resetter:c.resetter,milestones:c.milestones??[],achievements:c.achievements??[],result});
}
function expect(id,fields){
 const out=outputs.find(x=>x.id===id).result;
 for(const [k,v] of Object.entries(fields))assert.deepEqual(out[k],v,id+'/'+k);
}
expect('no_milestones_q',{unlocked:true,first:123,points:'0',best:'0',spent:'0',buyable11:'0',upgrades:[],milestones:[],spentOnBuyables:'0'});
expect('q2_reset_q',{unlocked:true,first:123,points:'0',best:'0',spent:'15',buyable11:'3',upgrades:[11,12],milestones:[],spentOnBuyables:'0'});
expect('q2_reset_h',{spent:'15',buyable11:'3',upgrades:[11,12],milestones:[]});
expect('q2_reset_ma',{spent:'0',buyable11:'0',upgrades:[11,12],milestones:[]});
expect('q0_q2_reset_q',{spent:'15',buyable11:'3',upgrades:[11,12],milestones:[0,1]});
expect('a64_reset_q',{spent:'0',buyable11:'0',upgrades:[11,12],milestones:[]});
expect('q0_reset_q',{spent:'0',buyable11:'0',upgrades:[],milestones:[0,1]});
expect('q2_same_row',{points:'99',best:'199',spent:'15',buyable11:'3',upgrades:[11,12],milestones:[0,1],spentOnBuyables:'8'});
assert.equal(outputs.length,8);
for(const row of outputs) { assert.equal(row.result.auto,true); assert.equal(row.result.autoBld,true); assert.deepEqual(row.result.pseudoUpgs,[77]); }
const result={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:{layers:layers.expected.sha256,game:game.expected.sha256,utils:utils.expected.sha256,mod:mod.expected.sha256},
 scope:'original layer.s.doReset+layerDataReset+resetBuyables+layOver+source_initializers+mod_alwaysKeep list integrated on eight controlled states; mocked only reduced layer registry buyable keys',
 records:outputs};
if(process.argv.includes('--check')){
 assert.deepEqual(result,require('./space-real-reset-samples.json'));
 console.log(JSON.stringify({integrated_original_reset_cases:outputs.length,
  q2_q_preserves:['upgrades','buyables','spent'],
  q2_ma_preserves:['upgrades']}));
}else console.log(JSON.stringify(result));
