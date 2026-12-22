import json, tempfile, unittest, zipfile
from pathlib import Path
from probe import TARGETS, norm
from check_bulk import check
HERE=Path(__file__).parent
class TestEvidence(unittest.TestCase):
 def test_exact_only(self):
    self.assertEqual(norm(" FR-3-Cal100301 "),"CAL100301")
    self.assertNotIn(norm("CAL100301A"),TARGETS)
    self.assertNotIn(norm("OTHER-CAL1003"),TARGETS)
 def test_snapshot(self):
    d=json.loads((HERE/"provider.json").read_text())
    self.assertEqual(sum(a[2] for a in d["agencies"]),d["denominator_all_agencies"])
    self.assertEqual(d["denominator_all_agencies"],58)
    self.assertIn(["3","Agence française de développement",13],d["agencies"])
    self.assertEqual(d["nonempty_reported_crs_id"],58)
    self.assertEqual(d["nonempty_donor_project_number"],17)
    rows=d["matching_provider_rows"]
    self.assertEqual(len(rows),5)
    self.assertEqual({r["code_agence"] for r in rows},{"3"})
    self.assertEqual(len({r["num_identification_snpc"] for r in rows}),5)
    self.assertEqual({r["numero_de_projet"] for r in rows},TARGETS-{"CAL1003","CAL1004"})
    row=next(r for r in rows if r["numero_de_projet"]=="CAL100301")
    self.assertIsNone(row["engagements_k_eur"]);self.assertEqual(row["montant_verse_k_eur"],25000)
 def test_optional_reader_rejects_wrong_or_unrelated_rows(self):
    hdr="Year|DonorName|RecipientName|AgencyName|AgencyCode|ProjectNumber|CrsID|USD_Commitment|USD_Disbursement\n"
    r="2023|France|Albania|A|3|CAL100301|id1||2\n"
    with tempfile.TemporaryDirectory() as tmp:
     p=Path(tmp)/"synthetic.zip"
     with zipfile.ZipFile(p,"w") as z:z.writestr("archive.txt",hdr+r+r.replace("Albania","Niger")+r.replace("CAL100301","CAL100301X"))
     ans=check(p);self.assertEqual(ans["n"],2);self.assertEqual(len(ans["matches"]),1)
     with zipfile.ZipFile(p,"w") as z:z.writestr("archive.txt",hdr+r.replace("2023","2022"))
     with self.assertRaises(ValueError):check(p)
if __name__=="__main__":unittest.main()
