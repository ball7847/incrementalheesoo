// Read-only audit of the CURRENT PokeTree runtime. Does not modify either game.
 // Unlike the legacy v1 extractor, every assertion executes the original game
 // modules and checks independently specified, user-approved v6 invariants.
import {readFileSync,writeFileSync} from "node:fs";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
import {createHash} from "node:crypto";

const [rootArg,outputArg,sha]=process.argv.slice(2);
if(!rootArg||!outputArg||!/^[0-9a-f]{40}$/.test(sha||""))
 throw new Error("Usage: node audit-current-v2.mjs GAME_DIR OUTPUT_JSON SOURCE_SHA");
const root=resolve(rootArg),src=resolve(root,"web-game/src");
const load=p=>import(pathToFileURL(resolve(src,p)).href);
const [config,model,game,pokemon,effects]=await Promise.all([
 load("balance-config.js"),load("balance-model.js"),load("game.js"),
 load("pokemon.js"),load("pokemon-effects.js")
]);
const {BALANCE}=config,{SPECIES,TYPE_IDS}=pokemon;
function verify(condition,label){if(!condition)throw new Error("V2 CONTRACT MISMATCH: "+label);}
function near(actual,expected,label,epsilon=1e-8){
 verify(Number.isFinite(actual)&&Number.isFinite(expected)&&
 Math.abs(actual-expected)<=epsilon*Math.max(1,Math.abs(expected)),label+": "+actual+" != "+expected);
}
const costExpected=(id,level)=>{
 if(id==="tree")return level<2?[10,17][level]:Math.floor(10*3.5**(level-1));
 if(id==="leaves")return Math.floor((10+55*level)*1.4**Math.max(0,level-10));
 if(id==="root")return Math.floor(12*1.42**level*1.01**(level*level));
 if(id==="stem")return Math.floor(100000*10**level);
 throw new Error("unsupported upgrade");
};
const baseProduction=tl=>tl===0?0:tl*(2**tl-tl**1.1);
const upgradeNames=["tree","leaves","root","stem"];
verify(game.SAVE_VERSION===6,"save version must be v6");
verify(SPECIES.length===41,"roster changed; manual adapter review");
verify(TYPE_IDS.length===18&&new Set(TYPE_IDS).size===18,"18 energy types");
verify(JSON.stringify(BALANCE.unlockTreeLevel)===JSON.stringify({tree:0,leaves:2,root:10,stem:20}),"upgrade unlocks");
verify(JSON.stringify(BALANCE.tree.initialCosts)===JSON.stringify(["10","17"]),"TL starter costs");
verify(Number(BALANCE.leaves.additiveBonusPerLevel)===0.12,"LL additive factor");
verify(Number(BALANCE.stem.exponentPerLevel)===0.05,"SL exponent");
verify(BALANCE.influence.dragMeters===100&&BALANCE.influence.ratePower===8,"influence baseline");
verify(Object.keys(effects.POKEMON_EFFECTS).length===SPECIES.length,"Pokemon effect coverage");
const costs=[];
for(const id of upgradeNames){
 for(const level of [0,1,2,3,4,5,8,9,10,11,18,19,20,21,25]){
  const item=game.upgradeCosts(id,level);
  const expected=costExpected(id,level);
  near(item.growth.raw.toNumber(),expected,id+" price level "+level,1e-9);
  const target=level+1;
  const energyExpected=id==="stem"?0:id==="leaves"?(target>=11?target:0):
    (target>=20?Math.floor(10*1.5**(target-20)):0);
  near(item.energy.raw.toNumber(),energyExpected,id+" energy level "+level);
  costs.push({id,level,life:item.growth.toString(),energy:item.energy.toString(),type:item.energyType});
 }
}
const productions=[];
for(const [tl,ll,sl] of [[0,0,0],[1,0,0],[2,0,0],[5,5,0],[10,10,0],[16,10,2],[20,20,4],[25,25,10]]){
 const expected=baseProduction(tl)*(1+0.12*(ll===0?0:ll**(1+sl*.05)));
 const actual=model.growthPerSecond(tl,ll,[],sl).raw.toNumber();
 near(actual,expected,"LP production "+[tl,ll,sl].join("/"),1e-8);
 productions.push({tl,ll,sl,lifePerSecond:model.growthPerSecond(tl,ll,[],sl).toString()});
}
const influences=[];
for(const [tl,rl,meters,seconds] of [[0,0,0,1],[1,0,0,.05],[10,10,25,1],[20,20,500,.5]]){
 const power=tl===0?0:8*(tl+1)*(rl+1),drag=100;
 const expected=Math.sqrt((meters+drag)**2+2*power*seconds)-drag;
 near(model.advanceInfluenceMeters(meters,tl,rl,seconds,8),Math.max(meters,expected),
 "accumulated influence "+[tl,rl,meters,seconds]);
 influences.push({tl,rl,meters,seconds,after:model.advanceInfluenceMeters(meters,tl,rl,seconds,8)});
}
verify(game.freshState().growth.toString()==="10","starter LP");
verify(game.production(game.freshState()).toString()==="0","TL0 produces no LP");
verify(game.influence(game.freshState())===0,"TL0 has no influence");
verify(!game.buy(game.freshState(),"leaves").bought,"LL unavailable at TL0");
const first=game.buy(game.freshState(),"tree");
verify(first.bought&&first.state.levels.tree===1&&game.production(first.state).toString()==="1","first purchase");
near(pokemon.arrivalIntervalSeconds(0),60,"initial arrival anchor");
near(pokemon.arrivalIntervalSeconds(10),1,"10km arrival anchor");
verify(JSON.stringify([0,1,2,3,4,6,18,102].map(pokemon.weightForCount))===
 JSON.stringify([1,2,5,6,6,7,9,15]),"arrival weights");
const species=SPECIES.map(s=>({id:s.id,name:s.name,types:s.types,requires:s.requires}));
const sourceFiles=["balance-config.js","balance-model.js","game.js","pokemon.js","pokemon-effects.js","large-number.js"];
const sourceHashes=Object.fromEntries(sourceFiles.map(p=>[p,createHash("sha256").update(readFileSync(resolve(src,p))).digest("hex")]));
const profiles=[
 {tl:0,ll:0,rl:0,sl:0,meters:0,lifetime:"0",pokemon:{}},
 {tl:8,ll:10,rl:0,sl:0,meters:100,lifetime:"2000",pokemon:{rattata:3,pidgey:1,bellsprout:1}},
 {tl:16,ll:10,rl:10,sl:0,meters:1200,lifetime:"250000",pokemon:{bulbasaur:1,charmander:1,squirtle:1,mankey:1,weedle:5,caterpie:5}},
 {tl:25,ll:20,rl:20,sl:2,meters:2500,lifetime:"100000000",pokemon:{rattata:20,raticate:1,sentret:15,furret:1,pikachu:1,eevee:1,obstagoon:1,linoone_galar:20}},
 {tl:40,ll:25,rl:25,sl:5,meters:10000,lifetime:"1000000000000",pokemon:{zigzagoon:20,zigzagoon_galar:20,linoone:1,linoone_galar:1,lechonk:20,oinkologne_female:1,oinkologne_male:1}}
];
const profilesAudited=profiles.map(profile=>{
 const levels={tree:profile.tl,leaves:profile.ll,root:profile.rl,stem:profile.sl};
 const state={...game.freshState(),levels,pokemon:profile.pokemon,
  lifetime:game.freshState().lifetime.add(profile.lifetime),
  influenceMeters:profile.meters};
 const radius=game.influence(state);
 return {...profile,
  radiusKm:radius,effectiveMeters:game.influenceMeters(state),
  influenceRate:game.influenceRate(state),
  lifePerSecond:game.production(state).toString(),
  eligible:pokemon.eligibleSpecies(SPECIES,state,radius).map(s=>s.id),
  modifiers:effects.pokemonModifiers(state),
  energyRates:Object.fromEntries(Object.entries(game.typeRates(state)).map(([type,value])=>[type,value.toString()]))
 };
});
// Deterministic source-driven synthetic action policies for independent Python replay.
// Each trace executes ACTUAL game.tick and game.buy; only synthetic decisions are added.
function sourceTrace(policy,horizon=360){
 let current=game.freshState();
 const checkpoints=[];
 for(let t=1;t<=horizon;t++){
  current=game.tick(current,1,()=>0.25);
  if(policy!=="idle"){
   const order=policy==="tree-first"?upgradeNames:
    [...upgradeNames].sort((a,b)=>
      current.levels[a]-current.levels[b]||upgradeNames.indexOf(a)-upgradeNames.indexOf(b));
   for(const upgrade of order){
    const result=game.buy(current,upgrade);
    if(result.bought){current=result.state;break;}
   }
  }
  if(t%30===0){
   checkpoints.push({t,levels:{...current.levels},
    life:current.growth.toString(),lifetime:current.lifetime.toString(),
    radiusKm:game.influence(current),rawMeters:current.influenceMeters,
    influencePower:current.influenceRatePower,
    milestone:current.influenceMilestone,
    pokemon:{...current.pokemon},arrivalElapsed:current.arrivalElapsed,
    energy:Object.fromEntries(TYPE_IDS.map(type=>[type,current.energy[type].toString()]))});
  }
 }
 return {policy,seconds:horizon,draw:0.25,checkpoints};
}
const traces=["idle","tree-first","balanced"].map(p=>sourceTrace(p));
const snapshot={
 schema:"poketree-snapshot-v2-audit",status:"research-only-not-python-parity",
 source:{repository:"ball7847/poketreeincremental",commit:sha,sha256:sourceHashes},
 saveVersion:game.SAVE_VERSION,balance:BALANCE,
 species,effects:effects.POKEMON_EFFECTS,
 assertions:{costs,productions,influences,profiles:profilesAudited,traces,
  starterLife:first.state.growth.toString(),firstLifeRate:game.production(first.state).toString(),
  arrivalWeights:[0,1,2,3,4,6,18,102].map(pokemon.weightForCount)}
};
writeFileSync(resolve(outputArg),JSON.stringify(snapshot,null,2)+"\n");
console.log(JSON.stringify({status:"PASS",schema:snapshot.schema,source:sha,
 costs:costs.length,productions:productions.length,influences:influences.length,species:species.length}));
