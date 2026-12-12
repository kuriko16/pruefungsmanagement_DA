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

    
    def test_move_valid(self):
        from backend.planung.anpassungen import termin_verschieben

        plan, _ = schedule([self.e[0]], self.s)
        a = plan[0]

        neuer_beginn = a.start + timedelta(minutes=60)

        neuer_plan = termin_verschieben(
            plan, a.exam.id, a.session,
            neuer_beginn, self.s
        )

        self.assertEqual(neuer_plan[0].start, neuer_beginn)
        self.assertNotEqual(plan[0].start, neuer_beginn)

    def test_move_conflict(self):
        from backend.planung.anpassungen import termin_verschieben

        plan, _ = schedule(
            [self.e[0], self.e[2]], self.s
        )

        a, b = plan

        with self.assertRaisesRegex(ValueError, 'Raum doppelt'):
            termin_verschieben(
                plan, b.exam.id, a.session,
                a.start, self.s
            )

    def test_move_outside_session(self):
        from backend.planung.anpassungen import termin_verschieben

        a = self.p[0]

        with self.assertRaisesRegex(ValueError, 'Außerhalb'):
            termin_verschieben(
                self.p, a.exam.id, a.session,
                a.session.end, self.s
            )

    def test_move_unknown_exam(self):
        from backend.planung.anpassungen import termin_verschieben

        a = self.p[0]

        with self.assertRaises(ValueError):
            termin_verschieben(
                self.p, 'UNBEKANNT', a.session,
                a.start, self.s
            )

    def test_halbtag_export(self):
        from openpyxl import Workbook
        from backend.planung.excel_export import ergaenze_halbtage

        wb = Workbook()

        ergaenze_halbtage(wb, self.p)

        blaetter = [
            ws for ws in wb.worksheets
            if ws.title.startswith('HT_')
        ]

        self.assertTrue(blaetter)

        anzahl = sum(
            ws.max_row - 10 for ws in blaetter
        )

        self.assertEqual(anzahl, len(self.p))

        wb.close()

    
    def test_display_names(self):
        a = self.p[0]

        pruefung = replace(
            a.exam,
            candidate_name='Max Muster',
            examiner_name='Thomas Beispiel',
            assessor_name='Anna Beispiel'
        )

        termin = replace(a, exam=pruefung)
        daten = rows([termin])[0]

        self.assertEqual(daten[2], 'Max Muster')
        self.assertEqual(daten[10], 'Thomas Beispiel')
        self.assertEqual(daten[11], 'Anna Beispiel')

    def test_identical_names(self):
        a = self.p[0]

        erste = replace(
            a.exam,
            id='A',
            candidate='1001',
            candidate_name='Max Muster'
        )

        zweite = replace(
            a.exam,
            id='B',
            candidate='1002',
            candidate_name='Max Muster'
        )

        termin_a = replace(a, exam=erste)
        termin_b = replace(a, exam=zweite)

        self.assertNotIn(
            'Kandidat doppelt',
            conflicts(termin_b, [termin_a])
        )






if __name__=='__main__': unittest.main()
