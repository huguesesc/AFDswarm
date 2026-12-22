"""Validate the four bounded UN Comtrade previews. Never attribute a market cell to a lot."""
import hashlib
import json
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
CASES = {(686, 2022): "870240", (686, 2023): "870240",
         (504, 2023): "860310", (504, 2024): "860310"}
FIELDS = ("classificationCode", "isOriginalClassification", "qty", "qtyUnitCode",
          "isQtyEstimated", "cifvalue", "primaryValue", "isAggregate", "isReported")
def digest(b):
    return hashlib.sha256(b).hexdigest()

def verify(k, receipt, raw=None):
    rep, y = k
    q = parse_qs(urlsplit(receipt["url"]).query)
    want = dict(reporterCode=rep, period=str(y), cmdCode=CASES[k], flowCode="M",
                partnerCode=0, partner2Code=0, customsCode="C00", motCode=0)
    assert all(q.get(f) == [str(v)] for f,v in want.items())
    assert receipt["rows"] == 1 and receipt["project_import_value_usd"] is None
    assert receipt["flags"]["classificationCode"] == "H6" and receipt["flags"]["isOriginalClassification"] is True
    assert receipt["flags"]["cifvalue"] == receipt["flags"]["primaryValue"] >= 0
    assert len(receipt["raw_sha256"]) == len(receipt["canonical_data_sha256"]) == 64
    if raw is not None:
        assert digest(raw) == receipt["raw_sha256"]
        obj=json.loads(raw)
        assert not obj.get("error") and obj["count"] == len(obj["data"]) == 1
        row=obj["data"][0]
        assert all(row[f] == v for f,v in want.items()) and row["typeCode"] == "C" and row["freqCode"] == "A"
        assert receipt["flags"] == {f:row[f] for f in FIELDS}
        assert not set(("projectId","awardId","contractId","supplierId","customsDeclarationId")) & row.keys()
        assert digest(json.dumps(obj["data"],sort_keys=True,separators=(",",":")).encode()) == receipt["canonical_data_sha256"]

def main():
    if len(sys.argv) > 2: raise SystemExit("replay.py [directory of privately retained original response bytes: 686-2022 etc.]")
    root = Path(sys.argv[1]) if len(sys.argv) == 2 else None
    cells=json.loads((HERE / "receipts.json").read_text())
    assert len(cells)==4 and {(r["reporter"],r["year"]) for r in cells}==set(CASES)
    for r in cells:
        k=(r["reporter"],r["year"])
        verify(k,r,(root/f"{k[0]}-{k[1]}").read_bytes() if root else None)
    # One-unit flags are publisher estimates in 3/4 cells, not observed shipments.
    assert sum(r["flags"]["isQtyEstimated"] for r in cells) == 3
    assert all(r["flags"]["qtyUnitCode"]==5 and r["flags"]["isAggregate"] and not r["flags"]["isReported"] for r in cells)
    print("PASS: four unique reporter/year/product cells; customs world scope; null project amounts; quantity flags"
          + ("; all four original envelopes and canonical row hashes reproduced" if root else ""))
if __name__=="__main__": main()
