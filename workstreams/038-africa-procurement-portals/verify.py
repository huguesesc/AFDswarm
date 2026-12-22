"""Validate scoped examples offline; pass --replay to re-read the two licensed archives.
No raw data is written, uploaded, logged or retained. Python 3 standard library.
The unlicensed Kenya collection is not bulk-downloaded; inspect the public contract using its ID.
"""
import argparse
import gzip
import hashlib
import json
import re
import urllib.request
from datetime import date
from pathlib import Path


def check(data):
    rows = data["rows"]
    assert [r["country"] for r in rows] == ["ZA", "KE", "UG"]
    assert len({r["procurement_key"] for r in rows}) == len(rows)
    assert {r["currency"] for r in rows} == {"ZAR", "KES", "UGX"}
    for r in rows:
        for field in ("buyer", "scope", "supplier", "stage", "record_url", "record_locator",
                      "subcontractors", "payments", "publisher", "system"):
            assert r[field]
        assert r["value"] > 0 and r["record_url"].startswith("https://")
        for field in ("award_date", "signature_date"):
            if r[field] is not None:
                date.fromisoformat(r[field])
        if r["archive_sha256"]:
            assert re.fullmatch("[0-9a-f]{64}", r["archive_sha256"])
    assert rows[0]["award_date"] is None
    assert rows[1]["award_key"] is None and rows[1]["award_date"] != rows[1]["signature_date"]
    assert rows[2]["signature_date"] is None
    return rows


def replay(row):
    req = urllib.request.Request(row["archive_url"], headers={"User-Agent": "AFDswarm-portal-audit/1.0"})
    with urllib.request.urlopen(req, timeout=45) as f:
        body = f.read(row["archive_bytes"] + 1)
    assert len(body) == row["archive_bytes"]
    assert hashlib.sha256(body).hexdigest() == row["archive_sha256"], "Archive changed; stop, do not substitute."
    matches = [r for line in gzip.decompress(body).splitlines()
               if (r := json.loads(line)).get("ocid") == row["procurement_key"]]
    assert len(matches) == 1
    r = matches[0]
    assert r["buyer"]["name"] == row["buyer"]
    a, = [a for a in r["awards"] if a["id"] == row["award_key"]]
    assert a["value"]["currency"] == row["currency"] and a["value"]["amount"] == row["value"]
    assert row["supplier"] in {s["name"] for s in a["suppliers"]}
    assert (a.get("date") or "")[:10] == (row["award_date"] or "")
    if row["country"] == "UG":
        c, = [c for c in r["contracts"] if c["id"] == row["contract_key"]]
        assert c["awardID"] == a["id"] and not c.get("dateSigned")
    assert not a.get("subcontracting")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    data = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
    rows = check(data)
    print("PASS: three sampled entries; identifiers, dates and missingness internally checked")
    if args.replay:
        for row in rows:
            if row["archive_sha256"]:
                replay(row)
                print("PASS:", row["country"], "fixed archive digest and selected award values agree")
