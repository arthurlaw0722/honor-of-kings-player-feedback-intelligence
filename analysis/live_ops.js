'use strict';

const STAGES = {
  triage: 'Needs triage', investigating: 'Investigating', blocked: 'Awaiting evidence',
  monitoring: 'Monitoring', closed: 'Closed locally'
};
const MOVES = {
  triage: ['triage', 'investigating', 'blocked'],
  investigating: ['investigating', 'blocked', 'monitoring'],
  blocked: ['blocked', 'investigating'],
  monitoring: ['monitoring', 'investigating', 'blocked', 'closed'],
  closed: ['closed', 'investigating']
};
const TEAMS = ['Matchmaking + Player Support', 'Game Data', 'Commerce + UX Research', 'Ranked Product + Community', 'Unassigned'];
const CASES = [
  {
    id:'rank-trust', code:'R-01', category:'ranked', priority:'P1', label:'INVESTIGATE FIRST',
    short:'Ranked lobby trust',
    title:'Players distrust who they are matched with',
    intro:'Public reports describe matches that feel uneven, but they point to different problems: suspected bots, party asymmetry and visible rank gaps. Route these separately before tuning queue speed.',
    team:TEAMS[0], stage:'triage', next:'Within 48h of telemetry access (proposed)',
    decision:'Assign a lobby composition check. Do not change global matching rules.',
    measure:'Matched-only P90 wait, match coverage, and visible rank spread, split by solo vs party and comparable rank bands.',
    actions:[
      'Player Support: code bot suspicion, party asymmetry and rank-gap reports as separate reasons. Keep the mode and patch; record unknowns as unknown.',
      'Game Data: request a minimal anonymised matched-and-unmatched queue extract. Compare busy and quiet blocks in the same region, patch and rank band.',
      'Matchmaking: run a paired off-peak shadow replay only if the logs support a queue constraint. Do not change player assignments in a replay.'
    ],
    gate:'Before any live test, show an off-peak P90 improvement of at least 15% in shadow, no loss in coverage, and no more than a 1 percentage-point rise in wide visible-tier lobbies. Review solo players separately. Proposed thresholds need baseline data and uncertainty rules.',
    canClose:'Document whether the case was supported, inconclusive, or superseded, cite the completed checks, and name any remaining follow-up. Public reviews cannot confirm a bot incident.',
    evidence:[
      ['REVIEW SIGNAL','56 of 365 ranked-tagged reviews mentioned bots versus 70 of 836 others. The gap stays positive after removing any one storefront (+5.3 to +9.5 pp). That is wording, not bot incidence.','findings.html#ranked-evidence','Ranked diagnostic'],
      ['COMMUNITY CASE','A player separately described a party-size mismatch and suspected bots. The report does not verify the other team’s party size or bot identities.','https://www.reddit.com/r/HonorOfKings/comments/1v1gf31/this_constant_bot_matching_is_close_to_making_me/','Public discussion'],
      ['SIMULATION','The adaptive rule shortened quiet-period P90 by 117 seconds in synthetic replay, but increased lobby rating spread. This motivates a trade-off test, not a production change.','findings.html#ranked','Queue replay'],
      ['MISSING','No internal queue starts, completed lobbies, party IDs or confirmed bot markers are available in this public workspace.','analysis/field_protocol.md','Field protocol']
    ]
  },
  {
    id:'skin-checkout', code:'C-01', category:'commerce', priority:'P2', label:'TEST ONE OFFER',
    short:'Skin checkout clarity',
    title:'Show the amount due, not just the token price',
    intro:'A real Augran skin moved from 990 to 1,688 tokens after the introductory window. The offer change is verified; whether players understood the cash cost is not.',
    team:TEAMS[2], stage:'triage', next:'Before the next comparable direct-sale offer (proposed)',
    decision:'Prototype exact local cash, number of top-ups and remaining balance for one direct-sale offer. Hold repricing.',
    measure:'Correct amount-due answers and time to answer on the same offer; monitor refunds and abandonment only if tested in live checkout.',
    actions:[
      'Commerce: verify price, region, wallet balance and eligibility for a comparable direct-sale offer. Keep the offer fixed in both test arms.',
      'UX Research: compare token-only display against cash due, purchase count and leftover balance. Include zero-balance and partial-balance tasks.',
      'Payments: reconcile the prototype to the payable amount. Stop the test if it understates what the player must pay.'
    ],
    gate:'Move past the comprehension pilot only if exact-cash comprehension improves by a proposed 10 percentage points with uncertainty assessed, and the UI does not understate what is due.',
    canClose:'Record the tested design and measured effect, or close as deferred with the reason. A cheaper mathematical basket is not evidence of improved checkout.',
    timeline:[
      ['20–26 Dec 2025','Publisher’s introductory price: 990 tokens.'],
      ['27 Dec 2025–18 Feb 2026','Published later price: 1,688 tokens. Same skin.'],
      ['19 Dec 2026','Later UK App Store pack snapshot used for the illustration below. Not the historic checkout.'],
      ['Outcome','No transaction or comprehension outcome is public. The applied change is verified; its player impact is not.']
    ],
    evidence:[
      ['PUBLISHER','The historical Augran direct-sale price windows are listed in the official Bonds update.','https://press.levelinfinite.com/en/CELEBRATE-TEAM-SPIRIT-WITH-THE-HONOR-OF-KINGS-BONDS-UPDATE-AND-EXPLORE','Offer announcement'],
      ['LISTING','Six UK pack sizes from the frozen App Store snapshot back the calculator. Prices and repeated pack purchases are assumptions, not a payable quote.','findings.html#pricing','Price snapshot'],
      ['COMMUNITY CASE','Players distinguish guaranteed direct acquisition from random draws; do not mix them into one cost figure.','https://www.reddit.com/r/HonorOfKings/comments/1x7pzfg/advice_for_acquiring_skins/','Public discussion']
    ]
  },
  {
    id:'season-read', code:'R-02', category:'ranked', priority:'Watch', label:'WATCH AT RESET',
    short:'Season reset context',
    title:'Separate rank progression from matchmaking fairness',
    intro:'Flow As One publicly introduced new ranking progression features. A separate player discussion raised a season-reset concern, but it does not establish that progression features changed who is placed in a lobby.',
    team:TEAMS[3], stage:'blocked', next:'First full reset week versus a matched mid-season window (proposed)',
    decision:'Treat season phase as a segmentation variable. Do not label the patch a matchmaking fix or regression.',
    measure:'Compare the same visible tier, region and party size across equivalent time blocks. Track support reason, wait and composition separately.',
    actions:[
      'Ranked Product: establish the actual regional reset time and patch for any internal observations.',
      'Community: tag repeated rank-progression questions separately from fairness complaints.',
      'Game Data: check whether visible-rank spread is concentrated near reset and fades under comparable conditions.'
    ],
    gate:'Escalate only if a repeated, comparable reset-window pattern stays after controlling for observable queue mix. Otherwise keep it on watch.',
    canClose:'Record the observed windows and what happened to the hypothesis. An announcement alone cannot establish player impact.',
    evidence:[
      ['PUBLISHER','The official September update described Path to Honor and Weekly Hero Challenge as new ranked progression systems.','https://press.levelinfinite.com/en-US/HONOR-OF-KINGS-SEPTEMBER-UPDATE-INTRODUCES-NEW-HEROES-AND-HONOR-ROYALE','Update announcement'],
      ['COMMUNITY CASE','Players discussed early-season differences in visible tiers; the report does not establish a root cause.','https://www.reddit.com/r/honorofkings/comments/1wrothh/anyone_experiencing_really_bad_match_making_this/','Public discussion'],
      ['MISSING','The public sources do not supply region-aligned queue logs or reliable season-reset exposure.','findings.html#method','Data scope']
    ]
  }
];
const SOURCE_LINK = 'https://arthurlaw0722.github.io/honor-of-kings-player-feedback-intelligence/';
const STORAGE_KEY = 'hok-live-ops-desk-v1';
const PACKS = [[23,29],[80,99],[240,299],[400,499],[800,999],[1200,1499]];
const isOwn = (obj,key) => Object.prototype.hasOwnProperty.call(obj,key);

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

function cleanText(value, limit=500) {
  return typeof value==='string' ? value.trim().slice(0,limit) : '';
}

function makeDecision(current, input) {
  const {stage,team}=input, note=cleanText(input.note);
  if (!isOwn(MOVES,current.stage) || !MOVES[current.stage].includes(stage)) throw new Error('Choose a stage available from the current state.');
  if (!TEAMS.includes(team)) throw new Error('Choose a listed owner.');
  if (team==='Unassigned' && !['triage','blocked'].includes(stage)) throw new Error('Assign an owner before investigating, monitoring or closing.');
  if (note.length<8) throw new Error('Add a short decision note (at least 8 characters).');
  const outcome=cleanText(input.outcome,40);
  if (stage==='closed' && !['Supported','Inconclusive','Deferred','Superseded'].includes(outcome)) throw new Error('Select a closure outcome.');
  if (stage==='closed' && note.length<24) throw new Error('Document the evidence or reason for closure (at least 24 characters).');
  return {stage,team,note,outcome:stage==='closed'?outcome:''};
}

function loadBoard(raw) {
  let data={};
  try { data=JSON.parse(raw || '{}') || {}; } catch (_) {}
  const out={};
  for (const c of CASES) {
    const row=data[c.id] || {};
    out[c.id]={
      stage:isOwn(STAGES,row.stage)?row.stage:c.stage, team:TEAMS.includes(row.team)?row.team:c.team,
      outcome:['Supported','Inconclusive','Deferred','Superseded'].includes(row.outcome)?row.outcome:'',
      log:Array.isArray(row.log)?row.log.filter(e=>e && isOwn(STAGES,e.stage) && TEAMS.includes(e.team) && Number.isFinite(Date.parse(e.at))).slice(0,50).map(e=>({
        stage:e.stage,team:e.team,note:cleanText(e.note),at:new Date(e.at).toISOString(),outcome:cleanText(e.outcome,40)
      })):[]
    };
  }
  return out;
}

function makeHandoff(board, now) {
  const lines=['# Honor of Kings Global | Live Ops handoff','',
    'Exported: '+now+' · Portfolio replay, not a Tencent assignment.','',
    'Evidence snapshot: App Store reviews through 2026-12-08 UTC. No internal telemetry is included.',''];
  for (const c of CASES) {
    const b=board[c.id];
    lines.push('## '+c.code+' · '+c.short, '', 'Local stage: '+STAGES[b.stage]+' · Proposed owner: '+b.team+(b.outcome?' · Outcome: '+b.outcome:''),
      'Recommended decision: '+c.decision,'Checkpoint: '+c.next,'Measures: '+c.measure,'Evidence gate: '+c.gate,
      'Case: '+SOURCE_LINK+'#'+c.id,'');
    if (b.log.length) {
      lines.push('Local decision history:');
      for (const e of b.log) lines.push('- '+e.at+' · '+STAGES[e.stage]+' · '+e.team+(e.outcome?' · '+e.outcome:'')+': '+e.note.replace(/\s+/g,' '));
    } else lines.push('No local decision recorded.');
    lines.push('');
  }
  return lines.join('\n');
}

const esc = value => String(value).replace(/[&<>"']/g, ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const money = pence => '£'+(pence/100).toFixed(2);
function globalInit() {
  const q=s=>document.querySelector(s);
  let initial=null;
  try {initial=window.localStorage.getItem(STORAGE_KEY);} catch (_) {}
  let board=loadBoard(initial);
  let selected=CASES.some(c=>location.hash==='#'+c.id)?location.hash.slice(1):CASES[0].id;
  const watch=q('#case-filter'), notice=q('#notice');
  let timer;
  function say(message) {
    clearTimeout(timer); notice.textContent=message;
    timer=setTimeout(()=>{notice.textContent='';},4200);
  }
  const opt=(value,label,active)=>'<option value="'+esc(value)+'"'+(value===active?' selected':'')+'>'+esc(label)+'</option>';
  function drawList() {
    const cases=CASES.filter(c=>watch.value==='all'||watch.value===c.category);
    q('#case-list').innerHTML=cases.map(c=>'<a class="case-choice" href="#'+c.id+'"'+(c.id===selected?' aria-current="true"':'')+'><span class="tag '+(c.priority==='P1'?'p1':'')+'">'+esc(c.code+' / '+c.priority+' / '+c.label)+'</span><strong>'+esc(c.short)+'</strong><small>'+esc(STAGES[board[c.id].stage]+' · '+board[c.id].team)+'</small></a>').join('');
  }
  function drawDetail() {
    const c=CASES.find(r=>r.id===selected), b=board[c.id], detail=q('#case-detail');
    detail.innerHTML='<div class="docket" id="'+c.id+'"><span class="tag">'+esc(c.code+' / '+c.category)+'</span><span class="stage">'+esc(STAGES[b.stage]+(b.outcome?' / '+b.outcome:''))+'</span></div>'+
      '<h3 tabindex="-1" id="case-title">'+esc(c.title)+'</h3><p class="lede">'+esc(c.intro)+'</p>'+
      '<div class="decision-strip"><dl class="decision-item"><dt>Decision recommendation</dt><dd>'+esc(c.decision)+'</dd></dl><dl class="decision-item"><dt>Current owner / checkpoint</dt><dd>'+esc(b.team)+' · '+esc(c.next)+'</dd></dl></div>'+
      '<h4>What to do</h4><ol class="decision-list">'+c.actions.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ol>'+
      '<h4>What would change the decision</h4><p>'+esc(c.measure)+' '+esc(c.gate)+'</p>'+
      (c.timeline?'<h4>Verified offer timeline</h4><ol class="timeline decision-list">'+c.timeline.map(([time,event])=>'<li><time>'+esc(time)+'</time>'+esc(event)+'</li>').join('')+'</ol>':'')+
      (c.id==='skin-checkout'?'<div class="calc"><h4>Try the cash illustration</h4><p class="muted">Frozen UK listings. No bonuses, fees or taxes. Assumes permitted repeat purchases. Not today’s price.</p><div class="formrow"><label>Skin price<select id="offer"><option value="1688">1,688 tokens · later offer</option><option value="990">990 tokens · introduction</option></select></label><label>Starting wallet (tokens)<input id="wallet" type="number" inputmode="numeric" min="0" max="100000" step="1" value="0"></label><label>Maximum top-ups<select id="limit"><option value="1">1 purchase</option><option value="2" selected>2 purchases</option><option value="4">4 purchases</option><option value="24">24 purchases</option></select></label></div><p class="calc-output" id="calc-out" role="status"></p></div>':'')+
      '<details class="evidence"><summary>View evidence &amp; what is still missing</summary><ul class="source-list">'+c.evidence.map(([type,ev,url,title])=>'<li><span class="label">'+esc(type)+'</span>'+esc(ev)+' <a href="'+esc(url)+'">'+esc(title)+' ↗︎</a></li>').join('')+'</ul></details>'+
      '<form id="decision-editor"><h4>Record a local decision</h4><p class="muted">This is a review exercise. Saving does not contact an owner or change the game.</p><div class="formrow"><label for="owner">Proposed owner<select name="owner" id="owner">'+TEAMS.map(t=>opt(t,t,b.team)).join('')+'</select></label><label for="stage">Move case to<select name="stage" id="stage">'+MOVES[b.stage].map(s=>opt(s,STAGES[s],b.stage)).join('')+'</select></label></div>'+
      '<div id="closure" hidden><label for="outcome">Closure outcome<select name="outcome" id="outcome"><option value="">Choose an outcome</option>'+['Supported','Inconclusive','Deferred','Superseded'].map(o=>opt(o,o,b.outcome)).join('')+'</select></label><p class="muted">'+esc(c.canClose)+'</p></div>'+
      '<label class="note-field" for="decision-note">Decision note<textarea id="decision-note" name="note" maxlength="500" required placeholder="What did you decide, and what evidence or follow-up supports it?"></textarea></label><div class="editor-actions"><button class="button solid" type="submit">Save decision</button><span id="form-error" class="error" role="alert"></span></div></form>'+
      '<details class="evidence" id="activity-details"><summary>Decision history ('+b.log.length+')</summary>'+
      (b.log.length?'<ol class="activity">'+b.log.map(e=>'<li><small>'+esc(e.at.slice(0,16).replace('T',' ')+' UTC · '+STAGES[e.stage]+' · '+e.team+(e.outcome?' · '+e.outcome:''))+'</small><span>'+esc(e.note)+'</span></li>').join('')+'</ol>':'<p class="muted">No local decision recorded.</p>')+'</details>';
    const syncClosure=()=>{q('#closure').hidden=q('#stage').value!=='closed';};
    q('#stage').addEventListener('change',syncClosure); syncClosure();
    if(c.id==='skin-checkout'){
      const recalc=()=>{
        try {
          const balance=q('#wallet').valueAsNumber, match=planTopUp(Number(q('#offer').value),balance,Number(q('#limit').value));
          q('#calc-out').textContent=match?(money(match.pence)+' · '+match.packs.length+' top-up'+(match.packs.length===1?'':'s')+' · '+match.left+' tokens left'+(match.packs.length?' · Packs: '+match.packs.join(' + '):'')):'No qualifying basket within this purchase limit.';
        } catch(e) {q('#calc-out').textContent=e.message;}
      };
      ['#offer','#wallet','#limit'].forEach(id=>q(id).addEventListener('input',recalc)); recalc();
    }
    q('#decision-editor').addEventListener('submit',event=>{
      event.preventDefault();
      const d=new FormData(event.currentTarget);
      let decision;
      try {decision=makeDecision(b,{stage:d.get('stage'),team:d.get('owner'),note:d.get('note'),outcome:d.get('outcome')});}
      catch(e){q('#form-error').textContent=e.message;return;}
      const record={...decision,at:new Date().toISOString()};
      board[c.id]={stage:decision.stage,team:decision.team,outcome:decision.outcome,log:[record,...b.log].slice(0,50)};
      let persisted=true;
      try{window.localStorage.setItem(STORAGE_KEY,JSON.stringify(board));}catch(_){persisted=false;}
      drawList();drawDetail();q('#activity-details').open=true;
      q('#case-title').focus({preventScroll:true});
      say(persisted?'Decision saved in this browser.':'Decision recorded for this tab only. Export it before closing.');
    });
  }
  function choose(id,{focus=false,unfilter=false}={}){
    const c=CASES.find(r=>r.id===id);
    if(!c)return;
    if(unfilter && watch.value!=='all' && watch.value!==c.category)watch.value='all';
    selected=id;drawList();drawDetail();
    if(focus)q('#case-title').focus({preventScroll:true});
  }
  watch.addEventListener('change',()=>{
    const onFilter=c=>watch.value==='all'||watch.value===c.category;
    if(!CASES.some(c=>c.id===selected && onFilter(c))){
      selected=CASES.find(onFilter).id;
      history.replaceState(null,'','#'+selected);
    }
    drawList();drawDetail();
  });
  window.addEventListener('hashchange',()=>{
    const id=location.hash.slice(1);
    if(CASES.some(c=>c.id===id)){
      choose(id,{focus:true,unfilter:true});
      q('#case-detail').scrollIntoView({block:'start'});
    }
  });
  q('#case-list').addEventListener('click',event=>{
    const target=event.target.closest('.case-choice');
    if(target && target.hash===location.hash){event.preventDefault();q('#case-title').focus();}
  });
  q('#board-export').addEventListener('click',()=>{
    const blob=new Blob([makeHandoff(board,new Date().toISOString())],{type:'text/markdown;charset=utf-8'});
    const url=URL.createObjectURL(blob), a=document.createElement('a');
    a.href=url;a.download='Honor-of-Kings-Live-Ops-Handoff.md';
    document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
    say('Handoff exported. No message was sent.');
  });
  choose(selected);
}

if(typeof document!=='undefined')globalInit();
if(typeof module!=='undefined')module.exports={planTopUp,makeDecision,loadBoard,makeHandoff,CASES,TEAMS,MOVES};
