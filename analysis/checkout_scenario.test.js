'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {planTopUp}=require('./checkout_scenario.js');
test('illustration respects purchase cap, wallet balance and the cash-first objective',()=>{
  assert.equal(planTopUp(1688,0,1),null);
  assert.equal(planTopUp(1688,0,2).pence,2498);
  assert.equal(planTopUp(1688,0,4).pence,2126);
  assert.equal(planTopUp(1688,0,24).pence,2096);
  assert.equal(planTopUp(990,0,24).packs.length,16);
  assert.equal(planTopUp(1688,200,2).pence,1998);
  assert.deepEqual(planTopUp(990,1020,4),{pence:0,bought:0,left:30,packs:[]});
  assert.throws(()=>planTopUp(990,-1,2),RangeError);
});
