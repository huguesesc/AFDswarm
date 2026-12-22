#!/usr/bin/env python3
"""World Bank IPF award pilot. Python standard library + curl; no authentication."""
import argparse,csv,hashlib,json,subprocess
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
PROJECTS={'P132515':('PE','transport'),'P151439':('EC','water'),'P165300':('CO','transport')}
BASE='https://datacatalogapi.worldbank.org/dexapps/fone/api/apiservice'
def url(p):
    return BASE+'?'+urlencode(dict(datasetId='DS00005',resourceId='RS00005',filter="project_id='"+p+"'",top=1000,type='json'))
def hx(b): return hashlib.sha256(b).hexdigest()
def j(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':'))
def val(x):return '' if x is None else str(x)
def anon(s,kind,safe):return val(s) if s and hx(val(s).encode()) in safe[kind] else ''
def day(s):return datetime.strptime(s,'%d-%b-%Y').date().isoformat() if s else None
def table(path,rows,fields):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
    a=argparse.ArgumentParser();a.add_argument('--fetch',action='store_true',help='contact source and write raw responses to private dir');a.add_argument('--raw',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--verify',action='store_true',help='compare every derived output byte to frozen release');t=a.parse_args()
    if t.out.resolve()==HERE or t.raw.resolve()==HERE:raise ValueError('Use separate private/output directories, not the script directory.')
    t.raw.mkdir(parents=True,exist_ok=True);t.out.mkdir(parents=True,exist_ok=True)
    safe=json.loads((HERE/'approved-text-sha256.json').read_text())
    awards=[];members=[];summary={};receipts={}
    for p,(country,sec) in PROJECTS.items():
        f=t.raw/(p+'.json')
        if t.fetch:subprocess.run(['curl','-sSfL','--retry','2','--max-time','120','-o',str(f),url(p)],check=True)
        raw=f.read_bytes();data=json.loads(raw);rows=data['data'];assert data['count']==len(rows)<=1000 and all(r['project_id']==p and r['borrower_country_code']==country for r in rows)
        receipts[p]={'url':url(p),'sha256':hx(raw),'bytes':len(raw),'as_of_dates':sorted({val(r['as_of_date']) for r in rows})}
        c=Counter();groups=defaultdict(list);seen=set()
        for r in rows:
            if j(r) in seen:c['exact_duplicate']+=1;continue
            seen.add(j(r));d=day(r['contract_signing_date'])
            if not d:c['date_missing']+=1;continue
            if not '2020-01-01'<=d<='2023-12-31':c['outside_window']+=1;continue
            if r['procurement_category'] not in ('Goods','Works'):c['not_goods_or_works']+=1;continue
            if not r['wb_contract_number']:c['missing_key']+=1;continue
            groups[str(r['wb_contract_number'])].append(r)
        vtot=Decimal(0);scodes=Counter();namount=0;multis=0;redact=0;nm=0
        for k,rs in sorted(groups.items()):
            rs.sort(key=lambda r:(val(r['supplier_id']),val(r['supplier']),j(r)))
            keys=['borrower_contract_reference_number','contract_signing_date','contract_description','procurement_category']
            flags=[]
            if any(len({val(r[c]) for r in rs})!=1 for c in keys):flags.append('inconsistent_award_metadata')
            ids=[r['supplier_id'] for r in rs]
            if len(rs)>1 and (not all(ids) or len(set(ids))!=len(ids)):flags.append('ambiguous_member_ids')
            agg=Decimal(0);r=rs[0];nm+=len(rs);multis+=len(rs)>1
            for n,m in enumerate(rs,1):
                amt=None if m['supplier_contract_amount_usd'] in (None,'') else Decimal(str(m['supplier_contract_amount_usd']))
                if amt is None or not amt.is_finite() or amt<0:flags.append('missing_or_invalid_member_amount')
                else:agg+=amt
                name=anon(m['supplier'],'supplier',safe);redact+=not bool(name)
                members.append(dict(project_id=p,wb_contract_number=k,member_ordinal=n,supplier_name=name,supplier_id=val(m['supplier_id']) if name else '',supplier_country_code=val(m['supplier_country_code']),supplier_amount_usd=f'{amt:.2f}' if amt is not None and amt.is_finite() and amt>=0 else '',name_status='organization_reviewed' if name else 'withheld_unconfirmed_or_person'))
                scodes[val(m['supplier_country_code'])]+=1
            if not flags:vtot+=agg;namount+=1
            awards.append(dict(project_id=p,wb_contract_number=k,borrower_country_code=country,project_sector=sec,contract_signing_date=day(r['contract_signing_date']),borrower_ref=anon(r['borrower_contract_reference_number'],'ref',safe),category=r['procurement_category'],description=anon(r['contract_description'],'desc',safe),members=len(rs),award_amount_usd='' if flags else f'{agg:.2f}',quality_flag=';'.join(sorted(set(flags)))))
        assert len(rows)==sum(c.values())+nm
        summary[p]=dict(source_supplier_rows=len(rows),excluded_rows_by_sequential_reason=dict(c),retained_supplier_rows=nm,retained_awards=len(groups),multiple_member_awards=multis,n_awards_with_valid_usd=namount,known_award_sum_usd=f'{vtot:.2f}' if namount else None,supplier_country_rows=dict(scodes),names_withheld=redact)
    table(t.out/'awards.csv',awards,'project_id wb_contract_number borrower_country_code project_sector contract_signing_date borrower_ref category description members award_amount_usd quality_flag'.split())
    table(t.out/'members.csv',members,'project_id wb_contract_number member_ordinal supplier_name supplier_id supplier_country_code supplier_amount_usd name_status'.split())
    for file,obj in [('receipts.json',receipts),('summary.json',summary)]:(t.out/file).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    assert len(awards)==len({(r['project_id'],r['wb_contract_number']) for r in awards})
    assert len(members)==len({(r['project_id'],r['wb_contract_number'],r['member_ordinal']) for r in members})
    assert all(not r['supplier_id'] for r in members if not r['supplier_name'])
    assert sum(r['members'] for r in awards)==len(members)
    if t.verify:
        for filename in ['awards.csv','members.csv','summary.json','receipts.json']:
            assert (t.out/filename).read_bytes()==(HERE/filename).read_bytes(),filename+' differs; investigate source revisions before interpreting'
    print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()

