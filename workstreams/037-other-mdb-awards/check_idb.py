#!/usr/bin/env python3
"""Replay only the preregistered five-row IDB metadata check; prints no names or addresses."""
import hashlib
import json
import sys
import urllib.request
from decimal import Decimal

URL = ("https://data.iadb.org/api/action/datastore_search?"
       "resource_id=dd09c605-9cd8-49c5-92dc-191ff6ecdd58&limit=5&sort=_id%20asc")
FIELDS = ("contract_id", "project_number", "operation_country_code", "awarded_firm_name",
          "awarded_firm_country_code", "total_amount", "idb_amount", "signature_date")
HASH = "82c29a2e06c27b9393677c1106d41c43a283591d392ec83c8abb45822ae1a898"


def summarize(raw):
    obj = json.loads(raw)
    assert obj["success"], "API did not return success"
    data = obj["result"]
    rows = data["records"]
    ids = [r["_id"] for r in rows]
    assert len(ids) == 5 and ids == sorted(set(ids)), "unexpected sorted five-row sample"
    schema = {v["id"]: v["type"] for v in data["fields"]}
    assert set(FIELDS) <= set(schema), "schema changed; review before using"
    def present(x):
        return x is not None and str(x).strip() != ""
    def zeros(field):
        return sum(Decimal(str(r[field])) == 0 for r in rows if present(r[field]))
    return {
        "response_sha256": hashlib.sha256(raw).hexdigest(),
        "response_bytes": len(raw),
        "api_reported_row_total_not_unique_contracts": data.get("total"),
        "catalogue_schema_columns": len(schema), "record_ids": ids,
        "first_project": next((r["project_number"] for r in rows if present(r["project_number"])), None),
        "distinct_nonblank_contract_ids": len({r["contract_id"] for r in rows if present(r["contract_id"])}),
        "nonblank_first_five": {k: sum(present(r[k]) for r in rows) for k in FIELDS},
        "total_amount_zero_first_five": zeros("total_amount"),
        "idb_amount_zero_first_five": zeros("idb_amount"),
        "observed_contract_years": sorted({str(r["contract_year"]) for r in rows}),
        "amount_storage_types": {k: schema[k] for k in ("total_amount", "idb_amount")},
        "dedicated_currency_field": any("currenc" in k.lower() for k in schema),
    }


if __name__ == "__main__":
    # --snapshot also tests exact source bytes. A failure is source drift, not authority to overwrite.
    if len(sys.argv) > 2 or sys.argv[1:] not in ([], ["--snapshot"]):
        raise SystemExit("Usage: python3 check_idb.py [--snapshot]")
    with urllib.request.urlopen(URL, timeout=40) as response:
        raw = response.read(750_001)
    if len(raw) > 750_000:
        raise SystemExit("Response exceeds bounded read")
    result = summarize(raw)
    print(json.dumps(result, sort_keys=True, indent=2))
    if "--snapshot" in sys.argv and result["response_sha256"] != HASH:
        raise SystemExit("Source bytes changed since 2026-12-22; retain both vintages")
