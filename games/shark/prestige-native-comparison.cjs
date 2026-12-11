'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {runProjection}=require('./prestige-projection.cjs');
const projection=require('./prestige-projection-samples.json');
const native=require('./prestige-native-sparse-samples.json');
const results=native.results.map(({actual})=>{
 const refs=[...actual.checkpoints.filter(c=>c.seconds>320),actual.final];
 const times=[...new Set(refs.map(c=>c.seconds))];
 const policy=projection.sweepPolicies.find(p=>p.id===actual.policy);
 const replay=runProjection(projection.start,7200,10,10,policy,times);
 const maxima={fish:0,totalFish:0,fishRate:0};let states=0;
 for(const r of refs){
  const p=replay.checkpoints.find(c=>c.seconds===r.seconds);assert.ok(p);
  for(const k of ['sharkLevel','s1','s2','s3'])if(p[k]!==Number(r[k]))states++;
  for(const k of Object.keys(maxima)){
   const error=Math.abs(p[k]-Number(r[k]))/Math.max(1,Math.abs(Number(r[k])));
   assert.ok(Number.isFinite(error));maxima[k]=Math.max(maxima[k],error);
  }
 }
 assert.equal(states,0);assert.ok(Math.max(...Object.values(maxima))<1e-8);
 assert.deepEqual(replay.first,actual.first);
 return {policy:actual.policy,checkpointComparisons:refs.length,stateMismatches:states,maxRelativeError:maxima,
  nativeFirst:actual.first,projectionFirst:replay.first,goalDeltaSeconds:Object.fromEntries(Object.entries(replay.first).map(([k,v])=>[k,v===null?null:v-actual.first[k]]))};
});
const output={game_id:'shark',version_id:native.version_id,errorDefinition:'abs(projection-native)/max(1,abs(native))',
 source:'prestige-native-sparse-samples.json; not an independent browser reference',results};
if(process.argv.includes('--write'))fs.writeFileSync(__dirname+'/prestige-native-comparison.json',JSON.stringify(output,null,2)+'\n');
if(process.argv.includes('--check')){
 const expected=require('./prestige-native-comparison.json');
 // Node 22/24 pow/subtraction produced a 1.65e-15 absolute difference in
 // this *derived normalized-error statistic*. Keep the original 1e-8
 // model/native gate above and exact states/times; allow 16 Number ulps
 // near unit scale for the statistic only, without replacing evidence.
 for(let i=0;i<output.results.length;i++)for(const key of Object.keys(output.results[i].maxRelativeError)){
  const a=output.results[i].maxRelativeError[key],b=expected.results[i].maxRelativeError[key];
  assert.ok(Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=16*Number.EPSILON,'error statistic drift: '+key);
 }
 const stable=x=>({...x,results:x.results.map(({maxRelativeError,...r})=>r)});
 assert.deepEqual(stable(output),stable(expected));
}
console.log(JSON.stringify(output,null,2));
