import test from "node:test";
import assert from "node:assert/strict";
import { TOP, BOTTOM, TEETH, validateFinding, nextTooth, emptyState, setPeriodontal, demoState } from "../static/model.mjs";
import { anatomySVG, surfaceRegions, surfaceSVG } from "../static/chart.mjs";
test("Universal chart is 32 unique teeth ordered from patient perspective",()=>{
  assert.deepEqual(TOP,Array.from({length:16},(_,i)=>i+1));
  assert.deepEqual(BOTTOM,Array.from({length:16},(_,i)=>32-i));
  assert.equal(new Set([...TOP,...BOTTOM]).size,32);
  assert.equal(new Set(Object.values(TEETH).map(t=>t.id)).size,32);
  assert.equal(TEETH[1].name,"Maxillary right third molar");
  assert.equal(TEETH[16].name,"Maxillary left third molar");
  assert.equal(TEETH[17].name,"Mandibular left third molar");
  assert.equal(TEETH[32].name,"Mandibular right third molar");
});
test("clinical surface and status entry validation",()=>{
  const base={tooth:19,type:"filling",status:"planned",surfaces:["O","B"]};
  assert.equal(validateFinding(base),null);
  assert.ok(validateFinding({...base,surfaces:[]}));
  assert.ok(validateFinding({...base,tooth:8}));
  assert.ok(validateFinding({...base,surfaces:["O","O"]}));
  assert.ok(validateFinding({...base,status:"finding"}));
  assert.equal(validateFinding({...base,type:"crown",surfaces:[]}),null);
  assert.ok(validateFinding({...base,type:"crown"}));
  for(const e of demoState().entries)assert.equal(validateFinding(e),null);
});
test("surface map faces midline; graphic generators cover all teeth",()=>{
  for(const n of [...TOP,...BOTTOM]){
    assert.equal(surfaceRegions(n).length,5);
    assert.deepEqual(new Set(surfaceRegions(n).map(r=>r.s)),new Set(TEETH[n].surfaces));
    const mesial=surfaceRegions(n).find(r=>r.s==="M");
    assert.equal(mesial.x, TEETH[n].right?85:15);
    assert.ok(anatomySVG(n).includes("<svg"));
  }
  assert.ok(surfaceSVG(19,demoState().entries.filter(e=>e.tooth===19)).includes("<circle"));
  assert.equal(nextTooth(19,"ArrowUp"),14);
  assert.equal(nextTooth(19,"ArrowLeft"),20);
});
test("periodontal blank remains distinct from zero and no bleeding",()=>{
  const s=emptyState();
  setPeriodontal(s,3,"MB",{depth:0});
  assert.deepEqual(s.periodontal["3-MB"],{depth:0,bleeding:null});
  setPeriodontal(s,3,"MB",{bleeding:"no"});
  assert.equal(s.periodontal["3-MB"].bleeding,"no");
  setPeriodontal(s,3,"MB",{depth:null,bleeding:null});
  assert.equal(s.periodontal["3-MB"],undefined);
  assert.throws(()=>setPeriodontal(s,3,"MB",{depth:-1}));
});
