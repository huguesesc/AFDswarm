"""Offline fixtures verify grain, fail-closed filters and publication safeguards."""
import copy, unittest
from decimal import Decimal
import pilot
P="P120014"
def row(**change):
    r=dict(project_id=P,borrower_country_code="KE",wb_contract_number="1",supplier_id="9000",supplier="Synthetic person (must never be published)",supplier_country_code="KE",supplier_contract_amount_usd=Decimal("1.10"),borrower_contract_reference_number="KE-MOE-12345-CW-RFB",contract_signing_date="31-Dec-2023",procurement_category="Works",procurement_method="Request for Bids")
    return dict(r,**change)
def go(*items):return pilot.one(P,{"count":len(items),"data":list(items)})
class Test(unittest.TestCase):
    def test_mix(self):
        x=row();a,m,c=go(x,copy.deepcopy(x),row(supplier_id="9010",supplier_contract_amount_usd=Decimal("0.24")))
        self.assertEqual(c["duplicate_full_rows"],1);self.assertEqual(a[0][9],"1.34"); self.assertEqual(len(m),2);self.assertTrue(all(not t[3] and not t[4] for t in m))
    def test_scoped_query(self):
        for payload in ({"count":2,"data":[row()]},{"count":1,"data":[row(project_id="POTHER")]},{"count":1,"data":[row(borrower_country_code="ZZ")]}):
            with self.assertRaises(ValueError):pilot.one(P,payload)
    def test_conflict_and_missing(self):
        for x in (row(supplier_contract_amount_usd=None),row(supplier_id=None),row(contract_signing_date="bad")):
            self.assertFalse(go(x)[0])
        for x in (row(supplier_contract_amount_usd=2),row(supplier_id="222",contract_signing_date="01-Jan-2024"),row(supplier_id="222",procurement_category="Goods")): self.assertFalse(go(row(),x)[0])
    def test_window_flags(self):
        a,m,c=go(row(contract_signing_date="31-Dec-2019",wb_contract_number="0"),row(supplier_contract_amount_usd=0),row(wb_contract_number="2",contract_signing_date="01-Jan-2020"))
        self.assertEqual(c["outside_window_rows"],1);self.assertEqual(len(a),2);self.assertEqual(a[0][10],1)
    def test_sensitive_ref(self):
        self.assertEqual(go(row(borrower_contract_reference_number="Non-reference text"))[0][0][4],"")
if __name__=="__main__": unittest.main()
