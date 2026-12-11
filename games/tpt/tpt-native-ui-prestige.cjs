'use strict';
// Original TPT Vue interface: tree node -> Prestige button -> Begin upgrade
// -> source tick -> second Prestige button. Fresh pages, no player injection.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node tpt-native-ui-prestige.cjs PINNED_DIR URL');
const commit='cec9198c8ce9a5c6d107179871cbe84fab92ae0d';
const evidence=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='tpt');
assert.equal(evidence.length,14);
const mismatches=[];
for(const e of evidence){
 assert.equal(e.comparison_commit,commit);
 const actual=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex');
 if(actual!==e.sha256)mismatches.push({path:e.repository_path,deployed:e.sha256,pinned:actual});
}
assert.deepEqual(mismatches.map(x=>x.path),['index.html'],'additional original/source hash mismatch');
const prior=require('./first-p11-browser-summary.json');
assert.equal(mismatches[0].pinned,prior.source_live_mismatch[0].github_pinned_sha256);
async function original(browser,policy){
 const page=await browser.newPage(),errors=[];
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
  const data=await page.evaluate(async ({policy})=>{
   const check=(v,m)=>{if(!v)throw Error(m)};
   const tick=()=>{window.__mineClock.advance(50);window.__mineClock.callback()};
   const vTick=()=>new Promise(resolve=>Vue.nextTick(resolve));
   check(window.__mineClock.period===50,'native original tick not 50ms');
   check(player.points.eq(10)&&player.p.points.eq(0)&&player.p.upgrades.length===0,'not fresh official player');
   const snap=(t)=>({seconds:t,points:player.points.toString(),p:player.p.points.toString(),p11:hasUpgrade('p',11),canReset:canReset('p'),rate:getPointGen().toString()});
   const start=snap(0);
   const tile=document.getElementById('p');
   check(tile&&tile.getClientRects().length>0,'original P layer tree node absent');
   tile.click();await vTick();
   check(player.tab==='p','P tab not opened by tree UI');
   const prestige=()=>[...document.querySelectorAll('button.p.reset')].find(x=>x.getClientRects().length>0);
   let button=prestige();
   check(button&&!button.classList.contains('locked'),'first Prestige UI unavailable');
   button.click();await vTick();
   check(player.p.points.eq(1)&&player.points.eq(0),'original Prestige UI did not reset');
   const first=snap(0);
   let boughtAt=null,readyAt=null,secondClickedAt=null;
   const events=[{type:'prestige-1',...first}],checkpoints=[];
   async function buyAt(t){
    await vTick();
    const btn=[...document.querySelectorAll('button.p.upg')].find(x=>x.textContent.includes('Begin')&&x.getClientRects().length>0);
    check(btn&&!btn.classList.contains('locked'),'original visible Begin p11 button not found');
    btn.click();await vTick();
    check(hasUpgrade('p',11),'native UI Begin purchase did not modify p11');
    boughtAt=t;events.push({type:'p11-buy-ui',...snap(t)});
   }
   if(policy==='buy-now')await buyAt(0);
   for(let i=1;i<=500;i++){
    const time=i*0.05;
    tick();
    if(policy==='buy-at2'&&boughtAt===null&&i===40)await buyAt(time);
    if(readyAt===null&&canReset('p')){
     readyAt=Number(time.toFixed(2));
     events.push({type:'prestige-2-ready',...snap(readyAt)});
     await vTick();
     button=prestige();
     check(button&&!button.classList.contains('locked'),'second Prestige visible button still locked');
     button.click();await vTick();
     secondClickedAt=readyAt;
     check(player.p.points.eq(1)&&player.points.eq(0),'second Prestige UI did not pay/reset');
     events.push({type:'prestige-2-clicked-ui',...snap(readyAt)});
     break;
    }
    if(i%20===0)checkpoints.push(snap(Number(time.toFixed(2))));
   }
   const final=snap(secondClickedAt??25);
   return {policy,start,first,boughtAt,readyAt,secondClickedAt,events,checkpoints,final};
  },{policy});
  assert.deepEqual(errors,[],'uncaught source browser UI exception');
  assert.equal(data.first.p,'1');
  assert.equal(data.secondClickedAt===null,data.policy==='no-p11');
  return data;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const id of ['buy-now','buy-at2','no-p11'])policies.push(await original(browser,id));
  assert.equal(new Set(policies.map(x=>JSON.stringify(x.start))).size,1);
  assert.equal(policies[0].readyAt,10.05);
  assert.equal(policies[1].readyAt,12.05);
  assert.equal(policies[2].readyAt,null);
  const result={game_id:'tpt',version_id:'1.3.1',source_commit:commit,source_match_count:13,source_exception:mismatches,
   original_html_vue_interface:true,source_native_50ms:true,normal_human_play_verified:false,automatic_balance_ready:false,
   model_level:'M3-candidate',scope:'fresh official P tree click+Prestige UI click+p11 Begin UI buy+second Prestige UI click',policies};
  const frozen=path.join(__dirname,'tpt-native-ui-two-prestige-summary.json');
  assert.ok(fs.existsSync(frozen),'mandatory source UI reference missing');
  {
   const expected=JSON.parse(fs.readFileSync(frozen,'utf8'));
   assert.equal(expected.source_commit,commit);
   for(let i=0;i<policies.length;i++){
    const a=policies[i],b=expected.policies[i];
    for(const key of ['policy','boughtAt','readyAt','secondClickedAt'])assert.equal(a[key],b[key]);
    assert.deepEqual(a.final,b.final);
   }
  }
  fs.writeFileSync('tpt-native-ui-two-prestige-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('TPT_NATIVE_UI_TWO_PRESTIGE='+JSON.stringify(policies.map(({policy,boughtAt,readyAt,secondClickedAt,final})=>({policy,boughtAt,readyAt,secondClickedAt,final}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
