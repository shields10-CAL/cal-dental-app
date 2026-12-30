// Clinical vocabulary and symbols are provisional pending review by the dental instructor.
export const TOP = Array.from({ length: 16 }, (_, i) => i + 1);
export const BOTTOM = Array.from({ length: 16 }, (_, i) => 32 - i);
export const TOOTH_ORDER = [...TOP, ...BOTTOM];

const positions = ["third molar", "second molar", "first molar", "second premolar",
  "first premolar", "canine", "lateral incisor", "central incisor"];

export const TEETH = Object.fromEntries(TOOTH_ORDER.map(n => {
  const upper = n <= 16;
  const right = n <= 8 || n >= 25;
  const pos = upper ? Math.min(n - 1, 16 - n) : Math.min(n - 17, 32 - n);
  const posterior = pos < 5;
  const kind = pos < 3 ? "molar" : pos < 5 ? "premolar" : pos === 5 ? "canine" : pos === 6 ? "lateral" : "central";
  return [n, { n, id: (upper ? "U" : "L") + (right ? "R" : "L") + (8 - pos),
    upper, right, posterior, kind, pos, name: (upper ? "Maxillary" : "Mandibular") +
      " " + (right ? "right" : "left") + " " + positions[pos],
    surfaces: ["M", "D", posterior ? "B" : "F", "L", posterior ? "O" : "I"] }];
}));

export const SURFACE_NAMES = { M: "Mesial", D: "Distal", B: "Buccal", F: "Facial", L: "Lingual", O: "Occlusal", I: "Incisal" };
export const STATUSES = {
  existing: { label: "Existing treatment", short: "E", color: "#28699b" },
  finding: { label: "Clinical finding", short: "F", color: "#b76d11" },
  planned: { label: "Planned treatment", short: "P", color: "#bc3943" },
  completed: { label: "Completed treatment", short: "C", color: "#25816d" }
};
export const CATALOG = {
  caries: { label: "Caries", mark: "CA", area: "surface", statuses: ["finding"] },
  fracture: { label: "Fracture / crack", mark: "FR", area: "either", statuses: ["finding"] },
  missing: { label: "Missing tooth", mark: "X", area: "whole", statuses: ["finding"] },
  impacted: { label: "Impacted tooth", mark: "IM", area: "whole", statuses: ["finding"] },
  filling: { label: "Filling", mark: "FL", area: "surface", statuses: ["existing", "planned", "completed"] },
  crown: { label: "Crown", mark: "CR", area: "whole", statuses: ["existing", "planned", "completed"] },
  rootcanal: { label: "Root canal treatment", mark: "RC", area: "whole", statuses: ["existing", "planned", "completed"] },
  implant: { label: "Implant", mark: "IP", area: "whole", statuses: ["existing", "planned", "completed"] },
  sealant: { label: "Sealant", mark: "SE", area: "surface", statuses: ["existing", "planned", "completed"] }
};
export const SITES = ["MB", "B", "DB", "ML", "L", "DL"];

export function validateFinding(candidate) {
  const tooth = TEETH[candidate.tooth];
  const kind = CATALOG[candidate.type];
  if (!tooth || !kind) return "Select a tooth and a finding or procedure.";
  if (!kind.statuses.includes(candidate.status)) return "Select a valid status for this entry.";
  const surfaces = candidate.surfaces;
  if (!Array.isArray(surfaces) || new Set(surfaces).size !== surfaces.length || surfaces.some(s => !tooth.surfaces.includes(s)))
    return "Select surfaces appropriate to this tooth.";
  if (kind.area === "surface" && surfaces.length === 0) return "Select at least one tooth surface.";
  if (kind.area === "whole" && surfaces.length !== 0) return "This entry applies to the whole tooth.";
  return null;
}
export function markFor(entry) {
  return STATUSES[entry.status].short + ":" + CATALOG[entry.type].mark;
}
export function entriesFor(state, tooth) {
  return state.entries.filter(e => e.tooth === tooth);
}
export function surfaceEntries(entries, surface) {
  return entries.filter(e => e.surfaces.includes(surface));
}
export function surfaceLabel(entry) {
  return entry.surfaces.length ? entry.surfaces.join(", ") : "Whole tooth";
}
export function nextTooth(n, key) {
  const row = n <= 16 ? TOP : BOTTOM;
  const i = row.indexOf(n);
  if (key === "ArrowUp" || key === "ArrowDown") return 33 - n;
  if (key === "ArrowLeft") return row[Math.max(i - 1, 0)];
  if (key === "ArrowRight") return row[Math.min(i + 1, 15)];
  if (key === "PageDown") return n === 32 ? 1 : n + 1;
  if (key === "PageUp") return n === 1 ? 32 : n - 1;
  return n;
}
export function emptyState() { return { version: 1, entries: [], periodontal: {}, history: [] }; }

export function demoState() {
  const state = emptyState();
  const sample = [
    [3, "filling", "existing", ["M", "O", "D"]],
    [8, "fracture", "finding", ["I"]],
    [13, "crown", "existing", []],
    [19, "caries", "finding", ["O", "B"]],
    [19, "filling", "planned", ["O", "B"]],
    [21, "rootcanal", "completed", []],
    [30, "filling", "completed", ["O"]],
    [32, "missing", "finding", []]
  ];
  state.entries = sample.map(([tooth, type, status, surfaces], i) => ({ id: "sample-" + i, tooth, type, status, surfaces, note: "", createdAt: "2026-12-01T12:00:00Z" }));
  state.periodontal["3-MB"] = { depth: 3, bleeding: "no" };
  state.periodontal["3-B"] = { depth: 2, bleeding: "no" };
  state.periodontal["3-DB"] = { depth: 3, bleeding: "yes" };
  return state;
}
export function setPeriodontal(state, tooth, site, update) {
  if (!TEETH[tooth] || !SITES.includes(site)) throw Error("Invalid site");
  const key = tooth + "-" + site;
  const prior = state.periodontal[key] || { depth: null, bleeding: null };
  const value = { ...prior, ...update };
  if (value.depth !== null && (!Number.isInteger(value.depth) || value.depth < 0 || value.depth > 20)) throw Error("Enter a whole number from 0 to 20, or leave it blank.");
  if (![null, "yes", "no"].includes(value.bleeding)) throw Error("Invalid bleeding value");
  if (value.depth === null && value.bleeding === null) delete state.periodontal[key];
  else state.periodontal[key] = value;
}
