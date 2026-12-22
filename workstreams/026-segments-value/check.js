// Local, dependency-free: node workstreams/026-segments-value/check.js
function validate(dict, fixture) {
  const fail = msg => {throw Error(msg);};
  const check = (cond,msg) => {if(!cond) fail(msg);};
  const codes = dict.stages.map(s=>s.code);
  check(codes.join(',') === 'DES,EQU,CON,OPR,MNT','five unique production stages');
  check(dict.stages.every(s=>['code','label','definition','include','exclude','monetary','physical','evidence'].every(k=>typeof s[k]==='string' && s[k].trim())), 'incomplete dictionary');
  check(fixture.synthetic === true,'fixture must be synthetic');
  const r=fixture.rows, ids=new Set(r.map(x=>x.id));
  check(r.length===ids.size,'duplicate record');
  for (const x of r) {
    check(Object.hasOwn(dict.basis,x.basis) && Object.hasOwn(dict.allocation_status,x.allocation),'basis or allocation not in dictionary');
    check(x.reason && x.locator && x.date && (!x.parent || ids.has(x.parent)), 'missing provenance or parent');
    check(x.candidates.every(z=>codes.includes(z)) && new Set(x.candidates).size===x.candidates.length,'invalid candidate stage');
    check(x.allocation==='single' ? codes.includes(x.stage) && !x.candidates.length : x.stage===null,'unsupported single stage');
    check(x.allocation!=='mixed_unallocated'||x.candidates.length>1,'bundle has no distinct candidate stages');
    check(x.basis.startsWith('physical_') ? Number.isFinite(x.quantity) && !!x.unit && x.amount===null : Number.isFinite(x.amount) && x.quantity===null && x.unit===null, 'money/physical measure conflated');
  }
  const sum=(a)=>a.reduce((v,x)=>v+x.amount,0);
  const signed=r.filter(x=>x.basis==='signed_price' && x.role==='line');
  const parent=r.filter(x=>x.role==='parent_control');
  check(parent.length===1 && signed.every(x=>x.parent===parent[0].id) && sum(signed)===parent[0].amount,'signed lines do not reconcile');
  const paid=r.filter(x=>x.basis==='paid');
  const exp=fixture.expected, facts={signed_total:sum(signed),signed_single_stage:sum(signed.filter(x=>x.allocation==='single')),signed_mixed:sum(signed.filter(x=>x.allocation==='mixed_unallocated')),paid_total:sum(paid),paid_single_stage:sum(paid.filter(x=>x.allocation==='single')),paid_unallocated:sum(paid.filter(x=>x.allocation==='mixed_unallocated'))};
  for (const k of Object.keys(facts)) check(exp[k]===facts[k],k+' mismatch');
  for (const [stage,k] of [['DES','paid_design'],['CON','paid_construction']]) check(!paid.some(x=>x.stage===stage) && exp[k]===null,k+' unresolved, not zero');
  return {stages:codes.length,synthetic_observations:r.length,verified_controls:Object.keys(facts).length};
}

if (typeof module !== 'undefined' && require.main === module) {
  const path=require('node:path'), fs=require('node:fs');
  const read=name=>JSON.parse(fs.readFileSync(path.join(__dirname,name),'utf8'));
  console.log(validate(read('stages.json'),read('example.json')));
}
