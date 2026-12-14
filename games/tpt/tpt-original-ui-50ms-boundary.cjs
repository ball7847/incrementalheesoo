'use strict';
// Direct original pinned Vue UI boundary trace, not the balance simulator.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const PIN = 'cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const root = process.argv[2], url = process.argv[3];
assert.ok(root && url, 'usage: node tpt-ui-boundary-probe.cjs SOURCE_ROOT URL');
const pinned = require('./tpt-native-ui-two-prestige-summary.json');
assert.equal(pinned.source_commit, PIN);
const original = Object.fromEntries(pinned.policies.map(p => [p.policy,p]));

async function runPolicy(browser, policy) {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror', error => errors.push(String(error)));
  await page.route('https://cdn.jsdelivr.net/npm/vue@2.6.12', route =>
    route.fulfill({status:200, contentType:'application/javascript',
                   path:require.resolve('vue/dist/vue.min.js')}));
  await page.addInitScript(() => {
    const actual = window.setInterval.bind(window);
    let now = Date.now();
    Date.now = () => now;
    window.__pinnedTime = {period:null, callback:null, tick(ms=50) {now += ms; this.callback();}};
    window.setInterval = (fn, ms, ...args) => {
      if (ms === 50 && typeof fn === 'function' && String(fn).includes('gameLoop(diff)')) {
        window.__pinnedTime.period = ms;
        window.__pinnedTime.callback = () => fn(...args);
        return 2147483647;
      }
      return actual(fn, ms, ...args);
    };
  });
  try {
    await page.goto(url,{waitUntil:'load'});
    await page.waitForFunction(() => window.__pinnedTime?.callback &&
       typeof player !== 'undefined' && typeof tmp !== 'undefined' && tmp !== null);
    const result = await page.evaluate(async policy => {
      const vt = () => new Promise(resolve => Vue.nextTick(resolve));
      const check = (condition, label) => {if (!condition) throw new Error(label);};
      check(window.__pinnedTime.period===50,'source scheduler not 50ms');
      check(player.points.eq(10)&&player.p.points.eq(0),'not official fresh Points10');
      const resetButton = () => [...document.querySelectorAll('button.p.reset')]
        .find(button => button.getClientRects().length>0);
      const snapshot = (time, when) => {
        const button = resetButton();
        return {
          time, when, points:player.points.toString(), p:player.p.points.toString(),
          p11:hasUpgrade('p',11),
          pointGen: getPointGen().toString(), cachedPointGen:tmp.pointGen.toString(),
          layerType:tmp.p.type,
          cachedBaseAmount:tmp.p.baseAmount.toString(),
          cachedRequires:tmp.p.requires.toString(),
          cachedBaseAmountBelowRequires:tmp.p.baseAmount.lt(tmp.p.requires),
          canReset:canReset('p'), cachedCanReset:tmp.p.canReset,
          resetVisible:!!button, resetLocked:button?button.classList.contains('locked'):null
        };
      };
      const node = document.getElementById('p');
      check(node && node.getClientRects().length>0,'original visible p node missing');
      node.click();await vt();
      const first = resetButton();
      check(first && !first.classList.contains('locked'),'original first P button locked');
      first.click();await vt();
      check(player.p.points.eq(1)&&player.points.eq(0),'first original P did not reset');
      let purchased = null;
      async function buy(t) {
        await vt();
        const button = [...document.querySelectorAll('button.p.upg')]
          .find(b=>b.getClientRects().length>0&&b.textContent.includes('Begin'));
        check(button && !button.classList.contains('locked'),'p11 original visible Begin unavailable');
        button.click();await vt();
        check(hasUpgrade('p',11),'original p11 purchase failed');
        purchased=t;
      }
      if (policy==='buy-now') await buy(0);
      const checkpoints = [];
      const boundary = policy==='buy-now'?200:240;
      let readyAt=null, clickedAt=null;
      for(let i=1;i<=boundary+3;i++){
        const t=Number((i*.05).toFixed(2));
        if(i>=boundary-2&&i<=boundary+3)checkpoints.push(snapshot(t-.05,'pre-tick'));
        window.__pinnedTime.tick();
        if(policy==='buy-at2'&&i===40)await buy(t);
        if(i>=boundary-2&&i<=boundary+3){
          checkpoints.push(snapshot(t,'post-tick-before-vue'));
          await vt();
          checkpoints.push(snapshot(t,'post-vue'));
        }
        if(readyAt===null&&canReset('p')){
          readyAt=t;
          await vt();
          const button=resetButton();
          check(button&&!button.classList.contains('locked'),'second original UI button locked');
          button.click();await vt();
          clickedAt=t;
          check(player.p.points.eq(1)&&player.points.eq(0),'second P click failed');
          checkpoints.push(snapshot(t,'after-UI-reset'));
          break;
        }
      }
      return {policy,purchased,readyAt,clickedAt,boundaryTick:boundary,checkpoints};
    },policy);
    assert.deepEqual(errors,[],'original page errors');
    const expected = original[policy];
    assert.equal(result.purchased,expected.boughtAt);
    assert.equal(result.readyAt,expected.readyAt);
    assert.equal(result.clickedAt,expected.secondClickedAt);
    const before=result.checkpoints.find(c=>c.when==='post-vue'&&
       c.time===Number((result.clickedAt-.05).toFixed(2)));
    const at=result.checkpoints.find(c=>c.when==='post-vue'&&c.time===result.clickedAt);
    assert.ok(before && at, 'the 50ms UI boundary was not captured');
    assert.equal(before.canReset,false,'original native reset became ready before reported clock');
    assert.equal(at.canReset,true,'original native reset did not become ready at reported clock');
    assert.equal(before.layerType,'normal','p source layer type changed');
    assert.equal(at.layerType,'normal','p source layer type changed at reset');
    assert.equal(before.cachedBaseAmountBelowRequires,true,
      'original cached layer baseAmount did not lag UI requirement');
    assert.equal(at.cachedBaseAmountBelowRequires,false,
      'original cached layer baseAmount remained short at the next tick');
    return result;
  } finally {
    await page.close();
  }
}
(async()=>{
  const browser = await chromium.launch({headless:true,args:['--no-sandbox']});
  try{
    const runs=[];
    for(const name of ['buy-now','buy-at2'])runs.push(await runPolicy(browser,name));
    const out={
      game_id:'tpt',source_commit:PIN,
      evidence_kind:'NEW_PINNED_ORIGINAL_VUE_UI_BOUNDARY_TRACE',
      original_game_executed:true,original_ui_clicked:true,
      model_level:'M2',new_scoped_M3_certification:false,
      human_time_verified:false,automatic_balance_ready:false,
      runs
    };
    fs.writeFileSync('tpt-original-ui-boundary-50ms.json',JSON.stringify(out,null,2)+'\n');
    console.log('TPT_ORIGINAL_UI_50MS_BOUNDARY='+JSON.stringify(runs.map(r=>({
       policy:r.policy,readyAt:r.readyAt,clickedAt:r.clickedAt,
       preceding:r.checkpoints.find(c=>c.when==='post-vue'&&c.time===r.clickedAt-.05),
       reached:r.checkpoints.find(c=>c.when==='post-vue'&&c.time===r.clickedAt)
    }))));
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
