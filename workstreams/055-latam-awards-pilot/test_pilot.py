import csv,json,unittest
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
P=Path(__file__).resolve().parent
def rows(s):
    with (P/s).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
class FrozenPilot(unittest.TestCase):
    def setUp(self):
        self.a=rows('awards.csv');self.m=rows('members.csv');self.s=json.loads((P/'summary.json').read_text()); self.k=lambda r:(r['project_id'],r['wb_contract_number'])
    def test_keys_and_calendars(self):
        self.assertEqual(len(set(map(self.k,self.a))),19)
        self.assertEqual(len({self.k(r)+(r['member_ordinal'],) for r in self.m}),28)
        self.assertTrue(all('2020-01-01'<=r['contract_signing_date']<='2023-12-31' and r['category'] in ('Works','Goods') for r in self.a))
    def test_reconciliation(self):
        by=defaultdict(list)
        for r in self.m:by[self.k(r)].append(Decimal(r['supplier_amount_usd']))
        self.assertEqual(set(by),set(map(self.k,self.a)))
        multi=0
        for r in self.a:
            v=by[self.k(r)]; self.assertEqual(len(v),int(r['members']));self.assertEqual(sum(v),Decimal(r['award_amount_usd']))
            if len(v)>1:multi+=1; self.assertEqual(len(set(v)),1)
        self.assertEqual(multi,9)
    def test_totals_and_waterfall(self):
        for p,s in self.s.items():
            self.assertEqual(s['source_supplier_rows'],s['retained_supplier_rows']+sum(s['excluded_rows_by_sequential_reason'].values()))
            v=[Decimal(r['award_amount_usd']) for r in self.a if r['project_id']==p]
            self.assertEqual(s['known_award_sum_usd'], f'{sum(v):.2f}' if v else None)
        self.assertIsNone(self.s['P165300']['known_award_sum_usd'])
    def test_withholding(self):
        s=[r for r in self.m if not r['supplier_name']]; self.assertEqual(len(s),3)
        self.assertTrue(all(not r['supplier_id'] and r['name_status']=='withheld_unconfirmed_or_person' for r in s))
        self.assertEqual(sum(not bool(r['supplier_name']) for r in self.m if r['project_id']=='P132515'),0)

