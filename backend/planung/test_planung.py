import unittest
from dataclasses import replace
from datetime import timedelta
from planung import *
class Tests(unittest.TestCase):
    def setUp(self): self.e,self.s,self.u=demo(); self.p,self.o=schedule(self.e,self.s,self.u)
    def test_complete(self): self.assertEqual(len(self.p),60); self.assertFalse(self.o)
    def test_valid(self): self.assertFalse(validate(self.p,self.u))
    def test_room(self):
        a=self.p[0]; b=replace(a,exam=replace(a.exam,id='X',candidate='X')); self.assertIn('Raum doppelt',conflicts(b,[a]))
    def test_candidate(self):
        a=self.p[0]; b=replace(a,exam=replace(a.exam,id='X')); self.assertIn('Kandidat doppelt',conflicts(b,[a]))
    def test_commission(self):
        a=self.p[0]; b=replace(a,exam=replace(a.exam,id='X')); self.assertIn('Kommission doppelt',conflicts(b,[a]))
    def test_unavailable(self):
        a=self.p[0]; self.assertIn('Lehrperson nicht verfügbar',conflicts(a,[],[(a.exam.examiner,a.start,a.end)]))
    def test_no_capacity(self): self.assertEqual(len(schedule(self.e,[])[1]),60)
    def test_duplicate(self):
        with self.assertRaises(ValueError): schedule([self.e[0]]*2,self.s)
    def test_prep_capacity(self):
        a=self.p[0]; b=replace(a,exam=replace(a.exam,id='X'),session=replace(a.session,prep_capacity=1)); self.assertIn('Vorbereitungskapazität überschritten',conflicts(b,[a]))
    def test_export(self):
        import tempfile
        from openpyxl import load_workbook
        with tempfile.TemporaryDirectory() as d:
            export(self.p,self.o,Path(d)); w=load_workbook(Path(d)/'pruefungsplan.xlsx'); self.assertEqual(w['Gesamtplan'].max_row,61); w.close(); self.assertIn('60 geplant',(Path(d)/'vorschau.html').read_text())
if __name__=='__main__': unittest.main()
