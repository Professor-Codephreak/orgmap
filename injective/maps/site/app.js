/* repomapper: the page script for index.html (the hub) and every <org>.html.
   A plain script, not a module, so the pages also work opened from disk (file://).
   Data comes from data/<org>.js (window.BANKON_MAPS) when loaded, else from data/<org>.json.
   For programs, use dapp.mjs instead. */
{
const $=s=>document.querySelector(s);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const GH='https://github.com/';
/* Where a map's account lives: GitHub unless its data says otherwise. Hugging Face repositories carry a type, r.t. */
const base=meta=>(meta&&meta.base)||GH;
const isHF=meta=>!!meta&&meta.host==='huggingface';
const path=(login,r)=>({dataset:'datasets/',space:'spaces/'}[r.t]||'')+esc(login)+'/'+encodeURIComponent(r.n);
const id=r=>r.t?r.t+'/'+r.n:r.n;
const kind=r=>r.o?'o':(r.u?(r.a?'a':''):'g');

const getMap=async org=>{
  const m=(window.BANKON_MAPS||{})[org];
  if(m&&Array.isArray(m.repos))return m;
  const res=await fetch(`data/${org}.json`);
  return{meta:null,repos:await res.json()};
};
const statsOf=R=>{
  const orig=R.filter(r=>r.o),blocked=R.filter(r=>r.b),gone=R.filter(r=>!r.o&&!r.u&&!r.b&&r.w!==true),unnamed=R.filter(r=>r.w===true),arch=R.filter(r=>r.a);
  const years=R.map(r=>r.cr.slice(0,4)).sort();
  return{orig,blocked,gone,unnamed,arch,first:years[0],last:years[years.length-1]};
};
const figsHTML=(R,meta)=>{
  const s=statsOf(R);
  const f=[[R.length,'repositories'],[s.orig.length,'original'],[R.length-s.orig.length,R.length-s.orig.length===1?'fork':'forks']];
  if(isHF(meta))for(const[t,w]of[['model','models'],['dataset','datasets'],['space','Spaces']]){const n=R.filter(r=>r.t===t).length;if(n)f.push([n,n===1?w.slice(0,-1):w])}
  if(s.gone.length)f.push([s.gone.length,'forks whose upstream is gone']);
  if(s.arch.length)f.push([s.arch.length,'forks whose upstream is archived']);
  if(s.blocked.length)f.push([s.blocked.length,'blocked by GitHub']);
  f.push([s.first===s.last?s.first:`${s.first}–${s.last}`,meta&&meta.status==='frozen'?'active years':'years so far']);
  return f.map(([b,t])=>`<div><b>${esc(b)}</b><span>${esc(t)}</span></div>`).join('');
};
const tileHTML=(org,r,meta)=>`<a class="${kind(r)}" href="${base(meta)}${path((meta&&meta.login)||org,r)}" data-n="${esc(id(r))}" aria-label="${esc(id(r))}"></a>`;

/* ---------- the hub: index.html ---------- */
const hub=async()=>{
  const cards=[...document.querySelectorAll('.card[data-org]')];
  for(const card of cards){
    const org=card.dataset.org;
    try{
      const{meta,repos}=await getMap(org);
      card.querySelector('.figs').innerHTML=figsHTML(repos,meta);
      card.querySelector('.tiles').innerHTML=repos.map(r=>tileHTML(org,r,meta)).join('');
    }catch(e){card.querySelector('.figs').textContent='The data for this map could not be loaded.'}
  }
};

/* ---------- a map page: <org>.html ---------- */
const mapPage=async org=>{
  let R=[],meta=null;
  const st={q:'',cat:'',lang:'',orig:false,gone:false,sort:'cr',dir:-1};
  const KEY=`bankon-map-${org}`;
  try{({meta,repos:R}=await getMap(org))}catch(e){$('#map').innerHTML='<p class="empty">The repository list could not be loaded.</p>';return}
  const S=statsOf(R);
  $('#figs').innerHTML=figsHTML(R,meta);
  if(!S.gone.length&&!S.blocked.length&&!S.unnamed.length){$('#gone').hidden=true;$('#key-g').hidden=true}
  if(!S.arch.length)$('#key-a').hidden=true;
  const cats=[...new Set(R.map(r=>r.c))];
  $('#map').innerHTML=cats.map(c=>{const rs=R.filter(r=>r.c===c);
    return `<div class="shelf" data-c="${esc(c)}"><button class="h" type="button" aria-pressed="false">${esc(c)} <i>${rs.length}</i></button><div class="tiles">${rs.map(r=>tileHTML(org,r,meta)).join('')}</div></div>`}).join('');
  $('#cat').innerHTML+=cats.map(c=>`<option>${esc(c)}</option>`).join('');
  const langs=[...new Set(R.map(r=>r.l).filter(Boolean))].sort();
  $('#lang').innerHTML+=langs.map(l=>`<option>${esc(l)}</option>`).join('')+'<option value="—">None listed</option>';
  try{Object.assign(st,JSON.parse(localStorage.getItem(KEY)||'{}'))}catch(e){}
  if(!S.gone.length&&!S.blocked.length&&!S.unnamed.length)st.gone=false;
  const save=()=>{try{const{q,cat,lang,orig,gone,sort,dir}=st;localStorage.setItem(KEY,JSON.stringify({q,cat,lang,orig,gone,sort,dir}))}catch(e){}};
  const sync=()=>{$('#q').value=st.q;$('#cat').value=st.cat;$('#lang').value=st.lang;$('#orig').setAttribute('aria-pressed',st.orig);$('#gone').setAttribute('aria-pressed',st.gone);
    $('#map').classList.toggle('dim',!!st.cat);
    document.querySelectorAll('.shelf').forEach(s=>{const on=s.dataset.c===st.cat;s.classList.toggle('on',on);s.querySelector('.h').setAttribute('aria-pressed',on)});
    document.querySelectorAll('th').forEach(t=>{if(t.dataset.k===st.sort)t.setAttribute('aria-sort',st.dir>0?'ascending':'descending');else t.removeAttribute('aria-sort')})};
  const up=r=>r.u?`<a href="${base(meta)}${esc(r.u)}">${esc(r.u)}</a>${r.a?' <span class="tag a">archived</span>':''}${r.v?`<div class="cat">via ${esc(r.v)} (gone)</div>`:''}`
    :(r.o?'—':r.w?(r.w===true?'<span class="tag g">not named on its card</span>':`${esc(r.w)} <span class="tag g">gone or private</span>`):(r.b?`<span class="tag g">blocked by GitHub${r.b===true?'':' since '+esc(r.b)}</span>`:'<span class="tag g">deleted upstream</span>'));
  const render=()=>{
    const q=st.q.trim().toLowerCase();
    let rs=R.filter(r=>(!st.cat||r.c===st.cat)&&(!st.lang||(st.lang==='—'?!r.l:r.l===st.lang))&&(!st.orig||r.o)&&(!st.gone||(!r.o&&!r.u))&&
      (!q||[r.n,r.d,r.u,r.l,r.c,r.t,r.li,...(r.bm||[])].join(' ').toLowerCase().includes(q)));
    const k=st.sort;rs=rs.slice().sort((a,b)=>String(a[k]||'').localeCompare(String(b[k]||''),undefined,{sensitivity:'base'})*st.dir||a.n.localeCompare(b.n));
    $('#count').textContent=`Showing ${rs.length} of ${R.length} repositories`;
    $('#rows').innerHTML=rs.length?rs.map(r=>`<tr><td class="n"><a href="${base(meta)}${path((meta&&meta.login)||org,r)}">${esc(r.n)}</a>${r.t?`<span class="tag g">${esc(r.t)}</span>`:''}${r.o?'<span class="tag">original</span>':''}<div class="cat">${esc(r.c)}${r.li?' · '+esc(r.li):''}</div></td><td class="d">${esc(r.d)||'—'}</td><td class="u">${up(r)}</td><td class="l">${esc(r.l)||'—'}</td><td class="y">${esc(r.cr)}</td></tr>`).join(''):'<tr><td colspan="5" class="empty">No repositories match. Clear the search or filters.</td></tr>';
    save();
  };
  const set=p=>{Object.assign(st,p);sync();render()};
  $('#q').addEventListener('input',e=>set({q:e.target.value}));
  $('#cat').addEventListener('change',e=>set({cat:e.target.value}));
  $('#lang').addEventListener('change',e=>set({lang:e.target.value}));
  $('#orig').addEventListener('click',()=>set({orig:!st.orig,gone:false}));
  $('#gone').addEventListener('click',()=>set({gone:!st.gone,orig:false}));
  document.querySelector('thead').addEventListener('click',e=>{const t=e.target.closest('th');if(!t)return;const k=t.dataset.k;set(st.sort===k?{dir:-st.dir}:{sort:k,dir:k==='cr'?-1:1})});
  $('#map').addEventListener('click',e=>{const h=e.target.closest('button.h');if(!h)return;const c=h.parentElement.dataset.c;set({cat:st.cat===c?'':c});
    if(st.cat)$('#catalogue').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})});
  const tip=$('#tip');
  const show=(a,x,y)=>{const r=R.find(r=>id(r)===a.dataset.n);if(!r)return;
    tip.innerHTML=`<b>${esc(r.n)}${r.t?' ('+esc(r.t)+')':''}</b>${esc(r.d)||'No description'}${r.u?`<br>Forked from ${esc(r.u)}${r.a?' (archived)':''}`:(r.b?`<br>Blocked by GitHub${r.b===true?'':' since '+esc(r.b)}`:'')}`;tip.style.display='block';
    const w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=Math.min(x+14,innerWidth-w-8)+'px';tip.style.top=(y+h+20>innerHeight?y-h-14:y+16)+'px'};
  $('#map').addEventListener('mouseover',e=>{const a=e.target.closest('.tiles a');if(a)show(a,e.clientX,e.clientY)});
  $('#map').addEventListener('mousemove',e=>{const a=e.target.closest('.tiles a');if(a)show(a,e.clientX,e.clientY);else tip.style.display='none'});
  $('#map').addEventListener('mouseleave',()=>tip.style.display='none');
  $('#map').addEventListener('focusin',e=>{const a=e.target.closest('.tiles a');if(a){const b=a.getBoundingClientRect();show(a,b.left,b.bottom)}});
  $('#map').addEventListener('focusout',()=>tip.style.display='none');
  sync();render();
};

const org=document.body.dataset.org;
if(org)mapPage(org);else hub();
}
