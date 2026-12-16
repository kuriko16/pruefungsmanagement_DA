"""Datenbankzugriff für die Weboberfläche.

Wir verwenden dasselbe SQLite-Schema wie der Import (backend/schema.sql).
Für die Oberfläche fehlen im Schema noch zwei Felder, die wir hier sanft ergänzen
(nur wenn sie noch nicht da sind), damit bestehende Datenbanken weiter funktionieren:

  pruefungsfach.pruefungstag  -> Datum der Prüfung (MS-03 "Prüfungstage eingeben")
  pruefungsfach.note_jn       -> Jahresnote, damit MP und GN daneben stehen (MS-04)

Vorschlag an Sirin: diese Spalten fix in schema.sql übernehmen.
"""
import os
import sqlite3
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[1]
SCHEMA = PROJEKT / "backend" / "schema.sql"
# Pfad zur Datenbank kann über eine Umgebungsvariable geändert werden (z. B. im Docker-Container)
DB_PFAD = Path(os.environ.get("PM_DB", PROJEKT / "data" / "pruefung.db"))

ERGAENZUNGEN = {
    # Version 1.1: Prüfungskommission je Klasse (alte Datenbanken werden ergänzt)
    "klasse": {"vorsitz_id": "INTEGER REFERENCES lehrperson(id)",
               "jahrgangsvorstand_id": "INTEGER REFERENCES lehrperson(id)",
               # Version 1.4: Tagesschule, Aufbaulehrgang oder Kolleg
               "schulform": "TEXT NOT NULL DEFAULT 'Tagesschule' CHECK (schulform IN ('Tagesschule', 'Aufbaulehrgang', 'Kolleg'))"},
    # Version 1.2: Herkunft händischer Werte, Sokrates-ID, Note der Diplomarbeit, letzter Import
    "pruefungsfach": {"pruefungstag": "TEXT", "note_jn": "REAL",
                      "quelle_pruefer": "TEXT CHECK (quelle_pruefer IN ('import','manuell'))",
                      "quelle_beisitz": "TEXT CHECK (quelle_beisitz IN ('import','manuell'))",
                      "quelle_note": "TEXT CHECK (quelle_note IN ('import','manuell'))",
                      # Version 1.3: Religionsprüfung früh einplanen (händisch)
                      "frueh_einplanen": "INTEGER NOT NULL DEFAULT 0 CHECK (frueh_einplanen IN (0, 1))"},
    "diplomarbeit": {"quelle_betreuer": "TEXT CHECK (quelle_betreuer IN ('import','manuell'))"},
    "anmeldung_diplomarbeit": {"note_da": "INTEGER CHECK (note_da BETWEEN 1 AND 5)",
                               "quelle_note_da": "TEXT CHECK (quelle_note_da IN ('import','manuell'))"},
    "anmeldung": {"import_lauf_id": "INTEGER REFERENCES import_lauf(id)"},
    "lehrperson": {"personen_id": "TEXT"},
}

# Indizes auf Spalten, die erst durch ERGAENZUNGEN dazukommen (darum nicht in schema.sql)
NACH_ERGAENZUNG = [
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_lehrperson_personen_id ON lehrperson(personen_id) "
    "WHERE personen_id IS NOT NULL",
]


def verbinden():
    """Neue Verbindung öffnen. row_factory erlaubt Zugriff per Spaltenname: zeile['nachname']."""
    DB_PFAD.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PFAD)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


# Neue Tabelle der Oberfläche (MS-05). Vorschlag an Sirin: fix in schema.sql übernehmen.
NEUE_TABELLEN = """
CREATE TABLE IF NOT EXISTS themengebiet (
    id               INTEGER PRIMARY KEY,
    pruefungsjahr_id INTEGER NOT NULL REFERENCES pruefungsjahr(id),
    fach             TEXT NOT NULL,
    nr               INTEGER NOT NULL,
    titel            TEXT NOT NULL,
    UNIQUE (pruefungsjahr_id, fach, titel)
);
"""


def initialisieren():
    """Schema anlegen (falls neu) und fehlende Spalten ergänzen."""
    con = verbinden()
    con.executescript(SCHEMA.read_text(encoding="utf-8"))
    con.executescript(NEUE_TABELLEN)
    for tabelle, spalten in ERGAENZUNGEN.items():
        vorhanden = {z["name"] for z in con.execute(f"PRAGMA table_info({tabelle})")}
        for name, typ in spalten.items():
            if name not in vorhanden:
                con.execute(f"ALTER TABLE {tabelle} ADD COLUMN {name} {typ}")
    for sql in NACH_ERGAENZUNG:
        con.execute(sql)
    con.commit()
    con.close()
