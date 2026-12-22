"""WB DS00005/RS00005; Python standard library. python replay.py [--source wb.json] [--comparison prior.csv]."""
import argparse, csv, datetime as dt, hashlib, json, sys, urllib.request
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
HERE=Path(__file__).resolve().parent
URL="https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice?datasetId=DS00005&resourceId=RS00005&filter=project_id%3D%27P176459%27&top=1000&type=json"
MAP={
 "JIANGSU GEOLOGY AND ENGINEERING CO, LTD":"CN_group_sugec",
 "CRBC-CHINA ROAD AND BRIDGE CORPORATION":"CN_group_crbc",
 "ZHONGMEI ENGINEERING GROUP LDA":"CN_group_zhongmei_via_zambia",
 "Zhongmei Engineering Group Ltd.":"CN_row_zhongmei",
 "CHINA STATE CONSTRUCTION ENGINEERING CORPORATION MOZAMBIQUE LIMITED":"CN_group_cscec_later_evidence",
 "CONSTRUCOES JJR & FILHOS MOZAMBIQUE":"PT_group_jjr"
}
def extract(payload):
 raw=payload["data"]
 assert payload["count"]==len(raw) and all(r["project_id"]=="P176459" and r["borrower_country_code"]=="MZ" for r in raw)
 rows=[]
 for r in raw:
  if r["procurement_category"]!="Works":continue
  pre="47A003041/" in r["borrower_contract_reference_number"]; emer=r["contract_description"].lower().startswith("emergency works"); assert pre==emer
  date=dt.datetime.strptime(r["contract_signing_date"],"%d-%b-%Y").date().isoformat()
  if not (pre and "2023-01-01"<=date<="2024-12-31"):continue
  val=D(str(r["supplier_contract_amount_usd"])); assert val>0 and val.as_tuple().exponent>=-2
  rows.append(dict(wb_id=r["wb_contract_number"],borrower_ref=r["borrower_contract_reference_number"],signed=date,supplier_id=r["supplier_id"],supplier=r["supplier"],wb_country=r["supplier_country_code"] or "unknown",allocated_usd=format(val,".2f"),affiliation_screen=MAP.get(r["supplier"],"unverified")))
 return sorted(rows,key=lambda r:(r["wb_id"],r["supplier_id"]))
def summarize(rows):
 groups=defaultdict(list); money=defaultdict(lambda:D("0")); country=defaultdict(lambda:D("0"))
 keys=[(r["wb_id"],r["supplier_id"]) for r in rows];assert len(keys)==len(set(keys)),"unresolved supplier duplicates; do not silently sum"
 for r in rows:
  groups[r["wb_id"]].append(r);v=D(r["allocated_usd"]);money[r["affiliation_screen"]]+=v;country[r["wb_country"]]+=v
 for g in groups.values():assert len({(r["signed"],r["borrower_ref"]) for r in g})==1
 assert all(r["supplier_id"] and r["wb_id"] for r in rows)
 return groups,money,country
def compare(groups,path):
 with open(path,encoding="utf-8-sig",newline="") as f:old=list(csv.DictReader(f))
 assert len(old)==len(groups)==len({r["wb_contract_number"] for r in old})
 for a in old:
  g=groups[a["wb_contract_number"]]
  assert a["contract_signing_date"]==g[0]["signed"] and a["borrower_contract_reference_number"]==g[0]["borrower_ref"] and int(a["supplier_row_count"])==len(g)
  assert D(a["contract_amount_usd"])==sum(D(r["allocated_usd"]) for r in g)
def main():
 p=argparse.ArgumentParser();p.add_argument("--source");p.add_argument("--live",action="store_true");p.add_argument("--comparison");a=p.parse_args()
 with open(HERE/"allocated_rows.csv",encoding="utf-8",newline="") as f: rows=list(csv.DictReader(f))
 if a.source or a.live:
  b=Path(a.source).read_bytes() if a.source else urllib.request.urlopen(URL,timeout=50).read()
  assert extract(json.loads(b))==rows,"frozen selected keys/values changed"; print("source_sha256",hashlib.sha256(b).hexdigest())
 groups,grp,c=summarize(rows);total=sum(c.values()); assert len(rows)==28 and len(groups)==27 and total==D("53154295.33")
 assert dict(c)=={"MZ":D("51497787.49"),"CN":D("1656507.84")}
 assert {k for k,g in groups.items() if len(g)>1}=={"1785734"} and {r["allocated_usd"] for r in groups["1785734"]}=={"1656507.84"}
 assert {k for k,g in groups.items() if "CP/166/2023" in g[0]["borrower_ref"]}=={"1786664","1786677"}
 assert set(grp)==set(MAP.values())|{"unverified"}
 if a.comparison:compare(groups,a.comparison)
 for k,v in [("all",total),*sorted(c.items()),*sorted(grp.items()),("any_CN_screen",sum(v for k,v in grp.items() if k.startswith("CN_")))]: print(k,format(v,".2f"),str((v*100/total).quantize(D("0.01")))+"%")
if __name__=="__main__":main()
