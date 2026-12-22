"""Negative and zero-vs-absent controls for the bounded receipt checker."""
import copy, json, unittest
from replay import FIELDS, HERE, digest, verify
class Controls(unittest.TestCase):
    def setUp(self):
        self.r=json.loads((HERE/"receipts.json").read_text())[0]
        self.k=(686,2022)
    def test_imputed_project_rejected(self):
        self.r["project_import_value_usd"]=0
        with self.assertRaises(AssertionError): verify(self.k,self.r)
    def test_partner_rejected(self):
        self.r["url"]=self.r["url"].replace("partnerCode=0","partnerCode=251")
        with self.assertRaises(AssertionError): verify(self.k,self.r)
    def test_absent_and_duplicate_rejected_even_if_hash_matches(self):
        for entries in ([],[{},{}]):
            raw=json.dumps({"count":len(entries),"data":entries}).encode()
            r=copy.deepcopy(self.r);r["raw_sha256"]=digest(raw)
            with self.assertRaises(AssertionError): verify(self.k,r,raw)
    def test_true_zero_preserved(self):
        r=copy.deepcopy(self.r)
        r["flags"].update(cifvalue=0,primaryValue=0)
        row=dict(r["flags"],reporterCode=686,period="2022",cmdCode="870240",flowCode="M",
                 partnerCode=0,partner2Code=0,customsCode="C00",motCode=0,typeCode="C",freqCode="A")
        raw=json.dumps({"count":1,"data":[row]}).encode()
        r["raw_sha256"]=digest(raw);r["canonical_data_sha256"]=digest(json.dumps([row],sort_keys=True,separators=(",",":")).encode())
        verify(self.k,r,raw)
if __name__=="__main__": unittest.main()
