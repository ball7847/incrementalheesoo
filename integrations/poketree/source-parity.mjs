// Read-only cross-engine fixture runner: requires local checkout of pinned
// poketreeincremental source and its npm dependencies. Not part of game build.
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";
import {writeFileSync} from "node:fs";

const game=resolve(process.argv[2]||"");
const outfile=resolve(process.argv[3]||"/tmp/poketree-original-parity.json");
const load=async p=>import(pathToFileURL(resolve(game,"web-game/src",p)).href);
const {BALANCE}=await load("balance-config.js");
const {SPECIES}=await load("pokemon.js");
const {treeCost,leafCost,rootCost,growthPerSecond,influenceRadiusKm}=await load("balance-model.js");
const {freshState,upgradeCosts,production,influence,buy,tick}=await load("game.js");
const {eligibleSpecies,arrivalIntervalSeconds,advanceArrival,weightForCount}=await load("pokemon.js");
const {LargeNumber:D}=await load("large-number.js");

const state=(tree=0,leaves=0,root=0,pokemon={},lifetime="0")=>({
  ...freshState(),
  levels:{tree,leaves,root},
  pokemon:{...pokemon},
  lifetime:D.from(lifetime),
  growth:D.from(lifetime)
});
const fixtures=[
  state(0,0,0),
  state(8,0,0),
  state(8,10,0),
  state(16,10,10,{"bulbasaur":1,"charmander":1,"squirtle":1},"2000"),
  state(20,20,20,{"weedle":5,"caterpie":5,"geodude":3},"2000"),
  state(0,0,0,{"caterpie":1},"2000")
];
const values=fixtures.map(s=>{
 const r=influence(s);
 return {levels:s.levels,lifetime:s.lifetime.toString(),pokemon:s.pokemon,
  radius:r,interval:arrivalIntervalSeconds(r),gpRate:production(s).toString(),
  eligible:eligibleSpecies(SPECIES,s,r).map(x=>x.id),
  typeSample:{...s.pokemon}};
});
const costs={};
for(const id of ["tree","leaves","root"]){
 costs[id]=[0,10,18,19,20].map(n=>{
  const v=upgradeCosts(id,n);
  return {level:n,gp:v.growth.toString(),energyType:v.energyType,energy:v.energy.toString()};
 });
}
const simulated=state(8,0,0);
const after=advanceArrival(simulated,60,influence(simulated),SPECIES,()=>0);
const instant={...state(0,0,0),growth:D.from("1000000000000000000000000000000")};
const purchase=buy(instant,"root");
function gameTrace(policy){
 let s=freshState();
 const points=[];
 for(let second=1;second<=600;second++){
  s=tick(s,1,()=>0.25);
  let priority;
  if(policy==="idle")priority=[];
  else if(policy==="tree-first")priority=["tree","leaves","root"];
  else priority=["tree","leaves","root"].sort((a,b)=>s.levels[a]-s.levels[b]||["tree","leaves","root"].indexOf(a)-["tree","leaves","root"].indexOf(b));
  for(const upgrade of priority){
   const fee=upgradeCosts(upgrade,s.levels[upgrade]);
   if(s.growth.compare(fee.growth)>=0&&s.energy[fee.energyType].compare(fee.energy)>=0){
    s=buy(s,upgrade).state;break;
   }
  }
  if([60,120,240,360,480,600].includes(second)){
   points.push({t:second,levels:s.levels,gp:s.growth.toString(),lifetime:s.lifetime.toString(),
    pokemon:s.pokemon,arrivalElapsed:s.arrivalElapsed,radius:influence(s),
    energies:{normal:s.energy.normal.toString(),grass:s.energy.grass.toString(),ground:s.energy.ground.toString()}});
  }
 }
 return points;
}
const traces={idle:gameTrace("idle"),"tree-first":gameTrace("tree-first"),balanced:gameTrace("balanced")};
const report={balance:BALANCE,species:SPECIES,values,costs,traces,firstArrival:{pokemon:after.pokemon,elapsed:after.arrivalElapsed},
  rootFirstPurchase:{bought:purchase.bought,root:purchase.state.levels.root},
  weights:[0,1,2,3,4,6,18,102].map(weightForCount)};
writeFileSync(outfile,JSON.stringify(report,null,2)+"\n");
process.stdout.write("PokeTree actual JavaScript parity fixtures: "+outfile+"\n");
