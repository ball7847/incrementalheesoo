'use strict';
// Normalizes EXISTING evidence into a six-game policy/goal registry, not new gameplay.
// Values never fabricated; all times retain the experiment scheduler and model scope.
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const data=p=>require(path.join(root,p));
function finite(x){return typeof x==='number'&&Number.isFinite(x);}
function time(seconds,unit='game_seconds'){return seconds===null?null:{value:seconds,unit};}
function metric(value,unit,reason=null){
 assert.ok(value===null||finite(value),'nonfinite metric');
 return {metric_value:value,unit,not_applicable:false,missing_reason:value===null?(reason??'goal_not_observed'):null};
}
function policy(id,params,goal,event,horizon,extra={}){
 assert.ok(finite(horizon)&&horizon>0);
 const observed=event===null?null:event;
 assert.ok(observed===null||finite(observed)&&observed>=0&&observed<=horizon);
 return {policy_id:id,policy_params:params,goal_predicate:goal,
  time_to_event:metric(observed,'game_seconds',observed===null?'not_reached_within_observed_policy_or_not_observed':null),
  observation_horizon_seconds:horizon,...extra};
}
const dd1=data('games/dd/gold-fire-dragon-policy-samples.json');
const dd2=data('games/dd/adult-dragon-savings-samples.json');
const dd3=data('games/dd/post-adult-fire-investment-samples.json');
const ce=data('games/ce/sensitivity.json');
const ce240=data('games/ce/cpu-base-purchase-order-samples.json');
const shark=data('games/shark/simulation.json');
const shark42=data('games/shark/early-s1-extended-samples.json');
const shark120=data('games/shark/prestige-continuation-120s-samples.json');
const sharkS2=data('games/shark/first-s2-reserve-320s-10hz-samples.json');
const imr=data('games/imr/simulation.json');
const ad=data('games/ad/sensitivity.json');
const tptSim=require('../games/tpt/simulate.cjs');
const tptNative=data('games/tpt/first-p11-two-prestige-samples.json');
const imrNative=data('games/imr/rank-muscler-investment-90s-samples.json');
assert.equal(dd1.scenarios.length,8);assert.equal(dd2.scenarios.length,4);
assert.equal(ce.outcomes.length,4);assert.equal(ad.rows.length,9);
const models=[
 {segment_id:'dd-gold-to-fire-1800s',game_id:'dd',version_id:dd1.source_reference,
  source_artifacts:['games/dd/gold-fire-dragon-policy-samples.json','games/dd/gold-fire-dragon-policy-probe.cjs'],
  source_sha256:dd1.source_sha256,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'native purchase/unlock/Decimal functions; source-anchored reduced production expressions',
  omitted_systems:['full updateSmall modifiers','full updateLarge side effects','browser UI','automation','save/load','offline'],
  scheduler:'150ms cache + 500ms accrual + one source manual click/s + explicit single/bulk purchase policy',
  goal_event:'fire_tab_unlock',
  policies:dd1.scenarios.map(s=>policy('miner-'+s.config.minerPolicy+'-fire1-'+String(s.config.fireUpgrades)+'-adult-'+String(s.config.adultDragon),s.config,
   'game.unlocks>=2',s.first.fireTab,1800,{
    milestones:{dragon_unlock:metric(s.first.dragon,'game_seconds'),fire_tab:metric(s.first.fireTab,'game_seconds'),
     miner50:metric(s.first.miner50,'game_seconds'),adult_dragon:metric(s.first.adult,'game_seconds')},
    final_state:{miners:s.final.miners,fire_upgrade_1:s.final.fireUpgrade1,gold:s.final.gold,fire:s.final.fire},
    checkpoint_count:s.checkpoints.length
   }))},
 {segment_id:'dd-save-to-adult-14400s',game_id:'dd',version_id:dd2.source_reference,
  source_artifacts:['games/dd/adult-dragon-savings-samples.json','games/dd/adult-dragon-savings-probe.cjs'],
  source_sha256:dd2.source_sha256,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'native Miner/Fire1/Dragon purchase calls and source-anchored base rate expressions',
  omitted_systems:['full game production multipliers','all other Fire upgrades','browser UI','automation','save/load','offline'],
  scheduler:'150ms cache + 500ms accrual + one click/s; stop Miner buys on Fire unlock; buy adult Dragon if Gold>=2500000',
  goal_event:'adult_dragon_stage_2',
  policies:dd2.scenarios.map(s=>policy('miner-'+s.config.minerPolicy+'-fire1-'+String(s.config.fireUpgrades),s.config,
    'game.dragonStage>=2',s.first.adult,14400,{
     milestones:{dragon_unlock:metric(s.first.dragon,'game_seconds'),fire_tab:metric(s.first.fireTab,'game_seconds'),
      adult_dragon:metric(s.first.adult,'game_seconds')},
     final_state:{miners:s.final.miners,fire_upgrade_1:s.final.fireUpgrade1,fire_per_second:s.final.firePerSecond,gold:s.final.gold},
     checkpoint_count:s.checkpoints.length}))},
 {segment_id:'dd-post-adult-fire2-4-5-14400s',game_id:'dd',version_id:dd3.version_id,
  source_artifacts:['games/dd/post-adult-fire-investment-samples.json','games/dd/post-adult-fire-investment-probe.cjs'],
  source_sha256:dd3.source_sha256,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'injected',independent_reference_crosscheck:false,
  injected_state_reference:'games/dd/adult-dragon-savings-samples.json',
  original_execution_scope:'source-extracted early Gold and Fire production branches with original Fire2/4/5 purchase calls; Stage3 native handler is threshold-gated but not reached',
  omitted_systems:['full browser updateSmall/updateLarge','Alchemy and Platinum unlock/effects','other Gold/Fire modifiers','source full UI','offline/save'],
  scheduler:dd3.constraints.scheduler+'; experimental prior-model 4h starting state',
  goal_event:'first_gold_20_million_balance',
  policies:dd3.scenarios.map(r=>policy('fire1-'+String(r.prior_model_fire1)+'-'+r.policy,
   {inheritedFire1:r.prior_model_fire1,firePurchasePriority:r.priority},
   'game.gold>=20000000',r.first.alchemyGold20m,dd3.constraints.continuationSeconds,{
    milestones:{
     gold_20m:metric(r.first.alchemyGold20m,'game_seconds'),
     gold_1e9:metric(r.first.gold1e9,'game_seconds'),
     dragon_stage3:metric(r.first.dragonStage3,'game_seconds')},
    priority:r.priority,
    purchases:r.purchaseCounts,
    checkpoint_count:r.checkpoints.length,
    final_state:r.final
   }))},
 {segment_id:'ce-cpu-first-150s',game_id:'ce',version_id:ce.version,
  source_artifacts:['games/ce/sensitivity.json'],source_sha256:null,
  evidence_level:'E2',model_level:'M2',start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'pinned source process/cost experiment under four altered rate/cost assumptions',
  omitted_systems:['whole game progression','player input timing','all late research','offline'],
  scheduler:'fixed '+ce.dt_ms+'ms steps; experiment variants production×1/1.1 and CPU cost×1/0.9',
  goal_event:'first_cpu_purchased',
  policies:ce.outcomes.map(o=>policy('production-'+o.change.production+'-cpuCost-'+o.change.cpuCost,o.change,
   'first_cpu_purchased_ms is present',o.events.first_cpu_purchased_ms/1000,ce.horizon_ms/1000,{
    milestones:{cpu_affordable:metric(o.events.first_cpu_affordable_ms/1000,'game_seconds'),
     base_upgrade_affordable:metric(o.events.first_base_upgrade_affordable_ms/1000,'game_seconds')},
    input_variation:true,checkpoint_count:0}))},
 {segment_id:'ce-cpu-base-reserve-240s',game_id:'ce',version_id:ce240.version_id,
  source_artifacts:['games/ce/cpu-base-purchase-order-samples.json','games/ce/cpu-base-purchase-order-probe.cjs'],
  source_sha256:null,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'game_initialization',independent_reference_crosscheck:false,
  original_execution_scope:'SHA-pinned fresh CE original calcAll, shopBuy(0,5) and calcShopCost with controlled 33ms Memory/Mine scheduler',
  omitted_systems:['full source browser event loop','manual programme optimization','Reboot/Quantum','save/offline','human purchase timing'],
  scheduler:'33ms per original calcAll, controlled Memory/Mine policy; reserve Money for first unbought CPU or Base item',
  goal_event:'first_cpu_and_base_both_purchased',
  policies:ce240.scenarios.map(row=>policy(row.policy,{order:row.order,reserveFundsForFirstUnbought:true},
   'first CPU and first Base purchased',row.first.cpuBought!==null&&row.first.baseBought!==null
    ? Math.max(row.first.cpuBought,row.first.baseBought)/1000:null,240,{
    milestones:{first_cpu:metric(row.first.cpuBought===null?null:row.first.cpuBought/1000,'game_seconds'),
     first_base:metric(row.first.baseBought===null?null:row.first.baseBought/1000,'game_seconds'),
     cpu_affordable:metric(row.first.cpuAffordable/1000,'game_seconds'),
     base_affordable:metric(row.first.baseAffordable/1000,'game_seconds')},
    final_state:row.final,checkpoint_count:row.checkpoints.length,
    purchases:row.buys
   }))},
 {segment_id:'tpt-prestige-two-15s',game_id:'tpt',version_id:'1.3.1',
  source_artifacts:['games/tpt/simulate.cjs'],source_sha256:null,
  evidence_level:'E1',model_level:'M2',start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'pinned Decimal arithmetic, simplified initial prestige and p11 formula; not full original reset engine',
  omitted_systems:['original full doReset','rowReset','layerDataReset','full layer gain engine','save/load','normal play'],
  scheduler:'step=0.05s; initial Points=10; points grow 1/s only after purchased p11; delayed policy waits 5s',
  goal_event:'second_prestige',
  policies:['immediate','delayed','idle'].map(name=>{
    const s=tptSim({strategy:name,horizon:15,dt:0.05});
    const events=s.events.filter(e=>e.event==='prestige');
    return policy(name,{strategy:name},'second prestige event',events[1]?.t??null,15,{
      milestones:{first_prestige:metric(events[0]?.t??null,'game_seconds'),second_prestige:metric(events[1]?.t??null,'game_seconds')},
      first_p11:metric(s.events.find(e=>e.event==='p11')?.t??null,'game_seconds'),
      final_state:s.samples[s.samples.length-1],checkpoint_count:s.samples.length
    });
  })},
 {segment_id:'tpt-first-p11-two-prestige-25s',game_id:'tpt',version_id:tptNative.version_id,
  source_artifacts:['games/tpt/first-p11-two-prestige-samples.json','games/tpt/first-p11-two-prestige-probe.cjs'],
  source_sha256:tptNative.source_sha256,evidence_level:'E3',model_level:'M2',
  start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'original initial points/Prestige/p11 cost/buyUpg/getPointGen/doReset, reduced other layer predicates',
  omitted_systems:['full browser clock and updateTemp','achievement/milestone effects',
   'other unlocked layers','side row','save/offline','original normal-play checkpoint'],
  scheduler:'fixed 0.5s experimental accrual, 25s; first Prestige time and p11 buy delay policies',
  goal_event:'second_prestige',
  policies:tptNative.policies.map(s=>policy(s.policy.name,s.policy,
   'second source doReset(p) successful',s.second_prestige_seconds,25,{
    milestones:{first_prestige:metric(s.first_prestige_seconds,'game_seconds'),
     p11_purchase:metric(s.p11_buy_seconds,'game_seconds','policy_never_purchases_p11')},
    final_state:s.final,checkpoint_count:s.checkpoints.length}))},
 {segment_id:'shark-early-level-24s',game_id:'shark',version_id:shark.version_id,
  source_artifacts:['games/shark/simulation.json'],source_sha256:null,
  evidence_level:'E2',model_level:'M2',start_state_provenance:'game_initialization',independent_reference_crosscheck:false,
  original_execution_scope:shark.mode+' source VM and constrained automation-free purchase decisions',
  omitted_systems:['full prestige','Core','later systems','actual user reaction time','offline'],
  scheduler:'30 ticks/s, 24s; idle vs buy levels each tick vs buy s1 after levels',
  goal_event:'shark_level_3',
  policies:shark.strategies.map(s=>policy(s.strategy,{strategy:s.strategy},
   'first shark-level 3 purchase',s.events.find(e=>e.kind==='shark-level'&&e.level==='3')?.seconds??null,24,{
    milestones:{first_shark_level:metric(s.events.find(e=>e.kind==='shark-level')?.seconds??null,'game_seconds'),
      first_s1:metric(s.events.find(e=>e.kind==='s1')?.seconds??null,'game_seconds')},
    final_state:s.points[s.points.length-1],checkpoint_count:s.points.length
   }))},
 {segment_id:'shark-s1-investment-42s',game_id:'shark',version_id:shark42.version_id,
  source_artifacts:['games/shark/early-s1-extended-samples.json','games/shark/early-s1-extended-probe.cjs'],
  source_sha256:null,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'game_initialization',independent_reference_crosscheck:false,
  original_execution_scope:'pinned original getPlayerData, updateTemp/calc, Shark and s1 purchase at 30FPS',
  omitted_systems:['real user response time','first Prestige','Core','other upgrade strategies','offline and save/load'],
  scheduler:'42 seconds at 30fps, level purchase before optional s1 purchase, no automatic full-game progression',
  goal_event:'shark_level_3',
  policies:shark42.summary.map(r=>policy(r.strategy,{strategy:r.strategy},
   'first Shark level3 purchase',r.first_level3,42,{
    milestones:{first_s1:metric(r.first_s1,'game_seconds',r.first_s1===null?'policy_did_not_buy_s1':null)},
    fish_balance_crossover_against_level_only:r.strategy==='level-only'
     ? {metric_value:null,unit:'game_seconds',not_applicable:true,missing_reason:null}
     : metric(r.fish_balance_crossover_against_level_only_seconds,'game_seconds',
       'not_observed_within_42_seconds'),
    final_state:r.final,checkpoint_count:42,
    actions:{shark_level_purchases:r.level_purchase_count,s1_purchases:r.s1_purchase_count}
   }))},
 {segment_id:'shark-investment-prestige-120s',game_id:'shark',version_id:shark120.version_id,
  source_artifacts:['games/shark/prestige-continuation-120s-samples.json','games/shark/prestige-continuation-120s-probe.cjs'],
  source_sha256:null,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'game_initialization',independent_reference_crosscheck:false,
  original_execution_scope:'source getPlayerData/updateTemp/calc/Shark level and s1 purchases; source RESETS.prestige gate and optional reset when available',
  omitted_systems:['browser timers and manual reaction','other Shark upgrades and research decisions','automation','offline and save/load','Core','normal play crosscheck'],
  scheduler:'120 seconds, 30Hz original VM; source level then optional s1 then conditional Prestige decisions',
  goal_event:'shark_level_5',
  policies:shark120.policies.map(s=>policy(s.id,{policy:s.id},
   'first original Shark level5 purchase',
   s.events.find(e=>e.type==='level'&&e.to==='5')?.t??null,120,{
    milestones:{
     shark_level_4:metric(s.events.find(e=>e.type==='level'&&e.to==='4')?.t??null,'game_seconds'),
     first_s1:metric(s.times.firstS1,'game_seconds'),
     prestige_available:metric(s.times.firstPrestigeAvailable,'game_seconds','not_reached_in_120_seconds'),
     first_prestige:metric(s.times.firstPrestige,'game_seconds','not_reached_in_120_seconds')},
    final_state:s.final,checkpoint_count:s.checkpoints.length,
    actions:{level_purchases:s.levelBuys,s1_purchases:s.s1Buys,prestige_resets:s.prestigeResets}
   }))},
 {segment_id:'shark-first-s2-reserve-320s',game_id:'shark',version_id:sharkS2.version_id,
  source_artifacts:['games/shark/first-s2-reserve-320s-10hz-samples.json','games/shark/first-s2-reserve-320s-10hz-probe.cjs',
    'games/shark/first-s2-240s-10hz-samples.json','games/shark/first-s2-240s-10hz-probe.cjs'],
  source_sha256:null,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'game_initialization',independent_reference_crosscheck:false,
  original_execution_scope:'pinned Shark VM updateTemp/calc/upgradeShark and original s1/s2 purchase gates; 240s shared-prefix comparison against shorter source VM',
  omitted_systems:['native 30FPS browser clock','manual interaction/other upgrades','automation','offline/save','Prestige reset'],
  scheduler:'320 game seconds; 10Hz policy decisions; buy Shark level then s1 according to stop time then first s2 if affordable',
  goal_event:'first_s2_purchased',
  policies:sharkS2.policies.map(s=>policy(s.policy,{stopS1At:s.stopS1At},
   'first original buySharkUpgrade(s2) successful',s.first.s2,320,{
    milestones:{
     shark_level_6:metric(s.first.level6,'game_seconds'),
     shark_level_7:metric(s.first.level7,'game_seconds'),
     prestige_available:metric(s.first.prestigeReady,'game_seconds','not_observed_in_320_seconds')},
    final_state:s.final,checkpoint_count:s.checkpoints.length,
    actions:{level_purchases:s.actions.levelBuys,s1_purchases:s.actions.s1Buys,
      s2_purchases:s.actions.s2Buys}
   }))},
 {segment_id:'imr-first-rank-60s',game_id:'imr',version_id:imr.version_id,
  source_artifacts:['games/imr/simulation.json'],source_sha256:null,
  evidence_level:'E2',model_level:'M2',start_state_provenance:'game_initialization',independent_reference_crosscheck:false,
  original_execution_scope:imr.mode+' source VM, early Rank and Muscler decisions only',
  omitted_systems:['later Mass tiers','scaling chains','prestige loops','offline'],
  scheduler:'20 ticks/s, 60s; idle or first rank and three Muscler buys',
  goal_event:'first_rank',
  policies:imr.strategies.map(s=>policy(s.strategy,{strategy:s.strategy},
   'first original rank transition',s.events.find(e=>e.kind==='rank')?.seconds??null,60,{
    milestones:{first_muscler:metric(s.events.find(e=>e.kind==='muscler')?.seconds??null,'game_seconds')},
    final_state:s.points[s.points.length-1],checkpoint_count:s.points.length
   }))},
 {segment_id:'imr-muscler-level3-90s',game_id:'imr',version_id:imrNative.version_id,
  source_artifacts:['games/imr/rank-muscler-investment-90s-samples.json','games/imr/rank-muscler-investment-90s-probe.cjs'],
  source_sha256:null,evidence_level:'E2',model_level:'M2',
  start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'source getPlayerData/updateTemp/calc/RANKS.reset/BUILDINGS.buy with quotes.push(1) injected',
  omitted_systems:['original browser event timing','offline/save','rank beyond first','other Mass buildings','automation'],
  scheduler:'90s and 20fps, one Rank reset and at most three Muscler purchases',
  goal_event:'muscler_level_3',
  policies:imrNative.summary.map(s=>policy(s.policy,{policy:s.policy},
   'player.build.mass_1.amt>=3',s.muscler_level_3,90,{
    milestones:{first_rank:metric(s.first_rank,'game_seconds'),
     first_muscler:metric(s.first_muscler,'game_seconds'),
     mass_balance_crossover_vs_rank_only:s.policy==='rank-only'
      ? {metric_value:null,unit:'game_seconds',not_applicable:true,missing_reason:null}
      : metric(s.first_mass_balance_crossover_vs_rank_only_seconds,'game_seconds',
       'not_observed_or_not_comparable_with_rank_only')},
    final_state:s.final,checkpoint_count:90}))},
 {segment_id:'ad-second-dimension-300s',game_id:'ad',version_id:'unresolved_in_sensitivity_snapshot',
  source_artifacts:['games/ad/sensitivity.json'],source_sha256:null,
  evidence_level:'E1',model_level:'M2',start_state_provenance:'injected',independent_reference_crosscheck:false,
  original_execution_scope:'reduced two-tier dimension simulator; original complete engine not run',
  omitted_systems:['all higher dimensions','Galaxy/Infinity','other upgrades','save/load','full automation'],
  scheduler:'33ms model steps for 300s; second-tier prioritized; nine cost/production param combinations',
  goal_event:'first_second_tier_purchase',
  policies:ad.rows.map(r=>policy('cost-'+r.costFactor+'-production-'+r.productionFactor,
   {costFactor:r.costFactor,productionFactor:r.productionFactor},
   'first_purchase_ms[1] is a recorded time',r.first_purchase_ms[1]===null?null:r.first_purchase_ms[1]/1000,ad.duration_ms/1000,{
    final_state:r.final,checkpoint_count:0,input_variation:true}))}
];
assert.equal(models.length,14);
const policies=models.reduce((n,s)=>n+s.policies.length,0);
assert.equal(policies,72);
for(const m of models){
 assert.ok(m.policies.length>=2);
 assert.ok(m.source_artifacts.every(x=>!x.startsWith('/')&&!x.includes('..')));
 assert.ok(m.omitted_systems.length>0&&!m.independent_reference_crosscheck);
 for(const p of m.policies){
  if(p.time_to_event.metric_value===null)assert.equal(typeof p.time_to_event.missing_reason,'string');
  if(p.time_to_event.metric_value!==null)assert.ok(p.time_to_event.metric_value<=p.observation_horizon_seconds);
 }
}
const output={schema_version:'1.0.0',scope:'source bounded partial policy metadata and metric normalization; not independently validated normal browser gameplay',
 model_assertions:{normal_play_verified:0,independent_reference_crosschecked:0,automatic_balance_ready:0},
 counts:{game_ids:new Set(models.map(m=>m.game_id)).size,segments:models.length,policy_variants:policies,
  observed_goals:models.reduce((n,m)=>n+m.policies.filter(p=>p.time_to_event.metric_value!==null).length,0)},
 segments:models};
if(process.argv.includes('--check')){
 assert.deepEqual(output,require('./segment-registry.json'),'source-backed growth segment registry changed');
 console.log(JSON.stringify({verified:'partial_source_policy_evidence_only',...output.counts}));
}else console.log(JSON.stringify(output));
