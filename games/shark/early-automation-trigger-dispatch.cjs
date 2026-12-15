'use strict';
/* Verify the source-defined targets of the first three Shark auto triggers. */
const assert=require('node:assert/strict');
const {boot}=require('../shark-imr.cjs');
const {evaluate,read}=boot('shark');
const raw=read('js/features/automation.js');  // SHA-256 checked by boot.
assert.ok(raw.includes("upgradeShark(true)"),'Original shark trigger changed');
assert.ok(raw.includes("buyAllSharkUpgrades(this.su)"),'SU dispatcher changed');
const original=require('../../sources/deployment-evidence.json')
 .find(x=>x.game_id==='shark'&&x.repository_path==='js/features/automation.js');
assert.equal(original.sha256,
 'b50cb7bc3628b409c95c92536f0c12aff324aa1b54baade4d7b08b9093486a7b');

const observed=JSON.parse(evaluate(`JSON.stringify((()=>{
 const log=[];
 const oldShark=upgradeShark,oldAll=buyAllSharkUpgrades;
 try {
   upgradeShark=(...args)=>{log.push({kind:'shark_upgrade',args})};
   buyAllSharkUpgrades=(ids)=>{log.push({kind:'upgrade_group',ids})};
   AUTOMATION.shark.trigger();
   AUTOMATION.su.trigger();
   AUTOMATION.spu.trigger();
 } finally {
   upgradeShark=oldShark;
   buyAllSharkUpgrades=oldAll;
 }
 return log;
})())`,'shark-initial-trigger-dispatch',15000));

assert.deepEqual(observed,[
 {kind:'shark_upgrade',args:[true]},
 {kind:'upgrade_group',ids:['s5','s4','s3','s2','s1']},
 {kind:'upgrade_group',ids:['p3','p2','p1']},
],'Native original automation trigger dispatch differs from expected source');

const automationIds=['shark','su','spu'];
const sourceLines=raw.split(/\r?\n/);
const sourceAnchors=automationIds.map(id=>{
 const i=sourceLines.findIndex(line=>line===`    ${id}: {`);
 assert.ok(i>=0,id+' source code anchor missing');
 return {automation_id:id,source_line:i+1};
});
const result={
 game_id:'shark',
 status:'original_vm_early_automation_trigger_dispatch',
 original_commit:'7c4003568bc62e070cb35e612674efce9ee2ef90',
 source_file:'js/features/automation.js',
 source_sha256:original.sha256,
 observed_automation_triggers:automationIds.length,
 source_anchors:sourceAnchors,
 source_calls:observed,
 trigger_bodies_directly_invoked:true,
 original_economic_purchase_functions_stubbed:true,
 source_economic_effects_verified:false,
 first_trigger_times_verified:false,
 all_23_automation_trigger_effects_verified:false,
 full_game_source_parity_verified:false,
 generic_purchase_action_equivalent_to_shark_source:false,
 automatic_balance_ready:false,
};
console.log(JSON.stringify(result));
