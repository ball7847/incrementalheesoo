'use strict';
// Native official original: repeat two pinned reset paths and observe third.
 // Source-native Chromium: fresh official start -> first Prestige UI -> optional
// p1 purchase UI -> second Prestige eligibility and original reset UI.
// Synthetic time and scripted 10Hz actions; not human play or optimization.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3],chosen='buy-after-second';
assert.equal(chosen,'buy-after-second','delayed policy must be explicitly selected');
assert.ok(root&&url,'usage: node second-prestige-browser.cjs SOURCE_DIR URL');
const sha='7c4003568bc62e070cb35e612674efce9ee2ef90';
const evidence=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='shark');
assert.equal(evidence.length,56);
for(const x of evidence){
 assert.equal(x.comparison_commit,sha);
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,x.repository_path))).digest('hex'),x.sha256,x.repository_path);
}
const previous=require('./first-prestige-7200-dom-reset-summary.json');
const recovery=require('./post-prestige-p1-120s-summary.json');
assert.equal(previous.firstPrestigeReady,6387);
assert.equal(previous.resetAt,6387.1);
async function execute(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const original=window.setInterval.bind(window);
  let now=Date.now();Date.now=()=>now;
  window.__mineClock={period:null,callback:null,advance(ms){now+=ms}};
  window.setInterval=(fn,ms,...args)=>{
   if(typeof fn==='function'&&fn.name==='loop'){
    window.__mineClock.period=ms;
    window.__mineClock.callback=()=>fn(...args);
    return 2147483647;
   }
   return original(fn,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock.callback!==null&&document.getElementById('app').style.display!=='none');
  const out=await page.evaluate(({policy})=>{
   const check=(v,m)=>{if(!v)throw Error(m)};
   check(window.__mineClock.period===1000/30,'source FPS');
   check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.prestige.times===0,'fresh official player required');
   check(!offline.active,'offline must be disabled');
   const clk=window.__mineClock;
   const snapshot=(t,relative=null)=>({
    seconds:t,sinceFirstReset:relative,fish:player.fish.toString(),totalFish:player.total_fish.toString(),
    fishRate:tmp.currency_gain.fish.toString(),sharkLevel:player.shark_level.toString(),
    s1:player.shark_upg.s1.toString(),s2:player.shark_upg.s2.toString(),s3:player.shark_upg.s3.toString(),
    p1:player.shark_upg.p1.toString(),shards:player.prestige.shards.toString(),
    lifetimeShards:player.prestige.total.toString(),times:player.prestige.times,
    feature:player.feature,canPrestige:RESETS.prestige.require
   });
   const buy=(id,selector,counters)=>{
    const button=document.getElementById(id);
    check(button&&button.getClientRects().length>0,'unavailable original purchase UI '+id);
    const prev=selector().toNumber();
    button.click();
    check(selector().eq(prev+1),'original purchase failed '+id);
    counters[id]=(counters[id]||0)+1;
   };
   const reset=(when,expectedTimes)=>{
    const button=document.getElementById('curr-top-0-btn');
    check(button&&button.getClientRects().length>0&&!button.classList.contains('locked'),'original Prestige button unavailable '+when);
    const before=snapshot(when);
    button.click();
    if(player.prestige.times!==expectedTimes){
     updatePopup();
     const confirm=document.getElementById('popup-btn0');
     check(confirm&&confirm.getClientRects().length>0,'original confirmation UI absent');
     confirm.click();
    }
    check(player.prestige.times===expectedTimes,'native Prestige count incorrect');
    check(player.fish.eq(1)&&player.total_fish.eq(0)&&player.shark_level.eq(0),'native Prestige did not reset core counters');
    check(player.shark_upg.s1.eq(0)&&player.shark_upg.s2.eq(0)&&player.shark_upg.s3.eq(0),'native upgrades not reset');
    return {before,after:snapshot(when)};
   };
   const t0=snapshot(0),actions={pre:{},post:{},third:{}},events=[],checkpoints=[],thirdCheckpoints=[];
   let firstReady=null,firstReset=null,firstUI=null,secondReady=null,secondReset=null,secondUI=null,p1BoughtAt=null;
   let thirdReady=null,thirdReset=null,thirdUI=null,secondTerminal=null,delayedP1BoughtAt=null;
   const maxTime=6387.1+7200+7200;
   for(let tick=1;tick<=Math.ceil(maxTime*10);tick++){
    const t=tick/10;
    clk.advance(100);clk.callback();
    if(firstReset===null&&firstReady!==null){
     firstUI=reset(t,1);firstReset=t;
     events.push({type:'first-prestige-ui-reset',at:t,...firstUI});
     continue;
    }
    if(firstReset===null){
     if(RESETS.prestige.require){firstReady=t;events.push({type:'first-prestige-ready',...snapshot(t)});continue;}
     if(player.fish.gte(SHARK.cost()))buy('shark-button',()=>player.shark_level,actions.pre);
     for(const key of ['s1','s2','s3'])if(canAffordSharkUpgrade(key))buy('su-'+key+'-cost',()=>player.shark_upg[key],actions.pre);
     continue;
    }
    if(secondReset!==null){
     const sinceSecond=Math.round((t-secondReset)*10)/10;
     if(thirdReady!==null){
      thirdUI=reset(t,3);thirdReset=t;
      events.push({type:'third-prestige-ui-reset',at:t,sinceSecond,...thirdUI});
      break;
     }
     if(RESETS.prestige.require){
      thirdReady=sinceSecond;
      events.push({type:'third-prestige-ready',at:t,sinceSecond,...snapshot(t)});
      continue;
     }
     if(sinceSecond===0.1){
      check(player.prestige.shards.eq(2)&&player.shark_upg.p1.eq(0),'original second reset not two saved shards');
      check(canAffordSharkUpgrade('p1'),'original p1 not affordable after second Prestige');
      buy('su-p1-cost',()=>player.shark_upg.p1,actions.third);
      check(player.shark_upg.p1.eq(1)&&player.prestige.shards.eq(1),'original delayed p1 did not spend exactly one shard');
      delayedP1BoughtAt=t;
      events.push({type:'delayed-p1-original-dom-purchase',at:t,sinceSecond,...snapshot(t)});
     }
     if(sinceSecond>0.1){
      if(player.fish.gte(SHARK.cost()))buy('shark-button',()=>player.shark_level,actions.third);
      for(const key of ['s1','s2','s3'])if(canAffordSharkUpgrade(key))buy('su-'+key+'-cost',()=>player.shark_upg[key],actions.third);
     }
     if(sinceSecond>0&&sinceSecond%300===0)thirdCheckpoints.push(snapshot(t,sinceSecond));
     if(sinceSecond>=7200)break;
     continue;
    }
    const elapsed=Math.round((t-firstReset)*10)/10;
    if(secondReady!==null){
     secondUI=reset(t,2);secondReset=t;
     events.push({type:'second-prestige-ui-reset',at:t,...secondUI});
     secondTerminal=snapshot(t);
     continue;
    }
    if(RESETS.prestige.require){secondReady=elapsed;events.push({type:'second-prestige-ready',...snapshot(t,elapsed)});continue;}
    if(elapsed===0.1&&policy==='buy-p1'){
     check(canAffordSharkUpgrade('p1'),'original p1 not affordable after real first Prestige');
     buy('su-p1-cost',()=>player.shark_upg.p1,actions.post);
     check(player.shark_upg.p1.eq(1)&&player.prestige.shards.eq(0),'original p1 purchase did not spend shard');
     p1BoughtAt=t;
     events.push({type:'p1-dom-buy',...snapshot(t,elapsed)});
    }
    if(elapsed>0.1){
     if(player.fish.gte(SHARK.cost()))buy('shark-button',()=>player.shark_level,actions.post);
     for(const key of ['s1','s2','s3'])if(canAffordSharkUpgrade(key))buy('su-'+key+'-cost',()=>player.shark_upg[key],actions.post);
    }
    if(elapsed>0&&elapsed%120===0)checkpoints.push(snapshot(t,elapsed));
    if(elapsed===120)events.push({type:'post-reset-120s',...snapshot(t,elapsed)});
    if(elapsed>=7200)break;
   }
   check(firstReady===6387&&firstReset===6387.1,'first source Prestige changed');
   check(firstUI.after.shards==='1'&&firstUI.after.times===1,'first Prestige reward changed');
   check(p1BoughtAt===null||p1BoughtAt===6387.2,'p1 source time drift');
   check(secondReady===null||secondReset!==null,'second Prestige ready but never clicked');
   check(secondReset!==null,'second native source Prestige unobserved before third cycle');
   check(thirdReady===null||thirdReset!==null,'third original Prestige became ready but was not clicked');
   if(thirdUI){
    check(thirdUI.after.times===3,'third original UI reset missing');
    check(thirdUI.after.lifetimeShards!==secondUI.after.lifetimeShards,'third native Shard reward not delivered');
   }
   if(secondUI){
    check(secondUI.after.times===2,'second original reset not executed');
    check(secondUI.after.lifetimeShards!==firstUI.after.lifetimeShards,'second reset did not award any Shards');
   }
   return {policy,firstReady,firstReset,firstUI,p1BoughtAt,secondReadySinceFirstReset:secondReady,
    secondReset,secondUI,postResetHorizonSeconds:7200,
    secondPrestigeMissingReason:secondReady===null?'not_observed_within_7200_post_reset_game_seconds':null,
    initial:t0,actions,events,checkpoints,secondTerminal,thirdReadySinceSecondReset:thirdReady,
    thirdReset,thirdUI,thirdCheckpoints,delayedP1BoughtAt,thirdHorizonSeconds:7200,
    thirdPrestigeMissingReason:thirdReset===null?'not_observed_within_7200_post_second_reset_game_seconds':null,
    final:snapshot(thirdReset??maxTime,thirdReset===null?7200:Math.round((thirdReset-secondReset)*10)/10)};
  },{policy});
  assert.deepEqual(errors,[],'original source page exceptions');
  assert.equal(out.firstReady,previous.firstPrestigeReady);
  assert.equal(out.firstReset,previous.resetAt);
  const frozen=recovery.policies.find(x=>x.policy==='save-shard');
  assert.ok(frozen);
  const checkpoint120=out.events.find(x=>x.type==='post-reset-120s');
  assert.ok(checkpoint120,'120s checkpoint missing');
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(const key of ['fish','totalFish','fishRate'])
   assert.ok(rel(checkpoint120[key],frozen.final[key])<=1e-8,'120s source regression drift '+policy+' '+key);
  for(const key of ['sharkLevel','s1','s2','s3','p1','times'])
   assert.equal(checkpoint120[key],key==='times'?frozen.final.prestigeTimes:frozen.final[key],policy+' 120s '+key);
  return out;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const id of [chosen]){
   const measured=await execute(browser,id);
   policies.push(measured);
   console.log('SHARK_THIRD_RAW_UI_POLICY='+JSON.stringify({
     policy:measured.policy,firstReset:measured.firstReset,secondReset:measured.secondReset,
     thirdReadySinceSecondReset:measured.thirdReadySinceSecondReset,
     thirdReset:measured.thirdReset,thirdMissing:measured.thirdPrestigeMissingReason,
     thirdActionCounts:measured.actions.third,thirdFinal:measured.final
   }));
  }
  if(policies.length===2){
   assert.deepEqual(policies[0].initial,policies[1].initial);
   assert.deepEqual(policies[0].firstUI,policies[1].firstUI);
  }
  const result={
   game_id:'shark',version_id:sha,scope:'fresh official Chromium history through first, second and possible third native UI Prestige reset for a declared source policy',
   source_sha256_files_checked:56,policy_clock_hz:10,after_first_prestige_horizon_seconds:7200,
   source_start:'official fresh Fish 1 with no player injection',
   model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,
   third_prestige_horizon_after_second_seconds:7200,original_first_second_reverified:true,\n   delayed_p1_only_after_second_prestige:true,policies};
  // Original 3600s post-reset paths are immutable. Extended no-p1
  // run must match that source at exactly 3600s, even if a later
  // second Prestige occurs between 3600 and 7200.
  const firstFrozen=JSON.parse(fs.readFileSync(path.join(__dirname,'second-prestige-browser-summary.json'),'utf8'));
  assert.equal(firstFrozen.version_id,sha);
  assert.equal(firstFrozen.policies.length,2);
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(const p of policies){
   const original=firstFrozen.policies.find(x=>x.policy==='save-shard');
   assert.ok(original,'missing original 3600s Shark source policy '+p.policy);
   for(const key of ['firstReady','firstReset','p1BoughtAt'])
    assert.equal(p[key],original[key],'first native source milestone drift '+key);
   assert.deepEqual(p.firstUI,policies[0].firstUI);
   if(p.policy==='buy-p1'){
    for(const key of ['secondReadySinceFirstReset','secondReset'])
     assert.equal(p[key],original[key],'p1 native second Prestige timing drift');
    for(const key of ['fish','totalFish','fishRate','shards','lifetimeShards'])
     assert.ok(rel(p.secondTerminal[key],original.final[key])<=1e-8,'native p1 source repeat '+key);
   }else{
    assert.equal(p.firstReset,6387.1);
    const at=p.checkpoints.find(x=>x.sinceFirstReset===3600);
    assert.ok(at,'original first 3600s source checkpoint missing');
    for(const key of ['fish','totalFish','fishRate','shards','lifetimeShards'])
     assert.ok(rel(at[key],original.final[key])<=1e-8,'native no-p1 3600s source prefix '+key);
    for(const key of ['sharkLevel','s1','s2','s3','p1','times'])
     assert.equal(at[key],original.final[key],key+' no-p1 native source prefix drift');
   }
  }
  // A 3600s right-censored Shard-saving policy is now observed through
  // its actual second Prestige. Never turn a prior null into infinity.
  const observed=JSON.parse(fs.readFileSync(path.join(__dirname,'second-prestige-7200s-summary.json'),'utf8'));
  assert.equal(observed.version_id,sha);
  assert.equal(observed.source_files_sha256_checked,56);
  assert.equal(observed.after_first_prestige_observation_limit_seconds,7200);
  assert.equal(observed.policies.length,2);
  for(const p of policies){
   const row=observed.policies.find(x=>x.policy==='save-shard');
   assert.ok(row,'missing Shark original source policy '+p.policy);
   for(const k of ['firstReady','firstReset','p1BoughtAt','secondReadySinceFirstReset','secondReset'])
    assert.equal(p[k],row[k],'second Prestige source milestone drift '+p.policy+' '+k);
   assert.deepEqual({pre:p.actions.pre,post:p.actions.post},row.actions);
   assert.equal(p.checkpoints.length,row.checkpointCount);
   for(const k of ['fish','totalFish','fishRate','shards','lifetimeShards'])
    assert.ok(rel(p.secondTerminal[k],row.final[k])<=1e-8,'second Prestige terminal source drift '+p.policy+' '+k);
   for(const k of ['sharkLevel','s1','s2','s3','p1','times','feature','canPrestige'])
    assert.equal(p.secondTerminal[k],row.final[k],'source second Prestige UI state drift '+p.policy+' '+k);
   if(row.reset){
    assert.ok(p.secondUI,'source second Prestige original reset disappeared');
    for(const key of ['shards','lifetimeShards','p1','times'])assert.equal(p.secondUI.after[key],row.reset.after[key]);
   }
   if(row.at3600){
    const at=p.checkpoints.find(x=>x.sinceFirstReset===3600);
    assert.ok(at,'original 3600s source snapshot gone');
    for(const k of ['fish','totalFish','fishRate'])assert.ok(rel(at[k],row.at3600[k])<=1e-8,'3600s Shark source drift '+k);
    for(const k of ['sharkLevel','s1','s2','s3','p1','times'])assert.equal(at[k],row.at3600[k]);
   }
  }
  fs.writeFileSync('shark-delayed-p1-third-prestige-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('SHARK_THIRD_PRESTIGE='+JSON.stringify(policies.map(x=>({policy:x.policy,firstReset:x.firstReset,secondReset:x.secondReset,delayedP1BoughtAt:x.delayedP1BoughtAt,thirdReadySinceSecondReset:x.thirdReadySinceSecondReset,thirdReset:x.thirdReset,thirdPrestigeMissingReason:x.thirdPrestigeMissingReason,thirdCheckpoints:x.thirdCheckpoints.length,thirdActions:x.actions.third,final:x.final,thirdUI:x.thirdUI}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
