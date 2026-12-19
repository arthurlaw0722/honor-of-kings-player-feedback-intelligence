/* Hypothetical queue policy experiment, NOT the Honor of Kings algorithm. */
const QueueLab = (() => {
  const POLICIES = [
    { name: "Narrow", description: "150-point lobby spread cap", cap: () => 150 },
    { name: "Widen with wait", description: "150 → 300 points after 45 s", cap: w => w >= 45 ? 300 : 150 },
    { name: "Open", description: "No spread cap", cap: () => Infinity }
  ];
  const HORIZON = 1200;
  const quantile = (a, q) => {
    if (!a.length) return null;
    let s = [...a].sort((x,y)=>x-y);
    return s[Math.max(0, Math.ceil(s.length*q)-1)];
  };
  function stream(cadence, seed=724) {
    if (![3,6,10].includes(cadence)) throw Error("Unsupported arrival scenario");
    let rng = seed >>> 0;
    const rnd = () => { rng=(Math.imul(rng,1664525)+1013904223)>>>0; return rng/4294967296; };
    const all=[];
    let id=0;
    for(let t=0;t<HORIZON;t+=Math.max(1,Math.round(cadence*(0.45+rnd()*1.1)))) {
      const rating=Math.round(900+600*(rnd()+rnd()+rnd())/3);
      all.push({id:id++,t,rating});
    }
    return all;
  }
  function teams(pool) {
    const total=pool.reduce((a,p)=>a+p.rating,0);
    let best=Infinity;
    // Choose exactly five of ten, keeping oldest player on one side to avoid symmetric pairs.
    for(let mask=1;mask<1024;mask+=2) {
      let n=0,sum=0;
      for(let i=0;i<10;i++) if(mask&(1<<i)) { n++; sum+=pool[i].rating; }
      if(n===5) best=Math.min(best,Math.abs(2*sum-total)/5);
    }
    return best;
  }
  function replay(players,policy) {
    let cursor=0, waiting=[], games=[];
    for(let t=0;t<=HORIZON;t++){
      while(cursor<players.length && players[cursor].t<=t)waiting.push(players[cursor++]);
      if(waiting.length<10)continue;
      let keep=true;
      while(keep && waiting.length>=10){
        keep=false;
        for(const anchor of waiting){
          const other=waiting.filter(p=>p.id!==anchor.id)
            .sort((a,b)=>Math.abs(a.rating-anchor.rating)-Math.abs(b.rating-anchor.rating)||a.t-b.t||a.id-b.id).slice(0,9);
          const pool=[anchor,...other], ratings=pool.map(p=>p.rating);
          const spread=Math.max(...ratings)-Math.min(...ratings);
          if(spread>policy.cap(t-anchor.t))continue;
          const ids=new Set(pool.map(p=>p.id));
          waiting=waiting.filter(p=>!ids.has(p.id));
          games.push({at:t,spread,teamGap:teams(pool),members:pool.map(p=>({id:p.id,wait:t-p.t}))});
          keep=true; break;
        }
      }
    }
    const matched=games.flatMap(g=>g.members);
    return {arrived:players.length,matched:matched.length,unmatched:waiting.length,matches:games.length,
      medianWait:quantile(matched.map(p=>p.wait),.5),p90Wait:quantile(matched.map(p=>p.wait),.9),
      medianSpread:quantile(games.map(g=>g.spread),.5),medianTeamGap:quantile(games.map(g=>g.teamGap),.5),games};
  }
  function render(select, body, stats){
    const cadence=Number(select.value), all=stream(cadence);
    const n=x=>x===null?"—":Number.isInteger(x)?String(x):x.toFixed(1);
    body.innerHTML=POLICIES.map(p=>{
      const r=replay(all,p);
      const fields=[p.name,r.matches,r.matched+"/"+r.arrived,n(r.medianWait),n(r.p90Wait),n(r.medianSpread),n(r.medianTeamGap)];
      // All strings come from hard-coded labels or numeric simulation output.
      return "<tr>"+fields.map((x,i)=>i===0?"<th scope=\"row\">"+x+"</th>":"<td>"+x+"</td>").join("")+"</tr>";
    }).join("");
    const compare=typeof document==="undefined"?null:document.querySelector("#queue-comparison");
    if(compare) {
      const narrow=replay(all,POLICIES[0]), widen=replay(all,POLICIES[1]);
      compare.textContent="Narrow → widen after 45 s: at the 90th percentile, wait changes from "+n(narrow.p90Wait)+" s to "+n(widen.p90Wait)+" s. Median lobby spread changes from "+n(narrow.medianSpread)+" to "+n(widen.medianSpread)+" rating points. Coverage: "+narrow.matched+"/"+all.length+" vs "+widen.matched+"/"+all.length+" players. These are simulated results, not game measurements.";
    }
    stats.textContent=all.length+" simulated solo players over 20 minutes, replayed under each policy.";
  }
  return { POLICIES, quantile, stream, replay, render };
})();
if(typeof module!=="undefined"&&module.exports)module.exports=QueueLab;
if(typeof document!=="undefined"){
  const select=document.querySelector("#queue-cadence");
  const body=document.querySelector("#queue-results"), stats=document.querySelector("#queue-stats");
  const refresh=()=>QueueLab.render(select,body,stats);
  select.addEventListener("change",refresh);refresh();
}
