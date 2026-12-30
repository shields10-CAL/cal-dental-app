import { TOP, BOTTOM, TOOTH_ORDER, TEETH, STATUSES, CATALOG, SURFACE_NAMES, SITES,
  validateFinding, nextTooth, entriesFor, surfaceLabel, markFor, demoState, emptyState, setPeriodontal } from "./model.mjs";
import { anatomySVG, surfaceSVG } from "./chart.mjs";

const $ = id => document.getElementById(id);
const STORAGE_KEY = "cal-odontogram-demo-v1";
const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const statusTag = status => `<span class="status-tag"><span class="status-dot status-${status}"></span>${STATUSES[status].label}</span>`;
let storageAvailable = true;
let state;
try {
  const raw = localStorage.getItem(STORAGE_KEY);
  state = raw ? JSON.parse(raw) : demoState();
  if (state?.version !== 1 || !Array.isArray(state.entries) || state.entries.some(e=>validateFinding(e)) ||
      !state.periodontal || !Array.isArray(state.history)) throw Error("Invalid demo");
} catch {
  state = demoState();
  try { localStorage.removeItem(STORAGE_KEY); } catch { storageAvailable = false; }
}
let selectedTooth = 19;
let selectedSurfaces = [];
let editing = null;
let view = "odontogram";
const undoStack = [], redoStack = [];

function save() {
  if (storageAvailable) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
      $("save-state").textContent = "Saved in this browser";
      return;
    } catch { storageAvailable = false; }
  }
  $("save-state").textContent = "Browser storage unavailable · session only";
}
function announce(message) { $("save-state").textContent = message; }
function copyData() { return structuredClone({ entries: state.entries, periodontal: state.periodontal }); }
function history(description) {
  state.history.unshift({ at: new Date().toISOString(), description });
  state.history = state.history.slice(0, 250);
}
function mutate(description, action) {
  const before = copyData();
  action();
  undoStack.push(before);
  if (undoStack.length > 100) undoStack.shift();
  redoStack.length = 0;
  history(description);
  save();
  refreshButtons();
}
function restoreSnapshot(from, to, label) {
  if (!from.length) return;
  to.push(copyData());
  Object.assign(state, from.pop());
  history(label);
  save();
  clearDraft();
  renderAll();
}
function refreshButtons() {
  $("undo").disabled = !undoStack.length;
  $("redo").disabled = !redoStack.length;
}
function legendHTML() {
  return Object.entries(STATUSES).map(([key,s])=>`<span class="legend-item"><span class="status-dot status-${key}"></span><b>${s.short}</b> ${s.label}</span>`).join("");
}
function tile(n, print = false) {
  const es = entriesFor(state, n);
  const desc = es.map(e=>`${CATALOG[e.type].label}, ${STATUSES[e.status].label}, ${surfaceLabel(e)}`).join("; ");
  const selection = n === selectedTooth && !print;
  const inner = `<strong>${n}</strong>${anatomySVG(n, es)}${surfaceSVG(n, es)}<span class="tooth-marks">${es.slice(0,2).map(e=>`<span class="mark status-${e.status}">${markFor(e)}</span>`).join("")}${es.length>2?`<span class="mark-overflow">+${es.length-2}</span>`:""}</span>`;
  return print ? `<div class="tooth">${inner}</div>` :
    `<button type="button" class="tooth ${selection?"selected":""}" data-tooth="${n}" tabindex="${selection?0:-1}" aria-pressed="${selection}" aria-label="Tooth ${n}, ${TEETH[n].name}${desc?", "+escapeHTML(desc):", no chart entries"}" title="Tooth ${n}: ${escapeHTML(desc || "No entries")}">${inner}</button>`;
}
function renderArch(focus = false) {
  $("upper").innerHTML = TOP.map(n=>tile(n)).join("");
  $("lower").innerHTML = BOTTOM.map(n=>tile(n)).join("");
  $("count").textContent = state.entries.length + (state.entries.length===1?" entry":" entries");
  if (focus) document.querySelector(`.tooth[data-tooth="${selectedTooth}"]`)?.focus({preventScroll:true});
}
function renderStatusOptions(preferred) {
  const kind = CATALOG[$("type").value];
  const keep = preferred ?? $("entry-status").value;
  $("entry-status").innerHTML = kind.statuses.map(s=>`<option value="${s}">${STATUSES[s].label}</option>`).join("");
  const fallback = kind.statuses.includes("planned") ? "planned" : kind.statuses[0];
  $("entry-status").value = kind.statuses.includes(keep) ? keep : fallback;
  if (kind.area === "whole") selectedSurfaces = [];
}
function renderEditor() {
  const t = TEETH[selectedTooth], es = entriesFor(state, selectedTooth);
  const kind = CATALOG[$("type").value];
  $("selected-name").textContent = "Tooth #" + selectedTooth;
  $("selected-full").textContent = t.name;
  $("detail-anatomy").innerHTML = anatomySVG(selectedTooth, es);
  $("surface-map").innerHTML = surfaceSVG(selectedTooth, es, selectedSurfaces, true);
  $("surface-side-label").textContent = t.upper ? "Buccal / facial at top" : "Buccal / facial at bottom";
  $("surface-buttons").innerHTML = t.surfaces.map(s=>`<button class="surface-button" type="button" data-surface="${s}" aria-pressed="${selectedSurfaces.includes(s)}" aria-label="${SURFACE_NAMES[s]} (${s})" title="${SURFACE_NAMES[s]}" ${kind.area==="whole"?"disabled":""}>${s}</button>`).join("") +
    `<button class="surface-button" type="button" data-whole aria-pressed="${selectedSurfaces.length===0}" title="Clear surface selection" ${kind.area==="surface"?"disabled":""}>Whole</button>`;
  $("surface-summary").textContent = selectedSurfaces.length
    ? selectedSurfaces.map(s=>SURFACE_NAMES[s]).join(" · ")
    : kind.area === "surface" ? "Select one or more surfaces." : "Whole-tooth entry";
  $("apply").textContent = editing ? "Save correction" : "Add entry";
  $("form-error").textContent = "";
}
function renderEntries() {
  const list = state.entries.filter(e=>!$("only-selected").checked || e.tooth===selectedTooth);
  const sorted = [...list].sort((a,b)=>a.tooth-b.tooth);
  $("entry-list").innerHTML = sorted.length ? sorted.map(e=>`<tr><td><button class="link-button" data-select="${e.tooth}">#${e.tooth}</button></td><td>${CATALOG[e.type].label}</td><td>${surfaceLabel(e)}</td><td>${statusTag(e.status)}</td><td class="note">${escapeHTML(e.note || "—")}</td><td class="action-cell"><button class="link-button" data-edit="${escapeHTML(e.id)}">Edit</button> <button class="link-button danger" data-remove="${escapeHTML(e.id)}">Remove</button></td></tr>`).join("") :
    '<tr><td colspan="6" class="empty-cell">No chart entries in this view.</td></tr>';
}
function renderHistory() {
  $("history-list").innerHTML = state.history.length ? state.history.map(h=>`<div class="history-event"><time>${escapeHTML(new Date(h.at).toLocaleString())}</time><p>${escapeHTML(h.description)}</p></div>`).join("") : '<p class="empty-cell">No changes yet.</p>';
}
function renderAll(focus = false) {
  renderArch(focus); renderEditor(); renderEntries(); renderHistory(); refreshButtons();
  if (view === "periodontal") renderPerio();
}
function clearDraft() {
  editing = null;
  selectedSurfaces = [];
  $("note").value = "";
  renderEditor();
}
function chooseTooth(n, focus = false) {
  if (!TEETH[n]) return;
  if (n !== selectedTooth) { selectedTooth = n; clearDraft(); }
  renderArch(focus); renderEditor(); renderEntries();
}
function toggleSurface(s, restoreFocus = false) {
  if (!TEETH[selectedTooth].surfaces.includes(s) || CATALOG[$("type").value].area === "whole") return;
  selectedSurfaces = selectedSurfaces.includes(s) ? selectedSurfaces.filter(v=>v!==s) : [...selectedSurfaces,s];
  renderEditor();
  if (restoreFocus) $("surface-buttons").querySelector(`[data-surface="${s}"]`)?.focus();
}
function apply() {
  const entry = { tooth: selectedTooth, type: $("type").value, status: $("entry-status").value,
    surfaces: TEETH[selectedTooth].surfaces.filter(s=>selectedSurfaces.includes(s)), note: $("note").value.trim() };
  const error = validateFinding(entry);
  if (error) { $("form-error").textContent = error; return false; }
  const duplicate = state.entries.some(e=>e.id!==editing && e.tooth===entry.tooth && e.type===entry.type &&
    e.status===entry.status && e.surfaces.join(",")===entry.surfaces.join(","));
  if (duplicate) { $("form-error").textContent = "That exact entry is already on this tooth. Edit the existing record if necessary."; return false; }
  const prior = state.entries.find(e=>e.id===editing);
  const previous = prior ? { ...prior } : null;
  const id = prior?.id || (globalThis.crypto?.randomUUID?.() ?? "entry-"+Date.now()+"-"+Math.random().toString(36).slice(2));
  const now = new Date().toISOString();
  if (previous) {
    mutate(`Corrected tooth #${entry.tooth}: ${CATALOG[previous.type].label} (${STATUSES[previous.status].label}, ${surfaceLabel(previous)}) → ${CATALOG[entry.type].label} (${STATUSES[entry.status].label}, ${surfaceLabel(entry)})`,
      ()=>{ state.entries = state.entries.map(e=>e.id===id?{ ...entry, id, createdAt: prior.createdAt, updatedAt: now }:e); });
  } else {
    mutate(`Added tooth #${entry.tooth}: ${CATALOG[entry.type].label} · ${STATUSES[entry.status].label} · ${surfaceLabel(entry)}`,
      ()=>{ state.entries.push({ ...entry, id, createdAt: now }); });
  }
  clearDraft();
  renderAll(true);
  return true;
}
function editEntry(id) {
  const e = state.entries.find(e=>e.id===id);
  if (!e) return;
  selectedTooth = e.tooth;
  editing = id;
  $("type").value = e.type; selectedSurfaces = [...e.surfaces];
  renderStatusOptions(e.status); $("note").value = e.note || "";
  renderAll(); $("type").focus();
}
function removeEntry(id) {
  const e = state.entries.find(e=>e.id===id);
  if (!e || !confirm(`Remove ${CATALOG[e.type].label} on tooth #${e.tooth}? You can undo this change.`)) return;
  mutate(`Removed tooth #${e.tooth}: ${CATALOG[e.type].label} · ${STATUSES[e.status].label} · ${surfaceLabel(e)}`,
    ()=>{ state.entries = state.entries.filter(item=>item.id!==id); });
  if (editing===id) clearDraft();
  renderAll();
}
function reset(isSample) {
  if (!confirm(isSample ? "Replace this browser's demo chart with the sample chart?" : "Clear this browser's demo chart and periodontal measurements?")) return;
  const target = isSample ? demoState() : emptyState();
  mutate(isSample?"Loaded sample chart":"Cleared chart",()=>{state.entries=target.entries;state.periodontal=target.periodontal;});
  clearDraft(); renderAll();
}

function setView(name) {
  view = name;
  for (const v of ["odontogram","periodontal","history"]) $(v+"-view").hidden = v !== view;
  document.querySelectorAll(".tab").forEach(t=>{ t.classList.toggle("active",t.dataset.view===view); t.setAttribute("aria-pressed", String(t.dataset.view===view)); });
  if (view==="periodontal") renderPerio();
  if (view==="history") renderHistory();
}
const bleedingLabel = value => value==="yes"?"B+":value==="no"?"B−":"B —";
function displaySite(n, site) { return TEETH[n].posterior ? site : site.replace("B","F"); }
function renderPerio() {
  const rows = [TOP,BOTTOM].map((arch,index)=>`<tr class="perio-arch"><td colspan="7">${index?"Mandibular / Lower":"Maxillary / Upper"}</td></tr>` + arch.map(n=>`<tr><td><b>#${n}</b></td>${SITES.map(site=>{
    const v=state.periodontal[n+"-"+site] || {};
    const label = `Tooth ${n}, ${displaySite(n,site)}`;
    return `<td><div class="perio-cell"><input type="number" min="0" max="20" step="1" inputmode="numeric" data-depth data-tooth="${n}" data-site="${site}" aria-label="${label} probing depth in millimeters" value="${v.depth ?? ""}"><button type="button" data-bleed data-tooth="${n}" data-site="${site}" data-bleeding="${v.bleeding ?? ""}" aria-label="${label} bleeding: ${v.bleeding ?? "not recorded"}">${bleedingLabel(v.bleeding)}</button></div></td>`;
  }).join("")}</tr>`).join("")).join("");
  $("perio-list").innerHTML = rows;
}
function changeDepth(input) {
  const n = Number(input.dataset.tooth), site=input.dataset.site;
  const prior = state.periodontal[n+"-"+site]?.depth ?? null;
  const next = input.value === "" ? null : Number(input.value);
  if (input.validity.badInput || (next !== null && (!Number.isInteger(next) || next<0 || next>20))) {
    input.value = prior ?? ""; announce("Depth not saved: enter 0–20 mm or blank."); return false;
  }
  if (prior === next) return true;
  mutate(`Tooth #${n} ${displaySite(n,site)} probing depth: ${prior ?? "blank"} → ${next ?? "blank"} mm`,()=>setPeriodontal(state,n,site,{depth:next}));
  return true;
}
function cycleBleeding(button) {
  const n=Number(button.dataset.tooth), site=button.dataset.site;
  const old=state.periodontal[n+"-"+site]?.bleeding ?? null;
  const next=old===null?"yes":old==="yes"?"no":null;
  mutate(`Tooth #${n} ${displaySite(n,site)} bleeding: ${old ?? "blank"} → ${next ?? "blank"}`,()=>setPeriodontal(state,n,site,{bleeding:next}));
  button.dataset.bleeding=next ?? ""; button.textContent=bleedingLabel(next);
  button.setAttribute("aria-label",`Tooth ${n}, ${displaySite(n,site)} bleeding: ${next ?? "not recorded"}`);
}
function buildReport() {
  const tableRows = [...state.entries].sort((a,b)=>a.tooth-b.tooth).map(e=>`<tr><td>${e.tooth}</td><td>${CATALOG[e.type].label}</td><td>${surfaceLabel(e)}</td><td>${STATUSES[e.status].label}</td><td>${escapeHTML(e.note || "—")}</td></tr>`).join("");
  const perioRows = TOOTH_ORDER.filter(n=>SITES.some(site=>state.periodontal[n+"-"+site])).map(n=>`<tr><td>#${n}</td>${SITES.map(site=>{const v=state.periodontal[n+"-"+site]||{};return `<td>${v.depth ?? "—"} / ${v.bleeding ?? "—"}</td>`;}).join("")}</tr>`).join("");
  $("print-report").innerHTML = `<h1>CAL Dental Charting — Morgan Rivera</h1><p class="print-sub">Fictional training patient · Odontogram prototype · ${escapeHTML(new Date().toLocaleString())}</p>
    <h2>Odontogram</h2><div class="legend">${legendHTML()}</div><div class="arch-inner"><div class="orientation"><span>Patient right</span><span>Upper</span><span>Patient left</span></div><div class="arch upper">${TOP.map(n=>tile(n,true)).join("")}</div><div class="arch lower">${BOTTOM.map(n=>tile(n,true)).join("")}</div><div class="orientation"><span>Patient right</span><span>Lower</span><span>Patient left</span></div></div>
    <h2>Chart entries</h2><table><thead><tr><th>Tooth</th><th>Finding / procedure</th><th>Surfaces</th><th>Status</th><th>Note</th></tr></thead><tbody>${tableRows || '<tr><td colspan="5">None recorded.</td></tr>'}</tbody></table>
    <h2>Periodontal measurements</h2><p class="print-sub">Depth (mm) / bleeding · blank = unrecorded</p><table><thead><tr><th>Tooth</th><th>MB/MF</th><th>B/F</th><th>DB/DF</th><th>ML</th><th>L</th><th>DL</th></tr></thead><tbody>${perioRows || '<tr><td colspan="7">None recorded.</td></tr>'}</tbody></table><p class="print-sub">Not a clinical record. Symbols, sites and anatomy are provisional and require instructor validation.</p>`;
}

$("legend").innerHTML = legendHTML();
$("type").innerHTML = Object.entries(CATALOG).map(([id, kind])=>`<option value="${id}">${kind.label}</option>`).join("");
$("type").value="caries"; renderStatusOptions();
for (const arch of ["upper","lower"]) {
  $(arch).addEventListener("click", e=>{ const btn=e.target.closest(".tooth"); if(btn)chooseTooth(Number(btn.dataset.tooth),true); });
  $(arch).addEventListener("keydown", e=>{
    const btn=e.target.closest(".tooth"); if(!btn)return;
    if (["ArrowLeft","ArrowRight","ArrowUp","ArrowDown","PageUp","PageDown"].includes(e.key)) {
      e.preventDefault(); chooseTooth(nextTooth(Number(btn.dataset.tooth),e.key),true);
    } else if(e.key==="Enter" && !e.ctrlKey && !e.metaKey) {e.preventDefault(); $("type").focus();}
  });
}
$("prev-tooth").addEventListener("click",()=>chooseTooth(selectedTooth===1?32:selectedTooth-1));
$("next-tooth").addEventListener("click",()=>chooseTooth(selectedTooth===32?1:selectedTooth+1));
$("type").addEventListener("change",()=>{renderStatusOptions();renderEditor();});
$("entry-status").addEventListener("change",()=>{$("form-error").textContent="";});
$("surface-buttons").addEventListener("click", e=>{const b=e.target.closest("button"); if(!b)return; if(b.hasAttribute("data-whole")){selectedSurfaces=[];renderEditor();$("surface-buttons").querySelector("[data-whole]")?.focus();}else toggleSurface(b.dataset.surface,true);});
$("surface-map").addEventListener("click", e=>{const region=e.target.closest("[data-surface]");if(region)toggleSurface(region.dataset.surface);});
$("entry-form").addEventListener("submit", e=>{e.preventDefault();apply();});
$("cancel").addEventListener("click",clearDraft);
$("only-selected").addEventListener("change",renderEntries);
$("entry-list").addEventListener("click", e=>{
  const b=e.target.closest("button"); if(!b)return;
  if(b.dataset.select)chooseTooth(Number(b.dataset.select), true);
  if(b.dataset.edit)editEntry(b.dataset.edit);
  if(b.dataset.remove)removeEntry(b.dataset.remove);
});
$("undo").addEventListener("click",()=>restoreSnapshot(undoStack,redoStack,"Undid last modification"));
$("redo").addEventListener("click",()=>restoreSnapshot(redoStack,undoStack,"Redid last modification"));
$("blank").addEventListener("click",()=>reset(false)); $("demo").addEventListener("click",()=>reset(true));
document.querySelectorAll(".tab").forEach(t=>t.addEventListener("click",()=>setView(t.dataset.view)));
$("perio-list").addEventListener("change", e=>{if(e.target.matches("[data-depth]"))changeDepth(e.target);});
$("perio-list").addEventListener("keydown", e=>{
  if(!e.target.matches("[data-depth]") || e.key!=="Enter")return;
  e.preventDefault();
  if(changeDepth(e.target)){
    const all=[...$("perio-list").querySelectorAll("[data-depth]")];
    all[all.indexOf(e.target)+1]?.focus();
  }
});
$("perio-list").addEventListener("click", e=>{const b=e.target.closest("[data-bleed]");if(b)cycleBleeding(b);});
document.addEventListener("keydown", e=>{
  if(view!=="odontogram" || e.defaultPrevented)return;
  if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();apply();return;}
  if(e.ctrlKey||e.metaKey||e.altKey || ["INPUT","TEXTAREA","SELECT"].includes(e.target.tagName))return;
  const key=e.key.toUpperCase();
  if(TEETH[selectedTooth].surfaces.includes(key)){e.preventDefault();toggleSurface(key);}
  if(key==="ESCAPE"){e.preventDefault();clearDraft();}
});
window.addEventListener("beforeprint",buildReport);
$("print").addEventListener("click",()=>{document.activeElement?.blur();buildReport();window.print();});
renderAll(); save();
