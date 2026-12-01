const D=window.REVIEW_DATA,$=id=>document.getElementById(id);
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let tab='tree', rows=[], mapping=new Map(), current;
$('order').innerHTML=D.orders.map(o=>`<option value="${esc(o.odp)}">${esc(o.odp)} · ${esc(o.machine_code)}</option>`).join('');
function load(){
 current=D.orders.find(o=>o.odp===$('order').value);
 mapping=new Map(D.diff[current.odp].map(r=>[r.code,r]));
 rows=D.models[current.machine_code];
 const hits=D.diff[current.odp].filter(r=>r.class==='BOTH');
 $('total').textContent=current.history_codes;$('found').textContent=hits.length;
 $('ambiguous').textContent=hits.filter(r=>+r.occurrence_count>1).length;
 $('unmatched').textContent=current.HISTORY_ONLY;$('unmatchedTab').textContent=`(${current.HISTORY_ONLY})`;
 $('model').textContent=`Super-BOM · ${current.machine_code}`;
 $('orderNote').textContent=`OdP ${current.odp} · ${rows.length.toLocaleString('de-DE')} Vorkommen`;
 $('detail').innerHTML='<p>Eine Position auswählen, um Herkunft und Zuordnung zu prüfen.</p><div class="notice">Die Struktur stammt aus dem Master. Ein historischer Materialcode belegt bei mehreren Vorkommen noch keine bestimmte Einbauposition.</div>';
 render();
}
function status(r){const m=mapping.get(r.code);return m?.class==='BOTH'?(+m.occurrence_count>1?'ambiguous':'hit'):'missing'}
function badge(r){const s=status(r);return `<span class="pill ${s==='hit'?'hit':s==='ambiguous'?'warn':''}">${s==='hit'?'Code-Treffer':s==='ambiguous'?'Mehrdeutig':'Nur im Master'}</span>`}
function visible(){const q=$('search').value.toLowerCase(),f=$('filter').value;return rows.filter(r=>(!q||`${r.code} ${r.description}`.toLowerCase().includes(q))&&(f==='all'||f===status(r)||f==='hit'&&status(r)==='ambiguous'))}
function render(){
 document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('active',b.dataset.tab===tab));
 const q=$('search').value.toLowerCase();
 if(tab==='ocl'){
  const fields=D.ocl[current.odp].filter(r=>`${r.field} ${r.value}`.toLowerCase().includes(q));
  $('content').innerHTML='<div class="notice" style="margin:16px 20px">Extrahierte Rohangaben · Auswahl und Feldbedeutung sind fachlich zu prüfen. Der Statusfilter gilt für die BOM-Struktur.</div><div class="ocl-list">'+(fields.map(r=>`<div class="ocl-item"><b>${esc(r.field)}</b><p>${esc(r.value||'Keine Angabe')}</p><small>${esc(r.source_method)}</small><details><summary>Quelldatei</summary><p>${esc(r.source_file)}</p></details></div>`).join('')||'<p>Keine passenden OCL-Angaben vorhanden.</p>')+'</div>';return;
 }
 if(tab==='unmatched'){
  const items=D.diff[current.odp].filter(r=>r.class==='HISTORY_ONLY'&&r.code.toLowerCase().includes(q));
  $('content').innerHTML='<div class="notice" style="margin:16px 20px">Diese historischen Codes fehlen im zugeordneten Master. Es wird keine Elternbeziehung erfunden. Der Statusfilter gilt für die BOM-Struktur.</div><table><thead><tr><th>Material</th><th>Zuordnung</th></tr></thead><tbody>'+items.map(r=>`<tr data-code="${esc(r.code)}"><td class="code">${esc(r.code)}</td><td><span class="pill warn">Kein exakter Treffer</span></td></tr>`).join('')+'</tbody></table>';
  $('content').querySelectorAll('[data-code]').forEach(el=>el.onclick=()=>{$('detail').innerHTML=`<span class="eyebrow">Historischer Materialcode</span><h3>${esc(el.dataset.code)}</h3><div class="notice">Im Master für ${esc(current.machine_code)} nicht gefunden. Revision oder fehlende offizielle Beziehung fachlich prüfen.</div>`});return;
 }
 const list=visible();
 $('content').innerHTML='<table><thead><tr><th>Material / Struktur</th><th>Beschreibung</th><th>Abgleich</th></tr></thead><tbody>'+list.map(r=>`<tr data-id="${esc(r.occurrence_id)}"><td class="code"><span style="display:inline-block;width:${Math.min(+r.level,12)*14}px"></span><span class="muted">${+r.level===0?'◆':'└'}</span> ${esc(r.code)} ${r.is_phantom?'<span class="pill">Phantom*</span>':''}</td><td>${esc(r.description)}</td><td>${badge(r)}</td></tr>`).join('')+'</tbody></table>'+(!list.length?'<div class="empty">Keine Positionen für diese Filter.</div>':'');
 $('content').querySelectorAll('[data-id]').forEach(el=>el.onclick=()=>{document.querySelectorAll('tr.selected').forEach(r=>r.classList.remove('selected'));el.classList.add('selected');detail(rows.find(r=>r.occurrence_id===el.dataset.id))});
}
function detail(r){
 const byId=new Map(rows.map(n=>[n.occurrence_id,n]));let path=[],n=r,seen=new Set();while(n&&!seen.has(n.occurrence_id)){seen.add(n.occurrence_id);path.unshift(n.code);n=byId.get(n.parent_occurrence_id)}
 $('detail').innerHTML=`<span class="eyebrow">Master-Vorkommen · Ebene ${esc(r.level)}</span><h3>${esc(r.code)}</h3><p>${esc(r.description)}</p>${badge(r)}<dl><dt>Elternpfad aus dem Master</dt><dd>${path.map(esc).join(' → ')}</dd><dt>Vorkommens-ID</dt><dd>${esc(r.occurrence_id)}</dd><dt>Quellzeile im Master</dt><dd>${esc(r.source_row)}</dd><dt>Mögliche Vorkommen dieses Codes</dt><dd>${esc(mapping.get(r.code)?.occurrence_count||'0')}</dd></dl><div class="notice">${status(r)==='ambiguous'?'Der Code ist historisch belegt, die konkrete Einbauposition bleibt offen.':status(r)==='hit'?'Ein exakter Code-Treffer an einer Masterposition. Die historische Baugruppenstruktur ist damit noch nicht bestätigt.':'Diese Position bildet Masterkontext ab. Aus fehlender historischer Code-Präsenz folgt keine automatische Abwahl.'}${r.is_phantom?'<br>* Phantomkennzeichnung vorläufig aus Tp=0.':''}</div>`;
}
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>{tab=b.dataset.tab;render()});
$('order').onchange=load;$('search').oninput=render;$('filter').onchange=render;
$('export').onclick=()=>{const quote=v=>'"'+String(v??'').replace(/"/g,'""')+'"';const csv=[['Auftrag','Modell','Material','Vorkommen','Ebene','Status'],...visible().map(r=>[current.odp,current.machine_code,r.code,r.occurrence_id,r.level,status(r)])].map(r=>r.map(quote).join(';')).join('\r\n');const url=URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download=`BOM_Abgleich_${current.odp}.csv`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
load();
