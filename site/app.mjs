const DATA_HASH = '3d79b6ccc1b5e469e997be21bbaed9d31cd213dfc5f43f672603eb5848bd9428';
const STORE = 'boundary-ledger-review-v1';
let data, caseId = 30299, view = 0, step = 0, timer, oldNote = '', editorNote = '', page = 0, filter = 'differences', selectedPair = [15,15];
const $ = id => document.getElementById(id);
const names = ['Original rows, left grouping', 'Original rows, right grouping', 'BRR, left grouping', 'BRR, right grouping', 'Exact relation'];
const worlds = Array.from({length:27}, (_, n) => [Math.floor(n/9), Math.floor(n/3)%3, n%3]);
const word = ['absent', 'Int', 'Bool'];
const bit = [1,2,4];
const decode = id => [Math.floor(id/5832), Math.floor(id/324)%18, Math.floor(id/18)%18, id%18];
const encode = p => p.reduce((n, x) => n*18+x, 0);
const type = id => {
  const [tail, fields] = data.catalog.descriptors[id];
  return `[${fields.map((v,j) => v===2||v===4 ? `${'xy'[j]}: ${v===2?'Int':'Bool'}` : '').filter(Boolean).concat(tail?['?']:[]).join(', ')}]`;
};
const concrete = n => `[${worlds[n].map((v,j) => v?`${'xyz'[j]}: ${word[v]}`:'').filter(Boolean).join(', ')}]`;
const matches = (t, i) => t[1].every((mask,j) => mask & bit[worlds[i][j]]) && (t[0] || worlds[i][2]===0);
const subtype = (i,j) => worlds[j].every((v,k) => v===0 || worlds[i][k]===v);
function relation(e) {
  if (!e) return Array(27).fill(0);
  return worlds.map((_,i) => matches(e[0],i) ? worlds.reduce((n,__,j) => n+(matches(e[1],j)&&subtype(i,j)?2**j:0),0) : 0);
}
const current = () => data.cases[caseId];
const count = rows => rows.reduce((n,row) => n+row.toString(2).replaceAll('0','').length,0);
function stop() {
  clearInterval(timer); timer = null;
  if ($('play')) { $('play').textContent='Play boundaries'; $('play').setAttribute('aria-pressed','false'); }
}
function notice(text) { $('notice').textContent=text; }
function choose(id) {
  stop(); caseId=id; step=0; const c=current(); selectedPair=c.spurious_witness?.[view] || (c.exact_path?[c.exact_path[0],c.exact_path[3]]:[0,0]); render();
}
function render() {
  const c=current(), path=decode(caseId);
  $('case-label').textContent=`Case ${caseId+1} of 104,976: ${path.map(type).join(' → ')}`;
  $('boundary-controls').innerHTML=path.map((d,k) => {
    const fs=d%9, tail=d>=9;
    return `<fieldset><legend>Boundary type ${k+1}</legend><div class="segments" role="group" aria-label="Type ${k+1} record tail">${['Closed','Open'].map((v,j)=>`<button data-tail="${k},${j}" aria-pressed="${tail===Boolean(j)}">${v}</button>`).join('')}</div>${['x','y'].map((label,j)=>`<div class="field-control"><span>${label}</span><div class="segments" role="group" aria-label="Type ${k+1} field ${label}">${['Unmentioned','Int','Bool'].map((v,m)=>`<button data-field="${k},${j},${m}" aria-pressed="${(j===0?Math.floor(fs/3):fs%3)===m}">${v}</button>`).join('')}</div></div>`).join('')}</fieldset>`;
  }).join('');
  $('views').innerHTML=names.map((n,i)=>`<button data-view="${i}" aria-pressed="${view===i}">${n}</button>`).join('');
  const bad=Boolean(c.initial_failure);
  $('static-failure').hidden=!bad; $('computed').hidden=bad;
  if (bad) $('static-failure').textContent=`Adjacent boundary check fails at transition${c.initial_failure.length>1?'s':''} ${c.initial_failure.map(x=>x+1).join(', ')}. This chain is outside the runtime-composition denominator of 10,640. Change a boundary type to inspect another chain.`;
  if (!bad) {
    $('grouping').textContent=view===4?'Compose exact static relations without intermediate abstraction.':`${names[view]}. ${view%2?'e₁ ∘ (e₂ ∘ e₃)':'(e₁ ∘ e₂) ∘ e₃'}`;
    const rows=view===4?data.catalog.relations[c.exact_relation]:relation(data.catalog.evidence[c.evidence[view]]);
    const errors=view===4?[0,0]:c.errors[view];
    $('result').textContent=`${count(rows)} endpoint pair${count(rows)===1?'':'s'} represented; ${errors[0]} spurious, ${errors[1]} missed against the exact finite relation.`;
    $('path-status').textContent=c.exact_path?'A complete concrete subtype path exists. The first one in registered order appears below.':'Every adjacent check passes, but no complete concrete subtype path exists. This is distinct from an adjacent check failing.';
    $('witness').innerHTML=path.map((d,k)=>`<div class="waypoint ${k<=step?'reached':''}"><span>Type ${k+1}</span><strong>${type(d)}</strong><small>${c.exact_path?concrete(c.exact_path[k]):'No complete concrete path'}</small></div>`).join('<span class="connector" aria-hidden="true">→</span>');
    $('step-label').textContent=`Showing ${step} of 3 boundary transitions. ${c.exact_path?'Playback illustrates the saved path.':'Playback follows the boundary descriptors; no complete concrete path exists.'} It does not run a program.`;
    const svgWidth=540, origin=26, pitch=18, squares=[];
    for (let i=0;i<27;i++) for (let j=0;j<27;j++) {
      const yes=Boolean(rows[i]&(1<<j));
      squares.push(`<rect data-pair="${i},${j}" x="${origin+j*pitch}" y="${origin+i*pitch}" width="15" height="15" class="${yes?'pair-yes':'pair-no'}"><title>${concrete(i)} to ${concrete(j)}: ${yes?'represented':'not represented'}</title></rect>`);
    }
    $('matrix').innerHTML=`<svg viewBox="0 0 ${svgWidth} ${svgWidth}" role="img" aria-label="27 by 27 endpoint relation matrix. Use the labelled source and target selectors for an accessible pair inspection."><text x="26" y="15">Target record type</text>${squares.join('')}<text x="26" y="531">Rows: source types. Filled square: represented pair.</text></svg>`;
    $('source-type').value=selectedPair[0]; $('target-type').value=selectedPair[1];
    inspectPair();
  }
  document.querySelectorAll('[data-needs-path]').forEach(b=>b.disabled=bad);
  $('view-scope').textContent='Flat records over x and y, with z as an extra-field sentinel. This is a finite diagnostic of a published construction, not a new theorem, production sanitizer or full interpreter.';
}
function inspectPair() {
  if (current().initial_failure) return;
  const i=Number($('source-type').value), j=Number($('target-type').value), c=current();
  selectedPair=[i,j];
  const exact=data.catalog.relations[c.exact_relation];
  const rows=view===4?exact:relation(data.catalog.evidence[c.evidence[view]]);
  const shown=Boolean(rows[i]&(1<<j)), valid=Boolean(exact[i]&(1<<j));
  $('pair-detail').textContent=`${concrete(i)} → ${concrete(j)}. ${shown?'Represented in this view.':'Not represented in this view.'} ${valid?'At least one complete exact path supports this endpoint pair.':'No complete exact path supports this endpoint pair.'}`;
}
function list() {
  const rows=data.cases.filter(c=>filter==='all'||(filter==='differences'&&!c.initial_failure&&c.evidence[0]!==c.evidence[1])||(filter==='exact'&&!c.initial_failure&&c.exact_path)||(filter==='static'&&c.initial_failure));
  const pages=Math.max(1,Math.ceil(rows.length/12)); page=Math.min(page,pages-1);
  $('page-label').textContent=`${rows.length.toLocaleString()} cases; page ${page+1} of ${pages}`;
  $('case-list').innerHTML=rows.slice(page*12,page*12+12).map(c=>`<button data-case="${c.id}" class="case-row"><span>Case ${c.id+1}</span><strong>${decode(c.id).map(type).join(' → ')}</strong><small>${c.initial_failure?'Adjacent check fails':c.exact_path?'Exact path exists':'No complete exact path'}</small></button>`).join('');
  $('previous-page').disabled=page===0; $('next-page').disabled=page===pages-1;
}
async function load() {
  stop(); data=null; $('evidence').hidden=true; $('retry').hidden=true; $('load-state').hidden=false;
  $('load-state').textContent='Verifying the saved census…'; $('published-example').disabled=true; $('valid-example').disabled=true;
  try {
    const response=await fetch('data.json',{cache:'no-store'}); if (!response.ok) throw new Error('unavailable');
    const bytes=await response.arrayBuffer();
    const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),n=>n.toString(16).padStart(2,'0')).join('');
    if(hash!==DATA_HASH) throw new Error('integrity');
    data=JSON.parse(new TextDecoder().decode(bytes));
    if (data.cases.length!==104976 || data.summary.primary_chains!==10640) throw new Error('shape');
    $('load-state').hidden=true; $('evidence').hidden=false; $('published-example').disabled=false; $('valid-example').disabled=false;
    for(const id of ['source-type','target-type']) $(id).innerHTML=worlds.map((_,i)=>`<option value="${i}">${i+1}. ${concrete(i)}</option>`).join('');
    render(); list();
  } catch(e) {
    data=null; $('load-state').textContent=e.message==='integrity'?'Saved evidence failed its integrity check. Numerical controls and export remain unavailable.':'Saved evidence is unavailable. Numerical controls and export remain unavailable.';
    $('retry').hidden=false;
  }
}
document.addEventListener('click', e=>{
  const b=e.target.closest('button');
  if(e.target.closest('[data-pair]') && data) {
    const [a,z]=e.target.closest('[data-pair]').dataset.pair.split(','); $('source-type').value=a; $('target-type').value=z; inspectPair();
  }
  if(!b)return;
  if(b.id==='theme'){const dark=document.documentElement.dataset.theme!=='dark';document.documentElement.dataset.theme=dark?'dark':'light';b.textContent=dark?'Light view':'Dark view';b.setAttribute('aria-pressed',String(dark));return;}
  if(b.id==='retry'){load();return;}
  if(!data)return;
  if(b.dataset.tail){const [k,v]=b.dataset.tail.split(',').map(Number),p=decode(caseId);p[k]=p[k]%9+9*v;choose(encode(p));}
  if(b.dataset.field){const[k,j,v]=b.dataset.field.split(',').map(Number),p=decode(caseId),d=p[k]%9; p[k]=9*Number(p[k]>=9)+(j===0?v*3+d%3:Math.floor(d/3)*3+v);choose(encode(p));}
  if(b.dataset.view!==undefined){stop();view=Number(b.dataset.view);render();}
  if(b.dataset.case!==undefined)choose(Number(b.dataset.case));
  if(b.dataset.filter){filter=b.dataset.filter;page=0;document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));list();}
  if(b.id==='previous-page'){page--;list();} if(b.id==='next-page'){page++;list();}
  if(b.id==='published-example'){view=0;choose(30299);}
  if(b.id==='valid-example'){view=4;choose(33213);}
  if(b.id==='step'){stop();step=Math.min(3,step+1);render();} if(b.id==='reset'){stop();step=0;render();}
  if(b.id==='play'){
    if(timer){stop();return;}
    if(matchMedia('(prefers-reduced-motion:reduce)').matches){step=Math.min(3,step+1);render();return;}
    step=0;render();$('play').textContent='Stop playback';$('play').setAttribute('aria-pressed','true');
    timer=setInterval(()=>{step++;render();if(step>=3)stop();},850);
  }
  if(b.id==='save-note')try{localStorage.setItem(STORE,JSON.stringify({caseId,view,step,pair:selectedPair,note:$('note').value}));notice('Review saved in this browser.');}catch{notice('Browser storage is unavailable. Export the review to keep it.');}
  if(b.id==='restore-note')try{const saved=JSON.parse(localStorage.getItem(STORE)||'null');if(!saved||!Number.isInteger(saved.caseId)||saved.caseId<0||saved.caseId>=104976)throw new Error();view=Number.isInteger(saved.view)&&saved.view>=0&&saved.view<=4?saved.view:0;choose(saved.caseId);if(Array.isArray(saved.pair)&&saved.pair.length===2&&saved.pair.every(x=>Number.isInteger(x)&&x>=0&&x<27))selectedPair=saved.pair;step=Number.isInteger(saved.step)?Math.max(0,Math.min(3,saved.step)):0;render();$('note').value=saved.note||'';notice('Saved boundary chain, comparison and note restored.');}catch{notice('No readable saved review is available.');}
  if(b.id==='undo-note'){const now=$('note').value;$('note').value=oldNote;oldNote=now;notice('Note edit undone.');}
  if(b.id==='clear-note')try{localStorage.removeItem(STORE);oldNote=$('note').value;$('note').value='';notice('Saved review cleared.');}catch{notice('Saved review could not be cleared.');}
  if(b.id==='export'){
    const payload={schema:1,data_sha256:DATA_HASH,case:current(),descriptor_ids:decode(caseId),descriptors:decode(caseId).map(type),view:names[view],boundary_step:step,selected_endpoint_pair:selectedPair,note:$('note').value,scope:$('view-scope').textContent};
    const url=URL.createObjectURL(new Blob([JSON.stringify(payload,null,2)],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download=`boundary-ledger-case-${caseId+1}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);notice('Review exported as JSON.');
  }
});
document.addEventListener('change',e=>{if(['source-type','target-type'].includes(e.target.id))inspectPair();});
document.addEventListener('focusin',e=>{if(e.target.id==='note')oldNote=e.target.value;});
document.addEventListener('click',e=>{if(e.target.closest('#edit-btn'))editorNote=$('note')?.value||'';},true);
document.addEventListener('keydown',e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='e')editorNote=$('note')?.value||'';},true);
document.addEventListener('study:restore',()=>{stop();if(data){render();list();$('note').value=editorNote;}});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
new IntersectionObserver(es=>{if(!es[0].isIntersecting)stop();},{threshold:.1}).observe($('witness-panel'));
load();
