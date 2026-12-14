'use strict';
// Official DodecaDragons fresh original 3600s source DOM Fire/Alchemy unlock paths after 600s investment.
// Two original 150ms/500ms timers, plus manual 1 click per second.
// Real HTML onclick handlers for mining, purchasing miners and unlocking Dragon.
// No injected resources, unlocks or loaded saves.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node games/dd/fresh-miner-dragon-browser.cjs SOURCE_DIR URL');
const sha='0ed545495bc779077a41832b24b164e6d85eeaa1';
// New Fire/Alchemy source outcomes are CI artifacts until original browser checks complete.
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
   const policies={'save-only':{click:true,miner:'repeat',dragon:true,fire:false},'fire-upgrades':{click:true,miner:'repeat',dragon:true,fire:true}};
   const cfg=policies[policy];
   check(!!cfg,'unknown policy');
   const snap=sec=>({seconds:sec,gold:game.gold.toString(),goldPerSecond:game.goldPerSecond.toString(),
    goldPerClick:game.goldPerClick.toString(),miners:game.miners.toString(),minerCost:game.minerCost.toString(),
    fireUpgradesBought:[1,2,3,4,5].map(i=>game['fireUpgrade'+i+'Bought'].toString()),
    unlocks:game.unlocks,dragonStage:game.dragonStage,fire:game.fire.toString()});
   const initial=snap(0),events=[],checkpoints=[],calls={click:0,minerSingle:0,minerBulk:0,dragon:0,fireUnlock:0,alchemyUnlock:0,fireUpgrades:[0,0,0,0,0]};
   let firstMiner=null,firstDragon=null,firstGold200=null;
   let fireUnlockedAt=null,alchemyAt=null,firstAlchemyGoldAt=null;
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
     if(cfg.miner==='repeat'&&sec<=600&&game.gold.gte(game.minerCost)){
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
     if(sec>600&&cfg.fire){
      const fireUnlock=buttonFor('buyFireUpgrades()');
      const alchemyUnlock=buttonFor('unlockAlchemy()');
      check(fireUnlock&&alchemyUnlock,'official source Fire/Alchemy DOM missing');
      if(fireUnlockedAt===null&&game.gold.gte(5000)){
       const prev=game.unlocks;
       fireUnlock.click();
       check(game.unlocks===prev+1&&game.unlocks===2,'native Fire unlock failed');
       fireUnlockedAt=sec;calls.fireUnlock++;
       events.push({kind:'fire-upgrades-unlocked',...snap(sec)});
      }
      if(fireUnlockedAt!==null){
       for(const i of [1,2,3,4,5]){
        const cost=game['fireUpgrade'+i+'Cost'];
        const bought=game['fireUpgrade'+i+'Bought'];
        check(cost!==undefined&&bought!==undefined,'original Fire upgrade missing '+i);
        if(bought.lt(8)&&game.fire.gte(cost)){
         const btn=buttonFor('buyFireUpgrade('+i+')');
         check(btn,'original Fire upgrade DOM button missing '+i);
         btn.click();
         check(game['fireUpgrade'+i+'Bought'].eq(bought.add(1)),'native Fire upgrade DOM purchase failed '+i);
         calls.fireUpgrades[i-1]++;
         events.push({kind:'fire-upgrade-dom',upgrade:i,...snap(sec)});
        }
       }
      }
      if(firstAlchemyGoldAt===null&&game.gold.gte(2e7))firstAlchemyGoldAt=sec;
      if(fireUnlockedAt!==null&&alchemyAt===null&&game.gold.gte(2e7)){
       const prev=game.unlocks;
       alchemyUnlock.click();
       check(game.unlocks===prev+1&&game.unlocks===3,'Alchemy original DOM unlock failed');
       alchemyAt=sec;calls.alchemyUnlock++;
       events.push({kind:'alchemy-dom-unlock',...snap(sec)});
      }
     }
     if(tick%20===0)checkpoints.push(snap(sec));
    }
    check(game.gold.gte(0),'native gold negative');
   }
   check(checkpoints.length===3600,'missing source duration');
   return {policy,initial,firstMiner,firstDragon,firstGold200,fireUnlockedAt,firstAlchemyGoldAt,alchemyAt,events,checkpoints,calls,final:checkpoints.at(-1)};
  },policy);
  assert.deepEqual(errors,[],'page errors during fresh original DD '+policy);
  return out;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const names=['save-only','fire-upgrades'],policies=[];
  for(const name of names)policies.push(await run(browser,name));
  for(const p of policies)assert.deepEqual(p.initial,policies[0].initial,'different official starting states');
  for(const p of policies)assert.equal(p.calls.click,3600);
  const result={game_id:'dd',source_commit:sha,source_first_party_files_sha256_verified:20,source_git_original_html_sha256_exception:sourceDifferences,
   scope:'official fresh Chrome HTML, native 150ms and 500ms game tick callbacks, manual 1 click per game second and original miners/dragon HTML onclick paths',
   synthetic_game_seconds:3600,policy_count:policies.length,
   clock:'virtual 50ms, source original 150ms updateSmall and 500ms updateLarge; non-economic render/autosave skipped',
   model_level:'M2',human_wall_time_play_verified:false,full_normal_ui_visibility_verified:false,
   source_autosave_replay_verified:false,automatic_balance_ready:false,policies};
  // All candidate policies must reproduce the original first 600 game
  // seconds before any Fire upgrades are unlocked or purchased.
  const first=JSON.parse(fs.readFileSync(path.join(__dirname,'fresh-miner-dragon-600s-summary.json'),'utf8'));
  const prior=first.policies.find(x=>x.policy==='miner-reinvest');
  assert.ok(prior&&first.source_commit===sha);
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(const p of policies){
   const at=p.checkpoints[599];
   assert.equal(at.seconds,600);
   for(const k of ['gold','goldPerSecond','goldPerClick','miners','minerCost','fire'])
    assert.ok(rel(at[k],prior.final[k])<=1e-8,'600s original source drift '+p.policy+' '+k);
   for(const k of ['unlocks','dragonStage'])assert.equal(at[k],prior.final[k]);
   for(const k of ['firstMiner','firstDragon'])assert.equal(p[k],prior[k]);
   // Frozen 600s summary did not contain firstGold200, so do not
   // compare its missing property to an observed native browser event.
   assert.equal(p.calls.click,3600);
   assert.equal(p.calls.minerSingle,62);
  }
  const unchanged=JSON.parse(fs.readFileSync(path.join(__dirname,'fresh-cutoff-sweep-3600s-summary.json'),'utf8'));
  const benchmark=unchanged.policies.find(x=>x.policy==='cutoff600');
  assert.ok(benchmark&&unchanged.source_commit===sha);
  const saving=policies.find(x=>x.policy==='save-only');
  for(const k of ['gold','goldPerSecond','goldPerClick','miners','minerCost','fire'])
   assert.ok(rel(saving.final[k],benchmark.final[k])<=1e-8,'source no-Fire save-only drift '+k);
  assert.equal(saving.final.unlocks,benchmark.final.unlocks);
  assert.equal(saving.fireUnlockedAt,null);
  assert.equal(saving.alchemyAt,null);
  // Require every frozen original 120-second source milestone to replay.
  const observed=JSON.parse(fs.readFileSync(path.join(__dirname,'fresh-fire-alchemy-3600s-summary.json'),'utf8'));
  assert.equal(observed.source_commit,sha);
  assert.equal(observed.horizon_seconds,3600);
  assert.equal(observed.full_checkpoint_count,7200);
  assert.equal(observed.stored_120s_checkpoint_count,60);
  assert.equal(observed.policies.length,2);
  const close=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)))<=1e-8;
  for(const p of policies){
   const frozen=observed.policies.find(x=>x.policy===p.policy);
   assert.ok(frozen,'missing original Fire/Alchemy source policy '+p.policy);
   for(const key of ['firstMiner','firstDragon','firstGold200','fireUnlockedAt','firstAlchemyGoldAt','alchemyAt'])
    assert.equal(p[key],frozen[key],p.policy+' source milestone '+key);
   assert.deepEqual(p.calls,frozen.calls);
   assert.equal(frozen.checkpoints120s.length,30);
   for(let i=0;i<30;i++){
    const actual=p.checkpoints[(i+1)*120-1],wanted=frozen.checkpoints120s[i];
    assert.equal(actual.seconds,wanted.seconds);
    for(const key of ['gold','goldPerSecond','goldPerClick','miners','minerCost','fire'])
     assert.ok(close(actual[key],wanted[key]),p.policy+' source drift '+actual.seconds+' '+key);
    for(const key of ['unlocks','dragonStage'])
     assert.equal(actual[key],wanted[key]);
    assert.deepEqual(actual.fireUpgradesBought,wanted.fireUpgradesBought);
   }
  }
  fs.writeFileSync('dd-fresh-fire-alchemy-3600s-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('DD_FRESH_3600_FIRE_ALCHEMY='+JSON.stringify(policies.map(p=>({policy:p.policy,firstMiner:p.firstMiner,firstDragon:p.firstDragon,fireUnlockedAt:p.fireUnlockedAt,firstAlchemyGoldAt:p.firstAlchemyGoldAt,alchemyAt:p.alchemyAt,calls:p.calls,final:p.final}))));
  console.log('DD_NATIVE_GROWTH_120S='+JSON.stringify(policies.map(p=>({policy:p.policy,snapshots:p.checkpoints.filter(x=>x.seconds%120===0)}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
