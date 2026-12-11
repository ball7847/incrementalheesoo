'use strict';
// Original TPT HTML in Chromium; 14 pinned source hashes; doReset/buyUpg are
// original game functions, not stubs or a VM engine.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node first-p11-browser.cjs SOURCE_DIR URL');
const sha='cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='tpt');
assert.equal(manifest.length,14);
const mismatches=[];
for(const e of manifest){
 assert.equal(e.comparison_commit,sha);
 const actual=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex');
 if(actual!==e.sha256)mismatches.push({path:e.repository_path,live_sha256:e.sha256,github_pinned_sha256:actual});
}
assert.deepEqual(mismatches.map(x=>x.path),['index.html'],'only documented source/deployment index.html difference is permitted');
console.log('TPT_PINNED_INDEX_DIFFERENCE='+JSON.stringify(mismatches));
async function attempt(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.route('https://cdn.jsdelivr.net/npm/vue@2.6.12',route=>route.fulfill({
  status:200,contentType:'application/javascript',path:require.resolve('vue/dist/vue.min.js')
 }));
 await page.addInitScript(()=>{
  const original=window.setInterval.bind(window);
  let now=Date.now();
  Date.now=()=>now;
  window.__mineClock={period:null,callback:null,advance(ms){now+=ms}};
  window.setInterval=(fn,ms,...args)=>{
   if(ms===50 && typeof fn==='function' && String(fn).includes('gameLoop(diff)')){
    window.__mineClock.period=ms;
    window.__mineClock.callback=()=>fn(...args);
    return 2147483647;
   }
   return original(fn,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock?.callback!==null&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp!==null,{timeout:25000});
  const result=await page.evaluate(policy=>{
   const check=(v,m)=>{if(!v)throw Error(m)};
   check(window.__mineClock.period===50,'original 50ms loop not intercepted');
   check(player.points.eq(10),'original fresh start not 10 Points');
   check(player.p.points.eq(0),'original fresh start has prestige');
   check(player.p.upgrades.length===0,'original fresh start has upgrade');
   const snap=t=>({seconds:t,points:player.points.toString(),p:player.p.points.toString(),p11:hasUpgrade('p',11),rate:getPointGen().toString(),canReset:canReset('p')});
   const initial=snap(0);
   check(canReset('p'),'original first reset unavailable at fresh 10 Points');
   doReset('p');
   check(player.p.points.eq(1)&&player.points.eq(0),'original doReset did not pay P');
   const firstPrestige=snap(0);
   const checkpoints=[],events=[{type:'first-prestige',...firstPrestige}];
   let purchasedAt=null,secondPrestigeAvailableAt=null;
   if(policy.buyAt===0){
    check(canAffordUpgrade('p',11),'p11 not affordable');
    buyUpg('p',11);
    check(hasUpgrade('p',11),'p11 native purchase failed');
    purchasedAt=0;events.push({type:'p11-purchase',...snap(0)});
   }
   const horizon=25,dt=0.05;
   for(let i=1;i<=horizon/dt;i++){
    const millis=i*50;
    window.__mineClock.advance(50);
    window.__mineClock.callback();
    const seconds=millis/1000;
    if(purchasedAt===null&&policy.buyAt!==null&&seconds>=policy.buyAt){
     if(canAffordUpgrade('p',11)){buyUpg('p',11);check(hasUpgrade('p',11),'native delayed p11 failed');purchasedAt=seconds;events.push({type:'p11-purchase',...snap(seconds)});}
    }
    if(secondPrestigeAvailableAt===null&&canReset('p')){secondPrestigeAvailableAt=seconds;events.push({type:'second-prestige-ready',...snap(seconds)});}
    if(i%20===0)checkpoints.push(snap(seconds));
   }
   return {policy:policy.id,dtSeconds:dt,initial,firstPrestige,purchasedAt,secondPrestigeAvailableAt,
     secondPrestigeMissingReason:secondPrestigeAvailableAt===null?'not_observed_within_25_game_seconds':null,
     checkpoints,events,final:snap(horizon)};
  },policy);
  assert.deepEqual(errors,[],'source browser page errors');
  assert.equal(result.checkpoints.length,25);
  assert.equal(result.firstPrestige.p,'1');
  assert.equal(result.firstPrestige.points,'0');
  console.log('TPT_CASE_OBSERVED='+JSON.stringify({policy:result.policy,purchasedAt:result.purchasedAt,secondPrestigeAvailableAt:result.secondPrestigeAvailableAt,final:result.final}));
  assert.equal(result.policy==='no-p11'&&result.purchasedAt!==null,false,'no-p11 policy bought an upgrade');
  return result;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const cases=[{id:'first0-buy0',buyAt:0},{id:'first0-buy2',buyAt:2},{id:'first0-no-p11',buyAt:null}];
  const results=[];
  for(const p of cases)results.push(await attempt(browser,p));
  assert.equal(new Set(results.map(x=>JSON.stringify(x.initial))).size,1,'different initial states');
  const output={game_id:'tpt',version_id:'1.3.1',source_commit:sha,source_files_sha_checked:manifest.length,
   time_basis:'synthetic 50ms source game loop in Chromium',actions:'original doReset and buyUpg calls; not UI clicks',
   horizonSeconds:25,model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,results};
  const fixture=require('./first-p11-browser-summary.json');
  assert.equal(fixture.source_commit,sha);
  assert.equal(fixture.source_matches_live,13);
  assert.equal(fixture.source_live_mismatch.length,1);
  assert.equal(fixture.source_live_mismatch[0].path,'index.html');
  assert.equal(fixture.source_live_mismatch[0].github_pinned_sha256,mismatches[0].github_pinned_sha256);
  assert.equal(fixture.policies.length,results.length);
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(let i=0;i<results.length;i++){
   const observed=results[i],expected=fixture.policies[i];
   assert.equal(observed.policy,expected.policy);
   assert.equal(observed.purchasedAt,expected.purchasedAt);
   assert.equal(observed.secondPrestigeAvailableAt,expected.secondPrestigeAvailableAt);
   for(const key of ['p11','canReset'])assert.equal(observed.final[key],expected.final[key]);
   for(const key of ['points','p','rate'])assert.ok(rel(observed.final[key],expected.final[key])<=1e-8,observed.policy+' '+key+' drift');
  }
  const pointAt=(item,seconds)=>item.checkpoints.find(x=>x.seconds===seconds);
  // A source-native scheduler/cached-temp boundary: current points have
  // crossed 10, while canReset still sees the prior temp.baseAmount.
  const rightAt10=pointAt(results[0],10);
  const rightAt12=pointAt(results[1],12);
  assert.ok(Number(rightAt10.points)>=10,'native p11 has not accrued 10 Points at second10');
  assert.equal(rightAt10.canReset,false,'cached requirement unexpectedly updated at 10s');
  assert.ok(Number(rightAt12.points)>=10,'deferred native p11 has not accrued 10 Points at second12');
  assert.equal(rightAt12.canReset,false,'cached requirement unexpectedly updated at 12s');
  assert.equal(results[0].secondPrestigeAvailableAt,10.05);
  assert.equal(results[1].secondPrestigeAvailableAt,12.05);
  assert.equal(results[2].secondPrestigeAvailableAt,null);
  console.log('TPT_FIRST_P11_SOURCE_BROWSER_REFERENCE_OK');
  fs.writeFileSync('tpt-first-p11-browser-result.json',JSON.stringify(output,null,2)+'\n');
  console.log('TPT_FIRST_P11_CHROMIUM='+JSON.stringify(results.map(x=>({policy:x.policy,purchasedAt:x.purchasedAt,secondPrestigeAvailableAt:x.secondPrestigeAvailableAt,final:x.final}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
