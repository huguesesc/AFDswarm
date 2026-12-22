"""Rebuild the integrity audit with Python 3 (no network; nominal USD)."""
import argparse,csv,hashlib,io,json,re
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
PINS={
  "workstreams/054-africa-awards-pilot/awards.csv": "e9810a7ec9cd2c694d7ca5be1f2a105ac68b59455018cc8f03f853c344d6625d",
  "workstreams/054-africa-awards-pilot/members.csv": "5c879e56865f129152463c7c7690ac39db4c70d889d79476b7f6ddb0927abad9",
  "workstreams/055-latam-awards-pilot/awards.csv": "94bf2e9f5ab8a5f83d67781a4b1f7b1725ff47f39a3523bdf9e1905711ded93f",
  "workstreams/055-latam-awards-pilot/members.csv": "0297a5a1167ba54d713edbff5df4b4b54ea36b37b50285659e96b1eef25c37e1",
  "workstreams/056-contract-segments/decisions.tsv": "dbd6720761529ad4cf0a347edb6a0bf4c98b35804bad8a41f5e0906c900aade9",
  "workstreams/059-joint-ventures/results.json": "1d05af155ee35b36ec6579f1a09bb35bfd2fc412a6d4daae53fd8fd09bf836d9",
  "workstreams/065-mozambique-origin/allocated_rows.csv": "c02508f1ce09101bc6d25ebf6d244244dc62f9b674eadf9599af94d02f16f1fa"
}
RAW={
  "P132515": "736f6f7a05080206b1f5aefecca572d43d18e755ce46a0f0b6b88403263e7011",
  "P151439": "0b9973fd7a85acd68b8a760e80921acb7be39124c31dd30f00419c0a2b7a93c5",
  "P165300": "9c941a105f9d3a90fd44e079c1a430257ed4dd14bdc95d73646599e6d3c9f1c1",
  "P120014": "7bcd1e469035646db8e08f9f25b0f1e79e729b9ac7f9c958497f5152e484282c",
  "P145559": "963858f78e2a7e32022976275e1a1293543e28b641f94b524a3e7443a558d07b",
  "P156186": "dcc2bae29eb3dcb0584eb30131026665816c958994aed1cc2dc8d94d83083866"
}
K=lambda r:(r['project_id'],r['wb_contract_number'])
money=lambda v:f'{v:.2f}'
def ensure(ok,msg):
    if not ok: raise ValueError(msg)
def rows(b,sep=','):
    return list(csv.DictReader(io.StringIO(b.decode()),delimiter=sep))
def cents(s):
    d=D(str(s)); ensure(d.is_finite() and d==d.quantize(D('.01')),'non-cent or invalid amount'); return d
def unique(keys,msg):
    ensure(len(keys)==len(set(keys)),msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def audit(data,raw=None,verify=True):
    if verify:
        for p,h in PINS.items():ensure(sha(data[p])==h,'input drift '+p)
    get=lambda n,s:data[next(p for p in PINS if '/'+n+'-' in p and p.endswith('/'+s))]
    res={};refs={};members={};akey=set(); mult={};reg= {}
    for n in ['054','055']:
        aws=rows(get(n,'awards.csv')); mem=rows(get(n,'members.csv'))
        unique([K(r) for r in aws],'award collision');unique([(*K(r),r['member_ordinal']) for r in mem],'member collision')
        seen={K(r):r for r in aws}; g=defaultdict(list)
        for m in mem:g[K(m)].append(m)
        ensure(set(g)==set(seen),'orphan/missing key');ensure(not(akey & set(g)),'overlapping frames');akey.update(g)
        for k,r in seen.items():
            ms=g[k];c=int(r.get('members') or r.get('source_member_count'))
            ensure(c==len(ms) and sorted(int(m['member_ordinal']) for m in ms)==list(range(1,c+1)),'member grain')
            if c>1:mult[k]=ms
            ensure(sum(cents(m['supplier_amount_usd']) for m in ms)==cents(r['award_amount_usd']),'member sum')
            ensure(bool(r['contract_signing_date']) and r['contract_signing_date'][:4] in ('2020','2021','2022','2023'),'date')
            ensure(all(len(m['supplier_country_code'])==2 for m in ms),'missing country')
        regs=[cents(r['award_amount_usd']) for r in aws]
        mk=[(*K(r),r['supplier_id']) for r in mem if r['supplier_id']]
        ids=Counter(mk);countries=sorted({r['borrower_country_code'] for r in aws}); jv=json.loads(get('059','results.json'))[n]
        ensure(sum(regs)==D(jv['value_usd']) and len([k for k,v in g.items() if len(v)>1])==jv['multi_awards'],'JV totals')
        res[n]={'awards':len(aws),'members':len(mem),'usd_sum':money(sum(regs)),'usd_min':money(min(regs)),'usd_max':money(max(regs)),'nonpositive_awards':sum(v<=0 for v in regs),'duplicate_visible_member_ids_within_award':sum(v-1 for v in ids.values()),'blank_members_by_field':{f:sum(not m[f].strip() for m in mem) for f in ('supplier_id','supplier_name','supplier_country_code','supplier_amount_usd')},'blank_award_fields':{f:sum(not r[f].strip() for r in aws) for f in aws[0] if any(not r[f].strip() for r in aws)},'borrower_counts':dict(Counter(r['borrower_country_code'] for r in aws))}
        refs.update(seen);members.update(g)
    seg=rows(get('056','decisions.tsv'),'\t'); unique([K(r) for r in seg],'duplicate segment');ensure({K(r) for r in seg}==akey,'segment coverage');res['segment_joins']=len(seg)
    # Confirmation against six frozen original WB response pages, including zero results.
    if raw:
        retained=set()
        for pid,h in RAW.items():
            b=(raw/ (pid+'.json')).read_bytes();ensure(sha(b)==h,'raw drift '+pid)
            j=json.loads(b,parse_float=D);orig=j['data'];ensure(j['count']==len(orig),'paging limit')
            for r in orig:
                ensure(r['project_id']==pid,'bad API filter')
                if not(2020<=int(r['contract_signed___calendar_year'])<=2023):continue
                if pid in ('P132515','P151439','P165300') and r['procurement_category'].lower() not in ('works','goods'):continue
                k=(pid,str(r['wb_contract_number']));reg.setdefault(k,[]).append((r['supplier_country_code'],cents(r['supplier_contract_amount_usd'])));retained.add(k)
        ensure(akey==retained,'raw join keys')
        for k,ms in members.items():ensure(sorted(reg[k])==sorted((m['supplier_country_code'],cents(m['supplier_amount_usd'])) for m in ms),'raw supplier country/amount')
    moz=rows(get('065','allocated_rows.csv')); unique([(r['wb_id'],r['supplier_id']) for r in moz],'Mozambique allocation duplicate')
    res['separate_mozambique']={'contracts':len(set(r['wb_id'] for r in moz)),'allocations':len(moz),'allocated_usd':money(sum(cents(r['allocated_usd']) for r in moz))}
    ec=[r for r in refs.values() if r['borrower_country_code']=='EC']; match=refs['P151439','1671484']
    ensure(match['borrower_ref']=='EC-EMAPAG-CW-RFB-007' and match['contract_signing_date']=='2021-10-06','wrong contract')
    wb=cents(match['award_amount_usd']);other=sum(cents(r['award_amount_usd']) for r in ec if r is not match)
    res['ecuador_sensitivities']={}
    for lab,v in [('register',wb),('audited_award',D(161964713)),('audited_total_with_addenda',D(165156662))]:
        res['ecuador_sensitivities'][lab]={'key_value_usd':money(v),'six_award_total_usd':money(v+other),'share_percent':money(100*v/(v+other)),'register_minus_key_usd':money(wb-v)}
    res['kenya']= {}
    for pair,step in [(('P120014','1659071'),D('2411269.36')),(('P145559','1607183'),D('727103.84'))]:
        vals=[cents(m['supplier_amount_usd']) for m in members[pair]]
        res['kenya'][pair[1]]={'member_spread_usd':money(max(vals)-min(vals)),'sum_usd':money(sum(vals)),'step_usd':money(step),'difference_usd':money(sum(vals)-step),'observed_percent':[money(100*v/sum(vals)) for v in sorted(vals)]}
    return res
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--raw',type=Path,help='optional folder containing the six original project_id.json files');ap.add_argument('--check',action='store_true');args=ap.parse_args()
    data={p:(args.root/p).read_bytes() for p in PINS};result=audit(data,args.raw)
    if args.check:ensure(result==json.loads(Path(__file__).with_name('results.json').read_text()),'output differs')
    print(json.dumps(result,indent=2,sort_keys=True))
