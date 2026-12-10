'use strict';
// Isolated invocation of 10 pinned original doReset methods, after static all-28 map.
// The layerDataReset() and addPoints() calls are observed spies, not full save mutation.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,properties,key,literal}=require('./source-audit.cjs');
const original=source('tpt','js/layers.js');
const registered=original.tree.body.filter(n=>n.type==='ExpressionStatement'&&n.expression?.type==='CallExpression'&&n.expression.callee?.name==='addLayer');
const defs=Object.fromEntries(registered.map(n=>{
 const [id,def]=n.expression.arguments,props=properties(def);
 const reset=props.find(p=>key(p)==='doReset');
 return [literal(id),{row:literal(props.find(p=>key(p)==='row')?.value),
  reset:reset?original.text.slice(reset.start,reset.end):null,
  start:reset?.loc.start.line??null}];
}));
const targets=['b','sb','sg','ss','hn','ma','mc','ne','id','c'];
const resetters=['p','b','t','h','m','hn','ma','ai','c'];
const conditions=[
 {name:'none'},
 {name:'ba2',milestones:['ba:2']},
 {name:'ma1',milestones:['ma:1']},
 {name:'ne1',milestones:['ne:1']},
 {name:'t0_q0_t2_e2',milestones:['t:0','q:0','t:2','e:2']},
 {name:'ai22',upgrades:['ai:22']},
 {name:'all',milestones:['e:0','t:0','s:0','q:0','t:2','e:2','ba:2','ma:1','ne:1'],achievements:['a:64'],upgrades:['ai:22']}
];
assert.equal(targets.length,10);
for(const id of [...targets,...resetters])assert.equal(typeof defs[id].row,'number','missing source row '+id);
const ctx=createContext({});
ctx.layers=Object.fromEntries(Object.entries(defs).filter(([,x])=>typeof x.row==='number').map(([id,x])=>[id,{row:x.row}]));
const records=[];
for(const target of targets){
 assert.ok(defs[target].reset,'missing reset callback '+target);
 for(const resetter of resetters){
  for(const cond of conditions){
   const resets=[],points=[];
   ctx.hasMilestone=(id,n)=>(cond.milestones??[]).includes(id+':'+n);
   ctx.hasUpgrade=(id,n)=>(cond.upgrades??[]).includes(id+':'+n);
   ctx.hasAchievement=(id,n)=>(cond.achievements??[]).includes(id+':'+n);
   ctx.layerDataReset=(id,keep)=>resets.push({id,keep:Array.from(keep)});
   ctx.addPoints=(id,amount)=>points.push({id,amount});
   const expression='({'+defs[target].reset+'}).doReset.call({layer:'+JSON.stringify(target)+',row:'+defs[target].row+'},'+JSON.stringify(resetter)+')';
   runInContext(expression,ctx,{timeout:1000});
   assert.equal(resets.length,Number(defs[resetter].row>defs[target].row),target+'/'+resetter+'/'+cond.name);
   if(resets.length)assert.equal(resets[0].id,target);
   records.push({target,resetter,condition:cond.name,resets,addPoints:points});
  }
 }
}
assert.equal(records.length,630);
function expect(target,resetter,condition,keep,points=[]){
 const r=records.find(x=>x.target===target&&x.resetter===resetter&&x.condition===condition);
 assert.ok(r);
 assert.deepEqual(r.resets.length?r.resets[0].keep:null,keep,target+'/'+resetter+'/'+condition);
 assert.deepEqual(r.addPoints,points);
}
expect('b','t','none',[]);
expect('b','t','t0_q0_t2_e2',['milestones','milestones','upgrades']);
expect('sb','h','all',[]);
expect('sg','h','all',[]);
expect('ss','ma','ba2',['upgrades']);
expect('hn','ma','ma1',['milestones','upgrades']);
expect('ne','ma','ne1',['thoughts','buyables','milestones']);
expect('ne','ai','ne1',[]);
expect('id','ma','ai22',['points','best','milestones']);
expect('id','c','ai22',[],[{id:'id',amount:4}]);
expect('id','c','none',[]);
expect('ma','ma','all',null);
expect('mc','ai','all',null);
expect('c','ai','all',null);
const summaries=targets.map(target=>{
 const xs=records.filter(r=>r.target===target);
 return {target,original_line:defs[target].start,row:defs[target].row,
  invoked:xs.length,resetCalls:xs.filter(x=>x.resets.length).length,
  withKeep:xs.filter(x=>x.resets.length&&x.resets[0].keep.length>0).length,
  addPointsEvents:xs.reduce((n,x)=>n+x.addPoints.length,0)};
});
const out={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:original.expected.sha256,
 scope:'ten_other_reset_callbacks_x_nine_resetter_layers_x_seven_synthetic_upgrade_milestone_states',
 method:'original doReset methods invoked in isolated source VM; layerDataReset and addPoints observed as spies; no actual player persistence or global rowReset',
 handlers:targets.length,resetter_layers:resetters.length,condition_vectors:conditions.length,
 observations:records.length,summaries,records};
if(process.argv.includes('--check')){
 assert.deepEqual(out,require('./other-reset-callbacks-samples.json'),'source runtime preservation path divergence');
 console.log(JSON.stringify({executed_original_handlers:out.handlers,observations:out.observations,
  withKeep:summaries.reduce((n,x)=>n+x.withKeep,0),
  addPoints:summaries.reduce((n,x)=>n+x.addPointsEvents,0)}));
}else console.log(JSON.stringify(out));
