'use strict';
// Full official IMR source in Chromium. Fresh getPlayerData start, captured
// original loop() at native 20Hz; compare idle against one original Rank action.
// No monetary state injection; action invokes source RANKS.reset, not UI click.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node first-rank-browser.cjs SOURCE_DIR URL');
const sourceSHA='be018c7d0864c3a9710724ee287075b9a479a822';
const evidence=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='imr');
assert.equal(evidence.length,46);
for(const e of evidence){
 assert.equal(e.comparison_commit,sourceSHA,'wrong original source commit');
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,e.repository_path))).digest('hex'),e.sha256,e.repository_path);
}
const reduced=require('./rank-muscler-investment-90s-samples.json');
async function run(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const setIntervalOriginal=window.setInterval.bind(window);
  let now=Date.now();Date.now=()=>now;
  window.__mineClock={period:null,callback:null,advance(ms){now+=ms}};
  window.setInterval=(f,ms,...args)=>{
   if(typeof f==='function'&&f.name==='loop'){
    window.__mineClock.period=ms;
    window.__mineClock.callback=()=>f(...args);
    return 2147483647;
   }
   return setIntervalOriginal(f,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineClock.callback!==null&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp.massGain!==undefined,{timeout:30000});
  // Original source's 2000ms DOM startup timeout is wall-time, not part of
  // the virtual game clock. Let the original source settle before drive.
  await page.waitForFunction(()=>tmp.start===true,{timeout:12000});
  const out=await page.evaluate((policy)=>{
   const check=(ok,msg)=>{if(!ok)throw Error(msg)};
   check(window.__mineClock.period===1000/20,'original FPS 20 not found');
   check(player.mass.eq(0)&&player.ranks.rank.eq(0),'not clean original player');
   check(player.build.mass_1.amt.eq(0),'not clean Muscler count');
   const snap=sec=>({seconds:sec,mass:player.mass.toString(),rate:tmp.massGain.toString(),
    rank:player.ranks.rank.toString(),muscler:player.build.mass_1.amt.toString(),
    rankAffordable:tmp.ranks.rank.can,rankRequirement:tmp.ranks.rank.req.toString()});
   const initial=snap(0),checkpoints=[],events=[];
   let firstRankAffordable=null,rankBoughtAt=null;
   for(let tick=1;tick<=1800;tick++){
    const seconds=tick/20;
    window.__mineClock.advance(50);
    window.__mineClock.callback();
    if(firstRankAffordable===null&&tmp.ranks.rank.can){
     firstRankAffordable=seconds;
     events.push({type:'rank-affordable',...snap(seconds)});
    }
    if(policy==='first-rank'&&rankBoughtAt===null&&tmp.ranks.rank.can){
     RANKS.reset('rank');
     check(player.ranks.rank.eq(1),'source rank() failed');
     rankBoughtAt=seconds;
     events.push({type:'rank-purchased-source',...snap(seconds)});
    }
    if(tick%20===0)checkpoints.push(snap(seconds));
    check(player.mass.gte(0),'negative mass source state');
   }
   return {policy,source_timing:'native loop, 20 fps, synthetic Date.now',initial,events,firstRankAffordable,rankBoughtAt,
    checkpoints,final:checkpoints.at(-1)};
  },policy);
  assert.deepEqual(errors,[],'uncaught official source browser error');
  assert.equal(out.checkpoints.length,90);
  assert.equal(out.policy==='idle',out.rankBoughtAt===null);
  return out;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const id of ['idle','first-rank'])policies.push(await run(browser,id));
  assert.deepEqual(policies[0].initial,policies[1].initial,'different original initial states');
  const old=Object.fromEntries(reduced.policies.map(x=>[x.config.name,x]));
  const diff=policies.map(x=>{
   const original=x.checkpoints;
   const vm=old[x.policy==='first-rank'?'rank-only':'idle'].checkpoints;
   assert.equal(vm.length,90);
   let maxMassRelativeError=0,maxRateRelativeError=0,rankMismatchCount=0;
   const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
   for(let i=0;i<90;i++){
    assert.equal(original[i].seconds,vm[i].seconds);
    maxMassRelativeError=Math.max(maxMassRelativeError,rel(original[i].mass,vm[i].mass));
    maxRateRelativeError=Math.max(maxRateRelativeError,rel(original[i].rate,vm[i].mass_gain));
    if(original[i].rank!==vm[i].rank)rankMismatchCount++;
   }
   return {policy:x.policy,source_rank_at:x.rankBoughtAt,partial_vm_first_rank:old[x.policy==='first-rank'?'rank-only':'idle'].events.find(e=>e.kind==='rank')?.seconds??null,
    max_mass_relative_error:maxMassRelativeError,max_rate_relative_error:maxRateRelativeError,rank_checkpoint_mismatches:rankMismatchCount};
  });
  const result={game_id:'imr',version_id:sourceSHA,source_files_checked:46,
   evidence_scope:'original full HTML/JS Chromium fresh start, original 20Hz loop, idle and one source Rank action',
   time_basis:'synthetic game seconds, no real player time',horizon_seconds:90,
   source_action:'direct RANKS.reset when source temp rank.can; no original DOM click',
   model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,policies,
   comparison_to_existing_partial_vm:diff};
  const frozen=path.join(__dirname,'first-rank-browser-90s-summary.json');
  assert.ok(fs.existsSync(frozen),'missing mandatory original IMR browser reference');
  {
   const baseline=JSON.parse(fs.readFileSync(frozen,'utf8'));
   assert.equal(baseline.version_id,result.version_id);
   assert.equal(result.source_files_checked,baseline.source_file_count);
   assert.deepEqual(result.comparison_to_existing_partial_vm,baseline.comparison_to_existing_partial_vm);
   assert.equal(result.policies[1].rankBoughtAt,5.1);
   assert.equal(result.comparison_to_existing_partial_vm[1].partial_vm_first_rank,5.05);
   for(let i=0;i<2;i++){
    const a=policies[i],b=baseline.policies[i];
    assert.equal(a.policy,b.policy);
    assert.equal(a.firstRankAffordable,b.firstRankAffordable);
    assert.equal(a.rankBoughtAt,b.rankBoughtAt);
    assert.equal(a.checkpoints.length,b.checkpoint_count);
    for(const k of ['rank','muscler','rankAffordable'])assert.equal(a.final[k],b.final[k]);
    const rel=(x,y)=>Math.abs(Number(x)-Number(y))/Math.max(1,Math.abs(Number(y)));
    for(const k of ['mass','rate','rankRequirement'])assert.ok(rel(a.final[k],b.final[k])<=1e-8,a.policy+' '+k);
   }
  }
  fs.writeFileSync('imr-first-rank-browser-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('IMR_FIRST_RANK_BROWSER='+JSON.stringify({summary:policies.map(x=>({policy:x.policy,firstRankAffordable:x.firstRankAffordable,rankBoughtAt:x.rankBoughtAt,final:x.final})),referenceDifferences:diff}));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
