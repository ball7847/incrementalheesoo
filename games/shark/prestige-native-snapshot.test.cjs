'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {compareNative}=require('./prestige-native-sparse-probe.cjs');
test('cross-runner Decimal event balance tolerates only bounded relative drift',()=>{
 const reference={actual:{events:[{seconds:320.1,fish:'1e28',totalFish:'1e30',fishRate:'1e27',sharkLevel:'19',s1:'300',s2:'16',s3:'4',prestigeReady:false}]}};
 const near=structuredClone(reference);
 near.actual.events[0].fish='1.000000005e28';
 assert.doesNotThrow(()=>compareNative(near,reference));
 const far=structuredClone(reference);
 far.actual.events[0].fish='1.00000002e28';
 assert.throws(()=>compareNative(far,reference),/relative/);
});
test('cross-runner snapshots still require exact events, times, upgrades and resets',()=>{
 const ref={events:[{seconds:20.1,fish:'100',sharkLevel:'2',prestigeReady:false}],reset:{times:1}};
 assert.doesNotThrow(()=>compareNative({...ref,events:[{...ref.events[0],fish:'100.0000005'}]},ref));
 for(const mutated of [
  {...ref,events:[{...ref.events[0],seconds:20.2}]},
  {...ref,events:[{...ref.events[0],sharkLevel:'3'}]},
  {...ref,events:[]},
  {...ref,reset:{times:2}}
 ])assert.throws(()=>compareNative(mutated,ref));
});
