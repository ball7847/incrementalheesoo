'use strict';
// Pinned official Calculator Evolution v1.1.37 fresh Chromium source HTML.
// Real original Program and Shop DOM clicks with 33ms source game loop.
// This is a scheduler comparison, not human wall time or game-wide optimization.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const {chromium}=require('playwright');
const root=process.argv[2],url=process.argv[3],chosen=process.argv[4];
assert.ok(root&&url&&chosen,'usage: node ce-original-ui-cpu-base-browser.cjs PINNED_ROOT URL POLICY');
const orders={'cpu-first':[5,0],'base-first':[0,5],'cpu-only':[5],'base-only':[0],'no-buy':[]};
assert.ok(Object.hasOwn(orders,chosen),'unknown policy');
const sourceSha='5915cc2917923b8c7c5e646c5304a7ae9db3379f';
const manifest=require('../../sources/deployment-evidence.json').filter(x=>x.game_id==='ce');
assert.equal(manifest.length,13);
for(const entry of manifest){
 assert.equal(entry.comparison_commit,sourceSha);
 const b=fs.readFileSync(path.join(root,entry.repository_path));
 assert.equal(crypto.createHash('sha256').update(b).digest('hex'),entry.sha256,entry.repository_path);
}
const frozen=require('./cpu-base-purchase-order-samples.json');
assert.equal(frozen.version_id,'1.1.37-web');

(async()=>{
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 try{
  const page=await browser.newPage(),errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  await page.addInitScript(()=>{
   const RealDate=window.Date;let now=RealDate.now();
   function DateShim(...args){return args.length?new RealDate(...args):new RealDate(now)}
   DateShim.prototype=RealDate.prototype;
   DateShim.now=()=>now;DateShim.parse=RealDate.parse;DateShim.UTC=RealDate.UTC;
   window.Date=DateShim;
   const original=window.setInterval.bind(window);
   window.__ceNative={callback:null,period:null,tick(){now+=33;this.callback()}};
   window.setInterval=(fn,ms,...args)=>{
    if(typeof fn==='function'&&String(fn).includes('calcAll(dt)')){
      window.__ceNative.callback=()=>fn(...args);window.__ceNative.period=ms;
      return 2147483601;
    }
    if(typeof fn==='function'&&String(fn).includes('save()')&&ms===20000)return 2147483602;
    return original(fn,ms,...args);
   };
  });
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:30000});
  await page.waitForFunction(()=>window.__ceNative?.callback&&typeof game!=='undefined'
     &&typeof calcAll==='function'&&document.querySelectorAll('#programs .program').length>=3);
  const data=await page.evaluate(({chosen,order})=>{
    const check=(v,msg)=>{if(!v)throw Error(msg)};
    check(window.__ceNative.period===33,'original source loop no longer ticks at 33ms');
    check(game.number.eq(0)&&game.money.eq(0)&&game.base.eq(2)&&game.digits.eq(1),'non-fresh original start');
    check(game.shopBought.every(x=>x===0),'original source shop was not fresh');
    const go=(n)=>{
      const link=document.querySelector('[onclick="goTab('+n+')"]');
      check(link&&link.getClientRects().length,'original tab navigation unavailable '+n);
      link.click();
      check(tabNow===n,'original tab refused DOM navigation '+n);
    };
    const program=(n)=>document.querySelector('#programs .program[onclick="activeProgram('+n+');"]');
    const shop=(n)=>document.querySelector('.shopItem[onclick="shopBuy('+n+')"]');
    const events=[],checkpoints=[],buys={cpu:0,base:0};
    const first={numberCap:null,cpuAffordable:null,baseAffordable:null,cpuBought:null,baseBought:null};
    const snap=(ms)=>({
      elapsed_ms:ms,number:game.number.toString(),money:game.money.toString(),
      base:game.base.toString(),digits:game.digits.toString(),
      cpu_level:game.shopBought[5],base_level:game.shopBought[0],
      active_program:game.programActive.findIndex(Boolean),
      money_per_second:(game.programActive[1]?calcMoneyGain():D(0)).toString(),
      cpuHz:calcCPU().toString(),
    });
    function selectProgram(n,ms){
      go(0);
      const node=program(n);
      check(node&&node.getClientRects().length,'original program button not visible '+n);
      const prior=!!game.programActive[n];
      if(prior)return;
      node.click();
      check(!prior&&game.programActive[n],'original program DOM action did not activate '+n);
      check(game.programActive.reduce((count,v)=>count+!!v,0)===1,'multi-program source scheduling changed');
      events.push({at_ms:ms,type:'original-program-ui',program:n});
    }
    function buy(id,name,ms){
      go(1);
      const node=shop(id);
      check(node&&node.getClientRects().length,'original shop UI item unavailable '+id);
      const level=game.shopBought[id],before=game.money.toString();
      node.click();
      check(game.shopBought[id]===level+1,'original shop purchase not successful '+name);
      first[name+'Bought']=ms;buys[name]++;
      events.push({at_ms:ms,type:'original-shop-ui',name,old_level:level,new_level:level+1,
        money_before:before,money_after:game.money.toString()});
      go(0);
    }
    selectProgram(0,0);
    const initial=snap(0),stepMs=33,ticks=Math.floor(240000/stepMs);
    for(let i=1;i<=ticks;i++){
      const ms=i*stepMs;
      window.__ceNative.tick();
      if(game.programActive[0]&&game.number.gte(game.base.pow(game.digits).sub(1))){
        if(first.numberCap===null)first.numberCap=ms;
        selectProgram(game.digits.lt(game.mDigits)?2:1,ms);
      }else if(game.programActive[2]){
        selectProgram(0,ms);
      }
      for(const [id,name] of [[5,'cpu'],[0,'base']]){
        if(game.money.gte(calcShopCost(id,game.shopBought[id]))&&first[name+'Affordable']===null)
          first[name+'Affordable']=ms;
      }
      for(const id of order){
        const name=id===5?'cpu':'base';
        if(buys[name]!==0)continue;
        if(!game.money.gte(calcShopCost(id,game.shopBought[id])))break;
        buy(id,name,ms);
      }
      if(i===1 || Math.floor(ms/5000)>Math.floor((ms-stepMs)/5000)||i===ticks)
        checkpoints.push(snap(ms));
      check(game.money.gte(0),'negative original Money');
    }
    return {policy:chosen,order,initial,first,buys,events,checkpoints,final:checkpoints.at(-1),
      source_ticks:ticks,source_tick_ms:stepMs};
  },{chosen,order:orders[chosen]});
  assert.deepEqual(errors,[],'official game JS exceptions');
  assert.equal(data.source_tick_ms,33);
  assert.equal(data.final.elapsed_ms,239976);
  assert.equal(data.buys.cpu,orders[chosen].includes(5)?1:0);
  assert.equal(data.buys.base,orders[chosen].includes(0)?1:0);
  assert.ok(data.first.numberCap!==null);
  const vm=frozen.scenarios.find(x=>x.policy===chosen);
  assert.ok(vm,'missing frozen partial original VM policy');
  const report={
    game_id:'ce',source_commit:sourceSha,source_files_sha256_checked:13,
    evidence_kind:'NEW_ORIGINAL_CHROMIUM_PROGRAM_SHOP_DOM_PURCHASE_TRACE',
    policy:chosen,source_original_full_browser_executed:true,
    original_ui_shop_and_program_clicks:true,
    source_vm_reference_file:'games/ce/cpu-base-purchase-order-samples.json',
    source_vm_independent_browser_validation_only:true,
    source_vm_first_purchases_ms:{cpu:vm.first.cpuBought,base:vm.first.baseBought},
    source_browser_first_purchases_ms:{cpu:data.first.cpuBought,base:data.first.baseBought},
    synthetic_clock:'33ms original full loop, 240000ms ceiling; no human wall time',
    original_source_m2:true,full_game_verified:false,automatic_balance_ready:false,trace:data
  };
  fs.writeFileSync('ce-original-cpu-base-'+chosen+'.json',JSON.stringify(report,null,2)+'\n');
  console.log('CE_ORIGINAL_CPU_BASE='+JSON.stringify({policy:chosen,first:data.first,
   buys:data.buys,source_vm_first:{cpu:vm.first.cpuBought,base:vm.first.baseBought},
   final:data.final,checkpoints:data.checkpoints.length}));
 }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
