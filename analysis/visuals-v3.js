/* Dashboard visualisations; numeric data, same-origin, no third-party scripts. */
(() => {
  const palette=["#ebcd87","#7accae","#a4bdef"];
  const namespace="http://www.w3.org/2000/svg";
  function add(parent, tag, attrs={}, text){
    const el=document.createElementNS(namespace,tag);
    for(const [k,v] of Object.entries(attrs)) el.setAttribute(k,String(v));
    if(text!==undefined)el.textContent=text;
    parent.appendChild(el);
    return el;
  }
  function frame(target, label, desc){
    target.replaceChildren();
    const out=add(target,"svg",{viewBox:"0 0 540 300",role:"img","aria-label":label});
    add(out,"title",{},label);add(out,"desc",{},desc);
    return out;
  }
  const W=540,H=300,L=61,R=22,T=31,B=51;
  const plotX=(n,max)=>L+(W-L-R)*n/max;
  const plotY=(n,min,max)=>H-B-(H-T-B)*(n-min)/(max-min);
  const label=(svg,x,y,t,attrs={})=>add(svg,"text",{x,y,...attrs},t);
  function gridY(svg, vals, low, high){
    for(const v of vals){
      const y=plotY(v,low,high);
      add(svg,"line",{x1:L,x2:W-R,y1:y,y2:y,class:"grid"});
      label(svg,L-9,y+4,String(v),{"text-anchor":"end"});
    }
  }
  function queuePlot(){
    const target=document.querySelector("#queue-chart"), select=document.querySelector("#queue-cadence");
    const data=QueueLab.stream(Number(select.value));
    const points=QueueLab.POLICIES.map(p=>({name:p.name,...QueueLab.replay(data,p)}));
    const desc=points.map(p=>p.name+": "+p.p90Wait+" seconds, "+p.medianSpread+" points, "+p.matched+" players matched").join(". ");
    const svg=frame(target,"Simulated wait versus lobby rating spread",desc);
    const maxX=200,maxY=350;
    gridY(svg,[0,100,200,300],0,maxY);
    for(const v of [0,50,100,150,200]){
      const x=plotX(v,maxX);
      add(svg,"line",{x1:x,x2:x,y1:T,y2:H-B,class:"grid"});
      label(svg,x,H-B+20,String(v),{"text-anchor":"middle"});
    }
    label(svg,L,T-13,"Median lobby spread · points",{class:"axis-label"});
    label(svg,(L+W-R)/2,H-8,"90th-percentile wait · seconds",{class:"axis-label","text-anchor":"middle"});
    points.forEach((p,i)=>{
      if(p.p90Wait===null||p.medianSpread===null)return;
      const x=plotX(p.p90Wait,maxX),y=plotY(p.medianSpread,0,maxY);
      const item=add(svg,"g",{class:"policy-mark","data-policy":p.name});
      const fill=palette[i], common={fill,stroke:"#172a25","stroke-width":2};
      if(i===0)add(item,"circle",{cx:x,cy:y,r:8,...common});
      if(i===1)add(item,"rect",{x:x-8,y:y-8,width:16,height:16,...common});
      if(i===2)add(item,"polygon",{points:`${x},${y-10} ${x+10},${y} ${x},${y+10} ${x-10},${y}`,...common});
      add(item,"title",{},p.name+": "+p.p90Wait+" s; "+p.medianSpread+" points");
    });
  }
  function pricePlot(){
    const target=document.querySelector("#price-chart");
    const rows=JSON.parse(document.querySelector("#pack-index").textContent);
    const low=99,high=103;
    const xAt=i=>plotX(i,rows.length-1);
    const equal=rows.every(r=>Math.abs(r[1]-r[2])<0.00001);
    const desc=rows.map(([qty,u,k])=>qty+" tokens: US "+u.toFixed(2)+", UK "+k.toFixed(2)).join(". ");
    const svg=frame(target,"Token unit-price index, 80 tokens equals 100",desc);
    gridY(svg,[99,100,101,102,103],low,high);
    const y=plotY(100,low,high);
    add(svg,"line",{x1:L,x2:W-R,y1:y,y2:y,class:"baseline"});
    for(const i of equal?[1]:[1,2]){
      const color=i===1?palette[1]:palette[2];
      const pts=rows.map((r,j)=>[xAt(j),plotY(r[i],low,high)]);
      add(svg,"polyline",{points:pts.map(x=>x.join(",")).join(" "),fill:"none",stroke:color,"stroke-width":3});
      pts.forEach(([x,y],j)=>{
        const dot=add(svg,"circle",{cx:x,cy:y,r:5,fill:color,stroke:"#182e27","stroke-width":2});
        add(dot,"title",{},rows[j][0]+" tokens: "+rows[j][i].toFixed(2));
      });
    }
    rows.forEach(([q],i)=>label(svg,xAt(i),H-B+20,q.toLocaleString("en-GB"),{"text-anchor":"middle"}));
    label(svg,L,T-13,equal?"US & UK · same index":"Unit price index",{class:"axis-label"});
    label(svg,(L+W-R)/2,H-8,"Tokens per pack",{class:"axis-label","text-anchor":"middle"});
  }
  queuePlot();pricePlot();
  document.querySelector("#queue-cadence").addEventListener("change",queuePlot);
})();
