'use strict';
// Reduced pre-Prestige projection. Never original runtime or browser completion evidence.
function runProjection(start, end, hz, decisionHz, policy, checkpointSeconds=[]){
 if(!Number.isInteger(hz)||!Number.isInteger(decisionHz)||hz<1||decisionHz<1||hz%decisionHz!==0)throw Error('decisionHz must divide simulation Hz');
 const initialTick=Math.round(start.seconds*hz);
 if(Math.abs(initialTick/hz-start.seconds)>1e-9)throw Error('unaligned initial state');
 const stride=hz/decisionHz, requested=new Set(checkpointSeconds.map(t=>Math.round(t*hz)));
 let fish=Number(start.fish),total=Number(start.totalFish),L=Number(start.sharkLevel??start.level),a=Number(start.s1),b=Number(start.s2??0),c=Number(start.s3??0);
 if(!Number.isFinite(start.seconds)||start.seconds<0||!Number.isFinite(end)||end<start.seconds||!Number.isSafeInteger(Math.round(end*hz)))throw Error('invalid time range');
 if(![fish,total,L,a,b,c].every(Number.isFinite)||fish<0||total<0||![L,a,b,c].every(x=>Number.isSafeInteger(x)&&x>=0)||L>=100||c>=30)throw Error('invalid or out-of-scope initial state');
 for(const key of ['s1Cap','s2Cap','s3Cap',...(Object.hasOwn(policy,'s1AfterS3Cap')?['s1AfterS3Cap']:[])]){
  const cap=policy[key];if(cap!==null&&(!Number.isSafeInteger(cap)||cap<0))throw Error('invalid policy cap: '+key);
 }
 if(policy.stopS1At!==null&&(!Number.isFinite(policy.stopS1At)||policy.stopS1At<0))throw Error('invalid stop time');
 // A partial checkpoint cannot reconstruct a pending s3 cache transition.
 if(c!==0&&start.cachedS3===undefined)throw Error('cachedS3 required for a nonzero s3 start');
 if(start.cachedS3!==undefined&&(!Number.isInteger(start.cachedS3)||start.cachedS3<0||start.cachedS3>c))throw Error('invalid s3 cache');
 const startLevels={L,a,b,c}, first={level15:null,firstS3:null,prestigeReady:null},events=[],checkpoints=[];
 const actions={level:0,s1:0,s2:0,s3:0};
 const allow=(v,cap)=>cap===null||v<cap;
 let finalTick=initialTick,rate=0,cachedS3=start.cachedS3??c;
 for(let i=initialTick+1;i<=Math.round(end*hz);i++){
  if(L>=100||c>=30)throw Error('outside pre-Prestige reduced formula scope');
  const t=i/hz;
  // Original updateSharkTemp evaluates s1 before refreshing the s3 cache.
  rate=L===0?0:L*(2+b)**L*(a+1)**(1+cachedS3/2);
  cachedS3=c;
  if(!Number.isFinite(rate))throw Error('nonfinite projected rate');
  fish+=rate/hz;total+=rate/hz;
  if(!Number.isFinite(fish)||!Number.isFinite(total))throw Error('nonfinite projected balance');
  if(i%stride===0){
   let cost=10**(L<=10?L:L*L/10);
   if(fish>=cost){fish-=cost;L++;actions.level++;events.push({type:'level',value:L,t});if(L===15)first.level15=t;}
   const s1Cap=c>0&&Object.hasOwn(policy,'s1AfterS3Cap')?policy.s1AfterS3Cap:policy.s1Cap;
   cost=100*1.1**a;
   if(L>=3&&allow(a,s1Cap)&&(policy.stopS1At===null||t<=policy.stopS1At)&&fish>=cost){fish-=cost;a++;actions.s1++;}
   cost=10**(6+b**1.25);
   if(L>=7&&allow(b,policy.s2Cap)&&fish>=cost){fish-=cost;b++;actions.s2++;events.push({type:'s2',value:b,t});}
   cost=10**(21+3*c**1.25);
   if(L>=15&&allow(c,policy.s3Cap)&&fish>=cost){fish-=cost;c++;actions.s3++;events.push({type:'s3',value:c,t});if(c===1)first.firstS3=t;}
  }
  finalTick=i;
  if(requested.has(i))checkpoints.push({seconds:t,fish,totalFish:total,sharkLevel:L,s1:a,s2:b,s3:c,fishRate:rate});
  if(total>=1e36){first.prestigeReady=t;events.push({type:'prestigeReady',t});break;}
 }
 return {policy:policy.id,hz,decisionHz,startSeconds:start.seconds,first,events,actions,checkpoints,final:{seconds:finalTick/hz,fish,totalFish:total,sharkLevel:L,s1:a,s2:b,s3:c,fishRate:rate},startLevels};
}
function buildProjection(d10,d30){
 const base=(id,s1Cap=null,stopS1At=null,s2Cap=null,s3Cap=null)=>({id,s1Cap,stopS1At,s2Cap,s3Cap});
 const validations=[];
 const validate=(label,p,start,end,hz,policy,refs)=>{
  const x=runProjection(start,end,hz,hz,policy,refs.map(c=>c.seconds));
  let maxFish=0,maxTotal=0,maxRate=0,mismatches=0;
  if(x.checkpoints.length!==refs.length)throw Error('checkpoint count mismatch: '+label);
  const rel=(a,b)=>Math.abs(a-b)/Math.max(1,Math.abs(b));
  for(let i=0;i<refs.length;i++){
   const a=x.checkpoints[i],b=refs[i];
   if(a.seconds!==b.seconds||a.sharkLevel!==Number(b.sharkLevel??b.level)||a.s1!==Number(b.s1)||a.s2!==Number(b.s2??0)||a.s3!==0)mismatches++;
   maxFish=Math.max(maxFish,rel(a.fish,Number(b.fish)));
   maxTotal=Math.max(maxTotal,rel(a.totalFish,Number(b.totalFish)));
   maxRate=Math.max(maxRate,rel(a.fishRate,Number(b.fishRate??b.fishGain)));
  }
  if(mismatches||Math.max(maxFish,maxTotal,maxRate)>1e-9)throw Error('source prefix replay failed: '+JSON.stringify({label,mismatches,maxFish,maxTotal,maxRate}));
  validations.push({policy:label,hz,startSeconds:start.seconds,endSeconds:end,checkpoints:refs.length,stateMismatches:mismatches,maxRelativeFish:maxFish,maxRelativeTotal:maxTotal,maxRelativeRate:maxRate});
 };
 for(const p of d10.policies){
  const s=p.checkpoints.find(c=>c.seconds===120);
  validate(p.policy,p,s,320,10,base(p.policy,null,p.stopS1At,p.policy==='s1-forever'?0:1,0),p.checkpoints.filter(c=>c.seconds>120));
 }
 for(const p of d30.policies){
  const s=p.checkpoints.find(c=>c.seconds===42);
  const cap=p.id==='level-only'?0:p.id==='s1-once'?1:null;
  validate(p.id,p,s,120,30,base(p.id,cap,null,0,0),p.checkpoints.filter(c=>c.seconds>42));
 }
 const start=d10.policies.find(p=>p.policy==='s1-stop120-s2once').final;
 const caps=[61,75,100,125,150,175,200,250,300,400,500,600,700,800,null];
 const baseline=[base('s2-once',61,320,1,0),base('s2-only',61,320),base('s1-cap100',100),base('s1-cap150',150),base('s1-s2-s3-repeat'),{...base('s1-cap150-resume-after-s3',150),s1AfterS3Cap:null}];
 const sweep=caps.flatMap(cap=>[base('fixed-'+(cap??'unlimited'),cap),{...base('resume-after-s3-'+(cap??'unlimited'),cap),s1AfterS3Cap:null}]).filter(p=>p.id!=='resume-after-s3-unlimited');
 const clocks=[{hz:10,decisionHz:10},{hz:30,decisionHz:10},{hz:30,decisionHz:30}];
 const summarize=x=>({policy:x.policy,hz:x.hz,decisionHz:x.decisionHz,startSeconds:x.startSeconds,first:x.first,actions:x.actions,final:x.final});
 const baselineResults=clocks.flatMap(({hz,decisionHz})=>baseline.map(p=>summarize(runProjection(start,7200,hz,decisionHz,p))));
 const sweepResults=clocks.flatMap(({hz,decisionHz})=>sweep.map(p=>summarize(runProjection(start,7200,hz,decisionHz,p))));
 const goals=['level15','firstS3','prestigeReady'];
 const bestByClock=clocks.map(({hz,decisionHz})=>{
  const rows=sweepResults.filter(r=>r.hz===hz&&r.decisionHz===decisionHz);
  const best=Object.fromEntries(goals.map(goal=>{
   const eligible=rows.filter(r=>r.first[goal]!==null);
   if(!eligible.length)return[goal,null];
   const min=Math.min(...eligible.map(r=>r.first[goal]));
   return[goal,{seconds:min,policies:eligible.filter(r=>r.first[goal]===min).map(r=>r.policy)}];
  }));
  const eligible=rows.filter(r=>r.first.level15!==null&&r.first.prestigeReady!==null);
  const frontier=eligible.filter(a=>!eligible.some(b=>b.first.level15<=a.first.level15&&b.first.prestigeReady<=a.first.prestigeReady&&(b.first.level15<a.first.level15||b.first.prestigeReady<a.first.prestigeReady))).map(r=>({policy:r.policy,level15:r.first.level15,prestigeReady:r.first.prestigeReady,actions:Object.values(r.actions).reduce((a,b)=>a+b,0)}));
  return {hz,decisionHz,best,frontier,reachedPrestige:eligible.length,policies:rows.length};
 });
 return {game_id:'shark',version_id:d10.version_id,model_level:'M2',evidence_level:'E2',normal_play_verified:false,independent_reference_crosscheck:false,automatic_balance_ready:false,model_kind:'reduced arithmetic projection; source checkpoint replay only; no original VM beyond 320s',start_state_provenance:'pinned original 10Hz 320s partial checkpoint; not full save',horizonSeconds:7200,sourceFiles:['js/features/shark.js','js/modules/currency.js','js/modules/scalings.js','js/features/resets.js'],sourceSnapshots:['first-s2-reserve-320s-10hz-samples.json','prestige-continuation-120s-samples.json'],errorDefinition:'absolute difference divided by max(1,abs(source)); validation only in prefix',omitted:['original runtime after 320s','independent browser replay','other actions, resets, research, automation, save/offline','late scaling and non-neutral bonuses'],validation:validations,start,baselinePolicies:baseline,sweepPolicies:sweep,clocks,baselineResults,sweepResults,bestByClock};
}
module.exports={runProjection,buildProjection};
if(require.main===module){
 const fs=require('node:fs'),assert=require('node:assert/strict');
 const data=buildProjection(require('./first-s2-reserve-320s-10hz-samples.json'),require('./prestige-continuation-120s-samples.json'));
 const target=__dirname+'/prestige-projection-samples.json';
 const compare=(a,b,path='root')=>{if(typeof a==='number'&&typeof b==='number'){assert.ok(Math.abs(a-b)<=1e-9*Math.max(1,Math.abs(b)),path+': '+a+' != '+b);return;} if(a&&b&&typeof a==='object'&&typeof b==='object'){assert.deepEqual(Object.keys(a),Object.keys(b),path+' keys');for(const k of Object.keys(a))compare(a[k],b[k],path+'.'+k);return;}assert.equal(a,b,path);};
 if(process.argv.includes('--check')){compare(data,JSON.parse(fs.readFileSync(target,'utf8')));console.log('SHARK_REDUCED_PRESTIGE_PROJECTION_CHECK_OK');}
 else if(process.argv.includes('--write'))fs.writeFileSync(target,JSON.stringify(data,null,2)+'\n');
 else console.log(JSON.stringify({validation:data.validation,bestByClock:data.bestByClock,baselineResults:data.baselineResults}));
}
