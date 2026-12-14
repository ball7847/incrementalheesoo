'use strict';
// Calculator Evolution official 1.1.37 built original HTML/JS in Chromium.
// Synthetic 33ms native game loop, native Program onclick UI with no injected
// money/base/CPU, compare fresh program scheduling alternatives.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3];
assert.ok(root&&url,'usage: node games/ce/original-program-900s-browser.cjs PINNED_DIR URL');
const sha='5915cc2917923b8c7c5e646c5304a7ae9db3379f';
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='ce');
assert.equal(manifest.length,13);
for(const x of manifest){
 assert.equal(x.comparison_commit,sha);
 assert.equal(crypto.createHash('sha256').update(fs.readFileSync(path.join(root,x.repository_path))).digest('hex'),x.sha256,'CE source SHA '+x.repository_path);
}
async function run(browser,policy){
 const page=await browser.newPage(),errors=[];
 page.on('pageerror',e=>errors.push(String(e)));
 await page.addInitScript(()=>{
  const RealDate=window.Date;let fakeNow=RealDate.now();
  function GameDate(...args){return args.length?new RealDate(...args):new RealDate(fakeNow)}
  GameDate.prototype=RealDate.prototype;
  GameDate.now=()=>fakeNow;
  GameDate.parse=RealDate.parse;
  GameDate.UTC=RealDate.UTC;
  window.Date=GameDate;
  const prev=window.setInterval.bind(window);
  window.__nativeLoop={callback:null,period:null,advance(ms){fakeNow+=ms}};
  window.setInterval=(fn,ms,...args)=>{
   if(typeof fn==='function'&&String(fn).includes('calcAll(dt)')){
    window.__nativeLoop.period=ms;window.__nativeLoop.callback=()=>fn(...args);
    return 2147483601;
   }
   if(typeof fn==='function'&&String(fn).includes('save()')&&ms===20000)return 2147483602;
   return prev(fn,ms,...args);
  };
 });
 try{
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});
  try{
   await page.waitForFunction(()=>window.__nativeLoop.callback!==null&&typeof game!=='undefined'&&typeof calcAll==='function'&&document.querySelectorAll('#programs .program').length>=3,{timeout:16000});
  }catch(err){
   const diag=await page.evaluate(()=>({title:document.title,readyState:document.readyState,
    loopFound:window.__nativeLoop.callback!==null,period:window.__nativeLoop.period,
    gamePresent:typeof game!=='undefined',appLoaded:typeof calcAll==='function',
    programButtons:[...document.querySelectorAll('#programs .program')].map(x=>x.getAttribute('onclick')),
    body:document.body.innerText.slice(0,600)}));
   console.log('CE_SOURCE_BROWSER_DIAGNOSTIC='+JSON.stringify({diag,errors}));
   throw err;
  }
  const output=await page.evaluate(policy=>{
   const check=(ok,msg)=>{if(!ok)throw Error(msg)};
   check(window.__nativeLoop.period===33,'original source 33ms clock changed');
   check(game.number.eq(0)&&game.money.eq(0)&&game.base.eq(2)&&game.digits.eq(1),'CE fresh original number/money/base/digit mismatch');
   check(game.shopBought.every(x=>x===0),'unexpected source shop levels');
   const btn=(n)=>document.querySelector('#programs .program[onclick="activeProgram('+n+');"]');
   for(const n of [0,1,2])check(btn(n)&&btn(n).getAttribute('onclick')==='activeProgram('+n+');','missing original program UI '+n);
   const snapshot=(t)=>({seconds:t,number:game.number.toString(),money:game.money.toString(),base:game.base.toString(),digits:game.digits.toString(),
    active:game.programActive.slice(0,3).map(Number),cpuHz:calcCPU().toString(),moneyPerSecond:calcMoneyGain().toString(),
    firstCpuUpgrade:game.shopBought[5],firstBaseUpgrade:game.shopBought[0],runtime:game.gameSpeed});
   const initial=snapshot(0),events=[],checkpoints=[];
   const policies={
    'idle':[],
    'increment-only':[0],
    'mine-only':[1],
    'alternate-inc-mine':[0,1],
    'rotate-inc-memory-mine':[0,2,1]
   };
   const schedule=policies[policy];check(schedule!==undefined,'unexpected schedule');
   let slot=-1,firstMoneyPositive=null,firstDigitTwo=null;
   const switchProgram=(n,t)=>{
    if(slot===n)return;
    const element=btn(n);
    const before=game.programActive[n];
    const visible=element.getClientRects().length>0;
    element.click();
    check(game.programActive[n]!==before,'original program button refused toggle');
    events.push({kind:'program-dom-click',program:n,at:t,visible,active:game.programActive.slice(0,3).map(Number)});
    slot=n;
   };
   if(schedule.length)switchProgram(schedule[0],0);
   for(let i=1;i<=909*30;i++){
    if(schedule.length>1&&i>1&&(i-1)%30===0){
     const next=schedule[Math.floor((i-1)/30)%schedule.length];
     switchProgram(next,(i-1)*0.033);
    }
    window.__nativeLoop.advance(33);
    window.__nativeLoop.callback();
    const sec=i*0.033;
    if(firstMoneyPositive===null&&game.money.gt(0))firstMoneyPositive=Number(sec.toFixed(3));
    if(firstDigitTwo===null&&game.digits.gte(2))firstDigitTwo=Number(sec.toFixed(3));
    if(i%30===0)checkpoints.push(snapshot(Number(sec.toFixed(3))));
    check(game.money.gte(0),'source money negative');
   }
   return {policy,initial,events,firstMoneyPositive,firstDigitTwo,checkpoints,final:checkpoints.at(-1)};
  },policy);
  assert.deepEqual(errors,[],'source page errors '+policy);
  assert.equal(output.checkpoints.length,909);
  return output;
 }finally{await page.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const ids=['alternate-inc-mine','rotate-inc-memory-mine'],policies=[];
  for(const id of ids)policies.push(await run(browser,id));
  for(const p of policies)assert.deepEqual(p.initial,policies[0].initial,'fresh source player diverged');
  const report={game_id:'ce',version_id:sha,first_party_source_files_checked:13,
   scope:'official fresh Chromium CE 33ms full loop; 2 early pinned program schedules extended to 899.91 synthetic seconds',
   time_basis:'synthetic 33ms source clock, 909 times 30 ticks = 899.91 game seconds',
   schedule_switch_interval_ticks:30,model_level:'M2-original-browser-reference',normal_human_play_verified:false,
   browser_render_and_source_timer_crosscheck:true,save_offline_verified:false,automatic_balance_ready:false,policies};
  const frozen=path.join(__dirname,'program-schedules-browser-summary.json');
  assert.ok(fs.existsSync(frozen),'mandatory frozen original CE Chromium program policies missing');
  {
   const expected=JSON.parse(fs.readFileSync(frozen,'utf8'));
   assert.equal(expected.version_id,sha);
   assert.equal(expected.source_sha256_files_checked,13);
   assert.equal(expected.checkpoint_count_per_policy,90);
   assert.equal(expected.observed_end_seconds,89.1);
   assert.equal(expected.policies.length,5);
   const rel=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
   for(const a of policies){
    const b=expected.policies.find(x=>x.policy===a.policy);
    assert.ok(b,'missing reference');
    assert.equal(a.policy,b.policy);
    assert.equal(a.events.filter(x=>x.at<89.1).length,b.event_count);
    // Early null is censored at 89.1s, not a claim of never progressing.
    for(const field of ['firstMoneyPositive','firstDigitTwo']){
     if(b[field]===null)assert.ok(a[field]===null||a[field]>89.1,field+' early censored event drift');
     else assert.equal(a[field],b[field],field+' early event drift');
    }
    assert.equal(a.events.filter(x=>x.at<89.1).length,b.event_count);
    for(const k of ['number','money','base','digits','cpuHz','moneyPerSecond'])assert.ok(rel(a.checkpoints[89][k],b.final[k])<=1e-8,a.policy+' 89.1s '+k);
    assert.deepEqual(a.checkpoints[89].active,b.final.active);
    assert.equal(a.checkpoints.length,909);
   }
  }
  // Strictly reproduce both prior original 299.97s browser paths
  // at checkpoint 303 before interpreting 899.91s extension.
  const ref=JSON.parse(fs.readFileSync(path.join(__dirname,'original-program-300s-summary.json'),'utf8'));
  assert.equal(ref.version_id,sha);
  assert.equal(ref.checkpoint_count_per_policy,303);
  assert.equal(ref.ticks_per_policy,9090);
  assert.equal(ref.policies.length,2);
  const tol=(a,b)=>Math.abs(Number(a)-Number(b))/Math.max(1,Math.abs(Number(b)));
  for(const p of policies){
   const prior=ref.policies.find(x=>x.policy===p.policy);
   assert.ok(prior,'original CE first 299.97s policy absent');
   const at=p.checkpoints[302];
   assert.equal(at.seconds,299.97);
   for(const k of ['number','money','base','digits','cpuHz','moneyPerSecond'])
    assert.ok(tol(at[k],prior.final[k])<=1e-8,'first 299.97s source drift '+p.policy+' '+k);
   assert.deepEqual(at.active,prior.final.active);
   assert.equal(p.events.filter(x=>x.at<299.97).length,prior.eventCount);
   for(const key of ['firstMoneyPositive','firstDigitTwo']){
    if(prior[key]===null)assert.ok(p[key]===null||p[key]>299.97,'source right-censored milestone changed');
    else assert.equal(p[key],prior[key],key+' first source event drift');
   }
   assert.equal(p.checkpoints.length,909);
  }
  // Freeze source 899.91s outcomes only after the independent 299.97s
  // game-state checkpoint regression above succeeds.
  const observed=JSON.parse(fs.readFileSync(path.join(__dirname,'original-program-900s-summary.json'),'utf8'));
  assert.equal(observed.version_id,sha);
  assert.equal(observed.horizon_ticks_per_policy,27270);
  assert.equal(observed.horizon_game_seconds,899.91);
  assert.equal(observed.checkpoint_count_per_policy,909);
  assert.equal(observed.policies.length,2);
  for(const a of policies){
   const b=observed.policies.find(x=>x.policy===a.policy);
   assert.ok(b,'missing source 899.91s CE policy');
   for(const key of ['firstMoneyPositive','firstDigitTwo'])assert.equal(a[key],b[key],key+' drift');
   assert.equal(a.events.length,b.eventCount);
   assert.equal(a.checkpoints.length,909);
   for(const key of ['number','money','base','digits','cpuHz','moneyPerSecond'])
    assert.ok(tol(a.final[key],b.final[key])<=1e-8,'899.91s source outcome drift '+a.policy+' '+key);
   for(const key of ['firstCpuUpgrade','firstBaseUpgrade','runtime'])
    assert.equal(a.final[key],b.final[key]);
   assert.deepEqual(a.final.active,b.final.active);
  }
  fs.writeFileSync('ce-original-program-900s-result.json',JSON.stringify(report,null,2)+'\n');
  console.log('CE_ORIGINAL_PROGRAM_900S='+JSON.stringify(policies.map(p=>({policy:p.policy,firstMoneyPositive:p.firstMoneyPositive,firstDigitTwo:p.firstDigitTwo,eventCount:p.events.length,final:p.final}))));
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
