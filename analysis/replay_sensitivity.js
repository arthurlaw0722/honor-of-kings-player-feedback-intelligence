/* Repeat the same simulated policy comparisons on 12 fixed seeds per traffic level. */
const {stream,replay,POLICIES}=require("./queue_lab");
const fs=require("node:fs");
const median=xs=>{let a=[...xs].sort((x,y)=>x-y),m=Math.floor(a.length/2);return a.length%2?a[m]:(a[m-1]+a[m])/2;};
const data=[];
for(const [name,cadence] of [["Busy",3],["Normal",6],["Quiet",10]]){
 const series=Array.from({length:12},(_,i)=>{
  const base=stream(cadence,724+97*i);
  const [tight,wide]=POLICIES.slice(0,2).map(p=>replay(base,p));
  if(tight.p90Wait===null||wide.p90Wait===null)throw Error("P90 unavailable");
  return {tight,wide};
 });
 const med=(which,f)=>median(series.map(x=>f(x[which])));
 const differences=series.map(({tight,wide})=>tight.p90Wait-wide.p90Wait);
 data.push({scenario:name,seeds:series.length,p90Narrow:med("tight",x=>x.p90Wait),p90Adaptive:med("wide",x=>x.p90Wait),
  pairedP90Drop:median(differences),fasterRuns:differences.filter(x=>x>0).length,
  spreadNarrow:med("tight",x=>x.medianSpread),spreadAdaptive:med("wide",x=>x.medianSpread),
  coverageNarrow:med("tight",x=>100*x.matched/x.arrived),coverageAdaptive:med("wide",x=>100*x.matched/x.arrived)});
}
fs.writeFileSync(require("node:path").join(__dirname,"sensitivity.json"),JSON.stringify(data,null,2)+"\n");
console.log(data);
