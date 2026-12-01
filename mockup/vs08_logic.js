(() => {
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const select = document.getElementById('logicModel');
  const details = document.getElementById('logicDetails');
  let data;
  function render() {
    const p = data[select.value];
    details.innerHTML = `<p><strong>Expected: ${p.doors} door(s) | ${esc(p.steam_description)} | Utility room: ${esc(p.side)}</strong></p>
      <p>Source: ${esc(p.source)}</p><ul>${p.checks.map(x => `<li>${esc(x)}</li>`).join('')}</ul>
      <div class="toolbar"><label>Actual number of doors <select id="logicDoors"><option value="">Select...</option><option>1</option><option>2</option></select></label>
      <label>Actual steam supply <select id="logicSteam"><option value="">Select...</option><option value="E">Electric</option><option value="I">Indirect steam</option><option value="M">Electric + direct steam</option><option value="V">Direct steam</option><option value="C">Electric + indirect steam</option></select></label>
      <label>Actual utility room side <select id="logicSide"><option value="">Select...</option><option>Right</option><option>Left</option></select></label></div><p id="logicCheck" role="status"></p>
      <p>Master positions: ${p.master_positions} | Historical orders: ${p.history_orders} | Described reference orders: ${p.orders.length}</p>
      <ul>${p.findings.map(x => `<li>${esc(x)}</li>`).join('')}</ul><p><strong>Next step:</strong> ${esc(p.next_step)}</p>
      <details><summary>Reference orders</summary>${p.orders.length ? `<div class="table-wrap"><table><thead><tr><th>Order</th><th>Status</th><th>Issues</th><th>Checklist</th><th>Options</th><th>Comments</th></tr></thead><tbody>${p.orders.map(o => `<tr><td>${esc(o.order)}</td><td>${esc(o.status)}</td><td>${esc(o.issues.join(' '))}</td><td>${esc(o.checklist)}</td><td>${esc(o.options)}</td><td>${esc(o.comments)}</td></tr>`).join('')}</tbody></table></div>` : '<p>No described reference orders for this exact model.</p>'}</details>
      <details><summary>Historical material candidates (${p.material_candidates.length})</summary><p>Frequency does not confirm installation conditions. Quantities are not netted.</p><div class="table-wrap"><table><thead><tr><th>Material</th><th>Description</th><th>Orders</th><th>Observed quantities</th><th>Status</th></tr></thead><tbody>${p.material_candidates.map(x => `<tr><td>${esc(x.code)}</td><td>${esc(x.description)}</td><td>${x.observed_orders} / ${x.total_orders}</td><td>${esc(x.observed_quantities.join(', '))}</td><td>${esc(x.classification)} | ${esc(x.status)}</td></tr>`).join('')}</tbody></table></div></details>`;
    function validate() {
      const issues = [];
      for (const [id, expected, label] of [['logicDoors', String(p.doors), 'Number of doors'], ['logicSteam', p.steam, 'Steam supply'], ['logicSide', p.side, 'Utility room side']]) {
        const value = document.getElementById(id).value;
        if (!value) issues.push(`${label}: missing value.`);
        else if (value !== expected) issues.push(`${label}: model code requires ${expected}.`);
      }
      if (p.alias_unconfirmed) issues.push('VS080 requires a separate technical reference.');
      document.getElementById('logicCheck').textContent = (issues.length ? issues.join(' ') : 'Model features consistent.') + ' This does not confirm a complete configured BOM.';
    }
    ['logicDoors', 'logicSteam', 'logicSide'].forEach(id => document.getElementById(id).onchange = validate);
    validate();
  }
  select.onchange = render;
  fetch('/api/vs08/logic').then(r => { if (!r.ok) throw Error(); return r.json(); }).then(result => {
    data = result;
    select.replaceChildren(...Object.keys(data).map(m => new Option(m, m)));
    render();
  }).catch(() => { details.textContent = 'Model validation requires the local app server and the Excel source files in VS08.'; });
})();
