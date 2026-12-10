'use strict';
const assert=require('node:assert/strict');
const {source,properties,key,literal}=require('./source-audit.cjs');
const src=source('tpt','js/layers.js');
const callbackTypes=new Set(['FunctionExpression','ArrowFunctionExpression']);
const sections=new Set(['upgrades','milestones','buyables','challenges','achievements','clickables','bars','infoboxes']);
const refs=new Set(['hasUpgrade','hasMilestone','hasAchievement','hasChallenge','inChallenge','upgradeEffect','milestoneEffect','challengeEffect','buyableEffect','getBuyableAmount','hasBuyable','hasUpgrade','layerDataReset','doReset','canReset','resetGain','hasUnlockedRow']);
function walk(n,visit){
 if(!n||typeof n!=='object')return;
 if(Array.isArray(n)){for(const x of n)walk(x,visit);return;}
 if(typeof n.type!=='string')return;
 visit(n);
 for(const [k,v] of Object.entries(n)){
  if(['loc','start','end','range','raw'].includes(k))continue;
  if(v&&typeof v==='object')walk(v,visit);
 }
}
function getName(n){return n?.type==='Identifier'?n.name:n?.type==='MemberExpression'?
  (n.property?.name??String(n.property?.value??'<computed>')):null;}
function dynamicCallback(layer,section,id,field,node){
 const calls=new Set(),refCalls=[],readState=new Set();
 walk(node,x=>{
  if(x.type==='CallExpression'){
   const fn=getName(x.callee);
   if(fn)calls.add(fn);
   if(fn&&refs.has(fn)){
    const args=x.arguments.slice(0,2).map(a=>{
     const v=literal(a);
     return typeof v==='string'||typeof v==='number'?v:null;
    });
    refCalls.push({function:fn,args});
   }
  }
  if(x.type==='MemberExpression'&&x.object?.type==='Identifier'&&
    ['player','tmp','layers'].includes(x.object.name))
    readState.add(x.object.name+'.'+(x.property.name??x.property.value??'<computed>'));
 });
 refCalls.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)));
 const uniqueRefs=[...new Map(refCalls.map(x=>[JSON.stringify(x),x])).values()];
 return {
  id:['tpt','callback',layer,section??'layer',id??'root',field].join('/'),
  layer,section:section??'layer',entry_id:id??null,field,
  locator:{path:'js/layers.js',start_line:node.loc.start.line,end_line:node.loc.end.line,
   sha256:src.expected.sha256},
  direct_function_calls:[...calls].sort(),source_level_reference_calls:uniqueRefs,
  direct_state_roots:[...readState].sort(),
  verification:'static_ast_only_not_function_execution'
 };
}
const layers=src.tree.body.filter(x=>x.type==='ExpressionStatement'&&x.expression?.type==='CallExpression'&&x.expression.callee?.name==='addLayer');
const records=[];
for(const l of layers){
 const args=l.expression.arguments;
 const layer=literal(args[0]),definition=args[1];
 assert.equal(typeof layer,'string');
 for(const p of properties(definition)){
  const field=key(p);
  if(callbackTypes.has(p.value?.type))records.push(dynamicCallback(layer,null,null,field,p.value));
  if(!sections.has(field))continue;
  for(const entry of properties(p.value)){
   const entryId=key(entry);
   for(const prop of properties(entry.value)){
    if(callbackTypes.has(prop.value?.type))
     records.push(dynamicCallback(layer,field,entryId,key(prop),prop.value));
   }
  }
 }
}
assert.equal(new Set(records.map(x=>x.id)).size,records.length);
const fieldCounts={},callCounts={},sectionCounts={},linkedLayers={};
for(const r of records){
 fieldCounts[r.field]=(fieldCounts[r.field]||0)+1;
 sectionCounts[r.section]=(sectionCounts[r.section]||0)+1;
 for(const call of r.direct_function_calls)callCounts[call]=(callCounts[call]||0)+1;
 const links=r.source_level_reference_calls;
 linkedLayers[r.layer]??={callbacks:0,references:0};
 linkedLayers[r.layer].callbacks++;
 linkedLayers[r.layer].references+=links.length;
}
const report={game_id:'tpt',source_commit:'cec9198c8ce9a5c6d107179871cbe84fab92ae0d',
 source_sha256:src.expected.sha256,method:'pinned deployed AST of addLayer declaration callbacks, no runtime evaluation',
 layer_declarations:layers.length,callback_total:records.length,
 sectionCounts,fieldCounts,callCounts,linkedLayers,records};
if(process.argv.includes('--check')){
 const pinned=require('./callback-dependency-samples.json');
 assert.deepEqual(report,pinned,'source-pinned callback inventory changed');
 console.log(JSON.stringify({verified_callbacks:report.callback_total,
  layer_declarations:report.layer_declarations,
  static_reference_calls:report.records.reduce((a,x)=>a+x.source_level_reference_calls.length,0)}));
}else console.log(JSON.stringify(report));
