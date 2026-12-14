'use strict';
// Original TPT save() -> localStorage -> actual reload -> load()/fixSave()
// within the independently source-verified first to second Prestige UI segment.
// Offline production is disabled via the game's own toggleOpt() so the
// comparison isolates persistence rather than unverified offline progression.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node tpt-save-resume-browser.cjs ORIGINAL_DIR URL');
const sourceSHA='cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='tpt');
const sourceMismatches=[];
assert.equal(manifest.length,14);
for(const e of manifest){
 assert.equal(e.comparison_commit,sourceSHA);
 const calculated=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex');
 if(calculated!==e.sha256)sourceMismatches.push({path:e.repository_path,source_sha256:calculated,deployed_sha256:e.sha256});
}
assert.deepEqual(sourceMismatches.map(x=>x.path),['index.html']);
const prior=require('./tpt-native-ui-two-prestige-summary.json');
assert.equal(prior.policies.find(x=>x.policy==='buy-now').readyAt,10.05);
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const context=await browser.newContext();
 const page=await context.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.route('https://cdn.jsdelivr.net/npm/vue@2.6.12',route=>route.fulfill({status:200,contentType:'application/javascript',path:require.resolve('vue/dist/vue.min.js')}));
 await page.addInitScript(()=>{
  const real=window.setInterval.bind(window);
  let now=Date.now();Date.now=()=>now;
  window.__mineClock={period:null,callback:null,advance(ms){now+=ms}};
  window.setInterval=(fn,ms,...args)=>{
   if(ms===50&&typeof fn==='function'&&String(fn).includes('gameLoop(diff)')){
    window.__mineClock.period=ms;
    window.__mineClock.callback=()=>fn(...args);
    return 2147483647;
   }
   return real(fn,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock?.callback!==null&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp!==null);
  const before=await page.evaluate(async()=>{
   const check=(ok,msg)=>{if(!ok)throw Error(msg)};
   const vt=()=>new Promise(done=>Vue.nextTick(done));
   check(window.__mineClock.period===50,'native clock not captured');
   check(player.points.eq(10)&&player.p.points.eq(0)&&player.p.upgrades.length===0,'not original fresh player');
   const p=document.getElementById('p');
   check(p&&p.getClientRects().length>0,'P layer tree DOM absent');
   p.click();await vt();
   check(player.tab==='p','P layer not opened');
   const prestige=[...document.querySelectorAll('button.p.reset')].find(x=>x.getClientRects().length>0);
   check(prestige&&!prestige.classList.contains('locked'),'initial Prestige button absent');
   prestige.click();await vt();
   check(player.points.eq(0)&&player.p.points.eq(1),'native first Prestige not paid');
   const upgrade=[...document.querySelectorAll('button.p.upg')].find(x=>x.textContent.includes('Begin')&&x.getClientRects().length>0);
   check(upgrade&&!upgrade.classList.contains('locked'),'native p11 UI absent');
   upgrade.click();await vt();
   check(hasUpgrade('p',11)&&player.p.points.eq(0),'p11 native UI purchase not made');
   check(player.offlineProd===true,'unexpected default offline setting');
   toggleOpt('offlineProd');
   check(player.offlineProd===false,'native source toggleOpt failed');
   for(let i=0;i<100;i++){window.__mineClock.advance(50);window.__mineClock.callback()}
   check(player.points.gt(0)&&player.points.lt(10),'not at source mid-segment');
   const snap={points:player.points.toString(),p:player.p.points.toString(),p11:hasUpgrade('p',11),canReset:canReset('p'),rate:getPointGen().toString(),
    offlineProd:player.offlineProd,saveName:allSaves.set};
   save();
   check(localStorage.getItem(modInfo.id)!==null,'native localStorage save absent');
   return snap;
  });
  await page.reload({waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock?.callback!==null&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp!==null);
  const after=await page.evaluate(async()=>{
   const check=(ok,msg)=>{if(!ok)throw Error(msg)};
   const vt=()=>new Promise(done=>Vue.nextTick(done));
   const restored={points:player.points.toString(),p:player.p.points.toString(),p11:hasUpgrade('p',11),canReset:canReset('p'),rate:getPointGen().toString(),
    offlineProd:player.offlineProd,saveName:allSaves.set};
   check(player.offlineProd===false,'source reload offline flag changed');
   check(player.points.gt(0)&&player.points.lt(10),'original reload invalid state');
   let ready=null,reset=null,purchasedAfterReload=false,at10BeforeGate=null;
   for(let i=1;i<=200;i++){
    window.__mineClock.advance(50);
    window.__mineClock.callback();
    const relative=i*0.05;
    if(i===100)at10BeforeGate={points:player.points.toString(),canReset:canReset('p')};
    if(canReset('p')&&ready===null){
     ready=Number((5+relative).toFixed(2));
     await vt();
     const btn=[...document.querySelectorAll('button.p.reset')].find(x=>x.getClientRects().length>0);
     check(btn&&!btn.classList.contains('locked'),'source Vue restored reset button not available');
     btn.click();await vt();
     check(player.points.eq(0)&&player.p.points.eq(1),'restored source Prestige UI did not pay P');
     check(hasUpgrade('p',11),'native p11 not preserved across reset');
     reset=ready;break;
    }
   }
   return {restored,ready,reset,at10BeforeGate,final:{points:player.points.toString(),p:player.p.points.toString(),p11:hasUpgrade('p',11),offlineProd:player.offlineProd}};
  });
  assert.deepEqual(errors,[],'source page exception');
  for(const key of ['points','p','p11','canReset','rate','offlineProd','saveName'])assert.equal(after.restored[key],before[key],'native save reload drift '+key);
  assert.equal(after.ready,10.05,'native save/reload moved second Prestige event');
  assert.equal(after.reset,10.05,'source Vue second reset not clicked');
  assert.equal(after.at10BeforeGate.canReset,false,'native cached 50ms boundary mismatch');
  assert.ok(Number(after.at10BeforeGate.points)>=10,'restored source point flow insufficient at 10s');
  assert.equal(after.final.points,'0');
  assert.equal(after.final.p,'1');
  assert.equal(after.final.p11,true);
  const result={game_id:'tpt',version_id:'1.3.1',source_commit:sourceSHA,source_file_count:14,matching_deployed_files:13,
   source_exception:sourceMismatches,scope:'official fresh Vue UI first P and p11 at t0, native save+localStorage reload at t5, second P Vue UI at t10.05',
   time_basis:'synthetic 50ms game time; native original offlineProd disabled before save via toggleOpt',
   saved_at_seconds:5,after_save_restore:after.restored,immediately_before_save:before,
   second_prestige_ready_seconds:after.ready,second_prestige_ui_reset_seconds:after.reset,
   cached_10s_gate:after.at10BeforeGate,final:after.final,
   human_play_verified:false,offline_simulation_verified:false,automatic_balance_ready:false,
   model_level:'M3-save-restore-candidate'};
  const frozen=path.join(__dirname,'tpt-save-reload-two-prestige-summary.json');
  assert.ok(fs.existsSync(frozen),'mandatory original TPT save/reload reference missing');
  {
   const expected=JSON.parse(fs.readFileSync(frozen,'utf8'));
   assert.equal(result.source_commit,expected.source_commit);
   assert.equal(result.saved_at_seconds,expected.saved_at_seconds);
   assert.equal(result.second_prestige_ready_seconds,expected.second_prestige_ready_seconds);
   assert.equal(result.second_prestige_ui_reset_seconds,expected.second_prestige_ui_reset_seconds);
   assert.deepEqual(result.immediately_before_save,expected.immediately_before_save);
   assert.deepEqual(result.after_save_restore,expected.after_save_restore);
   assert.deepEqual(result.final,expected.final);
  }
  fs.writeFileSync('tpt-save-reload-two-prestige-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('TPT_NATIVE_SAVE_RELOAD='+JSON.stringify(result));
 }finally{await page.close();await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
