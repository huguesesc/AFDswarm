"""Offline checks, runnable with python3 -m unittest discover -s workstreams/063-sector-comparison."""
import unittest
from replay import ingest, render, dist, top, PINS, PROJECT, D, Path

class Checks(unittest.TestCase):
    def setUp(self):
        root=Path(__file__).resolve().parent.parent
        self.raw={k:(root/k).read_bytes() for k in PINS}
    def test_golden_tables(self):
        self.assertEqual(render(self.raw),Path(__file__).with_name('TABLES.md').read_text())
    def test_scope(self):
        rows=ingest(self.raw)
        self.assertEqual(len(rows),134)
        gw=[r for r in rows if r[2] in ('Goods','Works')]
        self.assertEqual(len(gw),65)
        self.assertEqual({p for p in PROJECT if not any(r[0]==p for r in gw)},{'P145559','P165300'})
        self.assertEqual(dist([])[1],'—')
    def test_duplicate_award_and_drift(self):
        raw=self.raw.copy(); k=next(iter(PINS))
        raw[k]+=raw[k].splitlines(keepends=True)[1]
        with self.assertRaisesRegex(ValueError,'changed source'): ingest(raw)
        with self.assertRaisesRegex(ValueError,'duplicate award'): ingest(raw,False)
    def test_missing_stage(self):
        raw=self.raw.copy(); k=list(PINS)[-1]; raw[k]=b''.join(raw[k].splitlines(keepends=True)[:-1])
        with self.assertRaisesRegex(ValueError,'missing or wrong stage'): ingest(raw,False)
    def test_ties_and_median(self):
        rows=[('P',str(a),'Goods','E',D(n)) for a,n in [(2,'2.02'),(1,'2.02'),(3,'1.01'),(4,'1.01')]]
        self.assertEqual(top(rows)[1],'1'); self.assertEqual(dist(rows)[3],'1.515')
