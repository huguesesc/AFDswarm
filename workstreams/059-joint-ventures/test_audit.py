import unittest
from copy import deepcopy
from audit import audit

class JVTests(unittest.TestCase):
    def setUp(self):
        k={"project_id":"X", "wb_contract_number":"1"}
        self.a=[dict(k, members="2", award_amount_usd="100.00")]
        self.m=[dict(k,member_ordinal=str(i+1),supplier_amount_usd=n,supplier_id="",supplier_country_code=z) for i,(n,z) in enumerate([("50","AA"),("50","BB")])]
    def test_equal_and_masked_not_duplicate(self):
        r=audit(self.a,self.m)
        self.assertEqual((r['naive_total_usd'],r['repeated_nonblank_ids_within_award'],r['unknown_multi_member_ids'],r['groups'][0]['equality']),('200.00',0,2,'exact'))
    def test_one_cent(self):
        self.m[0]['supplier_amount_usd']="50.01"; self.a[0]['award_amount_usd']="100.01"
        self.assertEqual(audit(self.a,self.m)['groups'][0]['equality'],'one_cent')
    def test_real_spread(self):
        self.m[0]['supplier_amount_usd']="55"; self.m[1]['supplier_amount_usd']="45"
        self.assertEqual(audit(self.a,self.m)['groups'][0]['spread_usd'],'10.00')
    def test_invalid(self):
        for error in ['dup_award','dup_ordinal','unmatched','wrong_total','negative','wrong_count','fractional_cent']:
            with self.subTest(error=error):
                a,m=deepcopy(self.a),deepcopy(self.m)
                if error=='dup_award': a+=deepcopy(a)
                if error=='dup_ordinal': m[1]['member_ordinal']='1'
                if error=='unmatched': m[1]['wb_contract_number']='3'
                if error=='wrong_total': a[0]['award_amount_usd']='200'
                if error=='negative': m[0]['supplier_amount_usd']='-50'
                if error=='wrong_count': a[0]['members']='1'
                if error=='fractional_cent': m[0]['supplier_amount_usd']='50.001'
                with self.assertRaises(ValueError): audit(a,m)
    def test_known_duplicate_id_surfaced(self):
        for x in self.m:x['supplier_id']='X'
        self.assertEqual(audit(self.a,self.m)['repeated_nonblank_ids_within_award'],1)
    def test_single_consortium_rows_not_split(self):
        self.m=self.m[:1];self.a[0]['members']='1';self.a[0]['award_amount_usd']='50'
        self.m[0]['supplier_name']='Group A & B'
        self.assertEqual(audit(self.a,self.m)['multi_awards'],0)
if __name__=='__main__': unittest.main()
