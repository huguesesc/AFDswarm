#!/usr/bin/env python3
"""Replay the preregistered France-reported 2023 check, without redistributing raw rows.
The resulting snapshot is provider-side, not independent validation in the OECD file."""
import collections, datetime, hashlib, json, urllib.parse, urllib.request
BASE = "https://data.aide-developpement.gouv.fr/api/explore/v2.1/catalog/datasets/aide-publique-au-developpement"
FIELDS = ("annee_de_declaration,code_agence,agence,num_identification_snpc,numero_de_projet,"
          "pays_beneficiaire,code_objet,code_canal_de_transfert,code_type_de_financement,"
          "code_modalite_de_cooperation,engagements_k_eur,montant_verse_k_eur,"
          "engagements_k_usd,montant_verse_k_usd")
TARGETS = {"CAL1003","CAL1004","CAL100301","CAL100302","CAL100303","CAL100401","CAL100402"}
def norm(s):
    return (s or "").strip().upper().removeprefix("FR-3-")
def get(url):
    with urllib.request.urlopen(url, timeout=45) as r:
        b=r.read()
    return json.loads(b),{"url":url, "bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def run():
    meta, mprov = get(BASE)
    args = {"where":"annee_de_declaration >= date'2023-01-01' AND annee_de_declaration < date'2024-01-01' AND pays_beneficiaire = 'Albanie'",
            "select":FIELDS, "order_by":"code_agence, num_identification_snpc, numero_de_projet, code_objet",
            "limit":100,"offset":0}
    rows=[]; prov=[]
    while True:
        page, trace = get(BASE+"/records?"+urllib.parse.urlencode(args))
        rows.extend(page["results"]);prov.append(trace)
        if len(rows)>=page["total_count"]:break
        if not page["results"] or len(rows)>1000:raise ValueError("incomplete or oversized response")
        args["offset"]+=len(page["results"])
    assert len(rows)==page["total_count"] and len(rows)>0,"no verified France-Albania sample"
    assert all(r["annee_de_declaration"][:4]=="2023" and r["pays_beneficiaire"].lower()=="albanie" for r in rows)
    agencies=collections.Counter((r["code_agence"],r["agence"]) for r in rows)
    hit=[r for r in rows if norm(r["numero_de_projet"]) in TARGETS]
    vars=("code_agence","agence","num_identification_snpc","numero_de_projet","code_objet","code_canal_de_transfert","code_type_de_financement","code_modalite_de_cooperation","engagements_k_eur","montant_verse_k_eur","engagements_k_usd","montant_verse_k_usd")
    return {"access_date_utc":datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
      "source":"French Treasury and Ministry for Europe and Foreign Affairs; French DAC notification, not OECD-bulk verification",
      "catalog_data_processed":meta["metas"]["default"]["data_processed"],"license":meta["metas"]["default"]["license"],
      "catalog_trace":mprov,"page_traces":prov,"denominator_all_agencies":len(rows),
      "agencies":[[a,n,c] for (a,n),c in sorted(agencies.items(),key=lambda i:str(i[0]))],
      "nonempty_donor_project_number":sum(bool(norm(r["numero_de_projet"])) for r in rows),
      "nonempty_reported_crs_id":sum(bool(r["num_identification_snpc"]) for r in rows),
      "matched_donor_project_numbers":sorted({norm(r["numero_de_projet"]) for r in hit}),
      "unmatched_target_strings":sorted(TARGETS-{norm(r["numero_de_projet"]) for r in hit}),
      "matching_provider_rows":[{k:r[k] for k in vars} for r in hit]}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
