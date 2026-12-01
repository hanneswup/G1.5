/* Entire source BOM downloads are independent of table search filters. */
(() => {
  const el = id => document.getElementById(id);
  const escape = value => String(value ?? '').replace(/[&<>"']/g, c =>
    ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[c]));
  let catalog, active, generation = 0;
  const columns = ['source_level', 'level', 'code', 'description', 'qty', 'uom',
    'occurrence_id', 'parent_occurrence_id', 'hierarchy_status', 'quantity_status'];
  async function get(url) {
    const response = await fetch(url);
    if (!response.ok) throw new Error('BOM-Daten konnten nicht geladen werden.');
    return response.json();
  }
  function table() {
    if (!active) return;
    const query = el('vs08Search').value.toLowerCase();
    const rows = active.positions.filter(row => `${row.code} ${row.description}`.toLowerCase().includes(query));
    const shown = columns.filter(key => active.positions.some(row => key in row));
    el('vs08Status').textContent = `${active.summary.note} ${rows.length} von ${active.summary.positions} Positionen angezeigt. Downloads enthalten alle Quellpositionen.`;
    el('vs08Table').innerHTML = '<table><thead><tr>' + shown.map(key => `<th>${escape(key)}</th>`).join('') +
      '</tr></thead><tbody>' + rows.map(row => '<tr>' + shown.map(key => `<td>${escape(row[key])}</td>`).join('') + '</tr>').join('') + '</tbody></table>';
  }
  async function load() {
    const current = ++generation;
    active = null;
    el('vs08Excel').hidden = el('vs08Csv').hidden = true;
    el('vs08Table').replaceChildren();
    el('vs08Status').textContent = 'BOM wird geladen …';
    const query = new URLSearchParams({model: el('vs08Model').value});
    if (el('vs08Source').value) query.set('order', el('vs08Source').value);
    try {
      const result = await get('/api/vs08/bom?' + query);
      if (current !== generation) return;
      active = result;
      for (const [id, suffix] of [['vs08Excel', '.xlsx'], ['vs08Csv', '.csv']]) {
        el(id).href = '/api/vs08/bom' + suffix + '?' + query;
        el(id).hidden = false;
      }
      table();
    } catch (error) {
      if (current === generation) el('vs08Status').textContent = error.message;
    }
  }
  function modelChanged() {
    const options = catalog.orders.filter(row => row.machine_code === el('vs08Model').value);
    el('vs08Source').replaceChildren(new Option('Master / Super-BOM', ''),
      ...options.map(row => new Option(`Auftrag ${row.odp} · ${row.execution_variant}`, row.odp)));
    if (options.length) el('vs08Source').value = options[0].odp;
    load();
  }
  el('vs08Model').onchange = modelChanged;
  el('vs08Source').onchange = load;
  el('vs08Search').oninput = table;
  get('/api/vs08/models').then(result => {
    catalog = result;
    el('vs08Model').replaceChildren(...catalog.models.map(model => new Option(model, model)));
    modelChanged();
  }).catch(() => {
    el('vs08Status').textContent = 'VS08-Ansicht benötigt den lokalen App-Server: python serve_mockup.py';
  });
})();
