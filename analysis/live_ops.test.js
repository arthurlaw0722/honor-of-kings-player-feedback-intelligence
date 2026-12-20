'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const {planTopUp,makeDecision,loadBoard,makeHandoff,CASES,TEAMS,MOVES} = require('./live_ops.js');

test('historical basket costs and purchase limits', () => {
  assert.equal(planTopUp(1688,0,1), null);
  const two=planTopUp(1688,0,2);
  assert.deepEqual([two.pence,two.left,two.packs.length],[2498,312,2]);
  const four=planTopUp(1688,0,4);
  assert.deepEqual([four.pence,four.left,four.packs.length],[2126,15,4]);
  const twentyFour=planTopUp(1688,0,24);
  assert.deepEqual([twentyFour.pence,twentyFour.left,twentyFour.packs.length],[2096,4,24]);
  assert.equal(planTopUp(990,0,2).pence,1298);
  assert.equal(planTopUp(1688,200,2).pence,1998);
  assert.deepEqual(planTopUp(990,1000,1),{pence:0,bought:0,left:10,packs:[]});
  for (const balance of [-1,0.5,100001,NaN,Infinity]) assert.throws(()=>planTopUp(1688,balance,4),RangeError);
});
test('workflow requires owner, note and an explicit closure outcome', () => {
  assert.throws(()=>makeDecision({stage:'triage'},{stage:'closed',team:TEAMS[0],note:'Trying to bypass'}),/available/);
  assert.throws(()=>makeDecision({stage:'triage'},{stage:'investigating',team:'Unassigned',note:'Check logs'}),/owner/);
  assert.throws(()=>makeDecision({stage:'triage'},{stage:'investigating',team:TEAMS[0],note:'Hi'}),/note/);
  assert.throws(()=>makeDecision({stage:'monitoring'},{stage:'closed',team:TEAMS[0],note:'Missing an outcome'}),/outcome/);
  assert.throws(()=>makeDecision({stage:'monitoring'},{stage:'closed',team:TEAMS[0],note:'Too short',outcome:'Deferred'}),/reason for closure/);
  assert.equal(makeDecision({stage:'monitoring'},{stage:'closed',team:TEAMS[0],note:'The necessary logs were unavailable.',outcome:'Inconclusive'}).outcome,'Inconclusive');
  assert.ok(MOVES.closed.includes('investigating'));
});
test('stored data cannot introduce new stage or owner options', () => {
  for (const raw of [null,'not JSON','null','[]','{"rank-trust":{"stage":"__proto__","log":[null]}}']) {
    const board=loadBoard(raw);
    assert.equal(board['rank-trust'].stage,'triage');
    assert.equal(board['rank-trust'].log.length,0);
  }
});
test('handoff includes every case and durable local history', () => {
  const board=loadBoard(JSON.stringify({'rank-trust':{stage:'investigating',team:TEAMS[1],log:[{
    stage:'investigating',team:TEAMS[1],note:'Check ranked queue starts',at:'2026-12-21T00:00:00Z'
  }]}}));
  const result=makeHandoff(board,'2026-12-21T00:01:00Z');
  for (const c of CASES) assert.ok(result.includes('#'+c.id));
  assert.ok(result.includes('Check ranked queue starts'));
  assert.ok(result.includes('No internal telemetry'));
  assert.equal(board['rank-trust'].team,TEAMS[1]);
});
