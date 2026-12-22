"""Rebuild TABLES.md from frozen checked public award tables (standard library)."""
import csv, hashlib, io, sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median

PINS = {
    '054-africa-awards-pilot/awards.csv': 'e9810a7ec9cd2c694d7ca5be1f2a105ac68b59455018cc8f03f853c344d6625d',
    '055-latam-awards-pilot/awards.csv': '94bf2e9f5ab8a5f83d67781a4b1f7b1725ff47f39a3523bdf9e1905711ded93f',
    '056-contract-segments/decisions.tsv': 'dbd6720761529ad4cf0a347edb6a0bf4c98b35804bad8a41f5e0906c900aade9',
}
PROJECT = {'P120014':('AF','energy'), 'P145559':('AF','water'), 'P156186':('AF','transport'),
           'P132515':('LA','transport'), 'P165300':('LA','transport'), 'P151439':('LA','water')}
LABEL = {'E':'equipment','D':'design','C':'construction','O':'operation','M':'maintenance',
         'S':'supervision','P':'study','A':'ancillary','U':'unknown'}
SECTORS = ('energy','transport','water')
def need(test, msg):
    if not test: raise ValueError(msg)
def ingest(raw, verify=True):
    if verify:
        for path,h in PINS.items(): need(hashlib.sha256(raw[path]).hexdigest()==h, 'changed source '+path)
    def rec(path,sep): return csv.DictReader(io.StringIO(raw[path].decode('utf8'),newline=''),delimiter=sep)
    ap,lp,dp=PINS
    stages={}
    for r in rec(dp,'\t'):
        k=r['project_id'],r['wb_contract_number']
        need(k not in stages,'duplicate stage'); stages[k]=r['frame'],r['codes']
    result={}
    for path,frame in ((ap,'AF'),(lp,'LA')):
        for r in rec(path,','):
            p,a = k = r['project_id'],r['wb_contract_number']
            need(k not in result,'duplicate award')
            need(k in stages and stages[k][0]==frame,'missing or wrong stage')
            need(PROJECT[p]==(frame,r['project_sector']),'unexpected sector/frame')
            need('2020-01-01'<=r['contract_signing_date']<='2023-12-31','date out of window')
            cat=r.get('category') or r['procurement_category']; code=stages[k][1]
            need(all(i in LABEL for i in code.split('+')),'unknown stage token')
            value=D(r['award_amount_usd']); need(value.is_finite() and value>0 and value==value.quantize(D('.01')),'invalid amount for frozen positive-valued cohorts')
            result[k]=(p,a,cat,code,value)
    need(set(result)==set(stages),'unmatched stage'); return list(result.values())
def records(rs,projects):
    return [r for r in rs if r[0] in projects]
def pct(a,b): return f'{100*a/b:.2f}%' if b else '—'
def usd(x): return '—' if x is None else f'{x:,.3f}'.rstrip('0').rstrip('.')
def top(rs): return min(rs,key=lambda r:(-r[-1],r[0],r[1])) if rs else None
def total(rs): return sum((r[-1] for r in rs),D(0))
def dist(rs):
    if not rs: return ['0','—','—','—','—','—','—']
    vals=[r[-1] for r in rs]; peak=top(rs)
    return [len(rs),usd(sum(vals)),usd(min(vals)),usd(median(vals)),usd(max(vals)),peak[0]+'/'+peak[1],pct(peak[-1],sum(vals))]
def render(raw):
    rows=ingest(raw); out=['# Frozen sector results','', 'USD register amounts unless explicitly labelled otherwise. A dash means no observed amount or undefined share; a count of zero is a property of this extract. Medians can have a half-cent.','']
    def line(*parts): out.append('| '+' | '.join(map(str,parts))+' |')
    def table(*heads):
        out.append(''); line(*heads); line(*['---']*len(heads))
    for scope,rs in [('As sampled',rows),('Common goods and works',[r for r in rows if r[2] in ('Goods','Works')])]:
        out += ['','## '+scope]
        table('Frame or region','Sector','All / contributing projects','Awards','Total','Min','Median','Max','Top WB ID','Top / total')
        for s in SECTORS:
            for frame in ('pooled','AF','LA'):
                ps=[p for p,(f,sec) in PROJECT.items() if s==sec and frame in ('pooled',f)]
                if not ps: continue
                sel=records(rs,ps); line(frame,s,f'{len(ps)} / {len(set(r[0] for r in sel))}',*dist(sel))
        table('Project','Sector','Awards','Total','Min','Median','Max','Top WB ID','Top / total')
        for p,(f,s) in PROJECT.items(): line(p+' ('+f+')',s,*dist(records(rs,[p])))
        table('Sector','Drop top award','N left','Register sum left','Drop top project','N left','Register sum left')
        for s in SECTORS:
            ps=[p for p,(_,sec) in PROJECT.items() if sec==s]; sel=records(rs,ps)
            if not sel: line(s,'—',0,'—','—',0,'—'); continue
            peak=top(sel); pp=min(ps,key=lambda p:(-total(records(sel,[p])),p))
            a=[r for r in sel if r[:2]!=peak[:2]]; b=[r for r in sel if r[0]!=pp]
            line(s,peak[0]+'/'+peak[1],len(a),usd(total(a)) if a else '—',pp,len(b),usd(total(b)) if b else '—')
        table('Sector','WS056 scope (bundles kept whole)','Awards','Register total','Smallest','Median','Largest')
        for s in SECTORS:
            sel=records(rs,[p for p,(_,sec) in PROJECT.items() if sec==s])
            for code in sorted({r[3] for r in sel}):
                x=[r[-1] for r in sel if r[3]==code]
                line(s,('bundle: ' if '+' in code else '')+' + '.join(LABEL[i] for i in code.split('+')),len(x),usd(sum(x)),usd(min(x)),usd(median(x)),usd(max(x)))
        table('Water: basis for P151439/1671484 only','Single contract','Water total','Contract share of water total')
        water=records(rs,[p for p,(_,sec) in PROJECT.items() if sec=='water'])
        match=[r[-1] for r in water if r[:2]==('P151439','1671484')]
        need(match==[D('251207832.33')],'mismatched Los Merinos input')
        for basis,v in [('WB register (frozen)',match[0]),('Borrower FY2024 award (substitution)',D('161964713')),('Borrower FY2024 award + amendments (substitution)',D('165156662'))]:
            den=total(water)-match[0]+v; line(basis,usd(v),usd(den),pct(v,den))
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    root=Path(__file__).resolve().parent.parent
    print(render({p:(root/p).read_bytes() for p in PINS}),end='')
