'use strict';
// Official DodecaDragons fresh-source 3600s comparison of miner-one and miner-buy-max against frozen 600/1200s original source.
// Two original 150ms/500ms timers, plus manual 1 click per second.
// Real HTML onclick handlers for mining, purchasing miners and unlocking Dragon.
// No injected resources, unlocks or loaded saves.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node games/dd/fresh-miner-dragon-browser.cjs SOURCE_DIR URL');
const sha='0ed545495bc779077a41832b24b164e6d85eeaa1';
// Unfrozen 3600-second results are CI artifacts until independently cross-checked.
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='dd');
assert.equal(manifest.length,22);
const sourceDifferences=[];
for(const f of manifest){
 assert.equal(f.comparison_commit,sha,'wrong original GitHub version');
 const actual=crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f.repository_path))).digest('hex');
 if(actual!==f.sha256)sourceDifferences.push({path:f.repository_path,git_original_sha256:actual,deployed_sha256:f.sha256,manifest_status:f.status});
}
assert.deepEqual(sourceDifferences,[{path:'index.html',git_original_sha256:'c9a1f3c77dcc22813365a1bfa545cedfa9eaafbb050126728d6755c294b93208',deployed_sha256:'9cb061ffb924578034e6bf8c0e0d7d905fbb3ad6b75825546213c07e87de6cbd',manifest_status:'CONFLICT'},{path:'scripts/script.js',git_original_sha256:'19986f6bd02ccfbfbf8ccfa43ee457565239eb67b2ad57a3ff5264ce5b441b35',deployed_sha256:'98e504f52209ab05ebf98949c277fc97798b665426ec19dc05a7897631aeebf0',manifest_status:'CONFLICT'}], 'additional source mismatch beyond the two predeclared conflicts');
console.log('DD_SOURCE_PINNED_INDEX_EXCEPTION='+JSON.stringify(sourceDifferences));
async function run(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.route('https://code.jquery.com/jquery-3.6.0.min.js',route=>route.fulfill({status:200,contentType:'application/javascript',path:require.resolve('jquery/dist/jquery.min.js')}));
 await page.addInitScript(()=>{
  const orig=window.setInterval.bind(window);
  const now=Date.now();
  let offset=0;
  Date.now=()=>now+offset;
  window.__nativeTimer={callbacks:{},advance(ms){offset+=ms}};
  window.setInterval=(fn,ms,...args)=>{
   if(typeof fn==='function'&&(fn.name==='updateSmall'||fn.name==='updateLarge')){
    window.__nativeTimer.callbacks[fn.name]={fn:()=>fn(...args),intervalMs:ms};
    return fn.name==='updateSmall'?2147483001:2147483002;
   }
   // Disable the original autosave timer to avoid pollution with test
   // save-data; source autosave is not part of the present experiment.
   if(typeof fn==='function'&&fn.name==='save'&&ms===5000)return 2147483003;
   // Static UI rendering frame work is not gameplay production.
   if(typeof fn==='function'&&fn.name==='renderAuto')return 2147483004;
   return orig(fn,ms,...args);
  };
  // Dev-mode FPS visualization only; not game economy logic.
  window.requestAnimationFrame=()=>0;
 });
 try{
  await page.goto(url,{waitUntil:'load',timeout:30000});
  await page.waitForFunction(()=>typeof game!=='undefined'&&window.__nativeTimer.callbacks.updateSmall&&window.__nativeTimer.callbacks.updateLarge,{timeout:15000});
  const out=await page.evaluate(policy=>{
   const check=(ok,msg)=>{if(!ok)throw Error(msg)};
   const c=window.__nativeTimer.callbacks;
   check(c.updateSmall.intervalMs===150&&c.updateLarge.intervalMs===500,'native timer intervals changed');
   check(game.gold.eq(0)&&game.miners.eq(0)&&game.minerCost.eq(20)&&game.unlocks===0,'not fresh DD original source');
   check(game.goldPerClick.eq(1),'fresh original 1 Gold/click assumption invalid');
   const buttonFor=(onclick)=>[...document.querySelectorAll('button[onclick]')].find(x=>x.getAttribute('onclick')===onclick);
   const mine=buttonFor('produceGold()');
   const miner=document.getElementById('buyMinerButton');
   const bulk=buttonFor('buyMaxMiners()');
   const dragon=document.getElementById('unlockDragonButton');
   check(mine&&miner&&bulk&&dragon,'native DD HTML controls missing');
   for(const [el,call] of [[mine,'produceGold()'],[miner,'buyMiner()'],[bulk,'buyMaxMiners()'],[dragon,'unlockDragon()']])check(el.getAttribute('onclick')===call,'wrong source button '+call);
   const policies={idle:{click:false,miner:'none',dragon:false},'click-only':{click:true,miner:'none',dragon:false},'miner-one':{click:true,miner:'one',dragon:true},'miner-buy-max':{click:true,miner:'bulk',dragon:true},'miner-reinvest':{click:true,miner:'repeat',dragon:true}};
   const cfg=policies[policy];
   check(!!cfg,'unknown policy');
   const snap=sec=>({seconds:sec,gold:game.gold.toString(),goldPerSecond:game.goldPerSecond.toString(),
    goldPerClick:game.goldPerClick.toString(),miners:game.miners.toString(),minerCost:game.minerCost.toString(),
    unlocks:game.unlocks,dragonStage:game.dragonStage,fire:game.fire.toString()});
   const initial=snap(0),events=[],checkpoints=[],calls={click:0,minerSingle:0,minerBulk:0,dragon:0};
   let firstMiner=null,firstDragon=null,firstGold200=null;
   for(let tick=1;tick<=3600*20;tick++){
    const sec=tick/20;
    window.__nativeTimer.advance(50);
    if(tick%3===0)c.updateSmall.fn();
    if(tick%10===0)c.updateLarge.fn();
    if(tick%20===0){
     if(cfg.click){
      const prior=game.gold;
      mine.click();
      check(game.gold.gte(prior),'native Gold mining must not reduce gold');
      calls.click++;
     }
     if(firstGold200===null&&game.gold.gte(200))firstGold200=sec;
     if(cfg.dragon&&firstDragon===null&&game.gold.gte(200)){
      const old=game.unlocks;
      dragon.click();
      check(game.unlocks===old+1,'native original Dragon button did not unlock');
      firstDragon=sec;calls.dragon++;
      events.push({kind:'dragon-dom-unlock',...snap(sec)});
     }
     if(cfg.miner==='one'&&calls.minerSingle===0&&game.gold.gte(game.minerCost)){
      const prev=game.miners;
      miner.click();
      check(game.miners.eq(prev.add(1)),'native miner-once button failed');
      calls.minerSingle++;firstMiner=sec;events.push({kind:'first-miner-dom',...snap(sec)});
     }
     if(cfg.miner==='repeat'&&game.gold.gte(game.minerCost)){
      const prev=game.miners;
      miner.click();
      check(game.miners.eq(prev.add(1)),'native reinvest miner button failed');
      calls.minerSingle++;
      if(firstMiner===null)firstMiner=sec;
      events.push({kind:'miner-dom',...snap(sec)});
     }
     if(cfg.miner==='bulk'&&game.gold.gte(game.minerCost)){
      const prev=game.miners;
      bulk.click();
      calls.minerBulkAttempts=(calls.minerBulkAttempts||0)+1;
      if(game.miners.gt(prev)){
       calls.minerBulk++;
       if(firstMiner===null)firstMiner=sec;
       events.push({kind:'max-miner-dom',...snap(sec)});
      }else{
       calls.minerBulkNoops=(calls.minerBulkNoops||0)+1;
       // The original source's Decimal geometric bulk afford may return
       // zero even while its outer individual minerCost gate is true.
       if(calls.minerBulkNoops<=3)events.push({kind:'max-miner-zero-purchase',...snap(sec)});
      }
     }
     if(tick%20===0)checkpoints.push(snap(sec));
    }
    check(game.gold.gte(0),'native gold negative');
   }
   check(checkpoints.length===3600,'missing source duration');
   return {policy,initial,firstMiner,firstDragon,firstGold200,events,checkpoints,calls,final:checkpoints.at(-1)};
  },policy);
  assert.deepEqual(errors,[],'page errors during fresh original DD '+policy);
  return out;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const names=['miner-one','miner-buy-max'],policies=[];
  for(const name of names)policies.push(await run(browser,name));
  for(const p of policies)assert.deepEqual(p.initial,policies[0].initial,'different official starting states');
  for(const p of policies)assert.equal(p.calls.click,3600);
  const result={game_id:'dd',source_commit:sha,source_first_party_files_sha256_verified:20,source_git_original_html_sha256_exception:sourceDifferences,
   scope:'official fresh Chrome HTML, native 150ms and 500ms game tick callbacks, manual 1 click per game second and original miners/dragon HTML onclick paths',
   synthetic_game_seconds:3600,policy_count:policies.length,
   clock:'virtual 50ms, source original 150ms updateSmall and 500ms updateLarge; non-economic render/autosave skipped',
   model_level:'M2',human_wall_time_play_verified:false,full_normal_ui_visibility_verified:false,
   source_autosave_replay_verified:false,automatic_balance_ready:false,policies};
  // The first 600 seconds MUST reproduce the previously frozen 600s
  // source observation under precisely the same original tick/action order.
  const frozen=JSON.parse(fs.readFileSync(path.join(__dirname,'fresh-miner-dragon-600s-summary.json'),'utf8'));
  assert.equal(frozen.source_commit,sha);
  assert.equal(frozen.policy_checkpoint_count,3000);
  for(const p of policies){
   const prev=frozen.policies.find(x=>x.policy===p.policy);
   assert.ok(prev,'600s baseline missing '+p.policy);
   const at600=p.checkpoints[599];
   const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
   for(const key of ['gold','goldPerSecond','goldPerClick','miners','minerCost','fire'])
    assert.ok(rel(at600[key],prev.final[key])<=1e-8,'first 600s drift '+p.policy+' '+key);
   assert.equal(at600.unlocks,prev.final.unlocks);
   assert.equal(at600.dragonStage,prev.final.dragonStage);
   for(const k of ['firstMiner','firstDragon','firstGold200'])
    assert.equal(p[k],prev[k],'first 600s original milestone drift '+k);
  }
  // Freeze the 1200s source observation separately from the 600s gate.
  const extended=JSON.parse(fs.readFileSync(path.join(__dirname,'fresh-miner-dragon-1200s-summary.json'),'utf8'));
  assert.equal(extended.source_commit,sha);
  assert.equal(extended.full_checkpoint_count,3600);
  assert.equal(extended.stored_every_60s_checkpoint_count,60);
  for(const p of policies){
   const ref=extended.policies.find(x=>x.policy===p.policy);
   assert.ok(ref,'missing frozen 1200s policy '+p.policy);
   const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
   for(const k of ['firstMiner','firstDragon','firstGold200'])assert.equal(p[k],ref[k]);
   assert.equal(p.checkpoints[1199].miners,ref.final.miners);
   assert.equal(ref.checkpoints60s.length,20);
   for(let i=0;i<20;i++){
    const got=p.checkpoints[(i+1)*60-1],want=ref.checkpoints60s[i];
    assert.equal(got.seconds,want.seconds);
    for(const k of ['gold','goldPerSecond','goldPerClick','miners','minerCost','fire'])
     assert.ok(rel(got[k],want[k])<=1e-8,'1200s source drift '+p.policy+' '+got.seconds+' '+k);
    for(const k of ['unlocks','dragonStage'])assert.equal(got[k],want[k]);
   }
  }
  // Freeze both 3600s original browser continuations after 600/1200s gates.
  const long=JSON.parse(fs.readFileSync(path.join(__dirname,'fresh-miner-comparison-3600s-summary.json'),'utf8'));
  assert.equal(long.source_commit,sha);
  assert.equal(long.full_checkpoint_count,7200);
  assert.equal(long.stored_120s_checkpoint_count,60);
  const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
  assert.equal(long.policies.length,2);
  for(const p of policies){
   const q=long.policies.find(x=>x.policy===p.policy);
   assert.ok(q,'missing frozen original comparison policy '+p.policy);
   for(const k of ['firstMiner','firstDragon','firstGold200'])assert.equal(p[k],q[k]);
   assert.deepEqual(p.calls,q.calls);
   assert.equal(q.checkpoints120s.length,30);
   for(let i=0;i<30;i++){
    const actual=p.checkpoints[(i+1)*120-1],expected=q.checkpoints120s[i];
    assert.equal(actual.seconds,expected.seconds);
    for(const k of ['gold','goldPerSecond','goldPerClick','miners','minerCost','fire'])
     assert.ok(rel(actual[k],expected[k])<=1e-8,'original 3600s drift '+p.policy+' '+actual.seconds+' '+k);
    for(const k of ['unlocks','dragonStage'])assert.equal(actual[k],expected[k]);
   }
  }
  fs.writeFileSync('dd-fresh-miner-comparison-3600s-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('DD_FRESH_3600_COMPARISON='+JSON.stringify(policies.map(p=>({policy:p.policy,firstMiner:p.firstMiner,firstDragon:p.firstDragon,firstGold200:p.firstGold200,calls:p.calls,final:p.final}))));
  console.log('DD_NATIVE_GROWTH_120S='+JSON.stringify(policies.map(p=>({policy:p.policy,snapshots:p.checkpoints.filter(x=>x.seconds%120===0)}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
