// Original, simplified tooth artwork. Clinical anatomy and surface orientation need review.
// Coordinate system: 48 × 86. Root tips point up; lower teeth are reflected vertically.
import { TEETH, STATUSES, CATALOG, surfaceEntries } from "./model.mjs";

const CROWNS = {
  molar: "M5 48 Q7 40 15 42 Q20 38 25 43 Q31 39 36 43 Q44 43 44 54 L42 68 Q41 76 33 77 Q27 80 24 76 Q17 79 12 76 Q5 74 5 65 Z",
  premolar: "M9 48 Q11 43 18 43 Q23 39 28 42 Q37 42 39 49 L39 66 Q38 75 29 77 Q23 79 18 77 Q9 74 9 65 Z",
  canine: "M11 48 Q13 43 24 43 Q35 43 37 48 L36 62 Q33 68 24 79 Q15 68 12 62 Z",
  lateral: "M13 47 Q15 43 24 43 Q33 43 35 47 L34 69 Q33 76 25 76 Q16 76 14 71 Z",
  central: "M9 47 Q13 42 24 42 Q35 42 39 47 L39 70 Q38 75 34 77 L14 77 Q9 75 9 69 Z"
};
function roots(t) {
  if (t.kind === "molar" && t.upper) return [
    "M11 47 C9 32 7 17 10 7 Q13 3 16 12 Q21 29 21 44 Z",
    "M20 45 Q19 25 24 5 Q27 1 29 10 Q31 26 29 45 Z",
    "M29 47 Q33 25 37 10 Q41 4 42 13 Q43 29 38 48 Z"
  ];
  if (t.kind === "molar") return [
    "M10 48 Q7 30 9 9 Q12 3 15 11 Q22 29 24 45 Z",
    "M26 45 Q29 27 34 8 Q37 3 40 11 Q42 29 38 48 Z"
  ];
  if (t.kind === "premolar" && t.upper && t.pos === 4) return [
    "M15 48 Q13 27 15 9 Q17 3 20 10 Q25 29 25 45 Z",
    "M25 45 Q25 25 29 9 Q32 4 34 14 Q36 34 33 49 Z"
  ];
  const wide = t.kind === "central" ? 12 : 15;
  return [`M${wide} 48 Q${wide + 1} 27 21 9 Q24 1 27 9 Q${47 - wide} 26 ${48 - wide} 48 Z`];
}
export function anatomySVG(number, entries = []) {
  const t = TEETH[number];
  const outline = CROWNS[t.kind];
  const missing = entries.some(e => e.type === "missing");
  const implant = entries.find(e => e.type === "implant");
  const rc = entries.filter(e => e.type === "rootcanal");
  const crown = entries.filter(e => e.type === "crown");
  const status = implant ? STATUSES[implant.status].color : "#c4ab81";
  const flip = t.upper ? "" : 'transform="translate(0 82) scale(1 -1)"';
  const rootMarkup = implant
    ? `<path d="M18 44 L18 13 Q24 5 30 13 L30 44 Z" fill="#d7e1e2" stroke="${status}" stroke-width="1.5"/><path d="M17 16 H31 M17 22 H31 M17 28 H31 M17 34 H31 M17 40 H31" stroke="${status}" stroke-width="1.6"/>`
    : roots(t).map(d => `<path d="${d}" fill="#e5d5b7" stroke="#a08a6b" stroke-width="1.15" stroke-linejoin="round"/>`).join("");
  const fissure = t.posterior ? '<path d="M14 54 Q20 58 24 53 Q28 58 35 54 M24 53 L24 68" stroke="#c9b996" stroke-width="1.1" fill="none"/>' : '<path d="M17 54 Q24 51 31 54" stroke="#ded1b5" stroke-width="1.1" fill="none"/>';
  const lines = rc.map((e,i) => `<path d="M${24+i*2} 47 Q23 31 24 12" stroke="${STATUSES[e.status].color}" stroke-width="2" fill="none"/>`).join("");
  const crownStroke = crown.map((e,i) => `<path d="${outline}" fill="none" stroke="${STATUSES[e.status].color}" stroke-width="${3.6-i*.6}" ${e.status==="planned"?'stroke-dasharray="4 2"':""}/>`).join("");
  return `<svg viewBox="0 0 48 82" role="presentation" aria-hidden="true" class="tooth-anatomy"><g ${flip} opacity="${missing ? ".3" : "1"}">${rootMarkup}<path d="${outline}" fill="#fffaf0" stroke="#a99a7f" stroke-width="1.15" stroke-linejoin="round"/>${fissure}${lines}${crownStroke}</g>${missing ? '<path d="M7 17 L41 67 M41 17 L7 67" stroke="#b76d11" stroke-width="3" stroke-linecap="round"/>' : ""}</svg>`;
}

// A separate schematic is a surface-selection aid, not an anatomical drawing.
// Mesial faces the midline; facial/buccal faces the outer edge of each arch.
export function surfaceRegions(n) {
  const t = TEETH[n];
  const facial = t.posterior ? "B" : "F";
  const center = t.posterior ? "O" : "I";
  const left = t.right ? "D" : "M", right = t.right ? "M" : "D";
  const up = t.upper ? facial : "L", down = t.upper ? "L" : facial;
  return [
    { s: up, points: "5,5 95,5 70,30 30,30", x: 50, y: 16 },
    { s: left, points: "5,5 30,30 30,70 5,95", x: 15, y: 50 },
    { s: center, points: "30,30 70,30 70,70 30,70", x: 50, y: 50 },
    { s: right, points: "95,5 95,95 70,70 70,30", x: 85, y: 50 },
    { s: down, points: "5,95 30,70 70,70 95,95", x: 50, y: 85 }
  ];
}
export function surfaceSVG(n, entries = [], selected = [], large = false) {
  return `<svg viewBox="0 0 100 100" class="surface-diagram ${large?'large':''}" aria-hidden="true">${surfaceRegions(n).map(r=>{
    const es = surfaceEntries(entries, r.s);
    const statuses = [...new Set(es.map(e=>e.status))];
    const color = statuses.length===1 ? STATUSES[statuses[0]].color : "#fffaf0";
    const dots = statuses.length>1 ? statuses.map((s,i)=>`<circle cx="${r.x+(i-(statuses.length-1)/2)*5.5}" cy="${r.y+7}" r="2.6" fill="${STATUSES[s].color}"/>`).join("") : "";
    return `<g data-surface="${r.s}"><polygon points="${r.points}" fill="${color}" fill-opacity="${statuses.length===1 ? ".76" : "1"}" stroke="${selected.includes(r.s)?"#104b60":"#99a2a9"}" stroke-width="${selected.includes(r.s)?4:1.7}"/>${large ? `<text x="${r.x}" y="${r.y+3}" text-anchor="middle" fill="${statuses.length===1?"#fff":"#45515b"}" font-size="10.4" font-weight="700">${r.s}</text>` : ""}${dots}</g>`;
  }).join("")}</svg>`;
}
