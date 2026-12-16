// Generate a research-only JSON snapshot from the REAL PokeTree JavaScript modules.
// Fail-closed when game algorithm changes: these fingerprints exclude only the
// SPECIES literal, not the eligibility/arrival implementation around it.
// No game build changes, no magic regex-based Python source guessing.
import {readFileSync,writeFileSync} from "node:fs";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
const [gamePath,outputPath,sourceSha]=process.argv.slice(2);
if(!gamePath||!outputPath||!sourceSha||!/^[a-f0-9]{40}$/.test(sourceSha)){
 throw new Error("usage: node extract-rules.mjs GAME_DIR OUTPUT_JSON FULL_GAME_COMMIT_SHA");
}
const game=resolve(gamePath),output=resolve(outputPath);
const sourceDir=resolve(game,"web-game/src");
const load=async p=>import(pathToFileURL(resolve(sourceDir,p)).href);
const read=p=>readFileSync(resolve(sourceDir,p),"utf8");
const {BALANCE}=await load("balance-config.js");
const {SPECIES,TYPE_IDS}=await load("pokemon.js");
const referencePath=resolve(import.meta.dirname||resolve("."),"reference.json");
// Node22 import.meta.dirname available; if running older Node, fail rather than guess.
const previous=JSON.parse(readFileSync(referencePath,"utf8"));
function fingerprint(str){
 let h=2166136261;
 for(let i=0;i<str.length;i++){h^=str.charCodeAt(i);h=Math.imul(h,16777619);}
 return (h>>>0).toString(16).padStart(8,"0");
}
const pokemonCode=read("pokemon.js");
const replaced=pokemonCode.replace(/export const SPECIES=Object\.freeze\(\[[\s\S]*?\]\);/,"export const SPECIES=<DATA>;");
if(replaced===pokemonCode)throw new Error("Unsupported Pokemon source declaration; manual review required");
const frameMatch=read("main.js").match(/let last=performance\.now\(\)[\s\S]*?render\(\);requestAnimationFrame\(frame\);/);
if(!frameMatch)throw new Error("Unknown game browser frame scheduling; manual model review required");
const guard={
 "balance-model.js":fingerprint(read("balance-model.js")),
 "game.js":fingerprint(read("game.js")),
 "pokemon.js":fingerprint(replaced),
 "large-number.js":fingerprint(read("large-number.js")),
 "package.json":fingerprint(readFileSync(resolve(game,"package.json"),"utf8")),
 "main-frame.js":fingerprint(frameMatch[0])
};
const oldGuard=previous.source?.logic_fingerprints;
if(!oldGuard||Object.keys(guard).some(k=>guard[k]!==oldGuard[k])){
 throw new Error("GAME LOGIC DRIFT: source engine changed; automatic rules sync blocked until manual adapter review. Expected="+JSON.stringify(oldGuard)+" actual="+JSON.stringify(guard));
}
function keys(o,allowed,label){
 if(!o||typeof o!=="object"||Array.isArray(o))throw new Error(label+" must be a plain object");
 const extra=Object.keys(o).filter(k=>!allowed.includes(k));
 if(extra.length)throw new Error(label+" has unsupported keys "+extra.join(","));
}
const schema=previous.schema;
if(schema!=="poketree-snapshot-v1")throw new Error("Unsupported snapshot schema");
keys(BALANCE,["id","simulation","baseGrowthPerSecond","maxUpgradeLevel","tree","leaves","root","energyGate","influence","regionMilestonesKm","exampleTypeBuffMultiplier"],"BALANCE");
for(const u of ["tree","leaves","root"]){
 const allowed=["baseCost","geometric","quadratic",...(u==="tree"?["productionPower"]:u==="leaves"?["additiveBonusPerLevel"]:[])];
 keys(BALANCE[u],allowed,u);
 for(const k of ["baseCost","geometric","quadratic"])if(!(k in BALANCE[u]))throw new Error("Missing "+u+"."+k);
}
keys(BALANCE.energyGate,["startTargetLevel","baseCost","geometric","types"],"energyGate");
keys(BALANCE.influence,["basePower","treePower","rootPower","synergy","populationDensityPerKm2"],"influence");
keys(BALANCE.energyGate.types,["tree","leaves","root"],"energyGate.types");
if(Object.keys(BALANCE.energyGate.types).length!==3)throw new Error("Energy gates must have exactly 3 upgrades");
const nonnegative=(v,label)=>{if(!Number.isFinite(Number(v))||Number(v)<0)throw new Error("Invalid "+label);return String(v);};
const species=JSON.parse(JSON.stringify(SPECIES));
if(species.length===0||species.length>300)throw new Error("Unsupported species count");
const ids=new Set(species.map(x=>x.id));
if(ids.size!==species.length)throw new Error("Duplicate Pokemon ID");
if(TYPE_IDS.length!==18||new Set(TYPE_IDS).size!==18)throw new Error("Unexpected type taxonomy");
for(const x of species){
 keys(x,["id","name","types","requires"],"species");
 if(typeof x.id!=="string"||!/^[a-z0-9-]+$/.test(x.id)||typeof x.name!=="string"||!x.name)throw new Error("Invalid species ID/name");
 if(!Array.isArray(x.types)||x.types.length<1||x.types.length>2||new Set(x.types).size!==x.types.length||x.types.some(t=>!TYPE_IDS.includes(t)))throw new Error("Invalid type(s) for "+x.id);
 keys(x.requires||{},["tree","leaves","root","radius","lifetimeGP","pokemon","pokemonAny"],x.id+".requires");
 for(const [k,v] of Object.entries(x.requires||{})){
  if(k==="pokemon"||k==="pokemonAny"){
   keys(v,Array.from(ids),x.id+"."+k);
   if(!Object.keys(v).length)throw new Error("Empty condition "+x.id+"."+k);
   for(const [id,n] of Object.entries(v))if(!Number.isSafeInteger(n)||n<1)throw new Error("Invalid count condition "+id);
  }else if(k==="lifetimeGP")nonnegative(v,x.id+"."+k);
  else if(k==="radius")nonnegative(v,x.id+"."+k);
  else if(!Number.isSafeInteger(v)||v<0)throw new Error("Invalid level condition "+x.id+"."+k);
 }
}
const safe=() => {
 for(const u of ["tree","leaves","root"]){
  for(const k of ["baseCost","geometric","quadratic"])nonnegative(BALANCE[u][k],u+"."+k);
 }
 for(const k of ["basePower","treePower","rootPower","synergy"])nonnegative(BALANCE.influence[k],"influence."+k);
 for(const k of ["baseCost","geometric"])nonnegative(BALANCE.energyGate[k],"gate."+k);
 nonnegative(BALANCE.baseGrowthPerSecond,"base GP");
 nonnegative(BALANCE.leaves.additiveBonusPerLevel,"LL bonus");
 nonnegative(BALANCE.tree.productionPower,"TL power");
 if(!Number.isSafeInteger(BALANCE.maxUpgradeLevel)||BALANCE.maxUpgradeLevel<20)throw new Error("Invalid max level");
 if(!Number.isSafeInteger(BALANCE.energyGate.startTargetLevel)||BALANCE.energyGate.startTargetLevel<1)throw new Error("Invalid gate level");
 if(Object.values(BALANCE.energyGate.types).some(t=>!TYPE_IDS.includes(t)))throw new Error("Unknown energy type");
};safe();
const toCost=u=>({base:String(BALANCE[u].baseCost),geometric:String(BALANCE[u].geometric),quadratic:String(BALANCE[u].quadratic)});
const unmodeled={
 regionMilestonesKm:BALANCE.regionMilestonesKm,
 populationDensityPerKm2:BALANCE.influence.populationDensityPerKm2,
 exampleTypeBuffMultiplier:BALANCE.exampleTypeBuffMultiplier
};
if(JSON.stringify(unmodeled)!==JSON.stringify(previous.unmodeled_balance)){
 throw new Error("UNMODELED BALANCE DATA CHANGED: region/density/example buff requires manual simulation review");
}
const snapshot={
 schema,
 source:{
  repository:"ball7847/poketreeincremental",
  commit:sourceSha,
  files:previous.source.files,
  note:previous.source.note,
  logic_fingerprints:guard
 },
 unmodeled_balance:unmodeled,
 max_upgrade_level:BALANCE.maxUpgradeLevel,
 base_growth_per_second:String(BALANCE.baseGrowthPerSecond),
 costs:{tree:toCost("tree"),leaves:toCost("leaves"),root:toCost("root")},
 tree_production_power:String(BALANCE.tree.productionPower),
 leaves_additive_bonus:String(BALANCE.leaves.additiveBonusPerLevel),
 influence:{base:BALANCE.influence.basePower,tree:BALANCE.influence.treePower,root:BALANCE.influence.rootPower,synergy:BALANCE.influence.synergy},
 arrival:{
  initial_radius_power:BALANCE.influence.basePower,
  initial_interval_seconds:60,
  anchor_radius_km:10,
  anchor_interval_seconds:1
 },
 energy_gate:{
  first_target_level:BALANCE.energyGate.startTargetLevel,
  base_cost:String(BALANCE.energyGate.baseCost),
  geometric:String(BALANCE.energyGate.geometric),
  types:BALANCE.energyGate.types,
  status:previous.energy_gate.status
 },
 species
};
writeFileSync(output,JSON.stringify(snapshot,null,2)+"\n");
process.stdout.write(JSON.stringify({status:"extracted",game_sha:sourceSha,species:species.length,logic_fingerprints:guard})+"\n");
