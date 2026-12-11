'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {runProjection}=require('./prestige-projection.cjs');
const policy={id:'cache-boundary',s1Cap:0,s2Cap:0,s3Cap:1,stopS1At:null};
const start={seconds:0,fish:1e21,totalFish:0,sharkLevel:15,s1:99,s2:0,s3:0};
test('s3 purchase leaves one subsequent production tick on the old s1 exponent',()=>{
 const x=runProjection(start,0.3,10,10,policy,[0.1,0.2,0.3]);
 assert.equal(x.first.firstS3,0.1);
 assert.equal(x.checkpoints[0].fishRate,15*2**15*100);
 assert.equal(x.checkpoints[1].fishRate,x.checkpoints[0].fishRate);
 assert.equal(x.checkpoints[2].fishRate,10*x.checkpoints[0].fishRate);
});
test('invalid numbers, levels, clocks and unsupported cached starts fail closed',()=>{
 for(const patch of [{fish:NaN},{fish:Infinity},{fish:-1},{sharkLevel:100},{s3:30},{s1:1.5},{s3:1},{seconds:NaN}])
  assert.throws(()=>runProjection({...start,...patch},1,10,10,policy));
 assert.throws(()=>runProjection(start,Infinity,10,10,policy));
 assert.throws(()=>runProjection(start,1,30,7,policy));
 assert.throws(()=>runProjection(start,1,10,10,{...policy,s1Cap:undefined}));
});
