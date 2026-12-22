#!/usr/bin/env python3
"""Optional independent verifier, when the official 2023 CRS archive is available.
Pass the ORIGINAL ZIP. No network, extraction to disk or fuzzy matching."""
import csv, hashlib, io, json, sys, zipfile
from pathlib import Path
from probe import TARGETS, norm
def check(path):
    nex=0; countries=set(); hit=[]; agencies={}; bad=0
    with zipfile.ZipFile(path) as z:
        files=[p for p in z.namelist() if not p.startswith("__MACOSX") and p.lower().endswith((".csv",".txt"))]
        if len(files)!=1:raise ValueError("supply a one-table 2023 annual archive")
        with z.open(files[0]) as raw:
            sig=raw.peek(4)[:4]
            encoding="utf-16" if sig.startswith((b"\xff\xfe",b"\xfe\xff")) else "utf-8-sig" if sig.startswith(b"\xef\xbb\xbf") else "latin-1"
            lines=io.TextIOWrapper(raw,encoding=encoding,newline="")
            rd=csv.DictReader(lines,delimiter="|",quoting=csv.QUOTE_NONE)
            required={"Year","DonorName","RecipientName","AgencyName","AgencyCode","ProjectNumber","CrsID","USD_Commitment","USD_Disbursement"}
            if not required<=set(rd.fieldnames or ()):raise ValueError("unrecognised CRS annual schema")
            for r in rd:
                if r.get("Year")!="2023":raise ValueError("wrong observation year or malformed line")
                if None in r or any(r[k] is None for k in required):bad+=1;continue
                if (r["DonorName"].strip(),r["RecipientName"].strip())!=("France","Albania"):continue
                nex+=1; agencies[(r["AgencyCode"],r["AgencyName"])]=agencies.get((r["AgencyCode"],r["AgencyName"]),0)+1
                if norm(r["ProjectNumber"]) in TARGETS:hit.append({k:r[k] for k in sorted(required)})
    if bad:raise ValueError(f"{bad} malformed rows; investigate rather than reporting a missing match")
    if not nex:raise ValueError("France–Albania denominator empty: inspect schema/codes")
    with open(path,"rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    return {"archive_sha256":h,"n":nex,"agencies":[[k[0],k[1],v] for k,v in sorted(agencies.items())],"matches":hit}
if __name__=="__main__":print(json.dumps(check(Path(sys.argv[1])),indent=2))
