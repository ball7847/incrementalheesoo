'use strict';
// Antimatter Dimensions official pinned built SPA: first live browser
// first Antimatter Dimension DOM purchase vs idle, no saved player injection.
// This is real wall-clock foreground timing, not deterministic virtual game
// seconds, so avoid exact time or rate cross-checks without a source scheduler.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node games/ad/first-dimension-browser.cjs SOURCE_DIR URL');
const commit='6872931adbbfd33118a96a12d4d6d25ecd730013';
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='ad');
assert.equal(manifest.length,3);
for(const f of manifest){
 assert.equal(f.comparison_commit,commit);
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f.repository_path))).digest('hex'),f.sha256,
  'original AD deployed bundle not identical '+f.repository_path);
}
async function run(browser,policy){
 const context=await browser.newContext();
 const page=await context.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 try{
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});
  try{
   await page.waitForFunction(()=>typeof window.player!=='undefined'&&window.player.dimensions?.antimatter?.length===8&&
    !![...document.querySelectorAll('button.o-primary-btn--new')].find(b=>b.textContent.includes('Buy 1')&&b.textContent.includes('Cost: 10 AM')),{timeout:22000});
  }catch(err){
   const diagnostic=await page.evaluate(()=>({
    title:document.title,readyState:document.readyState,
    playerReady:typeof player!=='undefined',
    gameUIReady:typeof GameUI!=='undefined',
    uiHTML:document.querySelector('#ui')?.innerHTML.slice(0,1800),
    bodyText:document.body.innerText.slice(0,1200),
    buttonCount:document.querySelectorAll('button').length,
    sampleButtons:[...document.querySelectorAll('button')].slice(0,25).map(b=>({className:b.className,text:(b.textContent||'').slice(0,90)}))
   }));
   console.log('AD_FRESH_BROWSER_DIAGNOSTIC='+JSON.stringify({diagnostic,errors}));
   throw err;
  }
  const initial=await page.evaluate(()=>({
   antimatter:player.antimatter.toString(),
   bought:player.dimensions.antimatter[0].bought,
   amount:player.dimensions.antimatter[0].amount.toString(),
   visibleFirstBuyButtons:[...document.querySelectorAll('button.o-primary-btn--new')].filter(b=>b.textContent.includes('Buy 1')).length
  }));
  assert.equal(initial.bought,0,'not fresh original dimension state');
  assert.equal(initial.amount,'0');
  const actions=[];
  if(policy==='purchase'){
   const purchase=await page.evaluate(()=>{
    const btn=[...document.querySelectorAll('button.o-primary-btn--new')].find(b=>b.textContent.includes('Buy 1')&&b.textContent.includes('Cost: 10 AM'));
    if(!btn)throw Error('missing original button');
    const before=player.dimensions.antimatter[0].bought;
    const visible=btn.getClientRects().length>0;
    const disabled=btn.disabled;
    const text=(btn.textContent||'').trim().slice(0,160);
    btn.click();
    return {before,after:player.dimensions.antimatter[0].bought,visible,disabled,text};
   });
   assert.ok(purchase.after>purchase.before,'native Vue first Dimension DOM click did not buy');
   actions.push({type:'native-first-dimension-dom-click',...purchase});
  }
  const snapshots=[];
  for(let t=1;t<=10;t++){
   await page.waitForTimeout(1000);
   const current=await page.evaluate(()=>({
    antimatter:player.antimatter.toString(),
    bought:player.dimensions.antimatter[0].bought,
    amount:player.dimensions.antimatter[0].amount.toString(),
    firstEightBought:player.dimensions.antimatter.map(x=>x.bought),
    optionsRate:player.options.updateRate
   }));
   snapshots.push({elapsed_wall_seconds_approx:t,...current});
  }
  assert.equal(snapshots.length,10);
  const final=snapshots.at(-1);
  assert.ok(Number(final.antimatter)>=0);
  if(policy==='idle')assert.equal(final.bought,0);
  if(policy==='purchase')assert.ok(final.bought>=1);
  return {policy,source_bundle_commit:commit,initial,actions,errors:errors.slice(0,10),snapshots,final};
 }finally{await context.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const p of ['idle','purchase'])policies.push(await run(browser,p));
  assert.deepEqual(policies[0].initial,policies[1].initial,'fresh original player mismatch');
  const result={game_id:'ad',version_id:commit,source_deployed_bundle_sha_checked:3,
   scope:'original deployed SPA Chromium fresh idle versus original Vue first Antimatter Dimension DOM click, 10 wall-clock seconds per policy',
   time_basis:'approximate real wall-clock foreground Playwright waits; not deterministic game seconds',
   model_level:'M2-original-browser-candidate',normal_human_play_verified:false,save_reload_verified:false,
   all_dimensions_verified:false,automatic_balance_ready:false,policies};
  const frozen=path.join(__dirname,'first-dimension-browser-summary.json');
  assert.ok(fs.existsSync(frozen),'mandatory original 3-asset SPA browser reference missing');
  {
   const expected=JSON.parse(fs.readFileSync(frozen,'utf8'));
   assert.equal(expected.version_id,commit);
   assert.equal(expected.deployed_first_party_bundle_sha_checked,3);
   assert.equal(expected.policies.length,2);
   for(let i=0;i<2;i++){
    const a=policies[i],b=expected.policies[i];
    assert.equal(a.policy,b.policy);
    assert.deepEqual(a.initial,b.initial);
    assert.deepEqual(a.actions,b.actions);
    assert.deepEqual(a.errors,b.errors);
    assert.equal(a.actions.length,b.actions.length);
    assert.equal(a.snapshots.length,10);
    assert.equal(a.final.bought,b.first_dimension_bought);
    assert.equal(a.final.amount,b.first_dimension_amount);
    assert.deepEqual(a.final.firstEightBought,b.first_eight_bought);
    assert.equal(a.final.optionsRate,b.options_update_rate_ms);
    assert.equal(a.snapshots.length,b.ten_second_snapshots);
    // Mass/Antimatter production varies with actual browser wall time.
    // Never assert exact final Antimatter or timestamp equality here.
   }
  }
  fs.writeFileSync('ad-first-dimension-browser-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('AD_ORIGINAL_FIRST_DIMENSION='+JSON.stringify(policies.map(x=>({
   policy:x.policy,initial:x.initial,actions:x.actions,final:x.final,errors:x.errors
  }))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
