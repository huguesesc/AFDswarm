#!/usr/bin/env python3
"""Small, anonymous AFD registry screen. --archive DIR optionally preserves retrieved bytes."""
import argparse, collections, hashlib, json, pathlib, urllib.parse, urllib.request
API="https://opendata.afd.fr/api/explore/v2.1/catalog/datasets/les-projets-de-l-afd/records"
def seq(v): return v if isinstance(v,list) else ([] if v is None else [v])
def fetch(code,archive=None,replay=None):
    rows=[]; receipts=[]; offset=0
    while True:
        url=API+"?"+urllib.parse.urlencode(dict(where=f"recipient_country_code='{code}'",select="iati_identifier,recipient_country_code,title_narrative,sector_code,sector_narrative",order_by="iati_identifier",limit=100,offset=offset))
        if replay: data=(replay/f"{code}-{offset}.json").read_bytes()
        else:
            with urllib.request.urlopen(url,timeout=40) as f: data=f.read()
        result=json.loads(data); receipts.append({"url":url,"sha256":hashlib.sha256(data).hexdigest(),"bytes":len(data)})
        if archive is not None: (archive/f"{code}-{offset}.json").write_bytes(data)
        rows+=result["results"];offset=len(rows)
        if offset>=result["total_count"]: break
        if not result["results"]:raise ValueError("pagination stalled")
    assert len(rows)==result["total_count"]
    kept=[r for r in rows if sorted(set(seq(r["recipient_country_code"])))==[code]]
    by=collections.defaultdict(set);titles={}
    for r in kept:
        key=r["iati_identifier"]; assert key and code in seq(r["recipient_country_code"]);titles[key]=r["title_narrative"]
        by[key].update(str(x).strip() for x in seq(r["sector_code"]) if x)
    out={}
    for sector,prefixes in [("energy",set(map(str,range(230,237)))),("transport",{"210"})]:
        out[sector]=sorted(k for k,v in by.items() if any(x[:3] in prefixes for x in v))
    return {"query_rows":len(rows),"sole_country_rows":len(kept),"projects":len(by),"missing_sector":sum(not v for v in by.values()),"energy":out["energy"],"transport":out["transport"],"receipts":receipts},titles
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--archive",type=pathlib.Path);a.add_argument("--replay",type=pathlib.Path);a.add_argument("--titles",action="store_true");args=a.parse_args()
    if args.archive:args.archive.mkdir(parents=True,exist_ok=True)
    screen={};titles={}
    for c in ("KE","SN","MA"): screen[c],titles[c]=fetch(c,args.archive,args.replay)
    print(json.dumps(titles if args.titles else screen,indent=2,ensure_ascii=False))
