'use strict';
/* Source-pinned VM scenario tests: verify conditional reset effects, not end-to-end play. */
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate:run}=boot('shark');
const results=[];
function check(label,setup,action,expression,expected){
 const actual=JSON.parse(run(`JSON.stringify((()=>{
   player=getPlayerData();reloadTemp();for(let i=0;i<4;i++)updateTemp();
   ${setup}
   ${action}
   return (${expression});
 })())`,'shark-reset-conditions',15000));
 assert.deepEqual(actual,expected,label);
 results.push({label,actual});
}
const N='E(0)',V='E(7)';
const scenario = (label,setup,action,expression,expected)=>check(label,setup,action,expression,expected);
// Core reset: c1 preserves research, c2 sets exploration retention, high-BH changes base.
const coreSeed=`
 player.prestige.shards=E(45);player.prestige.total=E(67);player.shark_level=E(9);
 player.fish=E(1000);player.total_fish=E(9000);
 for(const id of ['s1','s2','s3','s4','p1','p2','p3'])player.shark_upg[id]=E(7);
 for(const id of ['p3','e1','e2'])player.research[id]=E(1);
 for(let i=0;i<5;i++){player.explore.depth[i]=E(42+i);player.explore.base[i]=E(5);player.explore.res[i]=E(11);}
 player.explore.active=2;`;
const coreState=`({
 fish:player.fish.toString(),totalFish:player.total_fish.toString(),
 level:player.shark_level.toString(),prestige:[player.prestige.shards.toString(),player.prestige.total.toString()],
 s:player.shark_upg.s1.toString(),p:player.shark_upg.p1.toString(),
 research:['p3','e1','e2'].map(id=>player.research[id].toString()),
 depth:player.explore.depth.map(x=>x.toString()),
 base:player.explore.base.slice(0,4).map(x=>x.toString()),
 unl:player.explore.unl,active:player.explore.active
})`;
const coreBase={fish:'1',totalFish:'0',level:'0',prestige:['0','0'],s:'0',p:'0',research:['0','0','0'],depth:['0','0','0','0','46'],base:['0','0','0','0'],unl:0,active:-1};
scenario('core: c1=0 c2=0 wipes early research/depth',coreSeed,'RESETS.core.doReset()',coreState,coreBase);
scenario('core: c1 protects selected research',coreSeed+`player.research.c1=E(1);`,'RESETS.core.doReset()',coreState,{...coreBase,research:['1','1','1']});
scenario('core: c2=2 retains first 2 exploration depths',coreSeed+`player.research.c2=E(2);`,'RESETS.core.doReset()',coreState,{...coreBase,depth:['42','43','0','0','46'],unl:2});
scenario('core: c2=4 feature>=8 unlocks fifth exploration',coreSeed+`player.research.c2=E(4);player.feature=8;`,'RESETS.core.doReset()',coreState,{...coreBase,depth:['42','43','44','45','46'],unl:5});
scenario('core: c2=4 feature<8 retains only four unlocked',coreSeed+`player.research.c2=E(4);player.feature=7;`,'RESETS.core.doReset()',coreState,{...coreBase,depth:['42','43','44','45','46'],unl:4});
scenario('core: bestBH=4 preserves explore base=1',coreSeed+`player.singularity.best_bh=E(4);`,'RESETS.core.doReset()',coreState,{...coreBase,base:['1','1','1','1']});
// Core reset force payout distinction and outer gating already covered by existing tests.
const humSeed=`
 player.core.fragments=E(99);player.core.total=E(199);player.core.reactor[0]=E(7);
 player.core.max_buildings=4;player.core.assembler[0]=2;player.core.assembler_strength[0]=3;
 player.shark_rank=E(5);player.shark_upg.s5=E(4);
 player.research.p8=E(1);player.research.c3=E(1);
 for(let i=0;i<5;i++){player.explore.depth[i]=E(31);player.explore.res[i]=E(6);}
 player.prestige.shards=E(9);player.shark_level=E(13);`;
const humState=`({
 fragments:player.core.fragments.toString(),total:player.core.total.toString(),
 reactor:player.core.reactor[0].toString(),rank:player.shark_rank.toString(),
 s5:player.shark_upg.s5.toString(),research:[player.research.p8.toString(),player.research.c3.toString()],
 buildings:player.core.max_buildings,assembler:player.core.assembler[0],strength:player.core.assembler_strength[0],
 depths:player.explore.depth.map(x=>x.toString()),
 prestige:player.prestige.shards.toString(),level:player.shark_level.toString()
})`;
const humBase={fragments:'0',total:'0',reactor:'0',rank:'0',s5:'0',research:['0','0'],buildings:0,assembler:-1,strength:0,depths:['0','0','0','0','0'],prestige:'0',level:'0'};
scenario('humanoid: defaults clear core and explored depth',humSeed,'RESETS.humanoid.doReset()',humState,humBase);
scenario('humanoid: bestBH=4 retains assembler and sets exploration base',humSeed+`player.singularity.best_bh=E(4);`,'RESETS.humanoid.doReset()',humState,{...humBase,buildings:4,assembler:2,strength:3});
scenario('humanoid: evolution goal4 preserves listed research',humSeed+`player.humanoid.goal=[4];`,'RESETS.humanoid.doReset()',humState,{...humBase,research:['1','1']});
scenario('humanoid: evolution goal1 preserves assembler',humSeed+`player.humanoid.goal=[1];`,'RESETS.humanoid.doReset()',humState,{...humBase,buildings:4,assembler:2,strength:3});
scenario('humanoid: evolution goal3 restores depth then core resets first four',humSeed+`player.humanoid.goal=[3];`,'RESETS.humanoid.doReset()',humState,{...humBase,depths:['0','0','0','0','7290']});
// Solar reset cascade; ensure spending and higher currencies persist correctly.
const solarSeed=`
 player.solar_system.observ=E(90);player.solar_system.reserv=E(80);player.solar_system.traject=E(70);
 for(const id of ['o1','o2','o3','o4','o5','r1','r2','r3','r4','r5','e1'])
  player.solar_system.sb_upgs[id]=E(3);`;
const solarState=`({
 obs:player.solar_system.observ.toString(),reserv:player.solar_system.reserv.toString(),
 traject:player.solar_system.traject.toString(),o:player.solar_system.sb_upgs.o1.toString(),
 r:player.solar_system.sb_upgs.r1.toString(),e:player.solar_system.sb_upgs.e1.toString()
})`;
scenario('reserv: only Observatory and o upgrades reset',solarSeed,'RESETS.reserv.doReset()',solarState,
 {obs:'0',reserv:'80',traject:'70',o:'0',r:'3',e:'3'});
scenario('traject: cascading reservoir reset preserves traject',solarSeed,'RESETS.traject.doReset()',solarState,
 {obs:'0',reserv:'0',traject:'70',o:'0',r:'0',e:'3'});
// Two-level conditions, upper BH reset path, milestone exceptions.
const bhSeed=`
 player.singularity.best_bh=E(0);player.prestige.times=5;player.core.times=4;player.humanoid.times=3;
 player.humanoid.shark=E(12);player.feature=13;
 player.auto.shark[0]=4;player.shark_upg.m1=E(2);
 player.humanoid.goal=[1,2];player.humanoid.mining_tier=E(9);
 player.singularity.remnants=E(44);player.singularity.upgs[0]=E(8);
 player.humanoid.forge.queue='test';`;
const bhState=`({
 times:[player.prestige.times,player.core.times,player.humanoid.times],
 shark:player.humanoid.shark.toString(),feature:player.feature,autoshark:player.auto.shark[0],
 goal:player.humanoid.goal,rank:player.shark_rank.toString(),
 m1:player.shark_upg.m1.toString(),remnants:player.singularity.remnants.toString(),
 singularityUpg:player.singularity.upgs[0].toString(),queue:player.humanoid.forge.queue
})`;
scenario('BH tier0: removes legacy progression',bhSeed,'RESETS["black-hole"].doReset()',bhState,
 {times:[0,0,0],shark:'0',feature:0,autoshark:0,goal:[],rank:'0',m1:'0',remnants:'0',singularityUpg:'0',queue:''});
scenario('BH tier3: preserves reset counts and forces stage12',bhSeed+`player.singularity.best_bh=E(3);`,'RESETS["black-hole"].doReset()',bhState,
 {times:[5,4,3],shark:'10',feature:12,autoshark:4,goal:[],rank:'0',m1:'0',remnants:'0',singularityUpg:'0',queue:''});
scenario('BH tier4: grants nine goals and stage12',bhSeed+`player.singularity.best_bh=E(4);`,'RESETS["black-hole"].doReset()',bhState,
 {times:[5,4,3],shark:'10',feature:12,autoshark:4,goal:[0,1,2,3,4,5,6,7,8],rank:'0',m1:'0',remnants:'0',singularityUpg:'0',queue:''});
scenario('BH tier7: stage13',bhSeed+`player.singularity.best_bh=E(7);`,'RESETS["black-hole"].doReset()',bhState,
 {times:[5,4,3],shark:'10',feature:13,autoshark:4,goal:[0,1,2,3,4,5,6,7,8],rank:'0',m1:'0',remnants:'0',singularityUpg:'0',queue:''});
// Explicit gate probes avoid UI confirmation paths.
scenario('gates: core uses prestige cumulative; humanoid uses current Fish',
 `player.prestige.total=E('1e450');player.prestige.shards=E(0);player.fish=E(1);`,'',
 `[RESETS.core.require,RESETS.humanoid.require]`,[true,false]);
scenario('gates: solar reserv/traject require both currency and difficulty',
 `player.solar_system.observ=E('1e12');player.solar_system.reserv=E('1e12');tmp.ss_difficulty=2;`,'',
 `[RESETS.reserv.require,RESETS.traject.require]`,[true,false]);
scenario('gates: solar difficulty4 allows both with sufficient amounts',
 `player.solar_system.observ=E('1e12');player.solar_system.reserv=E('1e12');tmp.ss_difficulty=4;`,'',
 `[RESETS.reserv.require,RESETS.traject.require]`,[true,true]);
scenario('gates: black-hole sum of particle accelerator slots',
 `for(const x in player.humanoid.particle_accel.percent)player.humanoid.particle_accel.percent[x]=E(0);
 player.humanoid.particle_accel.percent[0]=E(2);player.humanoid.particle_accel.percent[1]=E(3);`,'',
 `RESETS["black-hole"].require`,false);
scenario('gates: black-hole threshold6',
 `for(const x in player.humanoid.particle_accel.percent)player.humanoid.particle_accel.percent[x]=E(0);
 player.humanoid.particle_accel.percent[0]=E(3);player.humanoid.particle_accel.percent[1]=E(3);`,'',
 `RESETS["black-hole"].require`,true);

// Interacting evolution goal and core research: validate FINAL state after chained reset.
scenario('humanoid: goal3 plus core c2=1 retains only first restored depth',
 humSeed+`player.humanoid.goal=[3];player.research.c2=E(1);`,
 'RESETS.humanoid.doReset()',humState,
 {...humBase,depths:['10935','0','0','0','7290']});
scenario('humanoid: goal3 plus core c2=2 retains first two restored depths',
 humSeed+`player.humanoid.goal=[3];player.research.c2=E(2);`,
 'RESETS.humanoid.doReset()',humState,
 {...humBase,depths:['10935','5450','0','0','7290']});
scenario('humanoid: goal3 plus core c2=3 retains first three restored depths',
 humSeed+`player.humanoid.goal=[3];player.research.c2=E(3);`,
 'RESETS.humanoid.doReset()',humState,
 {...humBase,depths:['10935','5450','8605','0','7290']});
scenario('humanoid: goal3 plus core c2=4 retains all restored depths',
 humSeed+`player.humanoid.goal=[3];player.research.c2=E(4);player.feature=8;`,
 'RESETS.humanoid.doReset()',humState,
 {...humBase,depths:['10935','5450','8605','7236','7290']});

console.log(JSON.stringify({source:'shark original VM SHA-256 pinned',scenarios:results.length,labels:results.map(x=>x.label)}));
