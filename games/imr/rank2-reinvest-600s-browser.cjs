'use strict';
// Official pinned IMR fresh original Chromium Rank-2 decision experiment.
// First 100s MUST reproduce frozen source DOM Rank + Muscler trajectories.
// After 100s, original button can buy second Rank or leave resources intact.
// No resource or upgrade injections; synthetic original 50ms loop, not human time.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage node games/imr/second-rank-180s-browser.cjs SOURCE_DIR URL');
const sha='be018c7d0864c3a9710724ee287075b9a479a822';
const files=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='imr');
assert.equal(files.length,46);
for(const f of files){
 assert.equal(f.comparison_commit,sha);
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f.repository_path))).digest('hex'),f.sha256,f.repository_path);
}
const original100=require('./rank-muscler-dom-100s-summary.json');
const original180=require('./second-rank-180s-summary.json');
async function run(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const prev=window.setInterval.bind(window);
  let now=Date.now();Date.now=()=>now;
  window.__mineSource={period:null,loop:null,advance(ms){now+=ms}};
  window.setInterval=(fn,period,...args)=>{
   if(typeof fn==='function'&&fn.name==='loop'){
    window.__mineSource.period=period;
    window.__mineSource.loop=()=>fn(...args);
    return 2147483647;
   }
   return prev(fn,period,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__mineSource.loop!==null&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp.massGain!==undefined,{timeout:30000});
  await page.waitForFunction(()=>tmp.start===true,{timeout:12000});
  const out=await page.evaluate(policy=>{
   const check=(ok,m)=>{if(!ok)throw Error(m)};
   check(window.__mineSource.period===50,'original 20Hz source loop changed');
   check(player.mass.eq(0)&&player.ranks.rank.eq(0)&&player.build.mass_1.amt.eq(0),'not original fresh player');
   const rank=document.getElementById('ranks_0'),muscler=document.getElementById('building_btn_mass_1');
   check(rank&&muscler,'native HTML controls missing');
   check(rank.getAttribute('onclick').includes('RANKS.reset'),'native Rank onclick mapping changed');
   check(muscler.getAttribute('onclick').includes('BUILDINGS.buy'),'native Muscler onclick mapping changed');
   const cfg={'rank3-hold':{max:3,buySecond:false},
              'rank3-buy':{max:3,buySecond:true},
              'rank5-hold':{max:5,buySecond:false},
              'rank5-buy':{max:5,buySecond:true}}[policy];
   check(!!cfg,'unknown policy');
   const snap=sec=>({seconds:sec,mass:player.mass.toString(),
    massPerSecond:tmp.massGain.toString(),rank:player.ranks.rank.toString(),
    muscler:player.build.mass_1.amt.toString(),
    rankCan:tmp.ranks.rank.can,musclerCost:BUILDINGS_DATA.mass_1.cost().toString(),
    musclerUnlocked:BUILDINGS_DATA.mass_1.isUnlocked});
   const events=[],snapshots=[],initial=snap(0);
   let firstRankAt=null,secondRankAt=null,secondRankCanAt=null;
   let firstMusclerAt=null,thirdMusclerAt=null,fifthMusclerAt=null;
   const counts={rank:0,muscler:0};let postRank2FirstMusclerAt=null;
   for(let i=1;i<=600*20;i++){
    const sec=i/20;
    window.__mineSource.advance(50);window.__mineSource.loop();
    if(firstRankAt===null&&tmp.ranks.rank.can&&sec<=100){
     const old=player.ranks.rank;
     check(rank.getClientRects().length>0,'first native Rank HTML hidden');
     rank.click();
     check(player.ranks.rank.eq(old.add(1)),'first native Rank HTML did not buy');
     firstRankAt=sec;counts.rank++;events.push({kind:'rank1-dom',at:sec,state:snap(sec)});
    }
    if(sec<=100&&firstRankAt!==null&&player.build.mass_1.amt.lt(cfg.max)&&
       BUILDINGS_DATA.mass_1.isUnlocked&&player.mass.gte(BUILDINGS_DATA.mass_1.cost())){
     const old=player.build.mass_1.amt;
     check(muscler.getClientRects().length>0,'original Muscler HTML hidden');
     muscler.click();
     check(player.build.mass_1.amt.eq(old.add(1)),'native Muscler HTML did not buy');
     counts.muscler++;
     if(firstMusclerAt===null)firstMusclerAt=sec;
     if(player.build.mass_1.amt.eq(3))thirdMusclerAt=sec;
     if(player.build.mass_1.amt.eq(5))fifthMusclerAt=sec;
     events.push({kind:'muscler-dom',at:sec,state:snap(sec)});
    }
    if(sec>100&&secondRankCanAt===null&&tmp.ranks.rank.can&&player.ranks.rank.eq(1))
     secondRankCanAt=sec;
    if(sec>100&&cfg.buySecond&&secondRankAt===null&&tmp.ranks.rank.can&&player.ranks.rank.eq(1)){
     const old=player.ranks.rank;
     check(rank.getClientRects().length>0,'second native Rank HTML hidden');
     rank.click();
     check(player.ranks.rank.eq(old.add(1)),'second native Rank HTML did not buy');
     counts.rank++;secondRankAt=sec;
     events.push({kind:'rank2-dom',at:sec,state:snap(sec)});
    }
    // Post-180 source branch: only the Rank2 purchase policies rebuild
    // Muscler to the same target count through the original visible HTML.
    if(sec>180&&cfg.buySecond&&secondRankAt!==null&&
      player.build.mass_1.amt.lt(cfg.max)&&
      BUILDINGS_DATA.mass_1.isUnlocked&&player.mass.gte(BUILDINGS_DATA.mass_1.cost())){
     const old=player.build.mass_1.amt;
     check(muscler.getClientRects().length>0,'post-Rank2 Muscler DOM hidden');
     muscler.click();
     check(player.build.mass_1.amt.eq(old.add(1)),'post-Rank2 native purchase failed');
     if(postRank2FirstMusclerAt===null)postRank2FirstMusclerAt=sec;
     counts.muscler++;
     events.push({kind:'post-rank2-muscler-dom',at:sec,state:snap(sec)});
    }
    if(i%20===0)snapshots.push(snap(sec));
    check(player.mass.gte(0),'source Mass became negative');
   }
   check(snapshots.length===600,'source replay horizon drift');
   return {policy,initial,firstRankAt,firstMusclerAt,thirdMusclerAt,fifthMusclerAt,
    secondRankCanAt,secondRankAt,postRank2FirstMusclerAt,counts,events,
    snapshots,at100:snapshots[99],at180:snapshots[179],final:snapshots[599]};
  },policy);
  assert.deepEqual(errors,[],'source JS page errors '+policy);
  const reference=original100.policies.find(x=>x.policy==='rank-muscler-'+(policy.startsWith('rank3')?'3':'5'));
  assert.ok(reference,'missing frozen 100s source trajectory');
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(const k of ['firstMusclerAt','thirdMusclerAt','fifthMusclerAt'])
   assert.equal(out[k],reference[k],'100s first-policy milestone drift '+k);
  assert.equal(out.firstRankAt,reference.rankBoughtAt);
  for(const k of ['mass','massPerSecond','musclerCost'])
   assert.ok(rel(out.at100[k],reference.final[k])<=1e-8,'100s frozen policy drift '+policy+' '+k);
  for(const k of ['rank','muscler','rankCan','musclerUnlocked'])
   assert.equal(out.at100[k],reference.final[k],'100s frozen source state drift '+policy+' '+k);
  assert.equal(out.counts.muscler,Number(reference.final.muscler)*(policy.endsWith('-buy')?2:1), 'cumulative original DOM purchase count differs from held Muscler');
  return out;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const policies=[];
  for(const name of ['rank3-hold','rank3-buy','rank5-hold','rank5-buy'])policies.push(await run(browser,name));
  for(const p of policies)assert.deepEqual(p.initial,policies[0].initial);
  for(const k of [3,5]){
   const hold=policies.find(x=>x.policy==='rank'+k+'-hold');
   const buy=policies.find(x=>x.policy==='rank'+k+'-buy');
   assert.deepEqual(hold.at100,buy.at100,'same source 100s state differs');
   assert.equal(hold.secondRankAt,null);
   assert.equal(hold.final.rank,'1','hold cannot buy another Rank');
   assert.equal(buy.final.rank,'2','Rank2 source must persist');
   assert.equal(buy.final.muscler,String(k),'Rank2 post180 source Muscler rebuild missing');
   assert.equal(buy.counts.rank,1+(buy.secondRankAt===null?0:1));
   assert.equal(buy.counts.muscler,2*k);
  }
  const result={game_id:'imr',version_id:sha,source_sha256_files_checked:46,
    scope:'fresh Chromium 20Hz Rank1 Muscler3/5 then Rank2 at 100.05 or hold; Rank2 buy policy reinvests Muscler after 180s',
    time_basis:'synthetic source 50ms game ticks',horizon_game_seconds:600,
    fixed_first_100s_reference:'games/imr/rank-muscler-dom-100s-summary.json',
    fixed_first_180s_reference:'games/imr/second-rank-180s-summary.json',
    model_level:'M2',normal_human_play_verified:false,automatic_balance_ready:false,
    policies};
  const frozen=original180;
  assert.equal(frozen.version_id,sha);
  assert.equal(frozen.horizon_game_seconds,180);
  assert.equal(frozen.policies.length,4);
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(let i=0;i<4;i++){
   const a=policies[i],z=frozen.policies[i];
   assert.equal(a.policy,z.policy);
   assert.deepEqual(a.at100,z.at100);
   for(const k of ['firstRankAt','secondRankCanAt','secondRankAt'])assert.equal(a[k],z[k],a.policy+' '+k);
   assert.equal(a.counts.rank,z.counts.rank);
   // The original 180s has only the first Muscler purchases. Later
   // reinvestments change the total counts but do not alter the first 180s.
   assert.ok(a.counts.muscler>=z.counts.muscler);
   assert.deepEqual(a.at180,z.final);
   for(const at of ['at100']){
    for(const k of ['mass','massPerSecond','musclerCost'])assert.ok(rel(a[at][k],z[at][k])<=1e-8,'original state '+a.policy+' '+at+' '+k);
    for(const k of ['rank','muscler','rankCan','musclerUnlocked'])assert.equal(a[at][k],z[at][k],a.policy+' '+at+' '+k);
   }
  }
  const observed=JSON.parse(fs.readFileSync(path.join(__dirname,'rank2-reinvest-600s-summary.json'),'utf8'));
  assert.equal(observed.version_id,sha);
  assert.equal(observed.source_sha256_files_checked,46);
  assert.equal(observed.horizon_game_seconds,600);
  assert.equal(observed.policies.length,4);
  const diff=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(const a of policies){
   const b=observed.policies.find(x=>x.policy===a.policy);
   assert.ok(b,'missing pinned 600s source policy '+a.policy);
   for(const field of ['firstRankAt','secondRankAt','secondRankCanAt','postRank2FirstMusclerAt'])assert.equal(a[field],b[field]);
   assert.deepEqual(a.counts,b.counts);
   for(const checkpoint of ['at100','at180','final']){
    for(const k of ['mass','massPerSecond','musclerCost'])
     assert.ok(diff(a[checkpoint][k],b[checkpoint][k])<=1e-8,'original 600s drift '+a.policy+' '+checkpoint+' '+k);
    for(const k of ['rank','muscler','rankCan','musclerUnlocked'])
     assert.equal(a[checkpoint][k],b[checkpoint][k]);
   }
  }
  fs.writeFileSync('imr-rank2-600s-reinvest-result.json',JSON.stringify(result,null,2)+'\n');
  console.log('IMR_NATIVE_RANK2_600S_REINVEST='+JSON.stringify(policies.map(p=>({
    policy:p.policy,firstRankAt:p.firstRankAt,secondRankCanAt:p.secondRankCanAt,
    secondRankAt:p.secondRankAt,counts:p.counts,at100:p.at100,at180:p.at180,postRank2FirstMusclerAt:p.postRank2FirstMusclerAt,final:p.final
  }))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
