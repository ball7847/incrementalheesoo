'use strict';
// Fresh original Chromium -> first Prestige readiness -> genuine DOM reset.
// 7,200 synthetic seconds is a censoring horizon, not a promised completion.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node first-prestige-7200-browser.cjs ORIGINAL_DIR URL');
const sourceFiles=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='shark');
assert.equal(sourceFiles.length,56);
for(const e of sourceFiles){
 assert.equal(e.comparison_commit,'7c4003568bc62e070cb35e612674efce9ee2ef90');
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex'),e.sha256,e.repository_path);
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 try{
  await page.addInitScript(()=>{
   const interval=window.setInterval.bind(window);
   let now=Date.now();
   Date.now=()=>now;
   window.__mineClock={period:null,callback:null,advance(ms){now+=ms}};
   window.setInterval=(f,ms,...args)=>{
    if(typeof f==='function'&&f.name==='loop'){
     window.__mineClock.period=ms;
     window.__mineClock.callback=()=>f(...args);
     return 2147483647;
    }
    return interval(f,ms,...args);
   };
  });
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock.callback!==null&&document.getElementById('app').style.display!=='none');
  const data=await page.evaluate(()=>{
   const check=(v,m)=>{if(!v)throw Error(m)};
   check(window.__mineClock.period===1000/30,'wrong native FPS');
   check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.prestige.times===0,'not fresh original start');
   check(!offline.active,'offline mode at start');
   const snap=sec=>({seconds:sec,fish:player.fish.toString(),totalFish:player.total_fish.toString(),fishRate:tmp.currency_gain.fish.toString(),sharkLevel:player.shark_level.toString(),s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),s3:player.shark_upg.s3.toString(),prestigeReady:RESETS.prestige.require,prestigeShards:player.prestige.shards.toString(),prestigeTotal:player.prestige.total.toString(),prestigeTimes:player.prestige.times,feature:player.feature});
   const initial=snap(0),events=[],checkpoints=[],actions={level:0,s1:0,s2:0,s3:0};
   let firstS2=null,firstPrestigeReady=null,resetAt=null,beforeReset=null,afterReset=null;
   const buy=(id,get,key)=>{
    const btn=document.getElementById(id);
    if(!btn||!btn.getClientRects().length)return;
    const previous=get().toNumber();
    btn.click();
    check(get().eq(previous+1),'native DOM purchase failed '+id);
    actions[key]++;
   };
   for(let i=1;i<=72000;i++){
    const sec=i/10;
    window.__mineClock.advance(100);
    window.__mineClock.callback();
    if(firstPrestigeReady!==null){
     // Native UI is refreshed one source loop AFTER eligibility first emerges.
     const button=document.getElementById('curr-top-0-btn');
     check(button&&button.getClientRects().length>0,'Prestige button absent from native UI');
     check(!button.classList.contains('locked'),'Prestige button still locked after native UI tick');
     beforeReset=snap(sec);
     button.click();
     if(player.prestige.times===0){
      // Respect native confirmation popup instead of mutating player options.
      updatePopup();
      const confirm=document.getElementById('popup-btn0');
      check(confirm&&confirm.getClientRects().length>0,'original confirmation UI not found');
      confirm.click();
     }
     check(player.prestige.times===1,'Prestige DOM did not reset exactly once');
     check(player.feature>=1,'Prestige did not unlock first feature');
     check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.shark_level.eq(0),'Prestige failed to clear original Fish/level');
     check(player.shark_upg.s1.eq(0)&&player.shark_upg.s2.eq(0)&&player.shark_upg.s3.eq(0),'Prestige did not clear Shark upgrades');
     check(player.prestige.total.gt(0)&&player.prestige.shards.gt(0),'Prestige yielded no native shards');
     resetAt=sec;afterReset=snap(sec);
     events.push({type:'prestige-reset-ui',...afterReset});
     break;
    }
    check(player.prestige.times===0,'unexpected Prestige before manual UI');
    if(RESETS.prestige.require){
     firstPrestigeReady=sec;
     events.push({type:'first-prestige-ready',...snap(sec)});
     continue;
    }
    if(player.fish.gte(SHARK.cost()))buy('shark-button',()=>player.shark_level,'level');
    for(const id of ['s1','s2','s3'])if(canAffordSharkUpgrade(id))buy('su-'+id+'-cost',()=>player.shark_upg[id],id);
    if(firstS2===null&&player.shark_upg.s2.gt(0)){
     firstS2=sec;events.push({type:'first-s2',...snap(sec)});
    }
    if(i%600===0)checkpoints.push(snap(sec));
    if(i%100===0)check(!offline.active&&player.fish.gte(0)&&player.total_fish.gte(0),'unexpected source state');
   }
   const horizonSeconds=7200,observationSeconds=resetAt??horizonSeconds;
   const final=snap(observationSeconds);
   return {game_id:'shark',version_id:'7c4003568bc62e070cb35e612674efce9ee2ef90',
    policy:'reinvest-s1-s2-s3',hz:10,horizonSeconds,actionHz:10,initial,actions,events,checkpoints,firstS2,
    firstPrestigeReady,resetAt,beforeReset,afterReset,firstPrestigeMissingReason:firstPrestigeReady===null?'not_observed_within_7200_game_seconds':null,
    observationSeconds,final,model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false};
  });
  assert.deepEqual(errors,[],'uncaught source browser errors');
  assert.equal(data.firstPrestigeReady===null,data.resetAt===null);
  assert.equal(data.firstPrestigeReady===null,data.firstPrestigeMissingReason!==null);
  assert.equal(data.final.prestigeTimes,data.resetAt===null?0:1);
  assert.equal(data.firstS2,501.4);
  assert.ok(data.checkpoints.length>=1);
  const frozenFile=path.join(__dirname,'first-prestige-7200-dom-reset-summary.json');
  assert.ok(fs.existsSync(frozenFile),'missing mandatory pinned original Prestige source observation');
  {
   const frozen=JSON.parse(fs.readFileSync(frozenFile,'utf8'));
   const absRel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
   for(const key of ['firstS2','firstPrestigeReady','resetAt','firstPrestigeMissingReason'])assert.equal(data[key],frozen[key]);
   assert.deepEqual(data.actions,frozen.actions);
   assert.equal(data.firstPrestigeReady,6387);
   assert.equal(data.resetAt,6387.1);
   assert.ok(Number(data.beforeReset.totalFish)>=1e36);
   assert.equal(data.beforeReset.prestigeTimes,0);
   assert.equal(data.afterReset.prestigeTimes,1);
   assert.equal(data.afterReset.prestigeShards,'1');
   assert.equal(data.afterReset.prestigeTotal,'1');
   assert.equal(data.afterReset.fish,'1');
   assert.equal(data.afterReset.totalFish,'0');
   for(const key of ['prestigeTimes','feature','sharkLevel','s1','s2','s3','prestigeReady'])assert.equal(data.final[key],frozen.final[key],key);
   for(const key of ['fish','totalFish','fishRate','prestigeTotal','prestigeShards'])assert.ok(absRel(data.final[key],frozen.final[key])<=1e-8,'source reset drift '+key);
  }
  fs.writeFileSync('shark-first-prestige-7200-result.json',JSON.stringify(data,null,2)+'\n');
  console.log('SHARK_FIRST_PRESTIGE_7200='+JSON.stringify({firstS2:data.firstS2,firstPrestigeReady:data.firstPrestigeReady,resetAt:data.resetAt,firstPrestigeMissingReason:data.firstPrestigeMissingReason,actions:data.actions,beforeReset:data.beforeReset,afterReset:data.afterReset,final:data.final}));
 }finally{await page.close();await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
