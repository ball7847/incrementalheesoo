'use strict';
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs'), {evaluate:run}=boot('shark');
const checks=[];
function check(name,setup,act,expr,expected){
 const actual=JSON.parse(run(`JSON.stringify((()=>{player=getPlayerData();reloadTemp();for(let i=0;i<4;i++)updateTemp();${setup};${act};return (${expr});})())`,'shark-auto-policy',15000));
 assert.deepEqual(actual,expected,name);checks.push(name);
}
const state="({level:player.auto.shark[0],enabled:player.auto.shark[1],shards:player.prestige.shards.toString()})";
check('automation locked by feature on initial save',"player.prestige.shards=E(10000)","buyAutomation('shark')",state,{level:0,enabled:false,shards:'10000'});
check('automation toggle locked',"","toggleAutomation('shark')",state,{level:0,enabled:false,shards:'0'});
check('automation unlock at feature2',"player.feature=2","toggleAutomation('shark')",state,{level:0,enabled:true,shards:'0'});
check('automation locked with too few shards',"player.feature=2;player.prestige.shards=E(999)","buyAutomation('shark')",state,{level:0,enabled:false,shards:'999'});
check('automation exact first cost',"player.feature=2;player.prestige.shards=E(1000)","buyAutomation('shark')",state,{level:1,enabled:false,shards:'0'});
check('automation purchases last tier not cumulative',"player.feature=2;player.prestige.shards=E(10000)","buyAutomation('shark')",state,{level:3,enabled:false,shards:'1000'});
check('automation only toggles enabled bit',"player.feature=2;player.auto.shark[0]=3;player.prestige.shards=E(10)","toggleAutomation('shark');toggleAutomation('shark')",state,{level:3,enabled:false,shards:'10'});
check('upgrade automation bulk uses last-tier debit',"player.feature=2;player.prestige.shards=E(10000)","buyAutomation('su')",
 "({level:player.auto.su[0],debitWithinFloatTolerance:Math.abs(player.prestige.shards.toNumber()-2000)<1e-8})",{level:4,debitWithinFloatTolerance:true});
check('prestige upgrade automation locked before depth milestone',"player.feature=2;player.prestige.shards=E('1e200')","buyAutomation('spu')",
 "({level:player.auto.spu[0]})",{level:0});
check('prestige upgrade automation unlock by Ice 100 depth',"player.feature=2;player.explore.unl=2;player.explore.depth[1]=E(100);player.prestige.shards=E('1e125');updateTemp()","buyAutomation('spu')",
 "({level:player.auto.spu[0],remaining:player.prestige.shards.toString()})",{level:1,remaining:'0'});
console.log(JSON.stringify({source:'pinned original automation.js',verified:checks.length,checks}));
