// Uploaded checklists have their own review view, independent of historical orders.
const uploadForm = document.getElementById('oclUpload');
const uploadResult = document.getElementById('uploadResult');
const uploadStatus = document.getElementById('uploadStatus');
let latestUpload;
uploadForm.onsubmit = async event => {
 event.preventDefault();
 const file = document.getElementById('oclFile').files[0];
 if (!file) return;
 if (location.protocol === 'file:') {
  uploadStatus.textContent = 'Für den Upload bitte im Projektordner „python serve_mockup.py“ starten und http://127.0.0.1:8765 öffnen.';
  return;
 }
 if (!file.name.toLowerCase().endsWith('.pdf') || file.size > 25 * 1024 * 1024 || !file.size) {
  uploadStatus.textContent = 'Bitte eine PDF mit höchstens 25 MB auswählen.';
  return;
 }
 const button = document.getElementById('uploadButton');
 button.disabled = true;
 uploadResult.innerHTML = '';
 uploadStatus.textContent = 'PDF wird hochgeladen und ausgewertet …';
 try {
  const response = await fetch('/api/ocl-upload', {method:'POST', headers:{'Content-Type':'application/pdf','X-Filename':encodeURIComponent(file.name)}, body:file});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Upload fehlgeschlagen.');
  latestUpload = result;
  uploadStatus.textContent = `${result.filename} · ${result.pages} Seiten · ${result.fields.length} erkannte Felder · Prüfung erforderlich`;
  const formats = {new:'Available options checklist / Steelco',old:'Andere Order-Check-List-Vorlage',unknown:'Vorlage nicht erkannt'};
  uploadResult.innerHTML = `<p><b>Vorlage:</b> ${esc(formats[result.ocl_format])}${result.model ? ` · <b>Modell:</b> ${esc(result.model)}` : ''}</p>
   <div class="notice">Die Angaben sind zur fachlichen Prüfung gespeichert. Eine Zuordnung zu einem Auftrag oder eine konfigurierte BOM wurde daraus noch nicht erzeugt.</div>
   ${result.warnings.map(w => `<p class="amber">${esc(w)}</p>`).join('')}
   <div class="table-wrap"><table><thead><tr><th>Feld</th><th>Erkannter Wert</th><th>Rohwert / Herkunft</th></tr></thead><tbody>${result.fields.map(f => `<tr><td>${esc(f.field)}</td><td>${esc(f.value)}</td><td>${esc(f.raw_value)}<br><small>${esc(f.source_method)} · ${esc(f.form_name)}</small></td></tr>`).join('')}</tbody></table></div>
   <details><summary>Erkannter Text der ersten Seite</summary><pre style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(result.first_page_text || 'Kein lesbarer Text erkannt.')}</pre></details>
   <p><a href="/api/ocl-review/${encodeURIComponent(result.id)}.xlsx">Prüfergebnis als Excel herunterladen</a></p>
   <button type="button" id="downloadReview">Prüfergebnis als JSON herunterladen</button>`;
  document.getElementById('downloadReview').onclick = () => {
   const url = URL.createObjectURL(new Blob([JSON.stringify(latestUpload,null,2)], {type:'application/json'}));
   const link = document.createElement('a'); link.href=url; link.download=`OCL_${latestUpload.id}.json`; link.click();
   setTimeout(() => URL.revokeObjectURL(url),1000);
  };
 } catch(error) {
  uploadStatus.textContent = error instanceof TypeError ? 'Der lokale Upload-Server ist nicht erreichbar. Bitte „python serve_mockup.py“ starten.' : error.message;
 } finally { button.disabled = false; }
};
