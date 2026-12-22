"""Audit frozen WS054/055 joint-venture allocations. Python 3, standard library only."""
import csv, hashlib, io, json, sys
from pathlib import Path
from decimal import Decimal as D
from collections import Counter, defaultdict

PILOTS = {"054":"054-africa-awards-pilot","055":"055-latam-awards-pilot"}
PINS = {
    "054": ["2d0b801ee8ffa7230c1342408ed999b777db5741","d96bbf7020099e1311a1e509f517b1369d7fad80"],
    "055": ["2f30463ce049cac79c346846b3ce255ae93018b6","e801aacee2a0eed62be7c38a557dd2a719b331c5"]}
def read(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))
def check(ok,msg):
    if not ok: raise ValueError(msg)
def money(value):
    x=D(value)
    check(x.is_finite() and x>=0 and x==x.quantize(D(".01")), "invalid currency amount")
    return x
def key(r):
    k=(r["project_id"],r["wb_contract_number"]); check(all(k),"empty key"); return k
def fmt(x):
    return format(x,".2f")
def audit(award_rows,member_rows):
    awards={key(a):a for a in award_rows}
    check(len(awards)==len(award_rows),"duplicate award")
    groups=defaultdict(list)
    for m in member_rows: groups[key(m)].append(m)
    check(set(groups)==set(awards),"unmatched key")
    multi=[]; total=D(0); repeated=D(0); mvalue=D(0); unknown_id=0
    dup_ids=0; multi_unknown=0
    for k in sorted(awards,key=lambda k:(k[0],int(k[1]))):
        a=awards[k]; mm=groups[k]; n=len(mm)
        check(n==int(a.get("members") or a["source_member_count"]), "row count")
        check(sorted(int(x["member_ordinal"]) for x in mm)==list(range(1,n+1)),"duplicate or missing ordinal")
        ids=[x["supplier_id"] for x in mm if x["supplier_id"]]
        dup_ids+=len(ids)-len(set(ids)); unknown_id+=n-len(ids)
        amounts=[money(x["supplier_amount_usd"]) for x in mm]; val=money(a["award_amount_usd"])
        check(val==sum(amounts), "member allocations do not reconcile")
        total+=val
        if n>1:
            repeated+=(n-1)*val; mvalue+=val; multi_unknown+=n-len(ids)
            gap=max(amounts)-min(amounts)
            multi.append(dict(project=k[0],contract=k[1],rows=n,award_usd=fmt(val),
               reported_min_usd=fmt(min(amounts)),reported_max_usd=fmt(max(amounts)),spread_usd=fmt(gap),
               equality="exact" if gap==0 else "one_cent" if gap<=D(".01") else "unequal",
               countries=dict(sorted(Counter(m["supplier_country_code"] or "unknown" for m in mm).items())),
               ids_withheld=n-len(ids)))
    return dict(awards=len(awards),rows=len(member_rows),multi_awards=len(multi),multi_members=sum(e["rows"] for e in multi),
        value_usd=fmt(total),multi_value_usd=fmt(mvalue),multi_value_pct=fmt(100*mvalue/total) if total else None,
        naive_total_usd=fmt(total+repeated),naive_overcount_usd=fmt(repeated),
        repeated_nonblank_ids_within_award=dup_ids,unknown_member_ids=unknown_id,unknown_multi_member_ids=multi_unknown,groups=multi)
def run(inputs):
    out={}
    for region,files in inputs.items():
        hashes=[]
        for x,pin in zip(files,PINS[region]):
            blob=hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
            check(blob==pin,"pinned upstream Git blob changed")
            hashes.append(hashlib.sha256(x).hexdigest())
        out[region]={"input_sha256_awards_members":hashes,**audit(*map(read,files))}
    return out
if __name__=="__main__":
    root=Path(__file__).resolve().parent.parent
    inputs={k:[(root/v/n).read_bytes() for n in ("awards.csv","members.csv")] for k,v in PILOTS.items()}
    result=run(inputs)
    if "--check" in sys.argv:
        check(result==json.loads(Path(__file__).with_name("results.json").read_text()),"snapshot differs")
        print("PASS: both frozen pilots, all keys, amounts and stored results")
    else: print(json.dumps(result,indent=2))
