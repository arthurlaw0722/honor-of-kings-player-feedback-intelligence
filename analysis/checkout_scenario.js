'use strict';
const PACKS = [[23,29],[80,99],[240,299],[400,499],[800,999],[1200,1499]];
function planTopUp(required, balance, limit) {
  if (![990,1688].includes(required) || !Number.isInteger(balance) || balance < 0 || balance > 100000 || ![1,2,4,24].includes(limit)) {
    throw new RangeError('Use the listed offer, a whole-token balance and a listed purchase limit.');
  }
  const need = Math.max(0, required-balance);
  if (!need) return {pence:0, bought:0, left:balance-required, packs:[]};
  let dp = new Map([[0,{pence:0,packs:[]}]]);
  let best = null;
  for (let purchases=1; purchases<=limit; purchases++) {
    const next = new Map();
    for (const [bought, partial] of dp) for (const [size, price] of PACKS) {
      const total=bought+size, pence=partial.pence+price, packs=[...partial.packs,size];
      if (total >= need) {
        const candidate={pence,bought:total,left:total+balance-required,packs};
        if (!best || pence<best.pence || (pence===best.pence && (packs.length<best.packs.length ||
            (packs.length===best.packs.length && candidate.left<best.left)))) best=candidate;
      } else if (!next.has(total) || next.get(total).pence>pence) next.set(total,{pence,packs});
    }
    dp=next;
  }
  return best;
}


if (typeof document !== 'undefined') {
  const offer=document.getElementById('offer-case'), balance=document.getElementById('offer-balance');
  const limit=document.getElementById('offer-limit'), output=document.getElementById('offer-result');
  if (offer && balance && limit && output) {
    const update=()=>{
      try {
        const p=planTopUp(Number(offer.value),balance.valueAsNumber,Number(limit.value));
        output.textContent=p?'£'+(p.pence/100).toFixed(2)+' · '+p.packs.length+
          (p.packs.length===1?' purchase':' purchases')+' · '+p.left+' tokens left'+(p.packs.length?' · Packs: '+p.packs.join(' + '):''):'No basket fits this purchase limit.';
      } catch (e) { output.textContent=e.message; }
    };
    [offer,balance,limit].forEach(x=>x.addEventListener('input',update));
    update();
  }
}
if (typeof module !== 'undefined') module.exports={planTopUp};
