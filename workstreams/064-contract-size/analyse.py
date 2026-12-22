"""064: descriptive size / local-registration pilot. Python 3, standard library only."""
import csv, hashlib, io, json
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean
SOURCES=['054-africa-awards-pilot','055-latam-awards-pilot']
J='059-joint-ventures/results.json'
def cents(v):
    n=Decimal(v)*100
    assert n==n.to_integral_value()
    return int(n)
def group(ms, country):
    assert country
    known=set(c for c in ms if c)
    if '' in ms: return 'unknown_only' if not known else ('local_and_unknown' if country in known else 'foreign_and_unknown')
    return 'mixed' if country in known and len(known)>1 else 'local_only' if country in known else 'foreign_only'
def split(rows):
    # ties crossing rank (n+1)/2: omit entire tie group
    r=sorted(rows,key=lambda a:a[2]); n=len(r);lo=[];hi=[]; mid=[]; i=0
    while i<n:
        j=i+1
        while j<n and r[j][2]==r[i][2]: j+=1
        a=r[i:j]; (lo if 2*j < n+1 else hi if 2*(i+1)>n+1 else mid).extend(a)
        i=j
    return lo,hi,mid
def pack(rows):
    N=len(rows); c=Counter(x[3] for x in rows); v=sum(x[2] for x in rows)
    low={'local_only','mixed','local_and_unknown'}; high=low|{'foreign_and_unknown','unknown_only'}
    eligible=lambda ks: [r for r in rows if r[3] in ks]
    p=lambda k,d:round(100*k/d,3) if d else None
    return {'n':N,'classes':dict(sorted(c.items())),'register_usd':f'{Decimal(v)/100:.2f}',
            'at_least_one_local_n_bounds':[len(eligible(low)),len(eligible(high))],
            'presence_pct_bounds':[p(len(eligible(k)),N) for k in [low,high]],
            'whole_award_value_exposure_pct_bounds':[p(sum(x[2] for x in eligible(k)),v) for k in [low,high]]}
def contrast(lo,hi):
    if not lo or not hi:return None
    a,b=pack(lo)['at_least_one_local_n_bounds'],pack(hi)['at_least_one_local_n_bounds']
    return [100*(b[0]/len(hi)-a[1]/len(lo)),100*(b[1]/len(hi)-a[0]/len(lo))]
def analyse(rows):
    units={}; lower=[];upper=[];diff=[]
    for p in ['P120014','P145559','P156186','P132515','P151439','P165300']:
        rr=[r for r in rows if r[0]==p]; out={'all':pack(rr)}
        if len(rr)>=4:
            l,h,m=split(rr);c=contrast(l,h);lower+=l;upper+=h
            if c:diff.append(c)
            out.update({'low':pack(l),'high':pack(h),'omitted_middle':len(m),'high_minus_low_pp_bounds':None if c is None else [round(v,3) for v in c]})
        units[p]=out
    labels=['<100k','100k-<1m','1m-<10m','>=10m']
    bins=[[] for _ in labels]
    for x in rows: bins[sum(x[2]>=v for v in [10000000,100000000,1000000000])].append(x)
    return {'pooled':pack(rows),'project':units,'fixed_bins':dict(zip(labels,map(pack,bins))),'eligible_projects_for_contrast':len(diff),'pooled_low':pack(lower),'pooled_high':pack(upper),'equal_project_high_minus_low_pp_bounds':[round(mean([x[i] for x in diff]),3) for i in range(2)] if diff else None}
def run(read):
    jbytes=read(J)
    assert hashlib.sha1(b'blob '+str(len(jbytes)).encode()+b'\0'+jbytes).hexdigest()=='aa3cedc2ab27e51f5081fc646f327263e7858fe5', '059 ledger changed'
    j=json.loads(jbytes);allrows=[];flags=Counter();pins={}
    for folder in SOURCES:
        k=folder[:3]; pair=[]
        for fn in ['awards.csv','members.csv']:
            path=folder+'/'+fn; b=read(path); h=hashlib.sha256(b).hexdigest();pins[path]=h
            assert h==j[k]['input_sha256_awards_members'][len(pair)], 'frozen source hash'
            pair.append(list(csv.DictReader(io.StringIO(b.decode('utf-8')))))
        awards,members=pair; kk=lambda v:(v['project_id'],v['wb_contract_number'])
        A={kk(r):r for r in awards};assert len(A)==len(awards)
        M=defaultdict(list)
        for m in members:M[kk(m)].append(m)
        assert set(A)==set(M)
        expected={(v['project'],v['contract']) for v in j[k]['groups']}
        assert {key for key,v in M.items() if len(v)>1}==expected,'JV groups'
        for key,a in A.items():
            ms=M[key]; assert len(ms)==len(set(m['member_ordinal'] for m in ms))==int(a.get('source_member_count') or a['members'])
            if not a['award_amount_usd']:flags['missing']+=1;continue
            w=cents(a['award_amount_usd']);assert w==sum(cents(m['supplier_amount_usd']) for m in ms)
            if w<=0:flags['nonpositive']+=1;continue
            allrows.append((*key,w,group([m['supplier_country_code'] for m in ms],a['borrower_country_code']),a.get('procurement_category') or a['category']))
    maxes={p:max(x[2] for x in allrows if x[0]==p) for p in {x[0] for x in allrows}}
    return {'source_sha256':pins,'excluded_amounts':{'missing':flags['missing'],'nonpositive':flags['nonpositive']},
            'observed':analyse(allrows),'goods_works':analyse([x for x in allrows if x[4].casefold() in {'goods','works'}]),
            'drop_project_maxima':analyse([x for x in allrows if x[2]<maxes[x[0]]]),
            'drop_los_merinos':analyse([x for x in allrows if x[:2]!=('P151439','1671484')])}
def tests():
    assert group(['KE','US'],'KE')=='mixed' and group(['US',''],'KE')=='foreign_and_unknown'
    assert group(['KE',''],'KE')=='local_and_unknown' and group([''],'KE')=='unknown_only'
    assert pack([('p','a',100,'unknown_only','Works')])['at_least_one_local_n_bounds']==[0,1]
    for v,ans in [([1,2,2,2,3,4],[1,2,3]),([1,2,3,4],[2,2,0]),([1,2,3,4,5],[2,2,1]),([4,4,4,4],[0,0,4])]:
        assert list(map(len,split([('p',str(i),x,'local_only','') for i,x in enumerate(v)])))==ans
if __name__=='__main__':
    tests();base=Path(__file__).resolve().parents[1]
    import sys
    result=run(lambda p:(base/p).read_bytes())
    if sys.argv[1:]==['--check']:
        assert result==json.loads(Path(__file__).with_name('results.json').read_bytes())
        print('PASS frozen inputs, JV keys, edge cases, four scenarios and complete saved output')
    elif not sys.argv[1:]:print(json.dumps(result,sort_keys=True,indent=2))
    else:raise SystemExit('use --check or no arguments')
