'use strict';
// Independent Chromium DOM reference. No VM harness, no player writes or formula substitution.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { chromium } = require('playwright');
const root = process.argv[2];
const url = process.argv[3];
assert.ok(root && url, 'usage: node browser-reference.cjs SOURCE_DIR LOCAL_URL');
const evidence = require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='shark');
assert.equal(evidence.length,56);
for(const e of evidence){
 assert.equal(e.comparison_commit,'7c4003568bc62e070cb35e612674efce9ee2ef90');
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex'),e.sha256,e.repository_path);
}
const fixture=require('./first-s2-reserve-320s-10hz-samples.json').policies.find(p=>p.policy==='s1-stop120-s2once');
async function run(browser,hz,policy='s1-stop120-s2once'){
 const page=await browser.newPage();
 const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  // Freeze Date.now; let original bootstrap run, capture only its game interval.
  // Other timers and DOM initialization remain original. Drive the captured callback
  // at explicit integer-ms timestamps, not wall time or modified calc().
  const realInterval=window.setInterval.bind(window);
  let now=Date.now();
  Date.now=()=>now;
  window.__mineClock={advance(ms){now+=ms},callback:null,period:null};
  window.setInterval=(fn,ms,...args)=>{
   if(typeof fn==='function' && fn.name==='loop'){
    window.__mineClock.callback=()=>fn(...args);
    window.__mineClock.period=ms;
    return 2147483647;
   }
   return realInterval(fn,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock.callback!==null && document.getElementById('app').style.display!=='none');
  const result=await page.evaluate(({hz,policy})=>{
   const clock=window.__mineClock;
   const check=(v,msg)=>{if(!v)throw Error(msg)};
   const snap=t=>({seconds:t,fish:player.fish.toString(),totalFish:player.total_fish.toString(),sharkLevel:player.shark_level.toString(),s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),s3:player.shark_upg.s3.toString(),fishRate:tmp.currency_gain.fish.toString(),prestigeReady:RESETS.prestige.require});
   check(clock.period===1000/30,'original interval not 30FPS');
   check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.shark_level.eq(0)&&player.prestige.times===0,'not fresh initial state');
   check(!offline.active,'offline unexpectedly active');
   const initial=snap(0), checkpoints=[], events=[], actions={level:0,s1:0,s2:0,s3:0};
   const click=(id,get,action)=>{
    const btn=document.getElementById(id);
    check(btn && btn.getClientRects().length>0,'unavailable DOM button '+id);
    const before=get().toNumber();
    btn.click();
    check(get().eq(before+1),'purchase did not increment '+id);
    actions[action]++;
   };
   let previousMs=0, firstS2=null, firstLevel5=null;
   for(let i=1;i<=320*hz;i++){
    const ms=Math.round(i*1000/hz);
    clock.advance(ms-previousMs);
    previousMs=ms;
    clock.callback();
    // Same 10Hz action budget for both tick rates. 30Hz simulation is
    // integer Date.now deltas (33/34ms), not exact floating 1/30.
    if(i%(hz/10)===0){
     const t=ms/1000;
     let changed=false;
     if(player.fish.gte(SHARK.cost())){click('shark-button',()=>player.shark_level,'level');changed=true;}
     for(const id of ['s1','s2']){
      if((id==='s1'?policy!=='no-s1'&&(policy==='s1-forever'||t<=(policy==='s1-stop240-s2once'?240:120)):policy!=='s1-forever'&&player.shark_upg.s2.eq(0)) && canAffordSharkUpgrade(id)){
       // The DOM reflects the pre-calc tick. If a purchase changes visibility,
       // wait until next action rather than force hidden UI.
       const btn=document.getElementById('su-'+id+'-cost');
       if(btn && btn.getClientRects().length>0){
        click('su-'+id+'-cost',()=>player.shark_upg[id],id);changed=true;
       }
      }
     }
     if(firstS2===null&&player.shark_upg.s2.gt(0))firstS2=t;
     if(firstLevel5===null&&player.shark_level.gte(5))firstLevel5=t;
     if(changed)events.push(snap(t));
     if(ms===100||ms%10000===0)checkpoints.push(snap(t));
    }
    check(player.feature===0&&player.prestige.times===0&&!offline.active,'outside scope');
   }
   return {policy,hz,actionHz:10,initial,checkpoints,events,actions,firstS2,firstLevel5,final:snap(320)};
  },{hz,policy});
  assert.deepEqual(errors,[],'browser errors');
  assert.equal(result.checkpoints.length,33);
  assert.equal(result.final.seconds,320);
  return result;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const reference=await run(browser,10), nativeCadence=await run(browser,30), noS1=await run(browser,10,'no-s1'), s1Forever=await run(browser,10,'s1-forever'), stop240=await run(browser,10,'s1-stop240-s2once');
  const mismatches=[];
  let maxRelativeFish=0,maxRelativeTotal=0,maxRelativeRate=0;
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  assert.equal(fixture.checkpoints.length,reference.checkpoints.length);
  for(let i=0;i<fixture.checkpoints.length;i++){
   const a=reference.checkpoints[i],b=fixture.checkpoints[i];
   assert.equal(a.seconds,b.seconds);
   for(const k of ['sharkLevel','s1','s2','prestigeReady'])if(a[k]!==b[k])mismatches.push({seconds:a.seconds,field:k,browser:a[k],vm:b[k]});
   maxRelativeFish=Math.max(maxRelativeFish,rel(a.fish,b.fish));
   maxRelativeTotal=Math.max(maxRelativeTotal,rel(a.totalFish,b.totalFish));
   maxRelativeRate=Math.max(maxRelativeRate,rel(a.fishRate,b.fishRate));
  }
  const comparison={mismatches,maxRelativeFish,maxRelativeTotal,maxRelativeRate,withinExistingTolerance:mismatches.length===0&&Math.max(maxRelativeFish,maxRelativeTotal,maxRelativeRate)<=1e-8};
  const result={game_id:'shark',version_id:'7c4003568bc62e070cb35e612674efce9ee2ef90',browserVersion:browser.version(),scope:'fresh official HTML and original loop, synthetic integer-ms clock and DOM click policy, 320s prefix',model_level:'M2',automatic_balance_ready:false,normal_play_verified:false,reference,nativeCadence,noS1,s1Forever,stop240,comparison};
  fs.writeFileSync('shark-browser-reference-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('SHARK_BROWSER_REFERENCE_SUMMARY='+JSON.stringify({comparison,reference:{firstS2:reference.firstS2,firstLevel5:reference.firstLevel5,final:reference.final,actions:reference.actions},nativeCadence:{firstS2:nativeCadence.firstS2,firstLevel5:nativeCadence.firstLevel5,final:nativeCadence.final,actions:nativeCadence.actions},noS1:{firstS2:noS1.firstS2,firstLevel5:noS1.firstLevel5,final:noS1.final,actions:noS1.actions},s1Forever:{firstS2:s1Forever.firstS2,firstLevel5:s1Forever.firstLevel5,final:s1Forever.final,actions:s1Forever.actions},stop240:{firstS2:stop240.firstS2,firstLevel5:stop240.firstLevel5,final:stop240.final,actions:stop240.actions}}));
  assert.equal(comparison.withinExistingTolerance,true,'independent browser differs from pinned 10Hz source-VM fixture');
  assert.equal(reference.firstS2,188.2);
  assert.equal(nativeCadence.firstS2,188.2);
  assert.deepEqual(reference.actions,nativeCadence.actions,'30Hz action budget diverged');
  for(const key of ['sharkLevel','s1','s2','s3','prestigeReady']) assert.equal(reference.final[key],nativeCadence.final[key],key+' differs by cadence');
  for(const key of ['fish','totalFish','fishRate']) assert.ok(rel(nativeCadence.final[key],reference.final[key])<=1e-8,key+' cadence mismatch');
  assert.equal(noS1.actions.s1,0,'baseline unexpectedly buys s1');
  assert.equal(noS1.checkpoints.length,33);
  assert.deepEqual(noS1.initial,reference.initial,'policies must start from the same game initialization');
  const frozen=require('./browser-s2-policy-summary.json');
  for(const [id,now,previous] of [['invest_s1',reference,frozen.policies.invest_s1],['no_s1',noS1,frozen.policies.no_s1],['cadence',nativeCadence,frozen.cadence]]){
    for(const key of ['firstS2','firstLevel5'])assert.equal(now[key],previous[key],id+' '+key);
    assert.deepEqual(now.actions,previous.actions,id+' actions');
    for(const key of ['sharkLevel','s1','s2','s3','prestigeReady'])assert.equal(now.final[key],previous.final[key],id+' '+key);
    for(const key of ['fish','totalFish','fishRate'])assert.ok(rel(now.final[key],previous.final[key])<=1e-8,id+' '+key+' native source drift');
  }
  const allVM=require('./first-s2-reserve-320s-10hz-samples.json').policies;
  const supplementary=[];
  for(const observed of [s1Forever,stop240]){
    const expected=allVM.find(p=>p.policy===observed.policy);
    assert.ok(expected,'source VM policy missing '+observed.policy);
    assert.equal(expected.checkpoints.length,observed.checkpoints.length);
    let maxFishRelative=0,maxTotalRelative=0,maxRateRelative=0;
    for(let i=0;i<expected.checkpoints.length;i++){
      const a=observed.checkpoints[i],b=expected.checkpoints[i];
      assert.equal(a.seconds,b.seconds,observed.policy+' timestamp');
      for(const k of ['sharkLevel','s1','s2','prestigeReady'])assert.equal(a[k],b[k],observed.policy+' '+k+' t'+a.seconds);
      maxFishRelative=Math.max(maxFishRelative,rel(a.fish,b.fish));
      maxTotalRelative=Math.max(maxTotalRelative,rel(a.totalFish,b.totalFish));
      maxRateRelative=Math.max(maxRateRelative,rel(a.fishRate,b.fishRate));
    }
    assert.ok(Math.max(maxFishRelative,maxTotalRelative,maxRateRelative)<=1e-8,observed.policy+' VM crosscheck above tolerance');
    const vmActions=expected.actions;
    assert.equal(observed.actions.level,vmActions.levelBuys);
    assert.equal(observed.actions.s1,vmActions.s1Buys);
    assert.equal(observed.actions.s2,vmActions.s2Buys);
    supplementary.push({policy:observed.policy,maxFishRelative,maxTotalRelative,maxRateRelative,firstS2:observed.firstS2,final:observed.final,actions:observed.actions});
  }
  console.log('SHARK_BROWSER_SUPPLEMENTARY_VM_CROSSCHECK='+JSON.stringify(supplementary));
  assert.equal(noS1.firstS2,null,'baseline must remain explicitly censored by 320s');
  assert.ok(reference.firstS2!==null && reference.firstS2<=320,'investment target not observed');
  console.log('SHARK_BROWSER_INDEPENDENT_REFERENCE_OK');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
