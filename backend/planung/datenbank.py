
"""Lesender Zugriff auf die gemeinsame SQLite-Datenbank."""

import argparse
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path


def lade_pruefungen(verbindung, pruefungsjahr):
    spalten = {z[1] for z in verbindung.execute(
        'PRAGMA table_info(pruefungsfach)'
    )}

    tag = 'pf.pruefungstag' if 'pruefungstag' in spalten else 'NULL'

    abfrage = f'''
        SELECT pf.id AS pruefung_id,
               kd.personen_id,
               kd.vorname || ' ' || kd.nachname AS kandidat,
               k.name AS klasse,
               pf.fach, pf.feld,
               pf.pruefer_id, pf.beisitz_id,
               p.vorname || ' ' || p.nachname AS pruefer_name,
               b.vorname || ' ' || b.nachname AS beisitzer_name,
               {tag} AS pruefungstag
        FROM pruefungsfach pf
        JOIN anmeldung a ON pf.anmeldung_id = a.id
        JOIN kandidat kd ON a.personen_id = kd.personen_id
        JOIN klasse k ON a.klasse_id = k.id
        JOIN pruefungsjahr j ON k.pruefungsjahr_id = j.id
        LEFT JOIN lehrperson p ON pf.pruefer_id = p.id
        LEFT JOIN lehrperson b ON pf.beisitz_id = b.id
        WHERE pf.art = 'muendlich' AND j.bezeichnung = ?
        ORDER BY k.name, pf.id
    '''

    cursor = verbindung.execute(abfrage, (pruefungsjahr,))
    namen = [spalte[0] for spalte in cursor.description]

    return [dict(zip(namen, zeile)) for zeile in cursor]


def fehlende_angaben(pruefung):
    fehler = []

    if pruefung['pruefer_id'] is None:
        fehler.append('Prüfer fehlt')

    if pruefung['beisitz_id'] is None:
        fehler.append('Beisitzer fehlt')

    if (pruefung['pruefer_id'] is not None
            and pruefung['pruefer_id'] == pruefung['beisitz_id']):
        fehler.append('Prüfer und Beisitzer identisch')

    try:
        date.fromisoformat(pruefung['pruefungstag'] or '')
    except (ValueError, TypeError):
        fehler.append('Prüfungstag fehlt oder ist ungültig')

    return fehler


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', type=Path, required=True)
    parser.add_argument('--jahr', required=True)
    args = parser.parse_args()

    if not args.db.is_file():
        raise SystemExit('Datenbank nicht gefunden.')

    uri = args.db.resolve().as_uri() + '?mode=ro'

    with closing(sqlite3.connect(uri, uri=True)) as con:
        pruefungen = lade_pruefungen(con, args.jahr)

    offen = [p for p in pruefungen if fehlende_angaben(p)]

    print(f'Mündliche Prüfungen: {len(pruefungen)}')
    print(f'Vollständige Zuweisungen: {len(pruefungen) - len(offen)}')
    print(f'Unvollständige oder ungültige Zuweisungen: {len(offen)}')
