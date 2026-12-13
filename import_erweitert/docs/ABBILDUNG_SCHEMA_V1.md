# Abbildung: Julians Import → gemeinsames Datenmodell Version 1

**Julian Pavek · Stand 13.12.2026 · Grundlage: `backend/schema.sql` (Version 1 vom 12.12.) und `import_erweitert/backend/ziel_db.py`**

Ziel: Der erweiterte Import (`import_erweitert/`) schreibt künftig in `backend/schema.sql` statt in sein eigenes, angenommenes Schema. Alles SQL bleibt in `ziel_db.py`. `schema.sql` ändert nur Sirin. Was mir fehlt, steht in Abschnitt 3 als Wunsch für Version 1.1.

## 1. Tabellen und Spalten

| Mein Schema (`ziel_db.py`) | Version 1 (`schema.sql`) | Bemerkung |
|---|---|---|
| — (fehlt) | `pruefungsjahr` (`bezeichnung`) | Kommt neu als Parameter `--jahr 2026/27`. |
| `schueler.klasse` (Text) | `klasse` (`name`, `schwerpunkt`, `pruefungsjahr_id`) | Klasse hängt am Prüfungsjahr. |
| `schueler.personen_id` | `kandidat.personen_id` | Schlüssel bleibt die Sokrates-Personen-ID. |
| `schueler.nachname`, `vorname` | `kandidat.nachname`, `vorname` | gleich |
| — | `kandidat.geburtsdatum`, `geschlecht`, `email`, `schulkennzahl` | Befülle ich **nicht** (Datenminimierung), bleiben `NULL`. Die Oberfläche kommt damit klar, sie zeigt die Felder nur zum Bearbeiten an. |
| Sokrates-Export (CSV) wird in `schueler` geladen | **keine Tabelle** | Der Sokrates-Export dient nur zur Kontrolle (R09/R10) und bleibt im Arbeitsspeicher. In `kandidat` landen nur angemeldete Personen. So speichern wir niemanden, der sich gar nicht angemeldet hat. |
| `anmeldung.personen_id` (PK) | `anmeldung.id`, `personen_id`, `klasse_id` | Eindeutig über `(personen_id, klasse_id)`. |
| `anmeldung.klausurart` | `anmeldung.klausurart`, `anzahl_schriftlich`, `anzahl_muendlich` | Die Anzahlen rechne ich wie der Team-Import aus dem Text. |
| `anmeldung.schwerpunkt` | `klasse.schwerpunkt` | gilt je Klasse, nicht je Person |
| `anmeldung.kenntnisnahme` (0/1) | `anmeldung.kenntnisnahme` (Text „ja“) | Text wie in eduFLOW übernehmen |
| — | `anmeldung.status`, `ausgefuellt_am`, `verbindlich` | Werte aus eduFLOW übernehmen, prüfe ich ohnehin (R07). |
| `anmeldung.sprache_schriftlich` | `pruefungsfach` (Zeile `art='schriftlich'`, `feld='PS_D_oder_E1'` bzw. `PS_Deutsch`, `PS_Englisch`) | keine eigene Spalte, sondern Zeilen |
| `anmeldung.sprache_muendlich` | `pruefungsfach` (`art='muendlich'`, `feld='PM_D'` oder `PM_E`) | Zeile |
| `anmeldung.pm_spf` | `pruefungsfach` (`art='muendlich'`, `feld='PM_SPF'`) | Zeile |
| `anmeldung.wahlfach` | `pruefungsfach` (`art='muendlich'`, `feld='PM_WF_MB'`, `PM_WF_BI` oder `PM_WF_LOG`) | Zeile, `feld` je Klasse |
| — | `pruefungsfach` für `PS_AM`, `PS_FT` | Diese Zeilen fehlen bei mir bisher, sie kommen dazu. |
| `anmeldung.importiert_am` | `import_lauf.zeitpunkt` | Es gibt nur eine Zeit pro Importlauf, nicht pro Anmeldung (siehe 3.5). |
| `anmeldung.da_id` | `anmeldung_diplomarbeit` (`anmeldung_id`, `diplomarbeit_id`) | Verknüpfungstabelle |
| `diplomarbeit.da_id`, `titel` (UNIQUE) | `diplomarbeit.id`, `titel`, `pruefungsjahr_id` (UNIQUE je Jahr) | Titel nur innerhalb eines Jahres eindeutig |
| `diplomarbeit.betreuer_id` (Text `LP-…`) | `diplomarbeit.betreuer_id` (→ `lehrperson.id`), `betreuer_text` | `betreuer_text` = Rohwert aus eduFLOW. `betreuer_id` setze ich nur bei eindeutigem Treffer (R11/R12), siehe 3.1. |
| `lehrperson.personen_id` (Text, PK) | `lehrperson.id` (INTEGER) | siehe 3.2 |
| `lehrperson.kuerzel` (UNIQUE) | `lehrperson.kuerzel` (nicht eindeutig) | siehe 3.3 |
| `lehrperson.vorname`, `nachname` | gleich, `UNIQUE (nachname, vorname)` | |
| — | `lehrperson.aktiv` | Der Import lässt den Wert unverändert. |
| `pruefung` (`personen_id`, `pruefungsteil`) | `pruefungsfach` (`anmeldung_id`, `art`, `feld`, `fach`) | eine Zeile je Prüfungsfach |
| `pruefung.pruefer_id`, `beisitzer_id` (Text) | `pruefungsfach.pruefer_id`, `beisitz_id` (→ `lehrperson.id`) | In meiner Notendatei stehen Kürzel, siehe 3.3. |
| `pruefung.note` | `pruefungsfach.note_mp` | Prüfungsnote. Daneben gibt es `note_jn` (Jahresnote) und `note_gn` (Gesamtnote), siehe 4. |
| `pruefung.quelle_note`, `quelle_pruefer`, `quelle_beisitzer` | **fehlt** | siehe 3.1 |
| — | `pruefungsfach.pruefungstag` | Setzt der Import nicht, wird händisch gepflegt. |
| `pruefung.geaendert_am` | **fehlt** | nicht zwingend |
| Mein Protokoll (CSV, `stufe` FEHLER/WARNUNG/INFO) | `import_lauf`, `import_meldung` (`schwere` FEHLER/WARNUNG/HINWEIS) | `INFO` wird `HINWEIS`. Im Protokoll stehen nur Personen-IDs, keine Namen, wie im Team-Import. |
| — | `themengebiet` | Für den Import nicht relevant |

**Zuordnung meiner Notendatei (Spalte `pruefungsteil`) zu `pruefungsfach.feld`:**

| `pruefungsteil` | `feld` in Version 1 |
|---|---|
| `PS_AM`, `PS_FT`, `PM_SPF`, `PM_D`, `PM_E` | gleich |
| `PS_D`, `PS_E` | `PS_D_oder_E1` (bei 3+3, mit `fach` Deutsch bzw. Englisch) oder `PS_Deutsch` bzw. `PS_Englisch` (bei 4+2) |
| `PM_WF` | `PM_WF_MB`, `PM_WF_BI` oder `PM_WF_LOG`, je nach Klasse |
| `PM_DA` (Diplomarbeit, Präsentation und Diskussion) | **keine passende Zeile**, siehe 3.4 |

## 2. Was ohne Schemaänderung geht

- Kandidat, Klasse, Prüfungsjahr, Anmeldung, Prüfungsfächer, Diplomarbeit und Protokoll lassen sich vollständig auf Version 1 abbilden.
- Der Abgleich mit Sokrates braucht keine Tabelle (siehe oben).
- Betreuer, Prüfer und Beisitz lassen sich über Namen bzw. Kürzel auf `lehrperson.id` abbilden.

## 3. Was mir in Version 1 fehlt (Wunschliste für Version 1.1)

**3.1 Herkunft eines Werts: `quelle_*` mit `'import'` oder `'manuell'`** *(wichtig)*

- `pruefungsfach.quelle_pruefer`, `quelle_beisitz`, `quelle_note` (gilt für `note_mp`; für `note_jn`/`note_gn` nur, falls der Import diese Noten liefern soll)
- `diplomarbeit.quelle_betreuer`

Begründung: Ohne Herkunft kann der Import nur „leere Felder füllen“. Dann bleiben aber auch Fehler aus einem früheren Import für immer stehen. Mit `quelle_*` darf der Import eigene Werte korrigieren, händische Einträge aus der Oberfläche aber nie überschreiben. Die Oberfläche müsste beim Speichern `quelle_…='manuell'` setzen, das wäre eine Zeile pro Feld in `webapp/app.py` (Mikail). Hinweis: Der Team-Import setzt bei geändertem Fach im selben Feld Prüfer und Beisitz auf `NULL`. Mit `quelle_*` lässt sich auch dort entscheiden, ob das gewollt ist.

**3.2 `lehrperson.personen_id`** (TEXT, optional, `UNIQUE`)

Begründung: Damit lassen sich Lehrpersonen aus Sokrates eindeutig zuordnen und Stammdaten mehrfach importieren, auch wenn sich ein Name ändert. Optional, weil Lehrpersonen auch händisch in der Oberfläche angelegt werden.

**3.3 Kürzel eindeutig:** `CREATE UNIQUE INDEX … ON lehrperson(kuerzel) WHERE kuerzel IS NOT NULL`

Begründung: Prüfer und Beisitz kommen in der Notendatei als Kürzel. Ist ein Kürzel doppelt vergeben, ist die Zuordnung nicht eindeutig. Der Import würde dann ablehnen statt raten. Mit dem Index fällt das schon beim Anlegen auf.

**3.4 Wo steht die Prüfung „Diplomarbeit, Präsentation und Diskussion“?**

Die Export-Vorlage der Schule hat dafür eine Spalte. In eduFLOW gibt es aber kein Feld dafür, und in Version 1 auch keine Zeile. Vorschlag: eine eigene Zeile in `pruefungsfach` mit `art='muendlich'`, `feld='DA'`, `fach='Diplomarbeit'`. Achtung: Der Team-Import löscht beim erneuten Import alle Fächer, deren Feld nicht in der eduFLOW-Zeile steht. Er müsste `feld='DA'` deshalb auslassen. Alternative: eigene Notenspalten an `anmeldung_diplomarbeit`. **Entscheidung bei Sirin.**

**3.5 Zeitpunkt des letzten Imports je Anmeldung (optional):** `anmeldung.import_lauf_id` (→ `import_lauf.id`)

Begründung: Für die Kennzahl „Aktualität“ (JP-09). Ohne diese Spalte geht nur „letzter Importlauf insgesamt“. Das reicht für die Zwischenpräsentation, ist aber ungenau, wenn Klassen zu verschiedenen Zeiten importiert werden.

**3.6 Datenminimierung (Frage, keine Spalte):** Sollen `kandidat.geburtsdatum`, `geschlecht` und `email` im Modell bleiben? Der Import braucht sie nur zum Prüfen (R07, R11), nicht zum Speichern. Mein Vorschlag: Spalten behalten, aber nicht mehr befüllen. Die Oberfläche kann die E-Mail bei Bedarf händisch eintragen.

## 4. Noch offen, nicht raten (klärt Sirin mit dem Auftraggeber)

- `TODO (wartet auf Sirin)`: Formel für BET/UFW. Der Import berechnet keine Noten, er übernimmt nur gelieferte.
- `TODO (wartet auf Sirin)`: Gilt `note_gn` je Fach oder für die ganze Prüfung? Bis dahin importiere ich `note_gn` nicht.
- `TODO (wartet auf Sirin)`: Zusammensetzung der Kommission. Bis dahin importiere ich nur Prüfer und Beisitz.

## 5. Weitere Abstimmung im Team (keine Schemafrage)

- **Ein oder zwei Importer?** Der Team-Import (`backend/import_anmeldungen.py`, wird von der Oberfläche aufgerufen) und meine Erweiterung schreiben künftig in dieselben Tabellen. Vorschlag: Die Erweiterung wird zur Bibliothek, die der Team-Import aufruft (Betreuer-Abgleich, Sokrates-Kontrolle, Notenimport). So gibt es nur einen Einstieg.
- **Regelnummern:** Meine Regeln R01–R14 heißen gleich wie die Team-Regeln R01–R13, bedeuten aber teils etwas anderes. Damit im gemeinsamen Protokoll (`import_meldung.regel`) nichts verwechselt wird, bekommen meine Regeln, die zusätzlich dazukommen, neue Nummern ab R14. Doppelte Prüfungen entfallen.

## 6. Plan für Schritt 2 (nach Version 1.1)

1. `ziel_db.py` lädt `backend/schema.sql`, statt ein eigenes Schema anzulegen.
2. Parameter `--jahr`. Prüfungsjahr und Klassen werden darunter angelegt.
3. Schutz händischer Werte über die neuen `quelle_*`-Spalten.
4. Die 29 Tests laufen gegen das gemeinsame Schema, dazu ein Test: Ein zweiter Import überschreibt händisch gesetzte Prüfer, Beisitz und Noten nicht.
5. `python -m pytest tests -q` prüft, dass die Oberfläche mit einer Datenbank aus meinem Import weiter funktioniert.
