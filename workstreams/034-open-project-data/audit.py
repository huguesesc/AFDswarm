#!/usr/bin/env python3
"""Anonymous bounded pilot, Python 3 standard library. JSON output; no raw payloads saved."""
import collections
import concurrent.futures
import datetime
import hashlib
import json
import urllib.parse as p
import urllib.request as u
import xml.etree.ElementTree as ET

ROOT = "https://opendata.afd.fr/api/explore/v2.1/catalog/datasets"
P, C, T, H, A = ("les-projets-de-l-afd", "les-concours-de-l-afd",
    "les-transactions-de-l-afd", "donnees-aide-au-developpement-afd",
    "liste-des-marches-finances-par-lafd-avec-la-participation-financiere-de-lunion-e")
reg = "https://iatiregistry.org/api/3/action/package_show?id=afd-al"
catalog = "https://www.data.gouv.fr/api/1/datasets/les-projets-de-lafd/"
sources = {}
def get(url):
    for attempt in range(2):
        try:
            with u.urlopen(url, timeout=30) as r:
                b = r.read(4_000_001)
                if len(b)>4_000_000: raise ValueError("response exceeded 4 MB cap")
                # Keep stable discovery/download URL; signed redirect query strings are not stored.
                sources[url] = {"sha256": hashlib.sha256(b).hexdigest(), "bytes":len(b),
                                "final_origin":p.urlsplit(r.geturl()).netloc}
                return b
        except Exception:
            if attempt: raise
def j(url): return json.loads(get(url))
def records(dataset, **params):
    return j(ROOT + "/" + dataset + "/records?" + p.urlencode(params))
def eq(col,key):
    if not key.replace("-","").isalnum(): raise ValueError("unexpected key")
    return col + "='" + key + "'"
def bounded(dataset, col, key, fields, limit=60):
    pg=records(dataset,where=eq(col,key),select=fields,limit=limit)
    return pg["total_count"],pg["results"]
def summary_xml(a):
    typ=collections.Counter(x.find("transaction-type").get("code") for x in a.findall("transaction") if x.find("transaction-type") is not None)
    return {"id":a.findtext("iati-identifier"),"hierarchy":a.get("hierarchy"),"currency":a.get("default-currency"),
            "transaction_types":dict(typ),"children":[x.get("ref") for x in a.findall("related-activity") if x.get("type")=="2"]}
def audit():
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        fcat=ex.submit(j,ROOT+"?limit=60"); freg=ex.submit(j,reg); fgov=ex.submit(j,catalog)
        selected="iati_identifier,recipient_country_code,min_concours_annee_signature,date,date_dachevement,sum_transaction_value_text,min_transaction_value_value_date"
        fproj=ex.submit(records,P,select=selected,order_by="iati_identifier",limit=50)
        cat={i["dataset_id"]:i["metas"]["default"] for i in fcat.result()["results"] if i["dataset_id"] in (P,C,T,H,A)}
        rawreg=freg.result()["result"];gov=fgov.result();proj=fproj.result()
    assert len(proj["results"])==min(50,proj["total_count"])
    rs=proj["results"];ids=list(dict.fromkeys(x["iati_identifier"] for x in rs if x.get("iati_identifier")))
    if len(ids)<2: raise ValueError("too few project IDs")
    allcountries=collections.Counter(k for r in rs for k in r["recipient_country_code"] or [])
    prefix={"n":len(rs),"distinct_project_ids":len(ids),"country_codes_frequency":dict(allcountries),
            "field_presence":{k:sum(r.get(k) not in (None,"",[]) for r in rs) for k in selected.split(",")},
            "first_ids":ids[:2]}
    xmlsource=rawreg["resources"][0]["url"]
    try:
        tree=ET.fromstring(get(xmlsource));acts={x.findtext("iati-identifier"):x for x in tree.findall("iati-activity")}
        assert acts, "no activities in publisher file"
        xml_mode="registry-linked publisher file"
    except Exception as e:
        xml_mode="d-portal exact-ID fallback: "+type(e).__name__
        acts={}
        for id_ in ids[:2]:
            tr=ET.fromstring(get("https://d-portal.org/q.xml?"+p.urlencode({"aid":id_})))
            for a in tr.findall("iati-activity"):acts[a.findtext("iati-identifier")]=a
    cases={}
    for id_ in ids[:2]:
        bare=id_.removeprefix("FR-3-")
        n,cs=bounded(C,"iati_identifier",id_,"iati_identifier,code_concours")
        m,ts=bounded(T,"id_projet",id_,"id_projet,iati_identifier,transaction_transaction_type_code,transaction_transaction_date_iso_date,transaction_value_text")
        na,ats=bounded(A,"id_projet",bare,"id_projet,date_signature_du_contrat,montant_en_keur",3)
        legacy,_=bounded(H,"id_projet",bare,"id_projet",1)
        children=sorted({c["code_concours"] for c in cs if c["code_concours"]})
        payments=[x["transaction_transaction_date_iso_date"] for x in ts if x["transaction_transaction_type_code"]==3 and x["transaction_transaction_date_iso_date"] and x["transaction_value_text"] is not None]
        cases[id_]={"concours_total":n,"sampled_concours":children,"xml_project":summary_xml(acts[id_]) if id_ in acts else None,
                    "xml_sampled_concours":[summary_xml(acts[c]) for c in children if c in acts],"portal_transactions_total":m,"transactions_read":len(ts),
                    "portal_types":dict(collections.Counter(x["transaction_transaction_type_code"] for x in ts)),
                    "dated_type3_with_amount":len(payments),"type3_dates_read_range":[min(payments),max(payments)] if payments else None,
                    "tx_keys_in_concours":sum(x["iati_identifier"] in children for x in ts),"EU_award_rows":na,"legacy_rows":legacy}
    rev=None
    if not any(v["EU_award_rows"] for v in cases.values()):
        a=records(A,where="id_projet is not null",select="id_projet,date_signature_du_contrat,montant_en_keur",order_by="id_projet,montant_en_keur",limit=1)["results"][0]
        bare=a["id_projet"]
        if bare.replace("-","").isalnum():
            live,_=bounded(P,"iati_identifier","FR-3-"+bare,"iati_identifier",1)
            hist,_=bounded(H,"id_projet",bare,"id_projet",1)
            rev={"native_project_code":bare,"has_signature":bool(a.get("date_signature_du_contrat")),"has_amount":a.get("montant_en_keur") is not None,"live_exact":live,"legacy_exact":hist}
        else:rev={"status":"sampled published key is not a single alphanumeric code; no fuzzy join"}
    return {"accessed_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "source_metas":{k:{z:v[z] for z in ("title","records_count","data_processed","modified","license","license_url")} for k,v in cat.items()},
            "datagouv":{"id":gov["id"],"licence":gov["license"],"modified":gov["last_modified"]},
            "registry":{"resource":xmlsource,"licence":rawreg["license_id"],"actual_mode":xml_mode,"activities_read":len(acts)},
            "sorted_project_prefix":prefix,"cases":cases,"reverse_control":rev,"sources":sources}
if __name__=="__main__": print(json.dumps(audit(),indent=2,sort_keys=True,ensure_ascii=False))
