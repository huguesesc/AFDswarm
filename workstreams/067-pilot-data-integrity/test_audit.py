"""Run from repository root: python3 -m unittest discover -s workstreams/067-pilot-data-integrity"""
import copy,json,unittest
from pathlib import Path
from audit import PINS,audit
class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.d={p:Path(p).read_bytes() for p in PINS}
    def mutated(self,n,name,edit,verify=False):
        d=self.d.copy();p=next(p for p in d if '/'+n+'-' in p and p.endswith('/'+name));d[p]=edit(d[p])
        with self.assertRaises(ValueError):audit(d,verify=verify)
    def test_reference(self):
        out=audit(self.d);self.assertEqual(out,json.loads(Path(__file__).with_name('results.json').read_text()))
    def test_duplicate(self):self.mutated('055','awards.csv',lambda b:b+b.splitlines(keepends=True)[1])
    def test_join_missing(self):self.mutated('056','decisions.tsv',lambda b:b''.join(b.splitlines(keepends=True)[:-1]))
    def test_cent_mismatch(self):self.mutated('055','awards.csv',lambda b:b.replace(b'251207832.33',b'251207832.34'))
    def test_source_drift(self):self.mutated('055','members.csv',lambda b:b+b'\n',True)
