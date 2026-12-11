'use strict';
// Remaining 13 original doReset methods; source-executed with controlled player state,
// but layerDataReset is a side-effect spy (not a complete save lifecycle).
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,properties,key,literal}=require('./source-audit.cjs');
const original=source('tpt','js/layers.js');
const entries=original.tree.body.filter(n=>n.type==='ExpressionStatement'&&n.expression?.type==='CallExpression'&&n.expression.callee?.name==='addLayer');
const defs=Object.fromEntries(entries.map(n=>{
 const [id,node]=n.expression.arguments,ps=properties(node);
 const reset=ps.find(p=>key(p)==='doReset');
 return [literal(id),{row:literal(ps.find(p=>key(p)==='row')?.value),
  script:reset?original.text.slice(reset.start,reset.end):null,
  line:reset?.loc.start.line??null}];
}));
const targets=['g','h','q','o','ba','ps','n','hs','i','ge','en','r','ai'];
const resetters=['p','t','h','q','m','en','hn','r','id','ma','ai','c'];
const conditions=[
 {name:'none'},
 {name:'ba4_keep',milestones:['ba:4'],keepPosNeg:true},
 {name:'ma0',milestones:['ma:0']},
 {name:'ma2_hn0_hn3',milestones:['ma:2','hn:0','hn:3']},
 {name:'hn53',upgrades:['hn:53']},
 {name:'all',milestones:['ba:4','ma:0','ma:2','hn:0','hn:3','en:1','en:3'],upgrades:['hn:53'],keepPosNeg:true}
];
assert.equal(targets.length,13);
const ctx=createContext({});
runInContext(source('tpt','js/technical/break_eternity.js').text,ctx,{timeout:5000});
ctx.layers=Object.fromEntries(Object.entries(defs).filter(([,d])=>typeof d.row==='number').map(([id,d])=>[id,{row:d.row}]));
const paths={
 g:['g.power'],h:['q.time','q.energy','h.chall31bought'],
 q:['q.time','q.energy'],o:['q.time','q.energy'],
 ba:['ba.pos','ba.neg'],ps:['ps.souls','ps.buyables.21'],
 n:['n.purpleDust','n.blueDust','n.orangeDust','n.activeSecondaries'],
 hs:['hs.buyables.11'],i:['i.buyables.12'],
 ge:['ge.energy','ge.toothPower','ge.shrinkPower','ge.rotations'],
 en:['en.target'],
 r:['r.maxMinibots','r.spentMinibots','r.grownMinibots','r.fuel','r.buildings','r.growTime','r.deathTime'],
 ai:['ai.time','ai.consc']
};
function snapshot(target){
 const p=ctx.player;
 return Object.fromEntries(paths[target].map(k=>{
  let value=p;
  for(const piece of k.split('.'))value=value[piece];
  return [k,Array.isArray(value)?Array.from(value):typeof value==='number'?value:value?.toString()];
 }));
}
const results=[];
for(const target of targets){
 assert.ok(defs[target].script,'missing original reset method '+target);
 for(const resetter of resetters){
  assert.equal(typeof defs[resetter].row,'number','missing source resetter row '+resetter);
  for(const cfg of conditions){
   ctx.player=runInContext('({g:{power:new Decimal(13)},q:{time:new Decimal(13),energy:new Decimal(17)},h:{chall31bought:9},ba:{pos:new Decimal(19),neg:new Decimal(23),keepPosNeg:false},ps:{souls:new Decimal(31),buyables:{21:new Decimal(7)}},n:{purpleDust:new Decimal(11),blueDust:new Decimal(12),orangeDust:new Decimal(13),activeSecondaries:[2,4]},hs:{buyables:{11:new Decimal(7)}},i:{buyables:{12:new Decimal(7)}},ge:{energy:new Decimal(13),toothPower:new Decimal(14),shrinkPower:new Decimal(15),rotations:new Decimal(16)},en:{target:3},r:{maxMinibots:new Decimal(2),spentMinibots:new Decimal(3),grownMinibots:new Decimal(4),fuel:new Decimal(5),buildings:new Decimal(6),growTime:new Decimal(7),deathTime:new Decimal(8)},ai:{time:new Decimal(9),consc:new Decimal(10)}})',ctx,{timeout:1000});
   ctx.player.ba.keepPosNeg=!!cfg.keepPosNeg;
   const milestones=cfg.milestones??[],upgrades=cfg.upgrades??[];
   ctx.hasMilestone=(id,n)=>milestones.includes(id+':'+n);
   ctx.hasAchievement=()=>false;
   ctx.hasUpgrade=(id,n)=>upgrades.includes(id+':'+n);
   const calls=[];
   ctx.layerDataReset=(id,keep)=>calls.push({id,keep:Array.from(keep)});
   const before=snapshot(target);
   runInContext('({'+defs[target].script+'}).doReset.call({layer:'+JSON.stringify(target)+',row:'+defs[target].row+'},'+JSON.stringify(resetter)+')',ctx,{timeout:1000});
   const after=snapshot(target);
   const sourceRow=defs[resetter].row,targetRow=defs[target].row;
   const shouldReset=target==='r'?(sourceRow>targetRow+1||resetter==='ai'):(sourceRow>targetRow);
   assert.equal(calls.length,Number(shouldReset),target+'/'+resetter+'/'+cfg.name);
   if(calls.length)assert.equal(calls[0].id,target);
   results.push({target,resetter,condition:cfg.name,before,after,calls});
  }
 }
}
assert.equal(results.length,13*12*6);
function get(t,r,c){const x=results.find(z=>z.target===t&&z.resetter===r&&z.condition===c);assert.ok(x);return x;}
assert.equal(get('g','p','none').after['g.power'],'0');
assert.equal(get('h','p','none').after['q.time'],'0');
assert.equal(get('ba','p','none').after['ba.pos'],'0');
assert.equal(get('ba','p','ba4_keep').after['ba.pos'],'19');
assert.equal(get('ps','ma','none').after['ps.buyables.21'],'0');
assert.equal(get('ps','hn','none').after['ps.buyables.21'],'7');
assert.equal(get('n','p','none').after['n.purpleDust'],'0');
assert.equal(get('n','p','hn53').after['n.purpleDust'],'11');
assert.equal(get('ge','ma','none').after['ge.rotations'],'0');
assert.equal(get('ge','p','none').after['ge.rotations'],'16');
assert.equal(get('en','en','none').after['en.target'],1);
assert.equal(get('en','en','all').after['en.target'],4);
assert.equal(get('r','r','none').after['r.buildings'],'1');
assert.equal(get('r','hn','none').calls.length,0);
assert.equal(get('r','ai','none').calls.length,1);
assert.equal(get('ai','ai','none').after['ai.consc'],'0');
const summary=targets.map(target=>{
 const rr=results.filter(x=>x.target===target);
 return {target,source_line:defs[target].line,source_row:defs[target].row,
  cases:rr.length,reset_call_count:rr.filter(x=>x.calls.length).length,
  mutated_without_layer_reset:rr.filter(x=>!x.calls.length&&JSON.stringify(x.before)!==JSON.stringify(x.after)).length,
  with_keep:rr.filter(x=>x.calls.length&&x.calls[0].keep.length).length};
});
const output={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:original.expected.sha256,
 scope:'remaining_13_doReset_methods_x_12_resetter_layers_x_6_injected_states',
 method:'original source methods invoked with VM Decimal and controlled player fields; layerDataReset spied, not actual save reset',
 callback_count:targets.length,resetter_layers:resetters.length,condition_vectors:conditions.length,
 executed:results.length,summary,results};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./remaining-reset-callbacks-samples.json'),'source doReset output changed');
 console.log(JSON.stringify({original_callbacks:targets.length,observations:results.length,
  resetCalls:summary.reduce((n,x)=>n+x.reset_call_count,0),
  mutationWithoutReset:summary.reduce((n,x)=>n+x.mutated_without_layer_reset,0)}));
}else console.log(JSON.stringify(output));
