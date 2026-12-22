#!/usr/bin/env python3
"""Small public-source access audit. Python 3 standard library and curl. Writes aggregate JSON to stdout."""
import datetime as dt
import decimal
import hashlib
import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import urllib.parse
import subprocess

BASE = "https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice"
PROJECTS = ("P500625", "P156505")
PLAN_REF = "VU-MIPU-49346-CW-RFB"
PLAN_SIGNED = "12-Feb-2020"
REQUIRED = {"project_id", "borrower_contract_reference_number", "wb_contract_number",
            "supplier_id", "supplier_contract_amount_usd", "contract_signing_date",
            "as_of_date", "fiscal_year", "review_type"}

def req(args):
    query = dict(datasetId="DS00005", resourceId="RS00005")
    query.update(args)
    query["type"] = "json"
    url = BASE + "?" + urllib.parse.urlencode(query)
    raw = subprocess.check_output(["curl", "--fail", "--silent", "--show-error", "--location", "--max-time", "60", "--retry", "2", url])
    obj = json.loads(raw)
    assert type(obj["count"]) is int and isinstance(obj["data"], list)
    return obj, {"url": url, "response_sha256": hashlib.sha256(raw).hexdigest()}

def norm(v):
    return " ".join(str(v or "").upper().split())

def report(pid, obj):
    rows = obj["data"]
    assert 0 < obj["count"] == len(rows) <= 1000, "partial or empty; do not aggregate"
    assert all(REQUIRED.issubset(r) and r["project_id"] == pid for r in rows)
    group, links = defaultdict(list), defaultdict(set)
    dates, amounts = [], []
    for r in rows:
        if r["contract_signing_date"]:
            dates.append(dt.datetime.strptime(r["contract_signing_date"], "%d-%b-%Y").date())
        if r["supplier_contract_amount_usd"] is not None:
            amounts.append(decimal.Decimal(str(r["supplier_contract_amount_usd"])))
        if r["wb_contract_number"]:
            group[r["wb_contract_number"]].append(r)
            if norm(r["borrower_contract_reference_number"]):
                links[norm(r["borrower_contract_reference_number"])].add(r["wb_contract_number"])
    repeat = [rs for rs in group.values() if len(rs) > 1]
    ref = [r for r in rows if norm(r["borrower_contract_reference_number"]) == PLAN_REF]
    counts = {
        "rows": len(rows), "unique_bank_contracts_nonmissing": len(group),
        "unique_borrower_refs_nonmissing": len({norm(r["borrower_contract_reference_number"]) for r in rows if norm(r["borrower_contract_reference_number"])}),
        "borrower_refs_linking_multiple_bank_contracts": sum(len(v)>1 for v in links.values()),
        "bank_contracts_repeated_across_rows": len(repeat),
        "repeated_contracts_distinct_supplier_ids": sum(len({r["supplier_id"] for r in rs if r["supplier_id"]})>1 for rs in repeat),
        "repeated_contracts_equal_nonmissing_amounts": sum(all(r["supplier_contract_amount_usd"] is not None for r in rs) and len({r["supplier_contract_amount_usd"] for r in rs})==1 for rs in repeat),
        "repeated_contracts_different_nonmissing_amounts": sum(len({r["supplier_contract_amount_usd"] for r in rs if r["supplier_contract_amount_usd"] is not None})>1 for rs in repeat),
        "excess_identical_full_rows": len(rows)-len({json.dumps(r,sort_keys=True) for r in rows}),
        "missing_bank_id":sum(not r["wb_contract_number"] for r in rows),
        "missing_borrower_ref":sum(not norm(r["borrower_contract_reference_number"]) for r in rows),
        "missing_supplier_id":sum(not r["supplier_id"] for r in rows),
        "missing_signing_date":len(rows)-len(dates), "missing_usd_amount":len(rows)-len(amounts),
        "nonpositive_reported_amounts":sum(d <= 0 for d in amounts),
        "min_max_signing_dates": [min(dates).isoformat(),max(dates).isoformat()] if dates else [],
        "row_as_of_dates":sorted({r["as_of_date"] for r in rows}),
        "review_type_row_counts": dict(Counter(r["review_type"] for r in rows)),
        "observed_columns": sorted({k for r in rows for k in r})
    }
    if pid=="P156505":
        counts["public_plan_spotcheck"] = {
            "normalized_borrower_ref":PLAN_REF, "award_rows":len(ref),
            "distinct_bank_contracts":len({r["wb_contract_number"] for r in ref}),
            "plan_actual_signing": PLAN_SIGNED,
            "award_signing_dates": sorted({r["contract_signing_date"] for r in ref}),
            "all_award_dates_equal_plan": bool(ref) and all(r["contract_signing_date"] == PLAN_SIGNED for r in ref)
        }
    return counts

def main():
    qs = {"unfiltered": {"top":3}, "negative": {"filter":"project_id='P000000'","top":3}}
    for pid in PROJECTS:
        qs["explicit_"+pid] = {"filter":"project_id='"+pid+"'","top":1000}
        qs["bare_"+pid] = {"project_id":pid,"top":3}
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = dict(zip(qs, pool.map(req,qs.values())))
    control = results["unfiltered"][0]
    assert results["negative"][0]=={"count":0,"data":[]}, "negative filter control failed"
    bare = {}
    for pid in PROJECTS:
        obj = results["bare_"+pid][0]
        bare[pid] = {"count":obj["count"],"rows_returned":len(obj["data"]),
                     "all_rows_match_requested_id":bool(obj["data"]) and all(r["project_id"]==pid for r in obj["data"]),
                     "count_matches_unfiltered":obj["count"]==control["count"],
                     "first_rows_match_unfiltered":obj["data"]==control["data"]}
    print(json.dumps({"retrieved_utc":dt.datetime.now(dt.timezone.utc).isoformat(),
        "source":"World Bank Group, Contract Awards in Investment Project Financing (Since FY 2020), CC BY 4.0; authors' aggregate checks",
        "requests":{k:v[1] for k,v in results.items()},"unfiltered_count":control["count"],
        "negative_count":results["negative"][0]["count"],"bare_param_controls":bare,
        "projects":{pid:report(pid,results["explicit_"+pid][0]) for pid in PROJECTS}
    },ensure_ascii=True,indent=2,sort_keys=True))

if __name__ == "__main__":
    main()
