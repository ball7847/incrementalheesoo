'use strict';
// Original deployed layerShown functions only. Isolated synthetic unlock states, not play.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,properties,key,literal}=require('./source-audit.cjs');
const from=source('tpt','js/layers.js');
const defs=from.tree.body.filter(n=>n.type==='ExpressionStatement' &&
 n.expression?.type==='CallExpression' && n.expression.callee?.name==='addLayer');
const selectors=[];
for(const item of defs){
 const [id,definition]=item.expression.arguments;
 const layer=literal(id),method=properties(definition).find(x=>key(x)==='layerShown');
 if(method)selectors.push({layer,script:from.text.slice(method.start,method.end),
  start:method.loc.start.line,end:method.loc.end.line});
}
const early=['p','b','g','t','e','s','sb','sg','h','q','o','ss','m','ba','ps'];
for(const id of early)assert.ok(selectors.find(x=>x.layer===id),`missing layerShown: ${id}`);
const cases=[
 {name:'fresh',unlocked:[],milestones:[],upgrades:[],selectionActive:false},
 {name:'p_only',unlocked:['p'],milestones:[],upgrades:[],selectionActive:false},
 {name:'b_only',unlocked:['b'],milestones:[],upgrades:[],selectionActive:false},
 {name:'b_g',unlocked:['p','b','g'],milestones:[],upgrades:[],selectionActive:false},
 {name:'t_e_s',unlocked:['p','b','g','t','e','s'],milestones:[],upgrades:[],selectionActive:false},
 {name:'q_and_ss',unlocked:['q','ss'],milestones:[],upgrades:[],selectionActive:false},
 {name:'all_early_with_q_milestone',unlocked:early,milestones:['q:4'],upgrades:['q:33'],selectionActive:true}
];
const ctx=createContext({console:{log:()=>{}}});
const run=s=>runInContext(s,ctx,{timeout:1000});
const rows=[];
for(const test of cases){
 const active={};
 for(const x of defs)active[literal(x.expression.arguments[0])]={unlocked:test.unlocked.includes(literal(x.expression.arguments[0]))};
 active.ma??={unlocked:false};
 active.ma.selectionActive=test.selectionActive;
 ctx.player=active;
 ctx.hasMilestone=(id,n)=>test.milestones.includes(id+':'+n);
 ctx.hasUpgrade=(id,n)=>test.upgrades.includes(id+':'+n);
 const shown={};
 for(const id of early){
  const m=selectors.find(x=>x.layer===id);
  shown[id]=!!run('({'+m.script+'}).layerShown.call({layer:'+JSON.stringify(id)+'})');
 }
 rows.push({name:test.name,unlocked:test.unlocked,milestones:test.milestones,
  upgrades:test.upgrades,selectionActive:test.selectionActive,shown});
}
assert.equal(rows.length,7);
for(const [caseIndex,expected] of [
 [0,{p:true,b:false,g:false,t:false,e:false,s:false}],
 [1,{p:true,b:true,g:true,t:false,e:false,s:false}],
 [2,{p:true,b:false,g:false,t:true,e:false,s:false}],
 [3,{p:true,b:true,g:true,t:true,e:true,s:true}],
 ]){
 for(const [k,v] of Object.entries(expected))
  assert.equal(rows[caseIndex].shown[k],v,`${rows[caseIndex].name} ${k}`);
}
const report={game_id:'tpt',version_id:require('./inventory.json').version_id,
 scope:'first_15_layerShown_source_function_direct_calls_on_7_injected_unlock_states',
 evidence:{file:'js/layers.js',sha256:from.expected.sha256,method:'original method extracted from pinned AST and invoked in controlled VM'},
 selectors:selectors.filter(x=>early.includes(x.layer)).map(({layer,start,end})=>({layer,start,end})),
 cases:rows,total_executed:early.length*rows.length};
if(process.argv.includes('--check')){
 const saved=require('./layer-shown-runtime-samples.json');
 assert.deepEqual(report,saved,'pinned layerShown outputs diverged');
 console.log(JSON.stringify({verified_original_callbacks:early.length,
  states:rows.length,predicate_observations:report.total_executed}));
}else console.log(JSON.stringify(report));
