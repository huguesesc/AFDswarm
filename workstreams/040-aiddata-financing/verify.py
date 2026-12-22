#!/usr/bin/env python3
"""Replay #040 on private copies. Requires openpyxl and pdftotext; no network calls."""
import hashlib
import io
import sys
import subprocess
import zipfile
from decimal import Decimal as D
from pathlib import Path
import openpyxl

def checked(path, digest):
    b = Path(path).read_bytes()
    assert hashlib.sha256(b).hexdigest() == digest, "Source changed: re-audit, do not silently update"
    return b

def main(clg, cla, treasury):
    z = zipfile.ZipFile(io.BytesIO(checked(clg, "f5838f714bde2b537473e8ca6a56aa8c23dccabfe939eebebd6b9ff491a127db")))
    wb = openpyxl.load_workbook(io.BytesIO(z.read("AidDatas_CLG_Global_Dataset_v1.0.xlsx")), read_only=True, data_only=True)
    ids = {31777, 37103, 47025}
    rows = {}
    it = iter(wb["CLG-Global 1.0_Records"].values)
    names = next(it)
    for r in it:
        if r[0] in ids:
            rows[int(r[0])] = dict(zip(names,r))
            if len(rows) == len(ids):
                break
    assert set(rows) == ids
    assert rows[47025]["Commitment_Year"] == 2015
    w = openpyxl.load_workbook(io.BytesIO(checked(cla, "f96b71579919c4b34e7d9b41c321c3eaeb0227265c1202d274fa4df9d3ba6f8e")),read_only=True,data_only=True)
    it = iter(w["2025"].values)
    for r in it:
        if "BU ID" in r:
            labels = [str(v).strip() for v in r]
            break
    matches = {}
    for r in it:
        d = dict(zip(labels,r))
        n = str(d.get("Project Name","")).lower()
        if d.get("Country") == "Kenya" and d.get("Year") == 2014 and all(t in n for t in ("mombasa","nairobi","phase 1","railway")):
            matches[d["BU ID"]] = d
    assert set(matches) == {"KE.030","KE.041"}
    checked(treasury, "f96b4819c4cb87b706be71b02754721335d31fa988bb3af8bb25d5bbe7189cb5")
    pdf = subprocess.check_output(["pdftotext","-layout",treasury,"-"],text=True)
    for aid, bu, kid, orig, revised in [(31777,"KE.041","2014006_1","1,600,000,000.00","1,600,000,000.00"),(37103,"KE.030","2014008_1","2,003,584,028.87","1,903,404,827.43")]:
        rec = rows[aid]
        assert rec["Country_of_Activity_ISO3"] == "KEN" and rec["Commitment_Year"] == 2014
        assert rec["Original_Currency"] == "USD" and rec["Recommended_for_Aggregates"] == "Yes"
        line = next(line for line in pdf.splitlines() if line.lstrip().startswith(kid+" "))
        assert all(x in line for x in ("11/05/2014","Exim Bank of China","GoK",orig,revised))
        # BU presents USD millions, rounded (not original award value).
        usd = D(str(matches[bu]["Loan (USD M)"]))*1_000_000
        assert abs(usd-D(revised.replace(",",""))) < 10_000
        print(aid,bu,kid,rec["Amount_Original_Currency"],rec["Amount_Constant_USD_2023"],rec["Implementing_Agencies"],rec["Total_Source_Count"],rec["Official_Source_Count"],sep=" | ")
    print("PASS: two purposive Phase 1 loans corroborated; Phase 2A excluded; no supplier expenditure estimated.")

if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Usage: python verify.py clg.zip cla.xlsx treasury.pdf")
    main(*sys.argv[1:])
