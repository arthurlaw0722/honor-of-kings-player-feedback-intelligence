const assert=require("node:assert/strict");
const {POLICIES, replay, stream, quantile, render}=require("./queue_lab");
assert.equal(quantile([],0.5),null);
assert.equal(quantile([2,1,3,4],0.9),4);
for(const cadence of [3,6,10]){
 const players=stream(cadence), byId=new Map(players.map(p=>[p.id,p]));
 assert.deepEqual(players,stream(cadence));
 const results=POLICIES.map(policy=>{
  const data=replay(players,policy);
  assert.equal(data.matched+data.unmatched,players.length);
  assert.equal(data.matched, data.matches*10);
  const allIds=data.games.flatMap(g=>g.members.map(x=>x.id));
  assert.equal(new Set(allIds).size,allIds.length);
  for(const g of data.games){
   assert.ok(g.teamGap>=0 && g.teamGap<=g.spread);
   assert.ok(g.spread<=policy.cap(g.members[0].wait));
   for(const m of g.members) assert.equal(m.wait,g.at-byId.get(m.id).t);
  }
  return [data.matched,data.p90Wait,data.medianSpread];
 });
 console.log(cadence,results);
}
const empty=replay([],POLICIES[0]);assert.equal(empty.p90Wait,null);
const view={},hint={};render({value:"6"},view,hint);
assert.equal((view.innerHTML.match(/<tr>/g)||[]).length,3);
assert.match(hint.textContent,/simulated solo players/);
