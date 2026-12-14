'use strict';
// Re-execute only the frozen P/p11/P subset of the official TPT 1.3.1 Vue UI.
// Captures original source points/rates and reset state, not a surrogate result.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {chromium} = require('playwright');
const PIN = 'cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node tpt-original-ui-point-curve.cjs PINNED_ROOT URL');
const frozen=require('./tpt-native-ui-two-prestige-summary.json');
assert.equal(frozen.source_commit,PIN);
const expected=Object.fromEntries(frozen.policies.map(row=>[row.policy,row]));
const captureAt = new Set([0,0.05,0.1,0.25,0.5,1,1.5,2,2.05,2.5,3,4,5,6,7,8,9,9.5,9.9,9.95,10,10.05,10.1,10.5,11,11.5,11.95,12,12.05,12.1,12.5,13,14,15,20,25]);
async function runPolicy(browser,policy){
 const page=await browser.newPage();const errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.route('https://cdn.jsdelivr.net/npm/vue@2.6.12',route=>
   route.fulfill({status:200,contentType:'application/javascript',path:require.resolve('vue/dist/vue.min.js')}));
 await page.addInitScript(()=>{
   const actual=window.setInterval.bind(window);let now=Date.now();
   Date.now=()=>now;
   window.__sourceClock={period:null,callback:null,tick(){now+=50;this.callback();}};
   window.setInterval=(fn,ms,...args)=>{
     if(ms===50&&typeof fn==='function'&&String(fn).includes('gameLoop(diff)')){
       window.__sourceClock.period=ms;window.__sourceClock.callback=()=>fn(...args);
       return 2147483647;
     }
     return actual(fn,ms,...args);
   };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__sourceClock?.callback&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp!==null);
  const result=await page.evaluate(async({policy,times})=>{
    const vTick=()=>new Promise(resolve=>Vue.nextTick(resolve));
    const check=(v,msg)=>{if(!v)throw Error(msg)};
    check(window.__sourceClock.period===50,'original interval is not 50ms');
    check(player.points.eq(10)&&player.p.points.eq(0)&&!hasUpgrade('p',11),'not a fresh original save');
    const tile=document.getElementById('p');check(tile&&tile.getClientRects().length,'original P tree tile absent');
    tile.click();await vTick();
    const resetBtn=()=>[...document.querySelectorAll('button.p.reset')].find(el=>el.getClientRects().length);
    const upgradeBtn=()=>[...document.querySelectorAll('button.p.upg')].find(el=>el.getClientRects().length&&el.textContent.includes('Begin'));
    const first=resetBtn();check(first&&!first.classList.contains('locked'),'first Prestige original button locked');
    first.click();await vTick();check(player.points.eq(0)&&player.p.points.eq(1),'first original UI reset failed');
    let purchased=null,ready=null,clicked=null;
    const samples=[],set=new Set(times);
    const snap=(t,phase)=>({
      seconds:t,phase,points:player.points.toString(),p_points:player.p.points.toString(),
      p11:hasUpgrade('p',11),rate:getPointGen().toString(),
      cached_rate:tmp.pointGen.toString(),cached_base:tmp.p.baseAmount.toString(),
      can_reset:canReset('p')
    });
    async function buy(t){
       const btn=upgradeBtn();check(btn&&!btn.classList.contains('locked'),'visible Begin unavailable');
       btn.click();await vTick();check(hasUpgrade('p',11),'p11 original UI purchase failed');
       purchased=t;
    }
    if(policy==='buy-now')await buy(0);
    samples.push(snap(0,'after-actions'));
    for(let tick=1;tick<=500;tick++){
      const t=Number((tick*.05).toFixed(2));
      window.__sourceClock.tick();
      if(policy==='buy-at2'&&tick===40)await buy(t);
      if(set.has(t)){await vTick();samples.push(snap(t,'after-actions'));}
      if(ready===null&&canReset('p')){
        ready=t;await vTick();const btn=resetBtn();
        check(btn&&!btn.classList.contains('locked'),'original second Prestige locked');
        btn.click();await vTick();clicked=t;
        check(player.points.eq(0)&&player.p.points.eq(1),'second Prestige failed');
        // replace any pre-click row with the actual post-UI transaction state.
        if(samples.length&&samples[samples.length-1].seconds===t)samples.pop();
        samples.push(snap(t,'after-actions'));
        break;
      }
    }
    return {policy,purchased,ready,clicked,samples};
  },{policy,times:[...captureAt]});
  assert.deepEqual(errors,[],'uncaught pinned Vue error');
  assert.equal(result.purchased,expected[policy].boughtAt);
  assert.equal(result.ready,expected[policy].readyAt);
  assert.equal(result.clicked,expected[policy].secondClickedAt);
  assert.ok(result.samples.length>=10,'insufficient independent curve checkpoints');
  return result;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const name of ['buy-now','buy-at2','no-p11'])policies.push(await runPolicy(browser,name));
  const output={game_id:'tpt',version_id:'1.3.1',source_commit:PIN,
    original_source_Vue_UI_executed:true,clock:'pinned 50ms original loop, synthetic game seconds',
    first_UI_reset_seconds:0,
    original_source_reexecuted:true,full_game_verified:false,automatic_balance_ready:false,
    policies};
  fs.writeFileSync('tpt-original-point-curve.json',JSON.stringify(output,null,2)+'\n');
  console.log('TPT_ORIGINAL_CURVE_SUMMARY='+JSON.stringify(policies.map(p=>({
    policy:p.policy,bought:p.purchased,second:p.clicked,checkpoints:p.samples.length,
    preview:p.samples.filter(row=>[0,2,9.95,10,10.05,12,12.05,25].includes(row.seconds))
  }))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
