'use strict';
// Official 46-hash IMR Chromium original 20Hz loop from a fresh player.
// Buy Rank and Muscler through original DOM click handlers; no player
// injections (unlike the earlier partial VM's controlled quote state).
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage node games/imr/rank-muscler-dom-browser.cjs SOURCE_DIR URL');
const sha='be018c7d0864c3a9710724ee287075b9a479a822';
const files=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='imr');
assert.equal(files.length,46);
for(const f of files){
 assert.equal(f.comparison_commit,sha);
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,f.repository_path))).digest('hex'),f.sha256,f.repository_path);
}
const reference=require('./first-rank-browser-90s-summary.json');
async function runPolicy(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const prev=window.setInterval.bind(window);
  let now=Date.now();Date.now=()=>now;
  window.__source={period:null,callback:null,tick(ms){now+=ms}};
  window.setInterval=(fn,period,...args)=>{
   if(typeof fn==='function'&&fn.name==='loop'){
    window.__source.period=period;
    window.__source.callback=()=>fn(...args);
    return 2147483647;
   }
   return prev(fn,period,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'load'});
  await page.waitForFunction(()=>window.__source.callback!==null&&typeof player!=='undefined'&&typeof tmp!=='undefined'&&tmp.massGain!==undefined,{timeout:30000});
  await page.waitForFunction(()=>tmp.start===true,{timeout:12000});
  const data=await page.evaluate((policy)=>{
   const check=(x,m)=>{if(!x)throw Error(m)};
   check(window.__source.period===50,'source loop period is not 50ms');
   check(player.mass.eq(0)&&player.ranks.rank.eq(0)&&player.build.mass_1.amt.eq(0),'not original fresh player');
   const capture=(sec)=>({seconds:sec,mass:player.mass.toString(),massPerSecond:tmp.massGain.toString(),rank:player.ranks.rank.toString(),muscler:player.build.mass_1.amt.toString(),rankCan:tmp.ranks.rank.can,musclerCost:BUILDINGS_DATA.mass_1.cost().toString(),musclerUnlocked:BUILDINGS_DATA.mass_1.isUnlocked});
   const initial=capture(0);
   const events=[],snapshots=[],counts={rank:0,muscler:0};
   let rankCanAt=null,rankBoughtAt=null,firstMusclerAt=null,thirdMusclerAt=null,fifthMusclerAt=null;
   const rankButton=document.getElementById('ranks_0'),musclerButton=document.getElementById('building_btn_mass_1');
   check(rankButton&&musclerButton,'actual original HTML rank/muscler buttons missing');
   check(rankButton.getAttribute('onclick').includes("RANKS.reset"),'Rank DOM does not call native source');
   check(musclerButton.getAttribute('onclick').includes("BUILDINGS.buy"),'Muscler DOM does not call native source');
   const limits={'idle':0,'rank-only':0,'rank-muscler-1':1,'rank-muscler-3':3,'rank-muscler-5':5,'delayed10-muscler-3':3};
   const maxMuscler=limits[policy];
   check(maxMuscler!==undefined,'unknown policy');
   const wantsRank=policy!=='idle';
   for(let i=1;i<=100*20;i++){
    const sec=i/20;
    window.__source.tick(50);window.__source.callback();
    if(rankCanAt===null&&tmp.ranks.rank.can){
     rankCanAt=sec;events.push({kind:'rank-eligible',...capture(sec)});
    }
    if(wantsRank&&rankBoughtAt===null&&sec>=(policy==='delayed10-muscler-3'?10:0)&&tmp.ranks.rank.can){
     const old=player.ranks.rank;
     const domVisible=rankButton.getClientRects().length>0;
     rankButton.click();
     check(player.ranks.rank.eq(old.add(1)),'real Rank HTML onclick did not buy');
     counts.rank++;
     rankBoughtAt=sec;events.push({kind:'rank-dom-click',domVisible,...capture(sec)});
    }
    if(rankBoughtAt!==null&&maxMuscler>0&&player.build.mass_1.amt.lt(maxMuscler)&&BUILDINGS_DATA.mass_1.isUnlocked&&player.mass.gte(BUILDINGS_DATA.mass_1.cost())){
     const old=player.build.mass_1.amt;
     const domVisible=musclerButton.getClientRects().length>0;
     musclerButton.click();
     check(player.build.mass_1.amt.eq(old.add(1)),'real Muscler HTML onclick did not buy');
     counts.muscler++;
     if(firstMusclerAt===null)firstMusclerAt=sec;
     if(player.build.mass_1.amt.eq(3)&&thirdMusclerAt===null)thirdMusclerAt=sec;
     if(player.build.mass_1.amt.eq(5)&&fifthMusclerAt===null)fifthMusclerAt=sec;
     events.push({kind:'muscler-dom-click',domVisible,...capture(sec)});
    }
    if(i%20===0)snapshots.push(capture(sec));
    check(player.mass.gte(0),'original player mass became negative');
   }
   return {policy,initial,rankCanAt,rankBoughtAt,firstMusclerAt,thirdMusclerAt,fifthMusclerAt,counts,
    snapshots,events,final:snapshots.at(-1)};
  },policy);
  assert.deepEqual(errors,[],policy+' original uncaught source page errors');
  assert.equal(data.snapshots.length,100);
  assert.equal(data.rankCanAt,5.1,'first Rank can timestamp changed from source 90s baseline');
  assert.equal(data.policy==='idle',data.rankBoughtAt===null);
  assert.equal(Number(data.final.muscler),data.counts.muscler);
  return data;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const names=['idle','rank-only','rank-muscler-1','rank-muscler-3','rank-muscler-5','delayed10-muscler-3'];
  const policies=[];
  for(const p of names)policies.push(await runPolicy(browser,p));
  const initial=JSON.stringify(policies[0].initial);
  for(const p of policies)assert.equal(JSON.stringify(p.initial),initial,'policy not isolated in original fresh player');
  assert.equal(policies[0].final.rank,'0');
  for(const p of policies.slice(1))assert.equal(p.final.rank,'1','more than one Rank or no Rank');
  assert.equal(policies[1].final.muscler,'0');
  const byName=Object.fromEntries(policies.map(p=>[p.policy,p]));
  for(const n of [1,3,5])assert.equal(byName['rank-muscler-'+n].final.muscler,String(n),'source failed to buy target Muscler count');
  const compare=reference.policies.find(p=>p.policy==='first-rank');
  const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  assert.ok(rel(byName['rank-only'].snapshots[89].mass,compare.final.mass)<=1e-8,'source DOM 90s Rank differs from native function source baseline');
  const baseline=byName['rank-only'].snapshots;
  function breakeven(row){
   if(row.counts.muscler===0)return null;
   const lastBuy=row.events.filter(e=>e.kind==='muscler-dom-click')[0];
   if(!lastBuy)return null;
   for(let i=Math.ceil(lastBuy.seconds)-1;i<100;i++){
    if(Number(row.snapshots[i].mass)>=Number(baseline[i].mass))return i+1;
   }
   return null;
  }
  const allDomActions=policies.flatMap(p=>p.events.filter(x=>x.kind.endsWith('dom-click')));
  assert.equal(allDomActions.length,17,'native visible click event count changed');
  assert.equal(allDomActions.filter(x=>!x.domVisible).length,0,'native purchase clicked hidden DOM controls');
  const out={game_id:'imr',version_id:sha,source_sha256_checked:46,
   scope:'official source from fresh original player, 20Hz full loop, native HTML onclick rank and muscler',
   time_basis:'synthetic 20Hz game time; DOM click invoked by scripted 20Hz policy',
   horizon_seconds:100,model_level:'M2',human_wall_clock_verified:false,
   original_ui_dom_clicked:true,original_controls_have_visible_layout:true,offline_verified:false,
   automatic_balance_ready:false,policies,
   comparisons:policies.map(p=>({policy:p.policy,rankAt:p.rankBoughtAt,
     firstMusclerAt:p.firstMusclerAt,thirdMusclerAt:p.thirdMusclerAt,fifthMusclerAt:p.fifthMusclerAt,
     massBreakevenVsRankOnlyWholeSeconds:breakeven(p),
     final:p.final}))};
  const frozen=path.join(__dirname,'rank-muscler-dom-100s-summary.json');
  assert.ok(fs.existsSync(frozen),'mandatory original source DOM Rank/Muscler reference missing');
  {
   const expected=JSON.parse(fs.readFileSync(frozen,'utf8'));
   assert.equal(expected.version_id,sha);
   assert.equal(expected.policy_snapshot_count,600);
   assert.deepEqual(out.comparisons,expected.comparisons,'source policy crossovers and final balances drift');
   assert.equal(expected.policies.length,policies.length);
   for(let i=0;i<policies.length;i++){
    const a=policies[i],b=expected.policies[i];
    assert.equal(a.policy,b.policy);
    for(const field of ['rankCanAt','rankBoughtAt','firstMusclerAt','thirdMusclerAt','fifthMusclerAt'])assert.equal(a[field],b[field],a.policy+' '+field);
    assert.deepEqual(a.counts,b.counts);
    assert.equal(a.snapshots.length,b.snapshot_count);
    for(const k of ['mass','massPerSecond','musclerCost'])assert.ok(rel(a.final[k],b.final[k])<=1e-8,a.policy+' '+k);
    for(const k of ['rank','muscler','rankCan','musclerUnlocked'])assert.equal(a.final[k],b.final[k],a.policy+' '+k);
   }
  }
  fs.writeFileSync('imr-rank-muscler-dom-result.json',JSON.stringify(out,null,2)+'\n');
  console.log('IMR_RANK_MUSCLER_DOM='+JSON.stringify(out.comparisons));
  console.log('IMR_NATIVE_BUTTON_VISIBILITY='+JSON.stringify(policies.map(p=>({policy:p.policy,events:p.events.filter(x=>x.kind.endsWith('dom-click')).map(x=>({kind:x.kind,seconds:x.seconds,domVisible:x.domVisible}))}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
