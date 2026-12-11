'use strict';
// Full 28-declared doReset source effect map; purely static AST evidence.
const assert=require('node:assert/strict');
const {source,properties,key,literal}=require('./source-audit.cjs');
const original=source('tpt','js/layers.js');
const callNames=new Set(['layerDataReset','rowReset','resetBuyables','hasMilestone','hasUpgrade','hasAchievement','hasChallenge','inChallenge','upgradeEffect','getBuyableAmount','doReset','completeChallenge']);
function visit(node,fn){
 if(!node||typeof node!=='object')return;
 if(Array.isArray(node)){for(const x of node)visit(x,fn);return;}
 if(typeof node.type!=='string')return;
 fn(node);
 for(const [k,v] of Object.entries(node)){
  if(['loc','range','start','end','raw'].includes(k))continue;
  if(v&&typeof v==='object')visit(v,fn);
 }
}
function path(n){
 if(n?.type==='Identifier')return n.name;
 if(n?.type==='Literal')return String(n.value);
 if(n?.type==='MemberExpression'){
  const s=path(n.object),prop=n.computed?(n.property.type==='Literal'?JSON.stringify(n.property.value):'<dynamic>'):path(n.property);
  return s+(n.computed?'['+prop+']':'.'+prop);
 }
 return null;
}
const decl=original.tree.body.filter(n=>n.type==='ExpressionStatement'&&n.expression?.type==='CallExpression'&&n.expression.callee?.name==='addLayer');
const records=[];
for(const item of decl){
 const [id,definition]=item.expression.arguments;
 const layer=literal(id),props=properties(definition);
 const field=props.find(p=>key(p)==='doReset');
 if(!field)continue;
 const row=literal(props.find(p=>key(p)==='row')?.value);
 const calls=[],stateWrites=[],guardCounts={if:0,switch:0,loops:0,ternary:0,returns:0};
 visit(field.value,n=>{
  if(n.type==='IfStatement')guardCounts.if++;
  if(n.type==='SwitchStatement')guardCounts.switch++;
  if(['ForStatement','WhileStatement','ForInStatement','ForOfStatement','DoWhileStatement'].includes(n.type))guardCounts.loops++;
  if(n.type==='ConditionalExpression')guardCounts.ternary++;
  if(n.type==='ReturnStatement')guardCounts.returns++;
  if(['AssignmentExpression','UpdateExpression'].includes(n.type)){
   const target=path(n.left??n.argument);
   if(target?.startsWith('player.'))stateWrites.push(target);
  }
  if(n.type==='CallExpression'){
   const name=path(n.callee);
   const base=name?.split('.').at(-1);
   if(base==='push'&&path(n.callee.object)==='keep'){
    const arg=n.arguments[0];
    calls.push({fn:'keep.push',arg:arg?.type==='Literal'?arg.value:null,line:n.loc.start.line});
   }else if(callNames.has(base)){
    const args=n.arguments.slice(0,2).map(x=>x.type==='Literal'?(typeof x.value==='string'||typeof x.value==='number'?x.value:null):null);
    calls.push({fn:base,args,line:n.loc.start.line});
   }
  }
 });
 const byCall={};
 for(const c of calls)byCall[c.fn]=(byCall[c.fn]??0)+1;
 records.push({layer,row,method_line:field.loc.start.line,method_end_line:field.loc.end.line,
  source_sha256:original.expected.sha256,guards:guardCounts,call_counts:byCall,
  callsites:calls,mutates_player:[...new Set(stateWrites)].sort(),
  validation:'static AST callsite analysis, not source execution'});
}
assert.equal(records.length,28,'pinned 28 reset callbacks changed');
assert.equal(new Set(records.map(x=>x.layer)).size,records.length);
const summary={
 reset_handlers:records.length,with_layerDataReset:records.filter(x=>x.call_counts.layerDataReset).length,
 with_keep_push:records.filter(x=>x.call_counts['keep.push']).length,
 with_direct_player_writes:records.filter(x=>x.mutates_player.length).length,
 total_direct_player_field_targets:records.reduce((n,x)=>n+x.mutates_player.length,0),
 total_conditionals:records.reduce((n,x)=>n+x.guards.if+x.guards.switch+x.guards.ternary,0),
 explicit_retain_pushes:records.reduce((n,x)=>n+(x.call_counts['keep.push']??0),0)
};
const output={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:original.expected.sha256,
 method:'pinned addLayer direct doReset AST; walk nested expressions and list callsites, without executing or inferring reachability',
 summary,records};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./all-reset-effect-map.json'),'pinned doReset source effect map diverged');
 console.log(JSON.stringify({validated_reset_handler_ast:summary}));
}else console.log(JSON.stringify(output));
