'use strict';
// 180s source-native first Rank + Muscler 0/1/2/3/5 investment, fixed 20Hz policy clock.
// Uses original updateTemp/calc/RANKS.reset/BUILDINGS.buy, not full game UI.
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const inventory=require('./inventory.json');
const policies=[
 {name:'idle',rankAt:null,maxMuscler:0},
 {name:'rank-only',rankAt:0,maxMuscler:0},
 {name:'rank-one-muscler',rankAt:0,maxMuscler:1},
 {name:'rank-two-muscler',rankAt:0,maxMuscler:2},
 {name:'rank-three-muscler',rankAt:0,maxMuscler:3},
 {name:'rank-five-muscler',rankAt:0,maxMuscler:5},
 {name:'rank-delayed10-three',rankAt:10,maxMuscler:3}
];
function runPolicy(){
 const config=selectedPolicy,ticks=180*FPS,events=[],points=[],massAtTicks=[];
 player.quotes.push(1);
 for(let tick=1;tick<=ticks;tick++){
  updateTemp();calc(1/FPS);
  const second=tick/FPS;
  if(config.rankAt!==null&&second>=config.rankAt){
   updateRanksTemp();
   if(player.ranks.rank.lt(1)&&tmp.ranks.rank.can){
    RANKS.reset('rank');
    events.push({kind:'rank',seconds:second,rank:player.ranks.rank.toString()});
   }
   if(config.maxMuscler>0&&BUILDINGS_DATA.mass_1.isUnlocked&&
    player.build.mass_1.amt.lt(config.maxMuscler)&&
    player.mass.gte(BUILDINGS_DATA.mass_1.cost())){
    BUILDINGS.buy('mass_1');
    events.push({kind:'muscler',seconds:second,level:player.build.mass_1.amt.toString()});
   }
  }
  massAtTicks.push(player.mass.toNumber());
  if(tick%(10*FPS)===0)points.push({seconds:second,
   mass:player.mass.toString(),mass_gain:tmp.massGain.toString(),
   rank:player.ranks.rank.toString(),muscler:player.build.mass_1.amt.toString()});
 }
 return {config,events,points,massAtTicks};
}
function play(config){
 const {evaluate}=boot('imr');
 evaluate('var selectedPolicy = '+JSON.stringify(config));
 const o=JSON.parse(evaluate('JSON.stringify(('+runPolicy.toString()+')())','imr-native-rank-muscler-180s',180000));
 assert.equal(o.points.length,18);assert.equal(o.massAtTicks.length,180*20);
 assert.ok(o.events.length<=6);
 return o;
}
const reference90=require('./rank-muscler-investment-90s-samples.json');
const trajectories=policies.map(play),byName=Object.fromEntries(trajectories.map(x=>[x.config.name,x]));
const baseline=byName['rank-only'];
// Same exact original 20Hz prefix must match the older independently frozen
// 90-second run, with checkpoints compared as source Decimal strings.
for(const old of reference90.policies){
 const newer=byName[old.config.name];assert.ok(newer,'missing old control policy');
 for(const p of newer.points.filter(x=>x.seconds<=90)){
  const expected=old.checkpoints.find(x=>x.seconds===p.seconds);
  assert.deepEqual(p,expected,'source 90s prefix regression: '+old.config.name+' at '+p.seconds);
 }
 for(const event of old.events)assert.deepEqual(newer.events.find(x=>x.kind===event.kind&&x.seconds===event.seconds),event);
}

const firstRank=baseline.events.find(x=>x.kind==='rank')?.seconds??null;
assert.equal(firstRank,5.05);
assert.equal(byName['idle'].events.length,0);
assert.ok(byName['rank-delayed10-three'].events[0].seconds>=10);
const firstMilestone=(row,kind,level)=>row.events.find(x=>x.kind===kind&&(!level||x.level===level))?.seconds??null;
function crossover(row){
 if(row.config.maxMuscler===0||row.config.rankAt!==0)return null;
 const buy=row.events.find(x=>x.kind==='muscler');
 if(!buy)return null;
 for(let i=Math.ceil(buy.seconds*20)-1;i<180*20;i++){
  if(row.massAtTicks[i]>=baseline.massAtTicks[i])return (i+1)/20;
 }
 return null;
}
const result={game_id:'imr',version_id:inventory.version_id,
 scope:'source-native 180s first Rank and Muscler 0/1/2/3/5 purchases, 20fps policy scheduler',
 source_runtime:'pinned JS source through boot: original updateTemp/calc/updateRanksTemp/RANKS.reset/BUILDINGS.buy/BUILDINGS_DATA costs',
 starting_state:'getPlayerData() + four temp refreshes + player.quotes.push(1), as existing imr/analyze.cjs controlled experiment',
 game_seconds:180,fps:20,normal_browser_crosscheck:false,model_level:'M2',
 exclusions:['browser UI and human input delay','off-line/save effects','rank beyond 1','other buildings and rank reward policies'],
 summary:trajectories.map(r=>({
  policy:r.config.name,first_rank:firstMilestone(r,'rank'),
  first_muscler:firstMilestone(r,'muscler'),
  muscler_level_3:firstMilestone(r,'muscler','3'),
  first_mass_balance_crossover_vs_rank_only_seconds:crossover(r),
  final:r.points.at(-1)
 })),
 policies:trajectories.map(r=>({
  config:r.config,events:r.events,checkpoints:r.points
 }))};
assert.equal(result.policies.length,7);
if(process.argv.includes('--write'))require('node:fs').writeFileSync(__dirname+'/rank-muscler-investment-180s-samples.json',JSON.stringify(result,null,2)+'\n');
if(process.argv.includes('--check')){
 assert.deepEqual(result,require('./rank-muscler-investment-180s-samples.json'),
  'IMR source-native 180s regression changed');
 console.log(JSON.stringify({verified_imr_policies:7,seconds:180,summary:result.summary}));
}else console.log(JSON.stringify(result));
