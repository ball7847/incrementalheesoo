'use strict';
// Official Shark original Chromium fresh start -> first Prestige native DOM reset
// -> first 120 synthetic seconds. Two independent fresh pages; no state injection.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage node post-prestige-p1-browser.cjs ORIGINAL_DIR URL');
const sources=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='shark');
assert.equal(sources.length,56);
for(const e of sources){
 assert.equal(e.comparison_commit,'7c4003568bc62e070cb35e612674efce9ee2ef90');
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex'),e.sha256);
}
async function run(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const interval=window.setInterval.bind(window);
  let now=Date.now();Date.now=()=>now;
  window.__mineClock={period:null,callback:null,advance(ms){now+=ms}};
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
  const observed=await page.evaluate(({policy})=>{
   const check=(v,m)=>{if(!v)throw Error(m)};
   check(window.__mineClock.period===1000/30,'original 30FPS not loaded');
   check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.shark_level.eq(0)&&player.prestige.times===0,'nonfresh original player');
   check(!offline.active,'offline active');
   const clk=window.__mineClock;
   const snap=(sec)=>({seconds:sec,fish:player.fish.toString(),totalFish:player.total_fish.toString(),fishRate:tmp.currency_gain.fish.toString(),sharkLevel:player.shark_level.toString(),s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),s3:player.shark_upg.s3.toString(),p1:player.shark_upg.p1.toString(),prestigeShards:player.prestige.shards.toString(),prestigeTotal:player.prestige.total.toString(),prestigeTimes:player.prestige.times,feature:player.feature});
   const start=snap(0),actions={before:{level:0,s1:0,s2:0,s3:0},after:{level:0,s1:0,s2:0,s3:0,p1:0}};
   const purchase=(id,get,key,phase)=>{
    const button=document.getElementById(id);
    check(button&&button.getClientRects().length>0,'original button absent '+id);
    const previous=get().toNumber();
    button.click();
    check(get().eq(previous+1),'original purchase mismatch '+id);
    actions[phase][key]++;
   };
   let prestigeReady=null,resetAt=null,preReset=null,immediateAfterReset=null,postResetRecalculated=null;
   let p1PurchasedAt=null,p1Before=null,p1After=null;
   const checkpoints=[],horizon=7200;
   for(let i=1;i<=horizon*10;i++){
    const seconds=i/10;
    clk.advance(100);clk.callback();
    if(resetAt===null&&prestigeReady!==null){
     const btn=document.getElementById('curr-top-0-btn');
     check(btn&&btn.getClientRects().length>0&&!btn.classList.contains('locked'),'original Prestige UI unavailable');
     preReset=snap(seconds);btn.click();
     if(player.prestige.times===0){
      updatePopup();
      const confirm=document.getElementById('popup-btn0');
      check(confirm&&confirm.getClientRects().length>0,'native confirmation absent');
      confirm.click();
     }
     check(player.prestige.times===1&&player.prestige.shards.eq(1),'Prestige UI result mismatch');
     check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.shark_level.eq(0),'native Prestige reset incorrect');
     resetAt=seconds;immediateAfterReset=snap(seconds);
     continue;
    }
    if(resetAt===null){
     if(RESETS.prestige.require){prestigeReady=seconds;continue;}
     if(player.fish.gte(SHARK.cost()))purchase('shark-button',()=>player.shark_level,'level','before');
     for(const id of ['s1','s2','s3'])if(canAffordSharkUpgrade(id))purchase('su-'+id+'-cost',()=>player.shark_upg[id],id,'before');
    }else{
     // The first post-reset original source tick refreshes stale temp cache.
     const elapsed=Math.round((seconds-resetAt)*10)/10;
     if(elapsed===0.1){
      postResetRecalculated=snap(seconds);
      check(player.prestige.times===1&&player.shark_level.eq(0),'post-reset source tick mutated level unexpectedly');
      if(policy==='buy-p1'){
       check(canAffordSharkUpgrade('p1'),'p1 not affordable after real source Prestige');
       const button=document.getElementById('su-p1-cost');
       check(button&&button.getClientRects().length>0,'native p1 UI button absent');
       p1Before=snap(seconds);
       purchase('su-p1-cost',()=>player.shark_upg.p1,'p1','after');
       p1PurchasedAt=seconds;
       p1After=snap(seconds);
       check(player.prestige.shards.eq(0),'original p1 did not spend 1 Prestige Shard');
      }
     }
     if(elapsed>0.1){
      if(player.fish.gte(SHARK.cost()))purchase('shark-button',()=>player.shark_level,'level','after');
      for(const id of ['s1','s2','s3'])if(canAffordSharkUpgrade(id))purchase('su-'+id+'-cost',()=>player.shark_upg[id],id,'after');
     }
     if(elapsed>0&&elapsed%10===0)checkpoints.push({elapsedSeconds:elapsed,...snap(seconds)});
     if(elapsed>=120)break;
    }
   }
   check(prestigeReady===6387&&resetAt===6387.1,'previous pinned native Prestige event drift');
   check(postResetRecalculated!==null,'not enough original post-Prestige ticks');
   check(checkpoints.length===12,'missing 10s source recovery checkpoints');
   return {policy,source_version:'7c4003568bc62e070cb35e612674efce9ee2ef90',time_basis:'synthetic_game_seconds',
    start,prestigeReady,resetAt,preReset,immediateAfterReset,postResetRecalculated,
    p1PurchasedAt,p1Before,p1After,actions,checkpoints,final:checkpoints.at(-1)};
  },{policy});
  assert.deepEqual(errors,[],'browser page errors');
  assert.equal(observed.final.prestigeTimes,1);
  return observed;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const id of ['save-shard','buy-p1'])policies.push(await run(browser,id));
  const a=policies[0],b=policies[1];
  assert.deepEqual(a.start,b.start,'different fresh starts');
  assert.deepEqual(a.preReset,b.preReset,'different prior native Prestige transitions');
  assert.deepEqual(a.immediateAfterReset,b.immediateAfterReset,'different source resets');
  assert.equal(a.p1PurchasedAt,null);
  assert.equal(b.p1PurchasedAt,6387.2);
  assert.equal(a.final.p1,'0');
  assert.equal(b.final.p1,'1');
  const output={game_id:'shark',version_id:'7c4003568bc62e070cb35e612674efce9ee2ef90',scope:'fresh original Chromium through actual Prestige DOM reset followed by 120 game seconds',source_files_checked:56,
   model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,policies};
  const referencePath=path.join(__dirname,'post-prestige-p1-120s-summary.json');
  assert.ok(fs.existsSync(referencePath),'mandatory source p1 investment reference missing');
  {
   const expected=JSON.parse(fs.readFileSync(referencePath,'utf8'));
   assert.equal(expected.version_id,output.version_id);
   const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
   for(let i=0;i<2;i++){
    const x=policies[i],y=expected.policies[i];
    assert.equal(x.policy,y.policy);
    assert.equal(x.p1PurchasedAt,y.p1PurchasedAt);
    assert.deepEqual(x.actions,y.actions);
    assert.equal(x.prestigeReady,y.prestigeReady);
    assert.equal(x.resetAt,y.resetAt);
    for(const k of ['fish','totalFish','fishRate','prestigeShards'])assert.ok(rel(x.final[k],y.final[k])<=1e-8,x.policy+' final '+k+' drift');
    for(const k of ['sharkLevel','s1','s2','s3','p1','prestigeTimes'])assert.equal(x.final[k],y.final[k],x.policy+' final '+k);
    assert.equal(x.checkpoints.length,y.checkpoints.length);
    for(let j=0;j<x.checkpoints.length;j++){
     assert.equal(x.checkpoints[j].elapsedSeconds,y.checkpoints[j].elapsedSeconds);
     for(const k of ['sharkLevel','s1'])assert.equal(x.checkpoints[j][k],y.checkpoints[j][k]);
     for(const k of ['totalFish','fishRate'])assert.ok(rel(x.checkpoints[j][k],y.checkpoints[j][k])<=1e-8,x.policy+' '+k+' drift');
    }
   }
  }
  fs.writeFileSync('shark-post-prestige-p1-result.json',JSON.stringify(output,null,2)+'\n');
  console.log('SHARK_POST_PRESTIGE_P1='+JSON.stringify(policies.map(({policy,p1PurchasedAt,postResetRecalculated,actions,final})=>({policy,p1PurchasedAt,postResetRecalculated,actions,final}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
