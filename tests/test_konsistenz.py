"""Konsistenz beim Ändern und Löschen (SB-07, Issue #7), nur mit erfundenen Daten.

Regel: Nach dem Löschen darf kein Verweis ins Leere zeigen. Entweder wird
abhängiges mitgelöscht (Teil eines Datensatzes) oder das Löschen wird abgelehnt
(etwas, das noch gebraucht wird).
"""
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = (ROOT / "backend" / "schema.sql").read_text(encoding="utf-8")


@pytest.fixture
def con():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    db.executescript("""
        INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27');
        INSERT INTO lehrperson (id, nachname, vorname, kuerzel) VALUES
            (1, 'Muster', 'Anna', 'MUA'), (2, 'Beispiel', 'Bernd', 'BEB'), (3, 'Test', 'Clara', 'TEC');
        INSERT INTO klasse (id, name, pruefungsjahr_id, vorsitz_id, jahrgangsvorstand_id)
            VALUES (1, '5XHWII', 1, 3, NULL);
        INSERT INTO kandidat (personen_id, nachname, vorname) VALUES ('90000000000001', 'Ausgedacht', 'Lena');
        INSERT INTO anmeldung (id, personen_id, klasse_id) VALUES (1, '90000000000001', 1);
        INSERT INTO pruefungsfach (id, anmeldung_id, art, feld, fach, pruefer_id, beisitz_id)
            VALUES (1, 1, 'muendlich', 'PM_SPF', 'BET/UFW', 1, 2);
        INSERT INTO jahresnote (anmeldung_id, kurzbezeichnung, note) VALUES (1, 'BPG_BET', 2);
        INSERT INTO diplomarbeit (id, titel, betreuer_id, pruefungsjahr_id) VALUES (1, 'Beispielprojekt', 1, 1);
        INSERT INTO anmeldung_diplomarbeit (anmeldung_id, diplomarbeit_id) VALUES (1, 1);
    """)
    yield db
    db.close()


def anzahl(con, tabelle):
    return con.execute(f"SELECT COUNT(*) FROM {tabelle}").fetchone()[0]


# --- Teil eines Datensatzes: wird mitgelöscht ---------------------------------------

def test_anmeldung_loeschen_loescht_faecher_noten_und_da_zuordnung(con):
    con.execute("DELETE FROM anmeldung WHERE id = 1")
    assert anzahl(con, "pruefungsfach") == 0
    assert anzahl(con, "jahresnote") == 0
    assert anzahl(con, "anmeldung_diplomarbeit") == 0
    assert anzahl(con, "diplomarbeit") == 1        # die Arbeit selbst bleibt (andere Teammitglieder)


def test_importlauf_loeschen_loescht_seine_meldungen(con):
    con.execute("INSERT INTO import_lauf (id, datei, zeitpunkt) VALUES (1, 'test.xlsx', '2026-12-15')")
    con.execute("INSERT INTO import_meldung (import_lauf_id, schwere, regel, text) VALUES (1, 'HINWEIS', 'R08', 'x')")
    con.execute("DELETE FROM import_lauf WHERE id = 1")
    assert anzahl(con, "import_meldung") == 0


# --- Noch gebraucht: Löschen wird abgelehnt -----------------------------------------

@pytest.mark.parametrize("sql", [
    "DELETE FROM lehrperson WHERE id = 1",          # Prüferin und Betreuerin
    "DELETE FROM lehrperson WHERE id = 2",          # Beisitzer
    "DELETE FROM lehrperson WHERE id = 3",          # Vorsitz der Klasse
    "DELETE FROM kandidat WHERE personen_id = '90000000000001'",   # hat noch eine Anmeldung
    "DELETE FROM klasse WHERE id = 1",              # hat noch Anmeldungen
    "DELETE FROM pruefungsjahr WHERE id = 1",       # hat noch Klassen
    "DELETE FROM diplomarbeit WHERE id = 1",        # ist noch einer Person zugeordnet
])
def test_loeschen_wird_abgelehnt_wenn_noch_verwendet(con, sql):
    with pytest.raises(sqlite3.IntegrityError):
        con.execute(sql)


@pytest.mark.parametrize("sql", [
    "UPDATE pruefungsfach SET pruefer_id = 99 WHERE id = 1",
    "UPDATE klasse SET vorsitz_id = 99 WHERE id = 1",
    "UPDATE diplomarbeit SET betreuer_id = 99 WHERE id = 1",
    "UPDATE anmeldung SET klasse_id = 99 WHERE id = 1",
])
def test_aendern_auf_nicht_vorhandenen_verweis_wird_abgelehnt(con, sql):
    with pytest.raises(sqlite3.IntegrityError):
        con.execute(sql)


def test_keine_verwaisten_verweise_nach_ablauf(con):
    """Typischer Ablauf: Anmeldung löschen, dann Kandidat, dann nicht mehr genutzte Lehrperson."""
    con.execute("DELETE FROM anmeldung WHERE id = 1")
    con.execute("DELETE FROM kandidat WHERE personen_id = '90000000000001'")
    con.execute("DELETE FROM lehrperson WHERE id = 2")      # war nur Beisitzer
    assert con.execute("PRAGMA foreign_key_check").fetchall() == []


# --- Oberfläche: Lehrperson, die Vorsitz einer Klasse ist ----------------------------

def test_oberflaeche_loescht_vorsitz_nicht_sondern_meldet_es(tmp_path, monkeypatch):
    # Eigene Datenbank und frisch geladene Module, ohne die anderen Tests zu beeinflussen
    monkeypatch.setenv("PM_DB", str(tmp_path / "konsistenz.db"))
    monkeypatch.syspath_prepend(str(ROOT / "backend"))
    monkeypatch.syspath_prepend(str(ROOT / "webapp"))
    vorher = set(sys.modules)
    alte_module = {n: sys.modules.pop(n) for n in ("app", "db") if n in sys.modules}
    try:
        import db as webdb
        import app as webapp
        webdb.initialisieren()
        c = sqlite3.connect(webdb.DB_PFAD)
        c.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
        c.execute("INSERT INTO lehrperson (id, nachname, vorname, kuerzel) VALUES (7, 'Vorsitz', 'Eva', 'VOE')")
        c.execute("INSERT INTO klasse (id, name, pruefungsjahr_id, vorsitz_id) VALUES (1, '5XHWII', 1, 7)")
        c.commit()
        c.close()
        webapp.app.config["TESTING"] = True
        r = webapp.app.test_client().post("/lehrpersonen", data={"aktion": "loeschen", "id": "7"},
                                          follow_redirects=True)
        assert r.status_code == 200
        assert "Kann nicht gelöscht werden" in r.get_data(as_text=True)
        c = sqlite3.connect(webdb.DB_PFAD)
        assert c.execute("SELECT COUNT(*) FROM lehrperson WHERE id = 7").fetchone()[0] == 1
        c.close()
    finally:
        for n in set(sys.modules) - vorher:      # alles, was dieser Test neu geladen hat, wieder entfernen
            sys.modules.pop(n, None)
        for n in ("app", "db"):
            sys.modules.pop(n, None)
        sys.modules.update(alte_module)
