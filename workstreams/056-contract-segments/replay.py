"""Check and replay the preregistered, title-level award coding. Python 3 stdlib."""
import argparse, csv, hashlib, io, json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

D=Path(__file__).resolve().parent
ROOT=D.parents[1]
FRAMES={
 "AF":("054-africa-awards-pilot","e9810a7ec9cd2c694d7ca5be1f2a105ac68b59455018cc8f03f853c344d6625d"),
 "LA":("055-latam-awards-pilot","94bf2e9f5ab8a5f83d67781a4b1f7b1725ff47f39a3523bdf9e1905711ded93f")}
RAW={"P120014":"7bcd1e469035646db8e08f9f25b0f1e79e729b9ac7f9c958497f5152e484282c","P145559":"963858f78e2a7e32022976275e1a1293543e28b641f94b524a3e7443a558d07b","P156186":"dcc2bae29eb3dcb0584eb30131026665816c958994aed1cc2dc8d94d83083866","P132515":"736f6f7a05080206b1f5aefecca572d43d18e755ce46a0f0b6b88403263e7011","P151439":"0b9973fd7a85acd68b8a760e80921acb7be39124c31dd30f00419c0a2b7a93c5","P165300":"9c941a105f9d3a90fd44e079c1a430257ed4dd14bdc95d73646599e6d3c9f1c1"}
ORDER="DECOMSPAU"
def require(v, msg):
    if not v: raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return " ".join("".join(c for c in unicodedata.normalize("NFKD",t.lower()) if not unicodedata.combining(c)).split())
def narrow_control(raw):
    """Non-exhaustive second-pass scope checks, not an independent reader."""
    s=norm(raw)
    if not s or s in ("goods","works","consultancy","consultant services"):return "U"
    if re.search(r"\b(not|no|sans|sin|except|excluding)\b",s):return None
    if "libros fidic" in s or re.search(r'conseiller en (fiscalite|strategie).*concession',s):return "A"
    if re.search(r"impact assessment.*(proposed construction|temporary housing)|etude de faisabilite|audit de securite routiere avant exploitation",s):return "P"
    if re.search(r"project supervision and management of works|controle technique des infrastructures|suivi et le controle du cablage",s):return "S"
    if "design" in s and "supply" in s and re.search(r"i[n]?stallation",s):
        return "D+E+C+O+M" if "operation and maintenance" in s else "D+E+C"
    if re.search(r"^conception, fourniture et installation",s):return "D+E+C"
    if re.search(r"^mantenimiento .*camino|^maintenance pr.{0,2}ventive et curative",s):return "M"
    if re.search(r"^construccion de (conexiones|la planta)|^mejoramiento de(l camino| la carretera)",s):return "C"
    if re.search(r"^adquisicion de (licencias|renovacion de licencias)",s):return "A"
    if re.search(r"^adquisicion de (camaras|gps|once .*camionetas)|^acquisition de vehicules$",s):return "E"
    if s=="operation of the water treatment plant":return "O"
    if s=="design of the new bridge":return "D"
    return None
def parse_codes(s):
    x=s.split("+")
    require(all(a in tuple(ORDER) for a in x) and len(x)==len(set(x)),"bad code")
    require([ORDER.index(a) for a in x]==sorted(ORDER.index(a) for a in x),"noncanonical order")
    require("U" not in x or len(x)==1,"cannot combine unknown and observed")
    return x
def key(r):return (r["project_id"],str(r["wb_contract_number"]))
def check(rows,awards,raw=None):
    led={}; summary={}
    for row in rows:
        k=key(row);require(k not in led,"duplicate decision");led[k]=row
        parse_codes(row["codes"])
        require(row["frame"] in FRAMES and re.fullmatch("[0-9a-f]{64}",row["title_sha256"]),"invalid frame/hash")
        require(re.fullmatch("[a-z0-9_]+",row["locator_note"]),"bad note")
    for frame,content in awards.items():
        require(sha(content)==FRAMES[frame][1],"upstream award bytes changed: "+frame)
        ids=[key(r) for r in csv.DictReader(io.StringIO(content.decode()))]
        require(len(ids)==len(set(ids)) and set(ids)=={k for k,r in led.items() if r["frame"]==frame},"sample coverage mismatch")
        cats=Counter(led[k]["codes"] for k in ids)
        summary[frame]={"n":len(ids),"exact_code_counts":dict(sorted(cats.items())),"any_core_or_supervision":sum(v for c,v in cats.items() if set(c.split("+")) & set("DECOMS")),"multi_code_unsplit":sum(v for c,v in cats.items() if "+" in c),"strictly_one_core_or_supervision":sum(v for c,v in cats.items() if c in tuple("DECOMS")),"ancillary_only":cats["A"],"study_only":cats["P"],"unclear":cats["U"]}
    if raw is not None:
        require(set(raw)==set(RAW),"incomplete set of raw project extracts")
        seen={}; controls=Counter()
        for project,b in raw.items():
            require(sha(b)==RAW[project],"raw bytes changed "+project)
            for row in json.loads(b)["data"]:
                k=key(row)
                if k not in led:continue
                text=row["contract_description"];h=sha(text.encode())
                require(h==led[k]["title_sha256"],"unreviewed title or conflicting member descriptions "+str(k))
                if k not in seen:
                    c=narrow_control(text)
                    if c is not None:
                        require(c==led[k]["codes"],"narrow check differs from reviewed ledger "+str(k))
                        controls[led[k]["frame"]]+=1
                seen[k]=h
        require(seen.keys()==led.keys(),"missing title")
        for frame in summary:summary[frame]["raw_titles_verified"]=sum(1 for k in seen if led[k]["frame"]==frame);summary[frame]["narrow_controls_matched"]=controls[frame]
    return summary
def test():
    cases=[("Design of the new bridge","D"),("Acquisition de véhicules","E"),("Construcción de conexiones","C"),("operation of the water treatment plant","O"),("Mantenimiento periódico del camino vecinal","M"),("Contrôle technique des infrastructures","S"),("Design, supply, installation, operation and maintenance","D+E+C+O+M"),("impact assessment of proposed construction","P"),("Adquisición de libros FIDIC - contrato de construcción","A"),("Consultant Services","U"),("","U"),("supply except for installation",None),("Consultation on road equipment",None)]
    for s,c in cases:require(narrow_control(s)==c,"synthetic: "+s)
    for s in ["U+E","C+C","Z","C+E"]:
        try:parse_codes(s)
        except ValueError:continue
        raise ValueError("invalid codes passed: "+s)
    return len(cases)+4
def cli():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--af-awards",type=Path,default=ROOT/"workstreams"/FRAMES["AF"][0]/"awards.csv")
    p.add_argument("--la-awards",type=Path,default=ROOT/"workstreams"/FRAMES["LA"][0]/"awards.csv")
    p.add_argument("--af-raw",type=Path);p.add_argument("--la-raw",type=Path)
    a=p.parse_args()
    require(bool(a.af_raw)==bool(a.la_raw),"supply both raw directories or neither")
    raw=None if not a.af_raw else {k:((a.af_raw if k in ["P120014","P145559","P156186"] else a.la_raw)/(k+".json")).read_bytes() for k in RAW}
    with (D/"decisions.tsv").open() as f:rows=list(csv.DictReader(f,delimiter="\t"))
    print(json.dumps({"synthetic_checks":test(),"frames":check(rows,{"AF":a.af_awards.read_bytes(),"LA":a.la_awards.read_bytes()},raw)},sort_keys=True,indent=2))
if __name__=="__main__":cli()
