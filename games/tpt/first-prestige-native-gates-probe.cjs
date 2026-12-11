'use strict';
// Original p gain / canReset / doReset / rowReset source functions with original softcap.
// Partially stubbed global achievement/milestone update and side row, deliberately
// not a full gameplay loop or a normal-play time-to-first-prestige measurement.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,topLevelFunction,properties,key,literal}=require('./source-audit.cjs');
const from={
 game:source('tpt','js/game.js'),sc:source('tpt','js/sc.js'),
 layers:source('tpt','js/layers.js'),utils:source('tpt','js/utils.js'),
 mod:source('tpt','js/mod.js'),numeric:source('tpt','js/technical/break_eternity.js')
};
const definition=from.layers.tree.body.find(n=>n.type==='ExpressionStatement'&&
 n.expression?.type==='CallExpression'&&n.expression.callee.name==='addLayer'&&
 literal(n.expression.arguments[0])==='p');
assert.ok(definition);
const fields=properties(definition.expression.arguments[1]);
function method(name){const p=fields.find(x=>key(x)===name);
 assert.ok(p,'source p missing '+name);return from.layers.text.slice(p.start,p.end);}
const required=literal(fields.find(x=>key(x)==='requires')?.value);
assert.deepEqual(required,{decimal:'10'},'source p requirement changed');
const ctx=createContext({});
const run=s=>runInContext(s,ctx,{timeout:5000});
run(from.numeric.text);
run(from.sc.text);
for(const n of ['getResetGain','canReset','rowReset','layerDataReset','resetBuyables','addPoints','doReset'])
 run(topLevelFunction(from.game,n));
for(const n of ['isFunction','layOver','getStartBuyables','getStartChallenges','getStartClickables'])
 run(topLevelFunction(from.utils,n));
const keep=from.mod.text.split('\n').find(x=>x.trim().startsWith('var alwaysKeepTheseVariables ='));
assert.ok(keep);
run(keep);
ctx.layers={p:{layer:'p',row:0,buyables:null,clickables:null,challenges:null}};
run('Object.assign(layers.p,({'+['startData','doReset','baseAmount','exponent','gainMult','gainExp'].map(method).join(',')+'}))');
ctx.ROW_LAYERS={0:{p:true},side:{}};
ctx.hasMilestone=()=>false;
ctx.hasAchievement=()=>false;
ctx.hasUpgrade=()=>false;
ctx.needCanvasUpdate=false;
const cases=['0','9','9.99','10','11','39.99','40','40.000001','90','100','1000'];
const results=[];
for(const input of cases){
 const calls=[];
 ctx.updateMilestones=()=>calls.push('updateMilestones');
 ctx.updateAchievements=()=>calls.push('updateAchievements');
 ctx.completeChallenge=()=>calls.push('completeChallenge');
 ctx.updateTemp=()=>calls.push('updateTemp');
 ctx.player={p:ctx.layers.p.startData(),t:{unlocked:false},e:{unlocked:false},
  s:{unlocked:false},ma:{current:null},points:run('new Decimal('+JSON.stringify(input)+')')};
 ctx.player.p.activeChallenge=31;
 ctx.player.p.pseudoUpgs=[77];
 ctx.tmp={ma:{mastered:[]}}; // p methods consult tmp.ma before tmp.p is constructed
 ctx.tmp={ma:{mastered:[]},p:{
  row:0,type:'normal',requires:run('new Decimal('+JSON.stringify(required.decimal)+')'),
  baseAmount:ctx.layers.p.baseAmount(),
  exponent:run('new Decimal('+JSON.stringify(ctx.layers.p.exponent())+')'),
  gainMult:ctx.layers.p.gainMult(),gainExp:ctx.layers.p.gainExp(),
  resetsNothing:false
 }};
 const a=JSON.parse(run('JSON.stringify({exponent:tmp.p.exponent.toString(),gainMult:tmp.p.gainMult.toString(),gainExp:tmp.p.gainExp.toString()})'));
 assert.deepEqual(a,{exponent:'0.5',gainMult:'1',gainExp:'1'});
 ctx.tmp.p.resetGain=run('getResetGain("p")');
 const gain=ctx.tmp.p.resetGain.toString();
 const available=run('canReset("p")');
 const before={global_points:ctx.player.points.toString(),prestige_points:ctx.player.p.points.toString(),
  unlocked:ctx.player.p.unlocked,active_challenge:ctx.player.p.activeChallenge};
 run('doReset("p")');
 const after={global_points:ctx.player.points.toString(),prestige_points:ctx.player.p.points.toString(),
  best:ctx.player.p.best.toString(),total:ctx.player.p.total.toString(),
  unlocked:ctx.player.p.unlocked,active_challenge:ctx.player.p.activeChallenge,
  pseudoUpgs:[...ctx.player.p.pseudoUpgs],temp_base_amount:ctx.tmp.p.baseAmount.toString()};
 if(available){
  assert.equal(after.global_points,'0');
  assert.equal(after.prestige_points,gain);
  assert.equal(after.best,gain);
  assert.equal(after.total,gain);
  assert.equal(after.unlocked,true);
  assert.equal(after.active_challenge,null);
  assert.deepEqual(after.pseudoUpgs,[77]);
  assert.deepEqual(calls,['updateMilestones','updateAchievements','completeChallenge',
   'updateTemp','updateTemp','updateTemp']);
 }else{
  assert.equal(after.global_points,input);
  assert.equal(after.prestige_points,'0');
  assert.equal(after.unlocked,false);
  assert.equal(after.active_challenge,31);
  assert.deepEqual(calls,[]);
 }
 results.push({input_points:input,requires:'10',formula:a,reset_gain:gain,can_reset:available,
  before,after,engine_calls:calls});
}
assert.equal(results.length,11);
assert.equal(results.find(x=>x.input_points==='9.99').can_reset,false);
assert.equal(results.find(x=>x.input_points==='10').reset_gain,'1');
assert.equal(results.find(x=>x.input_points==='40').reset_gain,'2');
assert.equal(results.find(x=>x.input_points==='90').reset_gain,'3');
assert.equal(results.find(x=>x.input_points==='1000').reset_gain,'10');
const summary={cases:results.length,successful_first_prestiges:results.filter(x=>x.can_reset).length,
 insufficient_points:results.filter(x=>!x.can_reset).length};
const output={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(Object.entries(from).map(([k,f])=>[k,f.expected.sha256])),
 scope:'real first Prestige gain, canReset, doReset and rowReset with original sc softcaps and p layer methods; isolated injected points and stubbed milestone/achievement updates',
 source_requirements:{p_requires:required.decimal,p_exponent:'0.5'},
 normal_play_time_verified:false,gameplay_scope:'single first Prestige command only, no production/upgrade purchase before the reset',
 summary,results};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./first-prestige-native-gates-samples.json'),'first Prestige original boundary behavior changed');
 console.log(JSON.stringify({source_native_first_prestige:summary}));
}else console.log(JSON.stringify(output));
