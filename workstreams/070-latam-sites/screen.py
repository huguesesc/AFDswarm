import argparse, collections, hashlib, json, pathlib, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
API='https://opendata.afd.fr/api/explore/v2.1/catalog/datasets/les-projets-de-l-afd/records'
def seq(v): return v if isinstance(v,list) else ([] if v is None else [v])
def run(code,archive,replay):
    off=0;rows=[];receipts=[]
    while True:
        url=API+'?'+urllib.parse.urlencode(dict(select='iati_identifier,recipient_country_code,title_narrative,sector_code,date,min_concours_annee_signature',where="recipient_country_code='%s'" % code,order_by='iati_identifier',limit=100,offset=off))
        fn=archive/f'{code}-{off}.json'
        if replay: data=fn.read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=45) as res: data=res.read()
            fn.write_bytes(data)
        batch=json.loads(data); receipts.append(dict(url=url,sha256=hashlib.sha256(data).hexdigest(),nbytes=len(data)))
        rows+=batch['results'];off=len(rows)
        if off>=batch['total_count']:break
        assert batch['results']
    assert len(rows)==batch['total_count']
    only=[r for r in rows if set(seq(r['recipient_country_code']))=={code}]
    # Schema labels date "Date de commencement": administrative activity start, not construction start.
    dated=[r for r in only if r['date'] and str(r['date'])[:4].isdigit() and int(str(r['date'])[:4])<=2026]
    undated=[r for r in only if not r['date']]
    keys=[r['iati_identifier'] for r in dated];assert len(set(keys))==len(keys)
    assert len({r['iati_identifier'] for r in only})==len(only)
    groups={};pub={}
    for group,prefixes in [('energy',{'230','231','232','233','234','235','236'}),('transport',{'210'}),('water',{'140'})]:
        pop=[r for r in dated if any(str(x)[:3] in prefixes for x in seq(r['sector_code']))]
        groups[group]=len(pop)
        pub[group]=[(r['iati_identifier'],r['title_narrative'],r['date']) for r in pop]
    return code,dict(contains_country=len(rows),sole_country=len(only),dated_eligible=len(dated),undated=len(undated),sector_counts=groups,receipts=receipts),pub
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('archive',type=pathlib.Path);p.add_argument('--replay',action='store_true');p.add_argument('--titles',action='store_true');a=p.parse_args();a.archive.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool: r=list(pool.map(lambda c:run(c,a.archive,a.replay),('CO','BR','EC','PE')))
    print(json.dumps({c:(t if a.titles else summ) for c,summ,t in r},ensure_ascii=False,sort_keys=True,indent=2))
