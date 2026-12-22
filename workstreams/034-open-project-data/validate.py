#!/usr/bin/env python3
"""Offline checks: python validate.py [snapshot.json]; no network."""
import hashlib
import json
import pathlib
import re
import sys

def check(s):
    p=s["sorted_project_prefix"]
    assert 1 <= p["n"]<=50
    assert p["distinct_project_ids"]<=p["field_presence"]["iati_identifier"]<=p["n"]
    assert len(set(p["first_ids"]))==2 and set(p["first_ids"])==set(s["cases"])
    assert all(0<=v<=p["n"] for v in p["field_presence"].values())
    for pid,c in s["cases"].items():
        assert len(set(c["sampled_concours"]))<=c["concours_total"]
        assert sum(c["portal_types"].values())==c["transactions_read"]<=c["portal_transactions_total"]
        assert 0<=c["tx_keys_in_concours"]<=c["transactions_read"]
        assert c["dated_type3_with_amount"]<=c["portal_types"].get("3",0)
        if c["dated_type3_with_amount"]: assert c["type3_dates_read_range"][0]<=c["type3_dates_read_range"][1]
        if c["xml_project"]: assert c["xml_project"]["id"]==pid
        assert set(x["id"] for x in c["xml_sampled_concours"])<=set(c["sampled_concours"])
    assert all(re.fullmatch(r"[a-f0-9]{64}",z["sha256"]) and 0<z["bytes"]<=4_000_000 for z in s["sources"].values())
    assert all(url.startswith("https://") for url in s["sources"])
    print("PASS: bounds, two preselected keys, parent/child identity, transaction counts and HTTP fingerprints.")
if __name__=="__main__":
    f=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).with_name("snapshot.json")
    check(json.loads(f.read_text()))
