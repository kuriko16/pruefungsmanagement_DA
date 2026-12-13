"""Prüft das Datenmodell Version 1 (backend/schema.sql) mit erfundenen Daten."""
import sqlite3
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = (ROOT / "backend" / "schema.sql").read_text(encoding="utf-8")


@pytest.fixture
def con():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    yield db
    db.close()


def spalten(con, tabelle):
    return {z[1] for z in con.execute(f"PRAGMA table_info({tabelle})")}


def test_neue_spalten_in_pruefungsfach(con):
    assert {"pruefungstag", "note_jn"} <= spalten(con, "pruefungsfach")


def test_bestehende_spalten_unveraendert(con):
    assert {"id", "anmeldung_id", "art", "feld", "fach", "pruefer_id", "beisitz_id",
            "note_mp", "note_gn"} <= spalten(con, "pruefungsfach")


def test_themengebiet_je_jahr_und_fach_eindeutig(con):
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    con.execute("INSERT INTO themengebiet (pruefungsjahr_id, fach, nr, titel) VALUES (1, 'Religion', 1, 'Ethik und Moral')")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO themengebiet (pruefungsjahr_id, fach, nr, titel) VALUES (1, 'Religion', 2, 'Ethik und Moral')")


def test_themengebiet_braucht_gueltiges_pruefungsjahr(con):
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO themengebiet (pruefungsjahr_id, fach, nr, titel) VALUES (99, 'Religion', 1, 'X')")


def test_schema_mehrfach_ausfuehrbar(con):
    # Import und Oberfläche führen das Schema bei jedem Start erneut aus
    con.executescript(SCHEMA)


def test_alte_datenbank_v0_wird_von_der_oberflaeche_ergaenzt(tmp_path, monkeypatch):
    """Eine Datenbank, die noch mit Version 0 angelegt wurde, funktioniert weiter."""
    import sys
    sys.path.insert(0, str(ROOT))
    # Version 0 nachbauen: die zwei neuen Spalten weglassen
    zeilen = [z for z in SCHEMA.splitlines()
              if not z.strip().startswith(("pruefungstag  TEXT", "note_jn       REAL"))]
    v0 = "\n".join(z.replace("note_gn       REAL,", "note_gn       REAL") for z in zeilen)
    pfad = tmp_path / "alt.db"
    alt = sqlite3.connect(pfad)
    alt.executescript(v0)
    assert "note_jn" not in spalten(alt, "pruefungsfach")
    alt.close()

    from webapp import db as webdb
    monkeypatch.setattr(webdb, "DB_PFAD", pfad)
    webdb.initialisieren()
    neu = sqlite3.connect(pfad)
    assert {"pruefungstag", "note_jn"} <= spalten(neu, "pruefungsfach")
    neu.close()


# --- Version 1.1: Prüfungskommission je Klasse -------------------------------------

def test_klasse_hat_vorsitz_und_jahrgangsvorstand(con):
    assert {"vorsitz_id", "jahrgangsvorstand_id"} <= spalten(con, "klasse")


def test_kommission_nur_mit_lehrpersonen_aus_den_stammdaten(con):
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    con.execute("INSERT INTO lehrperson (id, nachname, vorname, kuerzel) VALUES (1, 'Muster', 'Anna', 'MUA')")
    con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id, vorsitz_id, jahrgangsvorstand_id) "
                "VALUES (1, '5XHWII', 1, 1, NULL)")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("UPDATE klasse SET jahrgangsvorstand_id = 99 WHERE id = 1")


def test_alte_datenbank_bekommt_kommissionsspalten(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT))
    zeilen = [z for z in SCHEMA.splitlines()
              if not z.strip().startswith(("vorsitz_id", "jahrgangsvorstand_id"))]
    pfad = tmp_path / "alt.db"
    alt = sqlite3.connect(pfad)
    alt.executescript("\n".join(zeilen))
    assert "vorsitz_id" not in spalten(alt, "klasse")
    alt.close()
    from webapp import db as webdb
    monkeypatch.setattr(webdb, "DB_PFAD", pfad)
    webdb.initialisieren()
    neu = sqlite3.connect(pfad)
    assert {"vorsitz_id", "jahrgangsvorstand_id"} <= spalten(neu, "klasse")
    neu.close()
