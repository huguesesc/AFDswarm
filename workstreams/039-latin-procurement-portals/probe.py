"""Re-run three pre-specified anonymous GETs; never print or persist row values.
A bounded body is parsed transiently; receipts contain types, keys, counts, hashes.
"""
import datetime, hashlib, json
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from concurrent.futures import ThreadPoolExecutor

CAP=2_000_000
CO="https://www.datos.gov.co"
BR="https://pncp.gov.br/api/consulta"
CL="https://api.mercadopublico.cl/APISOCDS/OCDS/allrelease/1509-5-L114"
COLS="id_contrato,proceso_de_compra,estado_contrato,valor_del_contrato"
CO_COLS=["id_contrato","proceso_de_compra","estado_contrato","valor_del_contrato","es_grupo","origen_de_los_recursos","valor_pagado","departamento","ciudad","direcci_n_de_ejecuci_n_del_contrato","codigo_proveedor","tipodocproveedor"]
URLS={
 "CO_schema":CO+"/api/views/jbjy-vk9h",
 "CO_row":CO+"/resource/jbjy-vk9h.json?"+urlencode({"$select":COLS,"$order":"id_contrato ASC","$limit":1}),
 "BR_schema":BR+"/v3/api-docs",
 "BR_page":BR+"/v1/contratos?dataInicial=20250102&dataFinal=20250102&pagina=1&tamanhoPagina=10",
 "CL_release":CL,
}
def state(d,k):
    return "absent" if k not in d else ("null" if d[k] is None else type(d[k]).__name__)
def summarize(k,j):
    if k=="CO_schema":
        cols=j["columns"]
        return {"source_created":j.get("viewCreatedAt"),"data_updated":j.get("rowsUpdatedAt"),"license":j.get("license"),"columns":len(cols),"fields":{c["fieldName"]:{"type":c["dataTypeName"]} for c in cols if c["fieldName"] in CO_COLS},"currency_like_field":[c["fieldName"] for c in cols if any(w in c["fieldName"].lower() for w in ["moneda","currency","divisa"])]}
    if k=="CO_row":
        return {"rows":len(j),"fields":{f:state(j[0],f) for f in COLS.split(",")} if j else {}}
    if k=="BR_schema":
        e=next(v["get"] for p,v in j["paths"].items() if p.endswith("/v1/contratos"))
        return {"version":j.get("info",{}).get("version"),"licence":j.get("info",{}).get("license"),"query":{p["name"]:p.get("schema") for p in e.get("parameters",[]) if p.get("in")=="query"}}
    if k=="BR_page":
        data=j["data"]
        return {"rows_on_page":len(data),"envelope_keys":sorted(j),"row1_fields":{f:state(data[0],f) for f in sorted(data[0])} if data else {}, "unit_keys":sorted((data[0].get("unidadeOrgao") or {})) if data else []}
    if k=="CL_release":
        rel=j.get("releases",[])
        return {"package_keys":sorted(j),"license":j.get("license"),"releases":len(rel),"sections":[sorted(r) for r in rel][:12],"tender_keys":sorted({key for r in rel for key in (r.get("tender") or {})}),"award_keys":sorted({key for r in rel for a in (r.get("awards") or []) for key in a}),"contract_keys":sorted({key for r in rel for c in (r.get("contracts") or []) for key in c}),"value_keys":sorted({key for r in rel for a in (r.get("awards") or []) for key in (a.get("value") or {})})}
def run(kv):
    k,url=kv;out={"url":url,"utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        req=Request(url,headers={"User-Agent":"public-institutional-portal-feasibility/1.0","Accept":"application/json"})
        try: r=urlopen(req,timeout=18)
        except HTTPError as err: r=err
        with r:
            out["status"]=r.status
            b=r.read(CAP+1)
            if len(b)>CAP: out["outcome"]="exceeded_byte_limit";return k,out
            out["bytes"]=len(b);out["sha256"]=hashlib.sha256(b).hexdigest()
            if r.status==200:out["summary"]=summarize(k,json.loads(b))
    except (ValueError,TypeError,KeyError,StopIteration,OSError,IndexError) as err:out["error"]=type(err).__name__  # suppress sensitive raw values
    return k,out
if __name__=="__main__":
    with ThreadPoolExecutor(max_workers=3) as pool:print(json.dumps(dict(pool.map(run,URLS.items())),indent=2,sort_keys=True,ensure_ascii=False))
