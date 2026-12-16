
"""Verbindet die Testdatenbank mit dem Planungsalgorithmus."""

import sqlite3
from contextlib import closing
from datetime import date, datetime, time
from pathlib import Path

from .datenbank import lade_pruefungen, fehlende_angaben
from .modelle import Exam, Session
from .planung import schedule, validate, export
from .prioritaeten import hat_prioritaet


def konvertiere_pruefungen(pruefungen):
    exams = []
    offen = []

    for p in pruefungen:
        fehler = fehlende_angaben(p)

        if fehler:
            offen.append((
                str(p['pruefung_id']),
                ', '.join(fehler)
            ))
            continue

        exams.append(Exam(
            id=str(p['pruefung_id']),
            candidate=str(p['personen_id']),
            group=p['klasse'],
            subject=p['fach'],
            examiner=str(p['pruefer_id']),
            assessor=str(p['beisitz_id']),
            priority=hat_prioritaet(p['fach']),
            exam_day=date.fromisoformat(p['pruefungstag']),
            candidate_name=p['kandidat'] or '',
            examiner_name=p.get('pruefer_name') or '',
            assessor_name=p.get('beisitzer_name') or ''
        ))

    return exams, offen


def erstelle_halbtage(exams):
    sessions = []

    klassen = sorted({e.group for e in exams})
    klassentage = sorted({
        (e.group, e.exam_day) for e in exams
    })

    for klasse, tag in klassentage:
        nr = klassen.index(klasse) + 1

        for beginn, ende in [(8, 12), (13, 17)]:
            sessions.append(Session(
                start=datetime.combine(tag, time(beginn)),
                end=datetime.combine(tag, time(ende)),
                room=f'Demo-R{nr}',
                prep_room=f'Demo-V{nr}',
                group=klasse,
                chair=f'Demo-Vorsitz-{nr}',
                supervisor=f'Demo-JV-{nr}',
                prep_capacity=2
            ))

    return sessions


def main():
    projekt = Path(__file__).resolve().parents[2]
    datenbank = projekt / 'data' / 'planung_test.db'

    if not datenbank.is_file():
        raise FileNotFoundError('Testdatenbank fehlt.')

    uri = datenbank.as_uri() + '?mode=ro'

    with closing(sqlite3.connect(uri, uri=True)) as con:
        pruefungen = lade_pruefungen(con, '2026/27')

    exams, unvollstaendig = konvertiere_pruefungen(pruefungen)
    sessions = erstelle_halbtage(exams)

    plan, nicht_planbar = schedule(exams, sessions)

    offen = unvollstaendig + nicht_planbar
    konflikte = validate(plan)

    if konflikte:
        raise RuntimeError(konflikte)

    if len(plan) + len(offen) != len(pruefungen):
        raise RuntimeError('Prüfungsanzahl stimmt nicht.')

    ausgabe = Path(__file__).parent / 'ausgabe' / 'datenbank'
    ausgabe.mkdir(parents=True, exist_ok=True)

    export(plan, offen, ausgabe)

    print('--- RDP Planungsmodul V0.3 ---')
    print(f'Prüfungen aus Datenbank: {len(pruefungen)}')
    print(f'Vollständige Zuweisungen: {len(exams)}')
    print(f'Erfolgreich geplant: {len(plan)}')
    print(f'Unvollständige Zuweisungen: {len(unvollstaendig)}')
    print(f'Nicht einplanbar: {len(nicht_planbar)}')
    print(f'Offene Prüfungen gesamt: {len(offen)}')
    print(f'Konflikte im Prüfungsplan: {len(konflikte)}')
    print(f'Ausgabe: {ausgabe}')


if __name__ == '__main__':
    main()
