'use strict';
// Source-native initial p Prestige -> p11 purchase -> Point generation -> next Prestige.
// Uses original game entry/gain/reset, utils purchase, mod Point generation and
// original p/h cost methods. Experimental 0.5s scheduler, not full browser play.
const assert=require('node:assert/strict');
const {createContext,runInContext}=require('node:vm');
const {source,topLevelFunction,properties,key,literal}=require('./source-audit.cjs');
const filenames={
 game:'js/game.js',layers:'js/layers.js',utils:'js/utils.js',
 mod:'js/mod.js',sc:'js/sc.js',decimal:'js/technical/break_eternity.js'
};
const files=Object.fromEntries(Object.entries(filenames).map(([k,v])=>[k,source('tpt',v)]));
function layerProps(id){
 const n=files.layers.tree.body.find(x=>x.type==='ExpressionStatement'&&
  x.expression?.callee?.name==='addLayer'&&literal(x.expression.arguments[0])===id);
 assert.ok(n,'source declaration '+id);
 return properties(n.expression.arguments[1]);
}
function rawMethod(props,name,file=files.layers){
 const p=props.find(x=>key(x)===name);assert.ok(p,'source method '+name);
 return file.text.slice(p.start,p.end);
}
const p=layerProps('p'),h=layerProps('h');
const upgradesProp=p.find(x=>key(x)==='upgrades');
const u11=properties(upgradesProp.value).find(x=>key(x)==='11');
assert.ok(u11);
const p11cost=rawMethod(properties(u11.value),'cost');
const ctx=createContext({});
const run=x=>runInContext(x,ctx,{timeout:5000});
run(files.decimal.text);
run(files.sc.text);
for(const n of ['isFunction','layOver','getStartBuyables','getStartChallenges',
 'getStartClickables','canAffordPurchase','canAffordUpgrade','buyUpg'])
 run(topLevelFunction(files.utils,n));
for(const n of ['getResetGain','canReset','rowReset','layerDataReset','resetBuyables','addPoints','doReset'])
 run(topLevelFunction(files.game,n));
for(const n of ['getStartPoints','canGenPoints','getPointGen'])
 run(topLevelFunction(files.mod,n));
const modInfoDecl=files.mod.text.slice(0,files.mod.text.indexOf('// Set your version'));
assert.ok(modInfoDecl.includes('initialStartPoints: new Decimal(10)'));
run(modInfoDecl);
const keep=files.mod.text.split('\n').find(x=>x.trim().startsWith('var alwaysKeepTheseVariables ='));
assert.ok(keep);run(keep);
ctx.layers={p:{layer:'p',row:0},h:{layer:'h',row:3}};
run('Object.assign(layers.p,({'+['startData','baseAmount','exponent','gainMult','gainExp','doReset'].map(n=>rawMethod(p,n)).join(',')+'}))');
run('Object.assign(layers.h,({'+['costMult11','costExp11'].map(n=>rawMethod(h,n)).join(',')+'}))');
run('layers.p.upgrades={11:({layer:"p",'+p11cost+'})}');
ctx.ROW_LAYERS={0:{p:true},side:{}};
ctx.hasUpgrade=(layer,id)=>!!ctx.player?.[layer]?.unlocked&&ctx.player[layer].upgrades?.includes(id);
ctx.hasAchievement=()=>false;ctx.hasMilestone=()=>false;ctx.inChallenge=()=>false;
ctx.updateMilestones=()=>{};ctx.updateAchievements=()=>{};ctx.completeChallenge=()=>{};ctx.updateTemp=()=>{};
const cases=[
 {name:'first0_buy0',firstAt:0,buyDelay:0},
 {name:'first0_buy2',firstAt:0,buyDelay:2},
 {name:'first0_buy5',firstAt:0,buyDelay:5},
 {name:'first0_no_buy',firstAt:0,buyDelay:null},
 {name:'first5_buy0',firstAt:5,buyDelay:0}
],dt=Number(process.argv.find(x=>x.startsWith('--dt='))?.slice(5)??'.5'),horizon=25,rows=[];
assert.ok([.05,.1,.5].includes(dt),'only audited timing grids .05/.1/.5 allowed');
for(const setting of cases){
 ctx.player={points:run('getStartPoints()'),p:ctx.layers.p.startData(),
  h:{unlocked:false,activeChallenge:null},b:{unlocked:false},g:{unlocked:false},
  t:{unlocked:false},e:{unlocked:false},s:{unlocked:false},q:{unlocked:false},
  ma:{current:'',mastered:[]},i:{buyables:{12:run('new Decimal(0)')}}};
 Object.assign(ctx.player.p,{upgrades:[],milestones:[],challenges:{},activeChallenge:null});
 ctx.needCanvasUpdate=false;
 ctx.tmp={ma:{mastered:[]},h:{},p:{row:0,type:'normal',requires:run('new Decimal(10)'),
  resetsNothing:false,upgrades:{11:{unlocked:true}}}};
 ctx.tmp.h.costMult11=ctx.layers.h.costMult11();
 ctx.tmp.h.costExp11=ctx.layers.h.costExp11();
 ctx.tmp.p.upgrades[11].cost=ctx.layers.p.upgrades[11].cost();
 assert.equal(ctx.tmp.p.upgrades[11].cost.toString(),'1','source first p11 cost changed');
 assert.equal(ctx.tmp.h.costMult11.toString(),'1');
 assert.equal(ctx.tmp.h.costExp11.toString(),'1');
 let first=null,purchased=null,second=null;
 const events=[],checkpoints=[];
 function refresh(){
  ctx.tmp.p.baseAmount=ctx.layers.p.baseAmount();
  ctx.tmp.p.exponent=ctx.layers.p.exponent();
  ctx.tmp.p.gainMult=ctx.layers.p.gainMult();
  ctx.tmp.p.gainExp=ctx.layers.p.gainExp();
  ctx.tmp.p.resetGain=run('getResetGain("p")');
 }
 function step(t){
  refresh();
  if(first===null&&t>=setting.firstAt){
   assert.ok(run('canReset("p")'),'starting Points not resettable');
   run('doReset("p")');first=t;
   events.push({at:t,action:'firstPrestige',prestigePoints:ctx.player.p.points.toString()});
   refresh();
  }
  if(first!==null&&purchased===null&&setting.buyDelay!==null&&t>=first+setting.buyDelay){
   const before=ctx.player.p.points.toString();
   run('buyUpg("p",11)');
   assert.ok(ctx.player.p.upgrades.includes(11),'source p11 purchase failed');
   purchased=t;
   events.push({at:t,action:'buyP11',pBefore:before,pAfter:ctx.player.p.points.toString()});
  }
  if(first!==null&&second===null&&t>first&&run('canReset("p")')){
   refresh();run('doReset("p")');second=t;
   events.push({at:t,action:'secondPrestige',prestigePoints:ctx.player.p.points.toString()});
  }
  if(t===0||t%2===0||t===horizon){
   checkpoints.push({at:t,points:ctx.player.points.toString(),
    p:ctx.player.p.points.toString(),p11:ctx.player.p.upgrades.includes(11),
    pointsPerSecond:run('getPointGen().toString()')});
  }
 }
 step(0);
 for(let tick=1;tick<=horizon/dt;tick++){
  const rate=run('getPointGen()');
  ctx.player.points=ctx.player.points.add(rate.mul(dt));
  step(tick*dt);
 }
 if(setting.buyDelay===null){
  assert.equal(second,null);
  assert.equal(ctx.player.points.toString(),'0');
  assert.equal(run('getPointGen().toString()'),'0');
 }else{
  if(dt===.5)assert.equal(second,setting.firstAt+setting.buyDelay+10);
  assert.equal(ctx.player.p.upgrades.includes(11),true);
  assert.ok(ctx.player.p.points.eq(1));
 }
 rows.push({policy:setting,first_prestige_seconds:first,p11_buy_seconds:purchased,
  second_prestige_seconds:second,events,checkpoints,
  final:{points:ctx.player.points.toString(),p:ctx.player.p.points.toString(),
   p11:ctx.player.p.upgrades.includes(11),pointsPerSecond:run('getPointGen().toString()')}});
}
if(dt===.5)assert.deepEqual(rows.map(x=>x.second_prestige_seconds),[10,12,15,null,15]);
const out={game_id:'tpt',version_id:require('./inventory.json').version_id,
 source_sha256:Object.fromEntries(Object.entries(files).map(([k,f])=>[k,f.expected.sha256])),
 scope:'source-native initial 10 Points -> p first Prestige -> p11 original buyUpg -> source getPointGen -> second Prestige; 0.5s experimental scheduler',
 start_state_provenance:'source modInfo.initialStartPoints, restricted source p startData and controlled empty early bonuses',
 source_functions:['getStartPoints','getResetGain','canReset','doReset','rowReset',
  'buyUpg','canAffordUpgrade','canAffordPurchase','canGenPoints','getPointGen',
  'p11.cost','h.costMult11','h.costExp11','p.startData'],
 mocks:['hasUpgrade membership/unlocked simplified','hasMilestone/hasAchievement/inChallenge false',
  'updateMilestones/updateAchievements/completeChallenge/updateTemp no effects',
  'other layers ununlocked and no side row','time scheduler fixed .5s and artificial purchase delay'],
 first_p11_cost:'1',original_start_points:'10',model_level:'M2',normal_browser_crosscheck:false,
 horizon_seconds:horizon,dt_seconds:dt,policies:rows};
if(process.argv.includes('--check')){
 assert.equal(dt,.5,'frozen baseline check only accepts the original 0.5s clock');
 assert.deepEqual(out,require('./first-p11-two-prestige-samples.json'),'source cycle behavior changed');
 console.log(JSON.stringify({policies:rows.length,firstStart:'10',p11Cost:'1',
  secondPrestigeTimes:rows.map(x=>x.second_prestige_seconds)}));
}else console.log(JSON.stringify(out));
