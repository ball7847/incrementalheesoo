'use strict';
// Source-native Chromium: fresh official start -> first Prestige UI -> optional
// p1 purchase UI -> second Prestige eligibility and original reset UI.
// Synthetic time and scripted 10Hz actions; not human play or optimization.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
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
   const t0=snapshot(0),actions={pre:{},post:{}},events=[],checkpoints=[];
   let firstReady=null,firstReset=null,firstUI=null,secondReady=null,secondReset=null,secondUI=null,p1BoughtAt=null;
   const maxTime=6387.1+3600;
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
    const elapsed=Math.round((t-firstReset)*10)/10;
    if(secondReady!==null){
     secondUI=reset(t,2);secondReset=t;
     events.push({type:'second-prestige-ui-reset',at:t,...secondUI});
     break;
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
    if(elapsed>=3600)break;
   }
   check(firstReady===6387&&firstReset===6387.1,'first source Prestige changed');
   check(firstUI.after.shards==='1'&&firstUI.after.times===1,'first Prestige reward changed');
   check(p1BoughtAt===null||p1BoughtAt===6387.2,'p1 source time drift');
   check(secondReady===null||secondReset!==null,'second Prestige ready but never clicked');
   if(secondUI){
    check(secondUI.after.times===2,'second original reset not executed');
    check(secondUI.after.lifetimeShards!==firstUI.after.lifetimeShards,'second reset did not award any Shards');
   }
   return {policy,firstReady,firstReset,firstUI,p1BoughtAt,secondReadySinceFirstReset:secondReady,
    secondReset,secondUI,postResetHorizonSeconds:3600,
    secondPrestigeMissingReason:secondReady===null?'not_observed_within_3600_post_reset_game_seconds':null,
    initial:t0,actions,events,checkpoints,final:snapshot(secondReset??maxTime,secondReset===null?3600:Math.round((secondReset-firstReset)*10)/10)};
  },{policy});
  assert.deepEqual(errors,[],'original source page exceptions');
  assert.equal(out.firstReady,previous.firstPrestigeReady);
  assert.equal(out.firstReset,previous.resetAt);
  const frozen=recovery.policies.find(x=>x.policy===policy);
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
  for(const id of ['save-shard','buy-p1'])policies.push(await execute(browser,id));
  assert.deepEqual(policies[0].initial,policies[1].initial);
  assert.deepEqual(policies[0].firstUI,policies[1].firstUI);
  const result={
   game_id:'shark',version_id:sha,scope:'two separate fresh official Chromium histories through first Prestige, 3600-second second cycle and original second Prestige UI if eligible',
   source_sha256_files_checked:56,policy_clock_hz:10,after_first_prestige_horizon_seconds:3600,
   source_start:'official fresh Fish 1 with no player injection',
   model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,policies};
  const summaryFile=path.join(__dirname,'second-prestige-browser-summary.json');
  assert.ok(fs.existsSync(summaryFile),'mandatory source-frozen second Prestige reference missing');
  {
   const frozen=JSON.parse(fs.readFileSync(summaryFile,'utf8'));
   assert.equal(result.version_id,frozen.version_id);
   for(let i=0;i<2;i++){
    const a=result.policies[i],b=frozen.policies[i];
    const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
    for(const k of ['policy','firstReady','firstReset','p1BoughtAt','secondReadySinceFirstReset','secondReset','secondPrestigeMissingReason'])assert.equal(a[k],b[k],k);
    assert.deepEqual(a.actions,b.actions);
    assert.equal(a.checkpoints.length,b.checkpoint_count,'original 120s checkpoint count changed');
    const at120=a.checkpoints.find(x=>x.sinceFirstReset===120);
    assert.ok(at120,'first 120s original checkpoint missing');
    for(const k of ['sharkLevel','s1'])assert.equal(at120[k],b.at_120[k]);
    for(const k of ['totalFish','fishRate'])assert.ok(rel(at120[k],b.at_120[k])<=1e-8,a.policy+' 120s '+k+' drift');
    if(b.beforeSecondReset){
     assert.ok(a.secondUI,'second Prestige source reset vanished');
     for(const k of ['p1','shards','lifetimeShards','sharkLevel','s1','s2','s3','times'])assert.equal(a.secondUI.before[k],b.beforeSecondReset[k],'before second reset '+k);
     for(const k of ['fish','totalFish'])assert.ok(rel(a.secondUI.before[k],b.beforeSecondReset[k])<=1e-8,'before second reset '+k);
    }else assert.equal(a.secondUI,null,'unobserved second Prestige unexpectedly appeared');

    for(const k of ['fish','totalFish','fishRate','shards','lifetimeShards'])assert.ok(rel(a.final[k],b.final[k])<=1e-8,a.policy+' '+k+' drift');
    for(const k of ['sharkLevel','s1','s2','s3','p1','times'])assert.equal(a.final[k],b.final[k],a.policy+' '+k);
   }
  }
  fs.writeFileSync('shark-second-prestige-browser-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('SHARK_SECOND_PRESTIGE_BROWSER='+JSON.stringify(policies.map(x=>({policy:x.policy,firstReady:x.firstReady,firstReset:x.firstReset,p1BoughtAt:x.p1BoughtAt,secondReadySinceFirstReset:x.secondReadySinceFirstReset,secondReset:x.secondReset,actions:x.actions,final:x.final,reset:x.secondUI}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
