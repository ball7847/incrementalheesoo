'use strict';
// Fresh-start official Chromium extended attempt to first source Prestige gate.
// Unobserved at the horizon remains null/censored; never invent an event.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage node first-prestige-browser.cjs ORIGINAL_DIR URL');
const evidence=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='shark');
assert.equal(evidence.length,56);
for(const e of evidence){
 assert.equal(e.comparison_commit,'7c4003568bc62e070cb35e612674efce9ee2ef90');
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex'),e.sha256);
}
async function run(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const interval=window.setInterval.bind(window);
  let now=Date.now();
  Date.now=()=>now;
  window.__mineClock={period:null,callback:null,advance(n){now+=n}};
  window.setInterval=(fn,ms,...args)=>{
   if(typeof fn==='function'&&fn.name==='loop'){
    window.__mineClock.period=ms;
    window.__mineClock.callback=()=>fn(...args);
    return 2147483647;
   }
   return interval(fn,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock.callback!==null&&document.getElementById('app').style.display!=='none');
  const data=await page.evaluate(({policy})=>{
   const clock=window.__mineClock;
   const check=(v,m)=>{if(!v)throw Error(m)};
   check(clock.period===1000/30,'source FPS not 30');
   check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.shark_level.eq(0)&&player.prestige.times===0,'not fresh start');
   check(!offline.active,'unexpected offline mode');
   const snap=t=>({seconds:t,fish:player.fish.toString(),totalFish:player.total_fish.toString(),fishRate:tmp.currency_gain.fish.toString(),sharkLevel:player.shark_level.toString(),s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),s3:player.shark_upg.s3.toString(),prestigeReady:RESETS.prestige.require,feature:player.feature,prestigeTimes:player.prestige.times});
   const initial=snap(0),events=[],checkpoints=[],actions={level:0,s1:0,s2:0,s3:0};
   let firstS2=null,firstPrestigeReady=null,lastMs=0;
   const buy=(id,get,key)=>{
    const btn=document.getElementById(id);
    if(!btn||!btn.getClientRects().length)return false;
    const prior=get().toNumber();
    btn.click();
    check(get().eq(prior+1),'failed original DOM buy '+id);
    actions[key]++;
    return true;
   };
   const hz=10,horizon=3600;
   for(let i=1;i<=horizon*hz;i++){
    const ms=i*100;
    clock.advance(ms-lastMs);lastMs=ms;
    clock.callback();
    if(RESETS.prestige.require){
     firstPrestigeReady=ms/1000;
     events.push({type:'first-prestige-ready',...snap(firstPrestigeReady)});
     checkpoints.push(snap(firstPrestigeReady));
     break;
    }
    check(player.prestige.times===0,'unexpected reset without intended action');
    if(player.fish.gte(SHARK.cost()))buy('shark-button',()=>player.shark_level,'level');
    for(const id of ['s1','s2','s3']){
     if(id==='s1'&&policy==='save-s1-after120'&&ms>120000)continue;
     if(id==='s2'&&policy==='save-s1-after120'&&player.shark_upg.s2.gte(1))continue;
     if(id==='s3'&&policy==='save-s1-after120')continue;
     if(canAffordSharkUpgrade(id))buy('su-'+id+'-cost',()=>player.shark_upg[id],id);
    }
    if(firstS2===null&&player.shark_upg.s2.gt(0)){
     firstS2=ms/1000;
     events.push({type:'first-s2',...snap(firstS2)});
    }
    if(ms%60000===0)checkpoints.push(snap(ms/1000));
    if(i%100===0){
     check(!offline.active,'offline became active');
     check(player.fish.gte(0)&&player.total_fish.gte(0),'negative source currency');
    }
   }
   const observationSeconds=firstPrestigeReady===null?horizon:firstPrestigeReady;
   return {policy,hz,actionHz:10,horizonSeconds:horizon,initial,actions,events,checkpoints,firstS2,firstPrestigeReady,prestigeGoalMissingReason:firstPrestigeReady===null?'not_observed_within_3600_game_seconds':null,final:snap(observationSeconds),observationSeconds};
  },{policy});
  assert.deepEqual(errors,[],'browser Javascript error');
  assert.ok(data.checkpoints.length>=1);
  assert.equal(data.final.prestigeTimes,0);
  assert.equal(data.firstPrestigeReady===null,data.prestigeGoalMissingReason!==null);
  return data;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const id of ['save-s1-after120','reinvest-s1-s2-s3'])policies.push(await run(browser,id));
  assert.deepEqual(policies.map(x=>x.initial),[policies[0].initial,policies[0].initial]);
  const output={game_id:'shark',version_id:'7c4003568bc62e070cb35e612674efce9ee2ef90',scope:'fresh official HTML initial state; 3600 synthetic game seconds or original first Prestige eligibility',time_basis:'synthetic_game_seconds',model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,policies};
  const frozen=require('./first-prestige-browser-3600s-summary.json');
  assert.equal(frozen.version_id,output.version_id);
  assert.equal(frozen.horizon_seconds,3600);
  assert.equal(frozen.prestige_requirement_total_fish,'1e36');
  assert.equal(frozen.policies.length,policies.length);
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(let i=0;i<policies.length;i++){
   const actual=policies[i],expected=frozen.policies[i];
   assert.equal(actual.policy,expected.policy);
   for(const k of ['firstS2','firstPrestigeReady','prestigeGoalMissingReason','observationSeconds'])assert.equal(actual[k],expected[k],actual.policy+' '+k);
   assert.deepEqual(actual.actions,expected.actions,actual.policy+' purchased actions');
   for(const k of ['sharkLevel','s1','s2','s3','prestigeReady','feature','prestigeTimes'])assert.equal(actual.final[k],expected.final[k],actual.policy+' '+k);
   for(const k of ['fish','totalFish','fishRate'])assert.ok(rel(actual.final[k],expected.final[k])<=1e-8,actual.policy+' '+k+' source trajectory drift');
   assert.equal(actual.final.prestigeReady,false);
   assert.equal(actual.firstPrestigeReady,null);
  }
  console.log('SHARK_FIRST_PRESTIGE_3600S_SOURCE_REFERENCE_OK');
  fs.writeFileSync('shark-first-prestige-browser-result.json',JSON.stringify(output,null,2)+'\n');
  console.log('SHARK_FIRST_PRESTIGE_BROWSER_SUMMARY='+JSON.stringify(policies.map(({policy,actions,firstS2,firstPrestigeReady,prestigeGoalMissingReason,final,observationSeconds})=>({policy,actions,firstS2,firstPrestigeReady,prestigeGoalMissingReason,final,observationSeconds}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
