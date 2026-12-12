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
    def test_exam_day(self):
        a = self.p[0]
        falscher_tag = a.start.date() + timedelta(days=1)

        pruefung = replace(a.exam, exam_day=falscher_tag)
        termin = replace(a, exam=pruefung)

        self.assertIn(
            'Falscher Prüfungstag',
            conflicts(termin, [])
        )

    def test_schedule_exam_day(self):
        pruefung = replace(
            self.e[0],
            exam_day=self.s[0].start.date() + timedelta(days=1)
        )

        plan, offen = schedule([pruefung], self.s)

        self.assertEqual(len(plan), 1)
        self.assertFalse(offen)
        self.assertEqual(
            plan[0].start.date(),
            pruefung.exam_day
        )

    
    def test_religion_priority(self):
        from backend.planung.prioritaeten import hat_prioritaet

        self.assertTrue(hat_prioritaet('RISL'))
        self.assertTrue(hat_prioritaet('RGOR'))
        self.assertTrue(hat_prioritaet('Evangelische Religion'))

    def test_no_religion_priority(self):
        from backend.planung.prioritaeten import hat_prioritaet

        self.assertFalse(hat_prioritaet('RKAT'))
        self.assertFalse(hat_prioritaet('Katholische Religion'))
        self.assertFalse(hat_prioritaet('Religion'))
        self.assertFalse(hat_prioritaet('Mathematik'))

    def test_priority_scheduling(self):
        normal = replace(
            self.e[0],
            id='A',
            candidate='Kandidat-A',
            priority=False
        )

        religion = replace(
            self.e[0],
            id='Z',
            candidate='Kandidat-B',
            subject='RISL',
            priority=True
        )

        plan, offen = schedule([normal, religion], self.s)

        self.assertEqual(len(plan), 2)
        self.assertFalse(offen)
        self.assertEqual(plan[0].exam.id, 'Z')




if __name__=='__main__': unittest.main()
