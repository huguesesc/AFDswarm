"""062: replay a domestic-industry value-added experiment; no replicated raw tables."""
from pathlib import Path
from hashlib import sha256
import sys, json
import numpy as np
from openpyxl import load_workbook

HASH = "a6606f072bd850b934d78fb62dbbb7fbdf4802393d889ea23f3b8baee542177d"
SOURCE = "https://www.dane.gov.co/files/operaciones/MIP/anex-MIP-2019.xlsx"

def model(z, x, va, y):
    # Supplier industry in rows, buyer in columns. Normalize *columns* by output.
    z, x, va, y = map(lambda a: np.asarray(a, dtype=float), (z,x,va,y))
    n=len(x)
    assert z.shape==(n,n) and va.shape==y.shape==(n,)
    assert np.isfinite(z).all() and np.isfinite(x).all() and np.all(x>0)
    assert np.isfinite(va).all() and np.all(y>=0) and abs(y.sum()-1)<1e-10
    a=z/x[None,:]; g=np.eye(n)-a
    req=np.linalg.solve(g,y)
    assert np.max(np.abs(g@req-y))<1e-10
    d=va/x
    return np.array([d@y, d@req])

def synthetic():
    # One unit bought from industry B uses 0.4 units of A; sector A has direct VA share 0.6.
    out=model([[0,80],[0,0]],[100,200],[60,100],[0,1])
    np.testing.assert_allclose(out,[.5,.74])
    np.testing.assert_allclose(model(np.zeros((2,2)),[20,40],[5,20],[.4,.6]),[.4,.4])
    try: model([[1]],[0],[1],[1])
    except AssertionError: pass
    else: raise AssertionError("zero sector not rejected")

def compute(p):
    assert sha256(p.read_bytes()).hexdigest()==HASH, "Unrecognized or revised DANE workbook"
    w=load_workbook(p,read_only=True,data_only=True)
    t={i:list(w["Cuadro "+str(i)].values) for i in [5,6,7,8]}
    col=slice(2,70); rows=slice(13,81)
    tags=[str(c) for c in t[7][10][col]]
    assert len(tags)==len(set(tags))==68
    for i in t:
        assert [str(r[0]) for r in t[i][rows]]==tags
        assert [str(v) for v in t[i][10][col]]==tags
    def block(i):
        return np.array([r[col] for r in t[i][rows]],dtype=float)
    z=block(5); m=block(6); all_=block(7); inv_pub=block(8)
    assert np.isfinite(z).all() and np.isfinite(m).all() and np.isfinite(all_).all()
    split_gap=float(np.max(np.abs(z+m-all_)))
    # Import component cells are precision-limited. Report both the failed strict test and bounded residual.
    assert split_gap <= 0.0001, 'published split differs by more than 0.0001 billion COP'
    def row(r, label):
        assert t[7][r-1][1].strip()==label
        return np.array(t[7][r-1][col],dtype=float)
    va=row(85,"Valor Agregado"); x=row(94,"Producción total"); tx=row(92,"Impuestos menos subvenciones sobre los productos")
    np.testing.assert_allclose(x,all_.sum(axis=0)+va+tx,atol=1e-5,rtol=1e-9)
    assert min(x)>0
    f=["067","068","069"]; mask=np.array([k in f for k in tags])
    scenarios={k:np.array([float(k==a) for a in tags]) for k in ["052",*f]}
    scenarios["F_output_weighted"]=mask*x/(mask*x).sum()
    out={}
    for k,y in scenarios.items():
        direct,total=model(z,x,va,y)
        assert -1e-9<=direct<=total+1e-9 and total<=1.000000001
        out[k]={"direct":round(float(direct),8),"domestic_chain_including_direct":round(float(total),8),"upstream_increment":round(float(total-direct),8)}
    # Identify rather than assume which inverse DANE publishes. Never use the total-import inverse as a domestic inverse.
    I=np.eye(len(x))
    errs={k:float(np.max(np.abs((I-b/x[None,:])@inv_pub-I))) for k,b in [("domestic",z),("total",all_)]}
    assert errs["total"] < 1e-6 and errs["domestic"]>1e-3
    return {"split_max_gap_billion_COP": round(split_gap,10),"country":"COL","year":2019,"domestic_denominator":"one unit of domestic final demand at industry output prices","results":out,"published_multiplier_identity_residual":{k:round(v,8) for k,v in errs.items()},"source_sha256":HASH}
if __name__=="__main__":
    synthetic()
    if len(sys.argv)>1: print(json.dumps(compute(Path(sys.argv[1])),indent=2,sort_keys=True))
    else: print("PASS: two synthetic examples and zero-output rejection")
