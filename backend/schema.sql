-- Datenmodell Version 1.4 (Sirin Ben Hamza, Stand 15.12.2026)
-- Version 0 war der erste Entwurf vom 10.11. Neu in Version 1 (aus webapp/db.py übernommen):
--   * pruefungsfach.pruefungstag  Datum der mündlichen Prüfung (MS-03)
--   * pruefungsfach.note_jn       Jahresnote, steht neben MP und GN (MS-04)
--   * Tabelle themengebiet        Themengebiete je Fach und Prüfungsjahr (MS-05)
-- Neu in Version 1.1 (geklärt mit Mag. Kalinka am 13.12.):
--   * klasse.vorsitz_id, klasse.jahrgangsvorstand_id  Prüfungskommission: für die ganze Klasse
--     derselbe Vorsitz und Jahrgangsvorstand; Prüfer:in und Beisitz stehen je Fach in pruefungsfach
--   * note_gn gilt je Fach (bestätigt), bleibt daher in pruefungsfach
-- Neu in Version 1.2 (Wunschliste Julian, PR #55, und Notenformel von Mag. Kalinka):
--   * quelle_pruefer, quelle_beisitz, quelle_note in pruefungsfach, quelle_betreuer in diplomarbeit:
--     'import' oder 'manuell'. Der Import überschreibt nur Werte mit quelle 'import' oder leere Werte.
--   * lehrperson.personen_id (Sokrates-Abgleich, eindeutig), Kürzel eindeutig
--   * anmeldung_diplomarbeit.note_da: Note für "Diplomarbeit, Präsentation und Diskussion"
--   * anmeldung.import_lauf_id: letzter Import je Anmeldung (Kennzahl Aktualität)
--   * Tabelle jahresnote: Jahresnoten aus dem Jahreszeugnis (Format der Notenlisten)
--   * Sicht v_note_bet_ufw: Note BET/UFW = 2/6 * BET + 4/6 * UFW, ab ,6 aufrunden, sonst abrunden
-- Neu in Version 1.4 (Sonderformen, Quelle: Allgemeine_Infos_sRDP_Studierende.pdf der Abteilung):
--   * klasse.schulform: Tagesschule, Aufbaulehrgang (RDP 3+3 oder 4+2) oder Kolleg (Diplomprüfung:
--     1 Klausur, 2 mündliche Prüfungen). Bei Aufbaulehrgang und Kolleg ist das Schwerpunktfach nur BET,
--     UFW ist dort ein Wahlfach. Darum gilt die Formel BET/UFW nur für die Tagesschule.
--   * Bei den Sonderformen heißt der Jahrgangsvorstand Studienkoordination (STUKO); gespeichert in
--     klasse.jahrgangsvorstand_id.
-- Neu in Version 1.3 (Abgleich mit der Planung, docs/analyse/Abgleich_Teilsysteme.md):
--   * pruefungsfach.frueh_einplanen: Religionsprüfung eines nicht-katholischen Bekenntnisses,
--     händisch markiert. eduFLOW liefert nur "Religion"; das Bekenntnis selbst wird nicht gespeichert.
-- Bestehende Spalten wurden nicht umbenannt, damit Import, Oberfläche und Unterlagen weiterlaufen.
-- ER-Diagramm: docs/analyse/ER-Diagramm.png
-- Alles ist pro Pruefungsjahr getrennt (z. B. '2026/27').
-- Schluessel fuer Personen: Personen-ID aus Sokrates.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS pruefungsjahr (
    id            INTEGER PRIMARY KEY,
    bezeichnung   TEXT NOT NULL UNIQUE          -- z. B. '2026/27'
);

CREATE TABLE IF NOT EXISTS klasse (
    id            INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,                -- z. B. '5AHWIM'
    schwerpunkt   TEXT,                         -- Maschinenbau, Betriebsinformatik, Logistik
    schulform     TEXT NOT NULL DEFAULT 'Tagesschule'
                  CHECK (schulform IN ('Tagesschule', 'Aufbaulehrgang', 'Kolleg')),
    pruefungsjahr_id INTEGER NOT NULL REFERENCES pruefungsjahr(id),
    vorsitz_id    INTEGER REFERENCES lehrperson(id),       -- Kommission: Vorsitz der ganzen Klasse, manuell
    jahrgangsvorstand_id INTEGER REFERENCES lehrperson(id), -- Kommission: Jahrgangsvorstand, manuell
    UNIQUE (name, pruefungsjahr_id)
);

CREATE TABLE IF NOT EXISTS lehrperson (          -- Stammdaten (Konsole zur Pflege von Lehrkraeften)
    id            INTEGER PRIMARY KEY,
    nachname      TEXT NOT NULL,
    vorname       TEXT NOT NULL,
    kuerzel       TEXT,
    aktiv         INTEGER NOT NULL DEFAULT 1,
    personen_id   TEXT,                         -- Sokrates-Personen-ID, optional (eindeutig über Index in webapp/db.py)
    UNIQUE (nachname, vorname)
);

CREATE TABLE IF NOT EXISTS kandidat (
    personen_id   TEXT PRIMARY KEY,             -- Sokrates-Personen-ID (14 Stellen)
    nachname      TEXT NOT NULL,
    vorname       TEXT NOT NULL,
    geburtsdatum  TEXT,                         -- ISO-Datum
    geschlecht    TEXT,
    email         TEXT,
    schulkennzahl TEXT
);

CREATE TABLE IF NOT EXISTS anmeldung (
    id            INTEGER PRIMARY KEY,
    personen_id   TEXT NOT NULL REFERENCES kandidat(personen_id),
    klasse_id     INTEGER NOT NULL REFERENCES klasse(id),
    status        TEXT,                         -- Status in eduFLOW (z. B. 'Abgeschlossen')
    ausgefuellt_am TEXT,
    klausurart    TEXT,                         -- '3 schriftliche ... 3 muendliche' oder '4 ... 2 ...'
    anzahl_schriftlich INTEGER,
    anzahl_muendlich   INTEGER,
    kenntnisnahme TEXT,
    verbindlich   TEXT,
    import_lauf_id INTEGER REFERENCES import_lauf(id),   -- letzter Import dieser Anmeldung
    UNIQUE (personen_id, klasse_id)
);

CREATE TABLE IF NOT EXISTS pruefungsfach (       -- eine Zeile je gewaehltem Fach / Pruefung
    id            INTEGER PRIMARY KEY,
    anmeldung_id  INTEGER NOT NULL REFERENCES anmeldung(id) ON DELETE CASCADE,
    art           TEXT NOT NULL CHECK (art IN ('schriftlich','muendlich')),
    feld          TEXT NOT NULL,               -- Spalte aus eduFLOW, z. B. 'PM_WF_MB'
    fach          TEXT NOT NULL,               -- z. B. 'Religion'
    pruefer_id    INTEGER REFERENCES lehrperson(id),     -- manuell durch Herrn Angerer
    beisitz_id    INTEGER REFERENCES lehrperson(id),     -- manuell durch Herrn Angerer
    note_mp       REAL,                         -- MP: bleibt manuell
    note_gn       REAL,                         -- GN: bleibt manuell
    pruefungstag  TEXT,                         -- Datum der mündlichen Prüfung (JJJJ-MM-TT), manuell
    note_jn       REAL,                         -- Jahresnote; bei BET/UFW aus v_note_bet_ufw
    quelle_pruefer TEXT CHECK (quelle_pruefer IN ('import','manuell')),
    quelle_beisitz TEXT CHECK (quelle_beisitz IN ('import','manuell')),
    quelle_note   TEXT CHECK (quelle_note    IN ('import','manuell')),  -- gilt für note_mp
    frueh_einplanen INTEGER NOT NULL DEFAULT 0 CHECK (frueh_einplanen IN (0, 1))  -- händisch, für die Planung
);

CREATE TABLE IF NOT EXISTS diplomarbeit (
    id            INTEGER PRIMARY KEY,
    titel         TEXT NOT NULL,
    betreuer_id   INTEGER REFERENCES lehrperson(id),    -- manuell eintragen
    betreuer_text TEXT,
    quelle_betreuer TEXT CHECK (quelle_betreuer IN ('import','manuell')),                                  -- Rohwert aus eduFLOW
    pruefungsjahr_id INTEGER NOT NULL REFERENCES pruefungsjahr(id),
    UNIQUE (titel, pruefungsjahr_id)
);

CREATE TABLE IF NOT EXISTS anmeldung_diplomarbeit (
    anmeldung_id  INTEGER PRIMARY KEY REFERENCES anmeldung(id) ON DELETE CASCADE,
    diplomarbeit_id INTEGER NOT NULL REFERENCES diplomarbeit(id),
    note_da       INTEGER CHECK (note_da BETWEEN 1 AND 5),   -- Diplomarbeit, Präsentation und Diskussion
    quelle_note_da TEXT CHECK (quelle_note_da IN ('import','manuell'))
);

-- Themengebiete je Fach und Prüfungsjahr (Oberfläche, MS-05).
-- Das Fach steht als Text wie in pruefungsfach.fach.
CREATE TABLE IF NOT EXISTS themengebiet (
    id               INTEGER PRIMARY KEY,
    pruefungsjahr_id INTEGER NOT NULL REFERENCES pruefungsjahr(id),
    fach             TEXT NOT NULL,
    nr               INTEGER NOT NULL,
    titel            TEXT NOT NULL,
    UNIQUE (pruefungsjahr_id, fach, titel)
);

-- Jahresnoten aus dem Jahreszeugnis, im Format der Notenlisten
-- (Kurzbezeichnung z. B. 'BPG_BET', Langbezeichnung z. B. 'Betriebstechnik', Note 1 bis 5).
CREATE TABLE IF NOT EXISTS jahresnote (
    id            INTEGER PRIMARY KEY,
    anmeldung_id  INTEGER NOT NULL REFERENCES anmeldung(id) ON DELETE CASCADE,
    kurzbezeichnung TEXT NOT NULL,
    langbezeichnung TEXT,
    note          INTEGER CHECK (note BETWEEN 1 AND 5),
    UNIQUE (anmeldung_id, kurzbezeichnung)
);

-- Kürzel einer Lehrperson ist eindeutig (Prüfer und Beisitz kommen im Import als Kürzel)
CREATE UNIQUE INDEX IF NOT EXISTS ux_lehrperson_kuerzel ON lehrperson(kuerzel) WHERE kuerzel IS NOT NULL;

-- Note für das Schwerpunktfach BET/UFW (Mag. Kalinka, 13.12.2026):
--   Note = 2/6 * BET + 4/6 * UFW, ab ,6 aufrunden, sonst abrunden.
-- 2/6*BET + 4/6*UFW = (BET + 2*UFW) / 3. Der Rest der Division ist 0, 1 oder 2,
-- also ,0 / ,33 / ,67. Nur bei Rest 2 (,67 >= ,6) wird aufgerundet.
-- Ganzzahlig gerechnet, damit keine Rundungsfehler von Kommazahlen entstehen.
-- Sicht wird bei jedem Start neu angelegt, damit Änderungen der Regel auch in bestehenden Datenbanken gelten
DROP VIEW IF EXISTS v_note_bet_ufw;
CREATE VIEW v_note_bet_ufw AS
SELECT a.id AS anmeldung_id,
       bet.note AS note_bet,
       ufw.note AS note_ufw,
       (bet.note + 2 * ufw.note) / 3
         + CASE WHEN (bet.note + 2 * ufw.note) % 3 = 2 THEN 1 ELSE 0 END AS note_bet_ufw
FROM anmeldung a
JOIN klasse k ON k.id = a.klasse_id AND k.schulform = 'Tagesschule'   -- Sonderformen: Schwerpunktfach nur BET
JOIN jahresnote bet ON bet.anmeldung_id = a.id AND bet.kurzbezeichnung = 'BPG_BET'
JOIN jahresnote ufw ON ufw.anmeldung_id = a.id AND ufw.kurzbezeichnung = 'BPG_UFW'
WHERE bet.note IS NOT NULL AND ufw.note IS NOT NULL;

-- Protokoll der Importe und Pruefmeldungen (fuer das Fehlerprotokoll)
CREATE TABLE IF NOT EXISTS import_lauf (
    id            INTEGER PRIMARY KEY,
    datei         TEXT NOT NULL,
    zeitpunkt     TEXT NOT NULL,
    zeilen_gelesen INTEGER,
    zeilen_importiert INTEGER
);

CREATE TABLE IF NOT EXISTS import_meldung (
    id            INTEGER PRIMARY KEY,
    import_lauf_id INTEGER NOT NULL REFERENCES import_lauf(id) ON DELETE CASCADE,
    schwere       TEXT NOT NULL CHECK (schwere IN ('FEHLER','WARNUNG','HINWEIS')),
    regel         TEXT NOT NULL,
    personen_id   TEXT,
    text          TEXT NOT NULL
);
