#!/usr/bin/env python3
"""Regenerate the registered supplier-country tables from the repository root. Standard library."""
import csv, hashlib, io, json, sys
from collections import defaultdict, Counter
from decimal import Decimal as D
from pathlib import Path

INPUT_GIT_BLOBS = {
  "workstreams/054-africa-awards-pilot/awards.csv": "2d0b801ee8ffa7230c1342408ed999b777db5741",
  "workstreams/054-africa-awards-pilot/members.csv": "d96bbf7020099e1311a1e509f517b1369d7fad80",
  "workstreams/055-latam-awards-pilot/awards.csv": "2f30463ce049cac79c346846b3ce255ae93018b6",
  "workstreams/055-latam-awards-pilot/members.csv": "e801aacee2a0eed62be7c38a557dd2a719b331c5",
  "workstreams/057-affiliation-evidence/evidence.tsv": "9737821ef9d3863c709ad354cd108666c31d7e14"
}
PROJECTS = {"Africa": {"P120014":"KE","P145559":"KE","P156186":"SN"},
            "Latin America": {"P132515":"PE","P151439":"EC","P165300":"CO"}}
def check(ok, why):
    if not ok: raise ValueError(why)
def cents(v):
    c=D(v)*100
    check(c>=0 and c==c.to_integral_value(), "negative or fractional-cent amount")
    return int(c)
def prop(n,d):
    return None if d==0 else str((D(100)*n/d).quantize(D("0.0001")))
def bounds(cc, countries):
    if not countries or any(not c for c in countries): return "unknown"
    if all(c==cc for c in countries): return "all_dom"
    if all(c!=cc for c in countries): return "all_for"
    return "mixed"
def agg(aw, mem):
    keys={}; members=defaultdict(dict)
    for m in mem:
        k=m["project_id"],m["wb_contract_number"]; o=int(m["member_ordinal"])
        check(o not in members[k],"duplicate member key")
        members[k][o]=m
    counts=Counter(); val=Counter(); reg=Counter()
    for a in aw:
        k=a["project_id"],a["wb_contract_number"]; check(k not in keys,"duplicate award")
        v=cents(a["award_amount_usd"]); cc=a["borrower_country_code"]; mm=members[k]
        check(cc and mm and sorted(mm)==list(range(1,1+int(a.get("members",a.get("source_member_count"))))),"member count/ordinal mismatch")
        check(v==sum(cents(m["supplier_amount_usd"]) for m in mm.values()),"award/member value mismatch")
        g=bounds(cc,[m["supplier_country_code"] for m in mm.values()])
        counts[g]+=1;val[g]+=v;keys[k]=v
        for m in mm.values():
            c=m["supplier_country_code"]
            reg["missing" if not c else "dom" if c==cc else "for"]+=cents(m["supplier_amount_usd"])
    check(set(keys)==set(members),"orphan members")
    t=sum(keys.values()); check(sum(reg.values())==t,"register decomposition")
    def pair(x,y):return [prop(x,t),prop(y,t)]
    assert val["all_dom"]<=reg["dom"]<=t-val["all_for"]
    return dict(n_awards=len(aw),n_members=len(mem),award_cents=t,
                row_cents={k:reg[k] for k in ("dom","for","missing")},
                row_pct={k:prop(reg[k],t) for k in ("dom","for","missing")},
                award_counts={k:counts[k] for k in ("all_dom","all_for","mixed","unknown")},
                award_cents_by_class={k:val[k] for k in ("all_dom","all_for","mixed","unknown")},
                domestic_member_bounds_pct=pair(val["all_dom"],t-val["all_for"]),
                foreign_member_bounds_pct=pair(val["all_for"],t-val["all_dom"]),
                ultimate_owner_domestic_bounds_pct=pair(0,t))
def build(inputs):
    data={}
    for p,blob in INPUT_GIT_BLOBS.items():
        raw=inputs[p]
        check(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\x00"+raw).hexdigest()==blob,"input drift: "+p)
        data[p]=list(csv.DictReader(io.StringIO(raw.decode()),delimiter="\t" if p.endswith("tsv") else ","))
    output={}; indexed={}
    for region, ids in PROJECTS.items():
        base="workstreams/"+("054-africa-awards-pilot" if region=="Africa" else "055-latam-awards-pilot")+"/"
        aw,mem=data[base+"awards.csv"],data[base+"members.csv"]
        check(all(ids.get(a["project_id"])==a["borrower_country_code"] for a in aw),"wrong project/country")
        output[region]={k:agg([a for a in aw if a["project_id"]==k],
                               [m for m in mem if m["project_id"]==k]) for k in ids}
        output[region]["ALL"]=agg(aw,mem)
        for m in mem:
            k=m["project_id"],m["wb_contract_number"],m["member_ordinal"]
            check(k not in indexed,"cross-sample collision");indexed[k]=m
    e=data["workstreams/057-affiliation-evidence/evidence.tsv"]; covered=set();awards=set()
    for row in e:
        k=row["project_id"],row["wb_contract_number"],row["member_ordinal"]
        check(k in indexed and k not in covered and indexed[k]["supplier_country_code"]==row["registered_country"]
              and cents(indexed[k]["supplier_amount_usd"])==cents(row["source_allocation_usd"]),"evidence linkage mismatch")
        check(row["verified_ultimate_ownership_at_signature"]=="unknown","revise ownership bound evidence")
        covered.add(k);awards.add(k[:2])
    output["documentary_review"]={"members_checked":len(covered),"awards_checked":len(awards),"ultimate_owner_unknown":len(covered),
                                  "adjudications":dict(sorted(Counter(r["adjudication"] for r in e).items()))}
    return output
def test():
    def a(id,v,n=1):return dict(project_id="p",wb_contract_number=id,borrower_country_code="KE",members=n,award_amount_usd=v)
    def m(id,o,c,v):return dict(project_id="p",wb_contract_number=id,member_ordinal=o,supplier_country_code=c,supplier_amount_usd=v)
    for c,g in [(["KE"],"all_dom"),(["FR"],"all_for"),(["KE","FR"],"mixed"),(["KE",""],"unknown")]:
        check(bounds("KE",c)==g,"class test")
    x=agg([a("1","100",2),a("2","50")],[m("1",1,"KE","60"),m("1",2,"FR","40"),m("2",1,"","50")])
    check(x["row_cents"]=={"dom":6000,"for":4000,"missing":5000} and x["domestic_member_bounds_pct"]==["0.0000","100.0000"],"mixed/unknown")
    check(agg([],[])["domestic_member_bounds_pct"]==[None,None],"no denominator")
    for aw,mm in [([a("1","10")],[m("1",1,"KE","9")]),([a("1","10")]*2,[m("1",1,"KE","10")]),([],[m("1",1,"KE","1")])]:
        try:agg(aw,mm)
        except ValueError:pass
        else:raise AssertionError("bad input accepted")
if __name__=="__main__":
    test()
    print(json.dumps(build({p:Path(p).read_bytes() for p in INPUT_GIT_BLOBS}),indent=2,sort_keys=True))
