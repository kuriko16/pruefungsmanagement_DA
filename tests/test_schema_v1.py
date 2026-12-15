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


def schema_ohne(spalten_anfaenge):
    """Älteren Schemastand nachbauen: Spaltenzeilen entfernen und das Komma
    der jeweils letzten Spalte vor ');' wegnehmen."""
    import re
    zeilen = [z for z in SCHEMA.splitlines() if not z.strip().startswith(tuple(spalten_anfaenge))]
    text = "\n".join(zeilen)
    # Komma vor optionalem Kommentar am Ende der letzten Spaltenzeile vor ");" entfernen
    return re.sub(r",(\s*(?:--[^\n]*)?\n\s*\);)", r"\1", text)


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
    v0 = schema_ohne(["schulform", "CHECK (schulform", "frueh_einplanen", "pruefungstag  TEXT", "note_jn       REAL", "quelle_", "vorsitz_id", "jahrgangsvorstand_id",
                      "personen_id   TEXT,", "import_lauf_id INTEGER", "note_da       INTEGER"])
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
    pfad = tmp_path / "alt.db"
    alt = sqlite3.connect(pfad)
    alt.executescript(schema_ohne(["vorsitz_id", "jahrgangsvorstand_id", "schulform", "CHECK (schulform"]))
    assert "vorsitz_id" not in spalten(alt, "klasse")
    alt.close()
    from webapp import db as webdb
    monkeypatch.setattr(webdb, "DB_PFAD", pfad)
    webdb.initialisieren()
    neu = sqlite3.connect(pfad)
    assert {"vorsitz_id", "jahrgangsvorstand_id"} <= spalten(neu, "klasse")
    neu.close()


# --- Version 1.2: Notenformel BET/UFW und Wünsche aus dem Import (PR #55) ----------

from fractions import Fraction
import itertools

sys_pfad = str(ROOT / "backend")


def erwartete_note(bet, ufw):
    """Vorgabe wörtlich: 2/6*BET + 4/6*UFW, ab ,6 aufrunden, sonst abrunden."""
    wert = Fraction(2, 6) * bet + Fraction(4, 6) * ufw
    ganz = int(wert)
    return ganz + 1 if wert - ganz >= Fraction(6, 10) else ganz


@pytest.mark.parametrize("bet,ufw", list(itertools.product(range(1, 6), repeat=2)))
def test_formel_bet_ufw_python(bet, ufw):
    import sys
    sys.path.insert(0, sys_pfad)
    from noten import note_bet_ufw
    assert note_bet_ufw(bet, ufw) == erwartete_note(bet, ufw)


def test_formel_beispiele():
    import sys
    sys.path.insert(0, sys_pfad)
    from noten import note_bet_ufw
    assert note_bet_ufw(1, 2) == 2      # 1,67 -> aufrunden
    assert note_bet_ufw(2, 1) == 1      # 1,33 -> abrunden
    assert note_bet_ufw(3, 3) == 3
    with pytest.raises(ValueError):
        note_bet_ufw(0, 3)
    with pytest.raises(ValueError):
        note_bet_ufw(2.5, 3)


def test_formel_bet_ufw_in_der_datenbank_gleich_wie_python(con):
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id) VALUES (1, '5XHWII', 1)")
    nr = 0
    for bet, ufw in itertools.product(range(1, 6), repeat=2):
        nr += 1
        pid = f"9{nr:013d}"
        con.execute("INSERT INTO kandidat (personen_id, nachname, vorname) VALUES (?, 'Test', 'Person')", (pid,))
        con.execute("INSERT INTO anmeldung (id, personen_id, klasse_id) VALUES (?, ?, 1)", (nr, pid))
        con.execute("INSERT INTO jahresnote (anmeldung_id, kurzbezeichnung, note) VALUES (?, 'BPG_BET', ?)", (nr, bet))
        con.execute("INSERT INTO jahresnote (anmeldung_id, kurzbezeichnung, note) VALUES (?, 'BPG_UFW', ?)", (nr, ufw))
    for bet, ufw, note in con.execute("SELECT note_bet, note_ufw, note_bet_ufw FROM v_note_bet_ufw"):
        assert note == erwartete_note(bet, ufw), (bet, ufw)
    assert con.execute("SELECT COUNT(*) FROM v_note_bet_ufw").fetchone()[0] == 25


def test_quelle_nur_import_oder_manuell(con):
    assert {"quelle_pruefer", "quelle_beisitz", "quelle_note"} <= spalten(con, "pruefungsfach")
    assert "quelle_betreuer" in spalten(con, "diplomarbeit")
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id) VALUES (1, '5XHWII', 1)")
    con.execute("INSERT INTO kandidat (personen_id, nachname, vorname) VALUES ('90000000000001', 'Test', 'Person')")
    con.execute("INSERT INTO anmeldung (id, personen_id, klasse_id) VALUES (1, '90000000000001', 1)")
    con.execute("INSERT INTO pruefungsfach (anmeldung_id, art, feld, fach, quelle_note) "
                "VALUES (1, 'muendlich', 'PM_SPF', 'BET/UFW', 'manuell')")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("UPDATE pruefungsfach SET quelle_note = 'geraten'")


def test_note_der_diplomarbeit(con):
    assert {"note_da", "quelle_note_da"} <= spalten(con, "anmeldung_diplomarbeit")
    assert "import_lauf_id" in spalten(con, "anmeldung")


def test_kuerzel_eindeutig(con):
    con.execute("INSERT INTO lehrperson (nachname, vorname, kuerzel) VALUES ('Muster', 'Anna', 'MUA')")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO lehrperson (nachname, vorname, kuerzel) VALUES ('Mustermann', 'Andi', 'MUA')")
    con.execute("INSERT INTO lehrperson (nachname, vorname, kuerzel) VALUES ('Ohne', 'Kuerzel', NULL)")
    con.execute("INSERT INTO lehrperson (nachname, vorname, kuerzel) VALUES ('Auch', 'Ohne', NULL)")


def test_alte_datenbank_v1_1_wird_auf_1_2_ergaenzt(tmp_path, monkeypatch):
    """Eine Datenbank im Stand 1.1 (z. B. die Demo) bekommt alle neuen Spalten und den Index."""
    import sys
    sys.path.insert(0, str(ROOT))
    neu_in_1_2 = ("schulform", "CHECK (schulform", "frueh_einplanen", "personen_id   TEXT,", "import_lauf_id INTEGER", "quelle_pruefer TEXT", "quelle_beisitz TEXT",
                  "quelle_note   TEXT", "quelle_betreuer TEXT", "note_da       INTEGER", "quelle_note_da TEXT")
    alt_sql = schema_ohne(neu_in_1_2)
    pfad = tmp_path / "alt.db"
    alt = sqlite3.connect(pfad)
    alt.executescript(alt_sql)
    alt.execute("INSERT INTO lehrperson (nachname, vorname, kuerzel) VALUES ('Muster', 'Anna', 'MUA')")
    alt.commit()
    assert "quelle_note" not in spalten(alt, "pruefungsfach")
    alt.close()
    from webapp import db as webdb
    monkeypatch.setattr(webdb, "DB_PFAD", pfad)
    webdb.initialisieren()
    neu = sqlite3.connect(pfad)
    assert {"quelle_pruefer", "quelle_beisitz", "quelle_note"} <= spalten(neu, "pruefungsfach")
    assert "personen_id" in spalten(neu, "lehrperson")
    neu.execute("UPDATE lehrperson SET personen_id = '91000000000001' WHERE kuerzel = 'MUA'")
    with pytest.raises(sqlite3.IntegrityError):
        neu.execute("INSERT INTO lehrperson (nachname, vorname, kuerzel, personen_id) "
                    "VALUES ('Andere', 'Person', 'ANP', '91000000000001')")
    neu.close()



# --- Version 1.3: Religion früh einplanen ------------------------------------------

def test_frueh_einplanen_standard_nein_und_nur_0_oder_1(con):
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id) VALUES (1, '5XHWII', 1)")
    con.execute("INSERT INTO kandidat (personen_id, nachname, vorname) VALUES ('90000000000001', 'Test', 'Person')")
    con.execute("INSERT INTO anmeldung (id, personen_id, klasse_id) VALUES (1, '90000000000001', 1)")
    con.execute("INSERT INTO pruefungsfach (id, anmeldung_id, art, feld, fach) VALUES (1, 1, 'muendlich', 'PM_WF_BI', 'Religion')")
    assert con.execute("SELECT frueh_einplanen FROM pruefungsfach WHERE id = 1").fetchone()[0] == 0
    con.execute("UPDATE pruefungsfach SET frueh_einplanen = 1 WHERE id = 1")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("UPDATE pruefungsfach SET frueh_einplanen = 2 WHERE id = 1")



# --- Version 1.4: Sonderformen -------------------------------------------------------

def test_schulform_standard_tagesschule_und_nur_bekannte_werte(con):
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id) VALUES (1, '5XHWII', 1)")
    assert con.execute("SELECT schulform FROM klasse WHERE id = 1").fetchone()[0] == "Tagesschule"
    con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id, schulform) VALUES (2, '6XAWII', 1, 'Aufbaulehrgang')")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id, schulform) VALUES (3, 'X', 1, 'Abendschule')")


def test_formel_bet_ufw_nur_fuer_die_tagesschule(con):
    """Im Aufbaulehrgang und Kolleg ist das Schwerpunktfach nur BET, UFW ist ein Wahlfach."""
    con.execute("INSERT INTO pruefungsjahr (id, bezeichnung) VALUES (1, '2026/27')")
    for kid, name, form in [(1, '5XHWII', 'Tagesschule'), (2, '6XAWII', 'Aufbaulehrgang'), (3, '6XKWII', 'Kolleg')]:
        con.execute("INSERT INTO klasse (id, name, pruefungsjahr_id, schulform) VALUES (?, ?, 1, ?)", (kid, name, form))
        pid = f"9000000000000{kid}"
        con.execute("INSERT INTO kandidat (personen_id, nachname, vorname) VALUES (?, 'Test', 'Person')", (pid,))
        con.execute("INSERT INTO anmeldung (id, personen_id, klasse_id) VALUES (?, ?, ?)", (kid, pid, kid))
        con.execute("INSERT INTO jahresnote (anmeldung_id, kurzbezeichnung, note) VALUES (?, 'BPG_BET', 1)", (kid,))
        con.execute("INSERT INTO jahresnote (anmeldung_id, kurzbezeichnung, note) VALUES (?, 'BPG_UFW', 2)", (kid,))
    assert [r[0] for r in con.execute("SELECT anmeldung_id FROM v_note_bet_ufw")] == [1]


def test_alte_sicht_wird_in_bestehender_datenbank_ersetzt(tmp_path, monkeypatch):
    import sys
    sys.path.insert(0, str(ROOT))
    pfad = tmp_path / "alt.db"
    alt = sqlite3.connect(pfad)
    alt.executescript(schema_ohne(["schulform", "CHECK (schulform"]).replace(
        "JOIN klasse k ON k.id = a.klasse_id AND k.schulform = 'Tagesschule'   -- Sonderformen: Schwerpunktfach nur BET\n", ""))
    alt.close()
    from webapp import db as webdb
    monkeypatch.setattr(webdb, "DB_PFAD", pfad)
    webdb.initialisieren()
    neu = sqlite3.connect(pfad)
    sql = neu.execute("SELECT sql FROM sqlite_master WHERE name = 'v_note_bet_ufw'").fetchone()[0]
    assert "schulform" in sql
    neu.execute("SELECT * FROM v_note_bet_ufw").fetchall()
    neu.close()
