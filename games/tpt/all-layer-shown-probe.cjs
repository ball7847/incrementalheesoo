'use strict';
// Source-execute every pinned layerShown method over isolated milestone/unlock vectors.
// This does not represent the legitimate order in which a player reaches these states.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,properties,key,literal}=require('./source-audit.cjs');
const upstream=source('tpt','js/layers.js');
const decl=upstream.tree.body.filter(n=>n.type==='ExpressionStatement'&&n.expression?.type==='CallExpression'&&n.expression.callee?.name==='addLayer');
const selected=decl.map(n=>{
 const [k,obj]=n.expression.arguments,layer=literal(k);
 const m=properties(obj).find(p=>key(p)==='layerShown');
 assert.ok(m,'missing layerShown for '+layer);
 return {layer,line:m.loc.start.line,script:upstream.text.slice(m.start,m.end)};
});
assert.equal(selected.length,31,'pinned layer declaration count changed');
const ids=selected.map(x=>x.layer);
assert.equal(new Set(ids).size,31);
const cases=[
 {name:'fresh'},
 {name:'p_only',unlocked:['p']},
 {name:'b_only',unlocked:['b']},
 {name:'b_and_g',unlocked:['p','b','g']},
 {name:'six_early',unlocked:['p','b','g','t','e','s']},
 {name:'q_and_ss',unlocked:['q','ss']},
 {name:'unlock_t_only',unlocked:['t']},
 {name:'unlock_s_only',unlocked:['s']},
 {name:'post_hn',unlocked:['p','b','g','t','e','s','q','h','ss','o','m','ba','ps','hn']},
 {name:'post_ma',unlocked:['ma','ps','i','mc']},
 {name:'post_en_ne',unlocked:['en','ne','mc','ma']},
 {name:'post_id_r_ai',unlocked:['id','r','ai']},
 {name:'sc_ach_only',achievements:['a:21']},
 {name:'sc_shown_only',scShown:true},
 {name:'sc_both',achievements:['a:21'],scShown:true},
 {name:'q33_selection',unlocked:['q'],upgrades:['q:33'],selectionActive:true},
 {name:'all_unlocked',unlocked:ids,achievements:['a:21'],milestones:['q:4'],upgrades:['q:33'],selectionActive:true,scShown:true}
];
const ctx=createContext({});
const results=[];
for(const c of cases){
 const unlocked=c.unlocked??[],milestones=c.milestones??[],upgrades=c.upgrades??[],achievements=c.achievements??[];
 const player=Object.fromEntries(ids.map(id=>[id,{unlocked:unlocked.includes(id)}]));
 player.ma.selectionActive=Boolean(c.selectionActive);
 player.scShown=Boolean(c.scShown);
 ctx.player=player;
 ctx.hasUpgrade=(layer,n)=>upgrades.includes(layer+':'+n);
 ctx.hasMilestone=(layer,n)=>milestones.includes(layer+':'+n);
 ctx.hasAchievement=(layer,n)=>achievements.includes(layer+':'+n);
 const result={name:c.name,unlocked,milestones,upgrades,achievements,selectionActive:Boolean(c.selectionActive),scShown:Boolean(c.scShown),visible:[]};
 for(const {layer,script} of selected){
  const value=runInContext('({'+script+'}).layerShown.call({layer:'+JSON.stringify(layer)+'})',ctx,{timeout:1000});
  assert.equal(typeof value,'boolean',layer+' returned non-boolean');
  if(value)result.visible.push(layer);
 }
 results.push(result);
}
assert.equal(results[0].visible.join(','),'p,a');
assert.equal(results[1].visible.join(','),'p,b,g,a');
assert.ok(results.find(x=>x.name==='sc_both').visible.includes('sc'));
assert.ok(!results.find(x=>x.name==='sc_ach_only').visible.includes('sc'));
assert.ok(!results.find(x=>x.name==='sc_shown_only').visible.includes('sc'));
assert.equal(results.find(x=>x.name==='all_unlocked').visible.length,31);
// Prior 15-layer observations must remain exactly consistent with this larger test population.
const prior=require('./layer-shown-runtime-samples.json');
const matches={fresh:'fresh',p_only:'p_only',b_only:'b_only',b_g:'b_and_g',
 t_e_s:'six_early',q_and_ss:'q_and_ss'};
for(const [oldName,newName] of Object.entries(matches)){
 const a=prior.cases.find(x=>x.name===oldName),b=results.find(x=>x.name===newName);
 assert.ok(a&&b);
 for(const [id,shown] of Object.entries(a.shown))
  assert.equal(b.visible.includes(id),shown,oldName+'/'+id);
}
const report={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:upstream.expected.sha256,
 scope:'31 original layerShown predicates x 17 synthetic save/unlock vectors; all direct function calls in pinned source VM',
 selectors:selected.map(({layer,line})=>({layer,line})),observations:results.length*selected.length,cases:results};
if(process.argv.includes('--check')){
 const pinned=require('./all-layer-shown-samples.json');
 assert.deepEqual(report,pinned,'31-layer visibility snapshot changed');
 console.log(JSON.stringify({layer_count:selected.length,vectors:results.length,verified_visibility_values:report.observations}));
}else console.log(JSON.stringify(report));
