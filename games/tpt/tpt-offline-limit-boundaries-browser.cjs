'use strict';
// Fresh official TPT pinned source: native Vue buttons, save() to localStorage,
// reload, and browser clock-only simulated 2h absence. No player/save injection.
// Compare game's native offlineProd true vs toggleOpt('offlineProd') false.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node games/tpt/tpt-offline-7200s-browser.cjs SOURCE_ROOT URL');
const sha='cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='tpt');
assert.equal(manifest.length,14);
const mismatch=[];
for(const f of manifest){
 assert.equal(f.comparison_commit,sha);
 const actual=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f.repository_path))).digest('hex');
 if(actual!==f.sha256)mismatch.push({path:f.repository_path,original_sha256:actual,deployed_sha256:f.sha256});
}
assert.deepEqual(mismatch.map(x=>x.path),['index.html'],'unexpected TPT source/deployed drift');
async function run(browser,policy,elapsed){
 const context=await browser.newContext(),page=await context.newPage(),errors=[];
 page.on('pageerror',x=>errors.push(String(x)));
 await page.route('https://cdn.jsdelivr.net/npm/vue@2.6.12',route=>route.fulfill({status:200,contentType:'application/javascript',path:require.resolve('vue/dist/vue.min.js')}));
 await page.addInitScript(({elapsed})=>{
  const orig=window.setInterval.bind(window);
  // This clock is independent of the game's localStorage save. A browser-only
  // sessionStorage marker permits deterministic elapsed wall time at reload.
  let now=Date.now();
  try{
   const saveMarker=sessionStorage.getItem('__tpt_harness_saved_clock');
   if(saveMarker!==null)now=Number(saveMarker)+elapsed*1000;
  }catch{}
  Date.now=()=>now;
  window.__tptSourceClock={period:null,callback:null,advance(ms){now+=ms}};
  window.setInterval=(fn,ms,...args)=>{
   if(ms===50&&typeof fn==='function'&&String(fn).includes('gameLoop(diff)')){
    window.__tptSourceClock.period=ms;
    window.__tptSourceClock.callback=()=>fn(...args);
    return 2147483647;
   }
   return orig(fn,ms,...args);
  };
 },{elapsed});
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__tptSourceClock?.callback&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp!==null,{timeout:30000});
  const before=await page.evaluate(async policy=>{
   const check=(x,msg)=>{if(!x)throw Error(msg)};
   const vt=()=>new Promise(done=>Vue.nextTick(done));
   check(player.points.eq(10)&&player.p.points.eq(0)&&player.p.upgrades.length===0,'not fresh source TPT state');
   check(window.__tptSourceClock.period===50,'source clock source period changed');
   const tree=document.getElementById('p');
   check(tree&&tree.getClientRects().length>0,'native P layer not visible');
   tree.click();await vt();
   const reset=[...document.querySelectorAll('button.p.reset')].find(x=>x.getClientRects().length>0);
   check(reset&&!reset.classList.contains('locked'),'source first Prestige reset button missing');
   reset.click();await vt();
   const p11=[...document.querySelectorAll('button.p.upg')].find(x=>x.getClientRects().length>0&&x.textContent.includes('Begin'));
   check(p11&&!p11.classList.contains('locked'),'source native p11 missing');
   p11.click();await vt();
   check(hasUpgrade('p',11),'source native p11 click did not buy');
   check(player.offlineProd===true,'default offlineProd flag changed');
   if(policy==='offline-disabled'){toggleOpt('offlineProd');check(player.offlineProd===false,'native offline toggle failed')}
   for(let i=0;i<100;i++){
    window.__tptSourceClock.advance(50);
    window.__tptSourceClock.callback();
   }
   check(player.points.gt(0)&&player.points.lt(10),'p11 native pre-save point state invalid');
   const state={points:player.points.toString(),p:player.p.points.toString(),
    p11:hasUpgrade('p',11),rate:getPointGen().toString(),offlineProd:player.offlineProd,
    saveName:allSaves.set,originalOfflineLimitHours:modInfo.offlineLimit};
   save();
   check(localStorage.getItem(modInfo.id)!==null,'native original save() failed');
   sessionStorage.setItem('__tpt_harness_saved_clock',String(Date.now()));
   return state;
  },policy);
  await page.reload({waitUntil:'load'});
  await page.waitForFunction(()=>window.__tptSourceClock?.callback&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp!==null,{timeout:30000});
  const after=await page.evaluate(()=>{
   const check=(x,msg)=>{if(!x)throw Error(msg)};
   check(modInfo.offlineLimit===1,'original configured one-hour offline cap changed');
   const restored={points:player.points.toString(),p:player.p.points.toString(),
    p11:hasUpgrade('p',11),rate:getPointGen().toString(),offlineProd:player.offlineProd,
    saveName:allSaves.set,originalOfflineLimitHours:modInfo.offlineLimit,
    offTimeRemainSeconds:player.offTime===null||player.offTime===undefined?null:player.offTime.remain,
    canPrestige:canReset('p')};
   // Original scheduled 50ms callback includes offline production (or not).
   window.__tptSourceClock.advance(50);
   window.__tptSourceClock.callback();
   const afterOneLoop={points:player.points.toString(),p:player.p.points.toString(),
    p11:hasUpgrade('p',11),rate:getPointGen().toString(),offlineProd:player.offlineProd,
    offTimeRemainSeconds:player.offTime===null||player.offTime===undefined?null:player.offTime.remain,
    canPrestige:canReset('p')};
   return {restored,afterOneLoop};
  });
  assert.deepEqual(errors,[],'source original TPT Vue page exception');
  for(const key of ['points','p','p11','rate','offlineProd','saveName','originalOfflineLimitHours'])
   assert.equal(after.restored[key],before[key],'saved original P state drift '+policy+' '+key);
  return {policy,original_commit:sha,synthetic_offline_wall_seconds:elapsed,clock_input_method:'sessionStorage harness marker and Date.now override only, no game player or save injection',
   original_one_hour_limit_seconds:3600,initial_saved:before,...after};
 }finally{await page.close();await context.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const cases=[
   ['enabled-1800s','offline-enabled',1800],
   ['enabled-3600s','offline-enabled',3600],
   ['enabled-7200s','offline-enabled',7200],
   ['enabled-3600000s','offline-enabled',3600000],
   ['enabled-3600001s','offline-enabled',3600001],
   ['disabled-7200s','offline-disabled',7200],
  ],policies=[];
  for(const [name,flag,elapsed] of cases){
   const p=await run(browser,flag,elapsed);
   p.policy=name;policies.push(p);
  }
  const baseline=JSON.parse(fs.readFileSync(path.join(__dirname,'tpt-offline-7200s-summary.json'),'utf8'));
  assert.equal(baseline.original_commit,sha);
  for(const [name,orig] of [['enabled-7200s','offline-enabled'],['disabled-7200s','offline-disabled']]){
   const p=policies.find(x=>x.policy===name),ref=baseline.policies.find(x=>x.policy===orig);
   assert.ok(p&&ref);
   assert.deepEqual(p.initial_saved,ref.initial_saved);
   assert.deepEqual(p.restored,ref.restored);
   assert.deepEqual(p.afterOneLoop,ref.afterOneLoop);
  }
  for(const p of policies){
   const enabled=p.initial_saved.offlineProd;
   const elapsed=p.synthetic_offline_wall_seconds;
   assert.equal(p.restored.offTimeRemainSeconds,enabled?elapsed:null);
   const expected=enabled?Math.min(elapsed,3600000)*.9:null;
   assert.ok(!enabled||Math.abs(p.afterOneLoop.offTimeRemainSeconds-expected)<1e-5,'original cap unit threshold source changed '+p.policy);
   assert.equal(enabled,p.restored.offlineProd);
   assert.ok(Number(p.afterOneLoop.points)>0);
  }
  const output={game_id:'tpt',version_id:'1.3.1',original_commit:sha,source_sha256_files:14,deployed_matching_files:13,source_exceptions:mismatch,
   scope:'original source Vue native P/p11, actual localStorage save+page reload; multiple browser-only Date.now absences 1800..3600001 seconds',
   time_basis:'clock-only virtual absence followed by original 50ms gameLoop, not human elapsed time',
   model_level:'M2',automatic_balance_ready:false,normal_human_play_verified:false,policies};
  // Pin all six independent source-native localStorage save/reload controls.
  const frozen=JSON.parse(fs.readFileSync(path.join(__dirname,'tpt-offline-limit-boundaries-summary.json'),'utf8'));
  assert.equal(frozen.original_commit,sha);
  assert.equal(frozen.original_offline_limit_hours,1);
  assert.equal(frozen.observed_source_cap_seconds,3600000);
  assert.equal(frozen.policy_count,6);
  assert.equal(frozen.policies.length,6);
  for(const p of policies){
   const previous=frozen.policies.find(x=>x.policy===p.policy);
   assert.ok(previous,'missing original TPT boundary policy '+p.policy);
   assert.equal(p.synthetic_offline_wall_seconds,previous.synthetic_offline_wall_seconds);
   assert.deepEqual(p.initial_saved,previous.initial_saved);
   assert.deepEqual(p.restored,previous.restored);
   assert.deepEqual(p.afterOneLoop,previous.afterOneLoop);
  }
  fs.writeFileSync('tpt-native-offline-boundaries-result.json',JSON.stringify(output,null,2)+'\n');
  console.log('TPT_NATIVE_OFFLINE_BOUNDARIES='+JSON.stringify(policies));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
