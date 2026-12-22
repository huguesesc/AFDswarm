"""AFDswarm 054: rebuild only from private, pinned WB response files; Python 3.9+ standard library."""
from pathlib import Path
from collections import defaultdict, Counter
from decimal import Decimal, InvalidOperation
import argparse, csv, datetime as dt, hashlib, json, re, subprocess, tempfile
from urllib.parse import urlencode

HERE=Path(__file__).resolve().parent
BASE="https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice"
PROJECTS={"P120014":("KE","energy"),"P145559":("KE","water"),"P156186":("SN","transport")}
# Manually inspected names with unambiguous organizational form or a named grouping of firms.
# Whitelist is deliberately conservative; a masked name is unknown, not necessarily a natural person.
CORPS=set("534407 136503 527577 323076 425568 472651 392929 392965 338027 726383 387827 337154 488986 448095 505145 474616 449370 634874 643691 875618 741697 360045 1001741 672344 672692 741582 515253 368959 474617".split())
H={"P120014":"7bcd1e469035646db8e08f9f25b0f1e79e729b9ac7f9c958497f5152e484282c","P145559":"963858f78e2a7e32022976275e1a1293543e28b641f94b524a3e7443a558d07b","P156186":"dcc2bae29eb3dcb0584eb30131026665816c958994aed1cc2dc8d94d83083866","P000000":"9c941a105f9d3a90fd44e079c1a430257ed4dd14bdc95d73646599e6d3c9f1c1"}
AF="project_id borrower_country_code project_sector wb_contract_number borrower_ref procurement_category procurement_method contract_signing_date source_member_count award_amount_usd nonpositive".split()
MF="project_id wb_contract_number member_ordinal supplier_id supplier_name identity_status supplier_country_code supplier_amount_usd nonpositive".split()
def url(p): return BASE+"?"+urlencode({"datasetId":"DS00005","resourceId":"RS00005","filter":"project_id='"+p+"'","top":1000,"type":"json"})
def pull(raw):
    raw.mkdir(parents=True,exist_ok=True)
    for p in H:
        data=subprocess.check_output(["curl","-fsSL","--max-time","60","--retry","2",url(p)])
        if hashlib.sha256(data).hexdigest()!=H[p]: raise ValueError(p+" changed; do not overwrite a snapshot with refreshed data")
        (raw/(p+".json")).write_bytes(data)
def load(raw,p):
    b=(raw/(p+".json")).read_bytes()
    if hashlib.sha256(b).hexdigest()!=H[p]: raise ValueError(p+" not pinned vintage; retrieve a documented vintage rather than overwriting")
    return json.loads(b,parse_float=Decimal)
def sign(d):
    try:return dt.datetime.strptime(d or "","%d-%b-%Y").date()
    except ValueError:return None
def amt(v):
    try:
        d=Decimal(str(v))
        return d if d.is_finite() else None
    except InvalidOperation:return None
def one(p,obj):
    rs=obj["data"]
    if not (0<=len(rs)==obj["count"]<=1000 and all(r["project_id"]==p and r["borrower_country_code"]==PROJECTS[p][0] for r in rs)): raise ValueError("incorrect filter/cap/country")
    c=Counter({"source_rows":len(rs)})
    groups=defaultdict(list); seen=set()
    for r in rs:
        fp=json.dumps(r,sort_keys=True,default=str)
        if fp in seen:c["duplicate_full_rows"]+=1;continue
        seen.add(fp)
        if not r.get("wb_contract_number"):
            c["missing_contract_key_rows"]+=1;continue
        groups[str(r["wb_contract_number"])].append(r)
    aa=[];mm=[]
    for n,rr in sorted(groups.items()):
        dates={sign(r["contract_signing_date"]) for r in rr}
        if None in dates or len(dates)!=1:
            c["quarantine_missing_or_conflicting_date_rows"]+=len(rr);continue
        d=next(iter(dates))
        if not 2020<=d.year<=2023:c["outside_window_rows"]+=len(rr);continue
        ids=[str(r["supplier_id"] or "") for r in rr]; amounts=[amt(r["supplier_contract_amount_usd"]) for r in rr]
        if not all(ids) or len(set(ids))!=len(rr) or None in amounts:
            c["quarantine_member_key_or_amount_rows"]+=len(rr);continue
        shared=[{r.get(f,"") for r in rr} for f in ("borrower_contract_reference_number","procurement_category","procurement_method")]
        if any(len(s)!=1 for s in shared):c["quarantine_inconsistent_attributes_rows"]+=len(rr);continue
        ref,cat,method=[next(iter(s)) or "" for s in shared]
        # Only preserve reviewed project/procurement reference patterns; retain source punctuation.
        if not re.fullmatch(r"(?:KE-(?:MOE|KPLC|REA|MOWI)-|SN-(?:CETUD|AGEROUTE)-|MOWSI/KWSCRP-)[0-9A-Z_./: -]+",ref,re.I):ref=""
        total=sum(amounts)
        c["retained_supplier_rows"]+=len(rr); c["retained_contracts"]+=1;c["contracts_multiple_rows"]+=int(len(rr)>1)
        aa.append([p,PROJECTS[p][0],PROJECTS[p][1],n,ref,cat,method,d.isoformat(),len(rr),str(total),int(total<=0)])
        for idx,r in enumerate(sorted(rr,key=lambda x:str(x["supplier_id"])),1):
            sid=str(r["supplier_id"]); v=amt(r["supplier_contract_amount_usd"]); show=sid in CORPS and "individual" not in method.lower()
            c["named_organization_rows"]+=int(show); c["missing_supplier_country_rows"]+=int(not r.get("supplier_country_code"))
            mm.append([p,n,idx,sid if show else "",r["supplier"] if show else "","organization_label" if show else "withheld_unconfirmed",r.get("supplier_country_code") or "",str(v),int(v<=0)])
    return aa,mm,c
def csvwrite(p,header,rows):
    with p.open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f,lineterminator="\n");w.writerow(header);w.writerows(rows)
def build(raw,out):
    if load(raw,"P000000")!={"count":0,"data":[]}:raise ValueError("negative control returned rows")
    a=[];m=[]; report={}
    for p in PROJECTS:
        obj=load(raw,p);aa,mm,c=one(p,obj);a+=aa;m+=mm
        report[p]={"flow":dict(sorted(c.items())),"award_total_usd":str(sum((Decimal(r[9]) for r in aa),Decimal(0))),"source_as_of":sorted({r["as_of_date"] for r in obj["data"]})}
    out.mkdir(parents=True,exist_ok=True);csvwrite(out/"awards.csv",AF,a);csvwrite(out/"members.csv",MF,m)
    (out/"flow.json").write_text(json.dumps({"retrieved_utc_date":"2026-12-22","negative_control_rows":0,"sources":{p:{"url":url(p),"sha256":h} for p,h in H.items()},"projects":report},indent=2,sort_keys=True)+"\n")
def check(out):
    F=lambda n:list(csv.DictReader((out/n).open(encoding="utf-8",newline="")))
    a=F("awards.csv");m=F("members.csv");flow=json.loads((out/"flow.json").read_text())["projects"]
    ga={(r["project_id"],r["wb_contract_number"]):r for r in a}; gm=defaultdict(list)
    assert len(ga)==len(a)
    for r in m:
        k=(r["project_id"],r["wb_contract_number"]); assert k in ga;gm[k].append(r)
        assert (r["supplier_id"] in CORPS and bool(r["supplier_name"])) if r["identity_status"]=="organization_label" else (r["identity_status"]=="withheld_unconfirmed" and not r["supplier_name"] and not r["supplier_id"])
    assert set(gm)==set(ga)
    for k,r in ga.items():
        members=gm[k];n=int(r["source_member_count"]);assert len(members)==n and sorted(int(t["member_ordinal"]) for t in members)==list(range(1,n+1))
        assert sum(Decimal(t["supplier_amount_usd"]) for t in members)==Decimal(r["award_amount_usd"])
        assert r["borrower_country_code"]==PROJECTS[k[0]][0] and 2020<=dt.date.fromisoformat(r["contract_signing_date"]).year<=2023
    for p,o in flow.items():
        f=Counter(o["flow"]);rows=[r for r in a if r["project_id"]==p]; mem=[r for r in m if r["project_id"]==p];assert len(rows)==f["retained_contracts"] and len(mem)==f["retained_supplier_rows"]
        assert f["source_rows"]==sum(f[k] for k in ("duplicate_full_rows","missing_contract_key_rows","quarantine_missing_or_conflicting_date_rows","outside_window_rows","quarantine_member_key_or_amount_rows","quarantine_inconsistent_attributes_rows","retained_supplier_rows"))
        assert sum(Decimal(r["award_amount_usd"]) for r in rows)==Decimal(o["award_total_usd"])
        assert f["contracts_multiple_rows"]==sum(int(r["source_member_count"])>1 for r in rows)
        assert f["named_organization_rows"]==sum(r["identity_status"]=="organization_label" for r in mem)
    print("PASS:",len(a),"contract keys;",len(m),"allocated member rows; flows, amounts, uniqueness and privacy controls agree.")
if __name__=="__main__":
    import sys
    cli=argparse.ArgumentParser();cli.add_argument("--raw",type=Path);cli.add_argument("--download",action="store_true");cli.add_argument("--out",type=Path,default=HERE);args=cli.parse_args()
    if args.download:
        if not args.raw:cli.error("--download requires --raw PRIVATE_DIR")
        pull(args.raw)
    if args.raw:build(args.raw,args.out)
    check(args.out)
