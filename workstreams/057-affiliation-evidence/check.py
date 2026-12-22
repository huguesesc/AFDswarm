"""Offline selection replay from complete checkout. Run: python3 workstreams/057-affiliation-evidence/check.py"""
import csv, hashlib
from decimal import Decimal
from pathlib import Path
ROOT = Path(__file__).resolve().parent
PINS = {
 'Africa': ('054-africa-awards-pilot','2d0b801ee8ffa7230c1342408ed999b777db5741','d96bbf7020099e1311a1e509f517b1369d7fad80'),
 'LatAm': ('055-latam-awards-pilot','2f30463ce049cac79c346846b3ce255ae93018b6','e801aacee2a0eed62be7c38a557dd2a719b331c5')}
def read(path, delim=',', pin=None):
 data=path.read_bytes()
 if pin: assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==pin, 'frozen source changed'
 return list(csv.DictReader(data.decode().splitlines(),delimiter=delim))
def key(x): return x['project_id'],x['wb_contract_number']
def main():
 found={}
 for region,(folder,ab,mb) in PINS.items():
  awards=read(ROOT.parent/folder/'awards.csv',pin=ab)
  members=read(ROOT.parent/folder/'members.csv',pin=mb)
  for multi in (False,True):
   pool=[a for a in awards if (int(a.get('source_member_count') or a['members'])>1)==multi]
   if not pool: continue
   a=sorted(pool,key=lambda x:(-Decimal(x['award_amount_usd']),key(x)))[0]
   group=[m for m in members if key(m)==key(a)]
   assert sum(Decimal(m['supplier_amount_usd']) for m in group)==Decimal(a['award_amount_usd'])
   for m in group: found[(region,*key(m),m['member_ordinal'])]=(a['contract_signing_date'],m['supplier_name'],m['supplier_country_code'],Decimal(m['supplier_amount_usd']))
 ev=read(ROOT/'evidence.tsv','\t')
 actual={(r['region'],*key(r),r['member_ordinal']):(r['award_signature'],r['supplier_label'],r['registered_country'],Decimal(r['source_allocation_usd'])) for r in ev}
 assert len(ev)==len(actual)==8 and actual==found
 assert len({key(r) for r in ev})==4
 assert sum(r['adjudication']=='MASKED_UNRESOLVED' for r in ev)==3
 assert all(r['verified_ultimate_ownership_at_signature']=='unknown' for r in ev)
 src=read(ROOT/'sources.tsv','\t'); ids={r['source'] for r in src}
 assert len(src)==len(ids)==13
 assert all(not r['sources'] or set(r['sources'].split(';'))<=ids for r in ev)
 assert sum(len(r['sha256_original_bytes'])==64 for r in src)==9
 print('PASS: four frozen files, four selected awards, eight matched rows, three masked; source references checked')
if __name__=='__main__': main()
