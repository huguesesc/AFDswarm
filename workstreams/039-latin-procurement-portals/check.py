"""Validate scoped, historical field-only receipts; does not contact source APIs."""
import datetime, json, re
from pathlib import Path

def validate(records, sources):
    expected={"CO_schema","CO_row","BR_schema","BR_page","CL_release"}
    assert set(records)==expected
    for record in records.values():
        assert record["status"]==200 and 0 < record["bytes"] <= 2_000_000
        assert re.fullmatch("[a-f0-9]{64}",record["sha256"])
        assert record["url"].startswith("https://") and not any(
            p in record["url"].lower() for p in ["ticket=","token=","key="])
        assert datetime.datetime.fromisoformat(record["utc"]).date().isoformat()=="2026-12-22"
    g=lambda k:records[k]["summary"]
    assert g("CO_row")["rows"]==1 and set(g("CO_row")["fields"].values())=={"str"}
    assert g("CO_schema")["fields"]["valor_del_contrato"]["type"]=="number"
    assert not g("CO_schema")["currency_like_field"]
    assert "/by-sa/4.0/" in g("CO_schema")["license"]["termsLink"] and g("CO_schema")["columns"]==95
    assert g("BR_page")["rows_on_page"]==g("BR_schema")["query"]["tamanhoPagina"]["minimum"]==10
    b=g("BR_page")["row1_fields"]
    assert b["numeroControlePNCP"]==b["numeroControlePncpCompra"]=="str" and b["identificadorCipi"]==b["codigoPaisFornecedor"]=="null"
    assert set(b.values())<={"null","str","int","float","dict","bool"}
    c=g("CL_release")
    assert c["releases"]==2 and "tender" in c["sections"][0] and "awards" in c["sections"][1]
    assert not c["contract_keys"] and set(c["value_keys"])=={"amount","currency"}
    assert c["license"]=="https://creativecommons.org/publicdomain/zero/1.0/"
    assert "participacion" in sources["CO_groups_schema"]["fields"] and len(sources)==10
    for s in sources.values():
        if s.get("http_status")==200: assert re.fullmatch("[a-f0-9]{64}",s["sha256"])
        else: assert s.get("error")
if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    validate(*(json.loads((folder/n).read_text()) for n in ("receipts.json","sources.json")))
    print("OK: five probes, ten documentation receipts, stages, fields and licence checks.")
