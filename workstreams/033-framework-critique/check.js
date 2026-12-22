"use strict";
// Two hypothetical accounting examples + a published finite-table count; no data downloads.
const assert = (ok, why) => { if (!ok) throw Error(why); };
const pct = (n, d) => (100*n/d).toFixed(2);
const ug = { local:296, international:2, missing:269, all:567 }; // CoST Uganda, Table 11
assert(ug.local+ug.international+ug.missing === ug.all, "published counts must balance");
assert(pct(ug.local,ug.local+ug.international) === "99.33", "conditional classified share");
assert(pct(ug.local,ug.all) === "52.20", "all missing international");
assert(pct(ug.local+ug.missing,ug.all) === "99.65", "all missing local");
const trace = (localInvoice,componentsImported) => {
  const foreignDirect=100-localInvoice, domesticVA=localInvoice-componentsImported;
  assert(componentsImported>=0 && domesticVA>=0, "synthetic nonnegative allocation");
  assert(domesticVA+foreignDirect+componentsImported===100,"purchase not reconciled");
  return {localInvoice,domesticVA};
};
const A=trace(80,60), B=trace(45,10), A2=trace(80,0), B2=trace(45,0);
assert(A.localInvoice>B.localInvoice && A.domesticVA===20 && B.domesticVA===35,"ranking reversal");
assert(A.localInvoice===A2.localInvoice && B.localInvoice===B2.localInvoice && A2.domesticVA>B2.domesticVA,"observational equivalence");
const cashGain = forgone => 10-2-forgone;
assert(cashGain(0)===8 && cashGain(9)===-1,"same paycheck, opposite gains");
console.log("PASS: CoST classified 99.33%, all-record bounds 52.20–99.65%; synthetic domestic VA 20<35 or 80>45 on identical invoices; worker +8 or −1 on identical pay.");
