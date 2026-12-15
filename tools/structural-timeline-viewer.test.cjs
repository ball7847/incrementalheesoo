'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {projectReport,selectEvents} = require('./structural-timeline-viewer-core.js');

const sample={
 status:'synthetic_fixed_tick_structural_scenario',
 source_game_parity_verified:false,
 automatic_balance_ready:false,
 duration_game_seconds:'20',
 step_game_seconds:'1',
 evaluation_mode:'conservative_event_jump_synthetic',
 tick_evaluations:7,
 fixed_ticks_avoided:14,
 event_timeline:[
  {time:'2',type:'milestone',id:'m'},
  {time:'4',type:'layer_purchase',id:'L',cost:'5'},
  {time:'4',type:'layer_unlock',id:'L'},
  {time:'6',type:'automation_activation',id:'a'},
  {time:'10',type:'scheduled_reset',id:'r',count:1},
 ],
 checkpoint_snapshots:[
  {time:'4',state:{balances:{ore:'1'},
    action_levels:{miner:0},milestones:['m'],layers:['L'],reset_counts:{r:0}},
    events_so_far:3},
  {time:'10',state:{balances:{ore:'0'},
    action_levels:{miner:0},milestones:[],layers:[],reset_counts:{r:1}},
    events_so_far:5},
 ],
 final_state:{
  balances:{ore:'20',core:'1'},
  action_levels:{miner:2},
  layers:['L'],milestones:['m'],
 },
 reset_counts:{r:1},
};

test('projects real CLI report fields and event categories',()=>{
 const model=projectReport(sample);
 assert.equal(model.events.length,5);
 assert.deepEqual(model.types,[
  'automation_activation','layer_purchase','layer_unlock','milestone','scheduled_reset']);
 assert.equal(selectEvents(model,'layer_unlock').length,1);
 assert.equal(selectEvents(model,'all').length,5);
 assert.equal(model.checkpoints.length,2);
 assert.deepEqual(model.checkpoints[1].resets,{r:1});
 assert.equal(model.finalBalances.core,'1');
 assert.equal(model.originalParityVerified,false);
 assert.equal(model.automaticBalanceReady,false);
 assert.equal(model.ticksAvoided,14);
});

test('rejects malformed event shape and invalid timestamps',()=>{
 for (const modification of [
  {event_timeline:null},
  {event_timeline:[{time:'NaN',type:'milestone',id:'x'}]},
  {event_timeline:[{time:'-1',type:'milestone',id:'x'}]},
  {event_timeline:[{time:'1',type:'',id:'x'}]},
  {checkpoint_snapshots:[{time:'1',state:null}]},
  {final_state:null},
 ]){
  assert.throws(()=>projectReport({...sample,...modification}));
 }
});

test('source parity is never silently inferred from plausible events',()=>{
 const model=projectReport({...sample,source_game_parity_verified:undefined});
 assert.equal(model.originalParityVerified,false);
 assert.equal(model.automaticBalanceReady,false);
});

test('pure report projection does not mutate input',()=>{
 const before=JSON.stringify(sample);
 projectReport(sample);
 assert.equal(JSON.stringify(sample),before);
});
