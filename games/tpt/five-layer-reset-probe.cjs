'use strict';
// Directly execute pinned five layer doReset callbacks with mocked reset side-effect recorder.
// This is not a whole-tree doReset or actual player save migration.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,properties,key,literal}=require('./source-audit.cjs');
const upstream=source('tpt','js/layers.js');
const declarations=upstream.tree.body.filter(n=>n.type==='ExpressionStatement'&&n.expression?.type==='CallExpression'&&n.expression.callee?.name==='addLayer');
const defs={};
for(const node of declarations){
 const [id,object]=node.expression.arguments,layer=literal(id);
 const props=properties(object);
 const row=literal(props.find(x=>key(x)==='row')?.value);
 const reset=props.find(x=>key(x)==='doReset');
 defs[layer]={row,reset:reset?{script:upstream.text.slice(reset.start,reset.end),line:reset.loc.start.line}:null};
}
const targets=['p','t','e','s','m'];
const resetters=['p','b','g','t','e','s','q','h','m','ba','hn','ma','en'];
for(const id of [...targets,...resetters])assert.equal(typeof defs[id]?.row,'number',id+' row missing');
for(const id of targets)assert.ok(defs[id].reset,'reset handler missing for '+id);
const conditions=[
 {name:'none'},
 {name:'b0',milestones:['b:0']},
 {name:'g0',milestones:['g:0']},
 {name:'e1',milestones:['e:1']},
 {name:'t1',milestones:['t:1']},
 {name:'s1',milestones:['s:1']},
 {name:'a41',achievements:['a:41']},
 {name:'q0',milestones:['q:0']},
 {name:'q2',milestones:['q:2']},
 {name:'a64',achievements:['a:64']},
 {name:'hn0',milestones:['hn:0']},
 {name:'q0_q2',milestones:['q:0','q:2']},
 {name:'q2_a64',milestones:['q:2'],achievements:['a:64']},
 {name:'b0_a41',milestones:['b:0'],achievements:['a:41']},
 {name:'q2_hn0',milestones:['q:2','hn:0']},
 {name:'all',milestones:['b:0','g:0','e:1','t:1','s:1','q:0','q:2','hn:0'],achievements:['a:41','a:64']}
];
const context=createContext({});
const observed=[];
const layers=Object.fromEntries(Object.entries(defs).filter(([,x])=>typeof x.row==='number').map(([id,x])=>[id,{row:x.row}]));
for(const target of targets){
 const method=defs[target].reset;
 for(const resetter of resetters){
  for(const config of conditions){
   const milestones=config.milestones??[],achievements=config.achievements??[];
   let calls=[];
   context.layers=layers;
   context.hasMilestone=(id,n)=>milestones.includes(id+':'+n);
   context.hasAchievement=(id,n)=>achievements.includes(id+':'+n);
   context.layerDataReset=(id,keep)=>{calls.push({id,keep:Array.from(keep)});};
   const expr='({'+method.script+'}).doReset.call({layer:'+JSON.stringify(target)+',row:'+defs[target].row+'},'+JSON.stringify(resetter)+')';
   runInContext(expr,context,{timeout:1000});
   assert.ok(calls.length<=1,'unexpected repeated layerDataReset');
   assert.equal(calls.length,Number(defs[resetter].row>defs[target].row),target+'/'+resetter);
   if(calls.length)assert.equal(calls[0].id,target);
   observed.push({target,resetter,condition:config.name,calls});
  }
 }
}
assert.equal(observed.length,5*13*16);
function check(target,resetter,condition,keep){
 const r=observed.find(x=>x.target===target&&x.resetter===resetter&&x.condition===condition);
 assert.ok(r,target+'/'+resetter+'/'+condition);
 assert.deepEqual(r.calls.length?r.calls[0].keep:null,keep,target+'/'+resetter+'/'+condition);
}
check('p','b','b0',['upgrades']);
check('p','g','g0',['upgrades']);
check('p','e','e1',['upgrades']);
check('p','ma','a41',['upgrades']);
check('p','p','a41',null);
check('t','q','q0',['milestones']);
check('t','q','q2',['upgrades']);
check('t','q','q0_q2',['milestones','upgrades']);
check('e','q','q2',['upgrades']);
check('e','q','a64',['upgrades']);
check('s','q','q2',['upgrades','buyables','spent']);
check('s','h','q2',['upgrades','buyables','spent']);
check('s','ma','q2',['upgrades']);
check('s','q','q0_q2',['milestones','upgrades','buyables','spent']);
check('s','q','none',[]);
check('m','hn','hn0',['milestones']);
check('m','m','hn0',null);
const summary=targets.map(target=>{
 const rows=observed.filter(x=>x.target===target);
 return {layer:target,row:defs[target].row,original_line:defs[target].reset.line,
  tested:rows.length,reset_invocations:rows.filter(x=>x.calls.length).length,
  with_preservation:rows.filter(x=>x.calls.length&&x.calls[0].keep.length>0).length};
});
const report={game_id:'tpt',version_id:require('./inventory.json').version_id,source_sha256:upstream.expected.sha256,
 method:'source-executed original layer.doReset callback with mocked hasMilestone/hasAchievement and layerDataReset spy',
 scope:'five_reset_handlers_13_resetter_layers_16_injected_milestone_achievement_vectors',
 handlers:targets.length,resetter_layers:resetters.length,condition_vectors:conditions.length,
 verified_calls:observed.length,summary,observations:observed};
if(process.argv.includes('--check')){
 const frozen=require('./five-layer-reset-samples.json');
 assert.deepEqual(report,frozen,'pinned doReset side effects changed');
 console.log(JSON.stringify({source_handlers:targets.length,observations:observed.length,
  invoked_reset_calls:summary.reduce((n,x)=>n+x.reset_invocations,0),preserved:summary.reduce((n,x)=>n+x.with_preservation,0)}));
}else console.log(JSON.stringify(report));
