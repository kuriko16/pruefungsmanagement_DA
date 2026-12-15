# Datenmodell (Sirin Ben Hamza)

Stand: Version 1.4, 15.12.2026 · Schema: `backend/schema.sql` · ER-Diagramm: `ER-Diagramm.png` (Quelle `ER-Diagramm.mmd`)

## Versionen

| Version | Datum | Was dazukam | Grundlage |
|---|---|---|---|
| 0 | 10.11. | Erster Entwurf: Prüfungsjahr, Klasse, Kandidat, Anmeldung, Prüfungsfach, Lehrperson, Diplomarbeit, Importprotokoll | eduFLOW-Export |
| 1 | 12.12. | Prüfungstag und Jahresnote je Prüfungsfach, Tabelle Themengebiet | Oberfläche (`webapp/db.py`) |
| 1.1 | 13.12. | Prüfungskommission: Vorsitz und Jahrgangsvorstand je Klasse | Antwort Mag. Kalinka |
| 1.4 | 15.12. | `klasse.schulform` (Tagesschule, Aufbaulehrgang, Kolleg); Formel BET/UFW nur für die Tagesschule | Unterlage der Abteilung zu den Sonderformen |
| 1.3 | 15.12. | `pruefungsfach.frueh_einplanen` (Religion nicht-katholisch früh einplanen, händisch) | Abgleich mit der Planung (`Abgleich_Teilsysteme.md`) |
| 1.2 | 13.12. | Herkunft händischer Werte (`quelle_*`), Sokrates-ID und eindeutiges Kürzel bei Lehrpersonen, Note der Diplomarbeit, letzter Import je Anmeldung, Jahresnoten, Formel BET/UFW | Wunschliste Julian (PR #55), Antwort Mag. Kalinka |

## Geklärte Fachfragen (Mag. Kalinka, 13.12.2026)

| Frage | Antwort | Umsetzung |
|---|---|---|
| Gilt die Gesamtnote (GN) je Fach oder für die ganze Prüfung? | je Fach | `pruefungsfach.note_gn` |
| Wie ist die Prüfungskommission zusammengesetzt? | Für die ganze Klasse derselbe Vorsitz und Jahrgangsvorstand, je Fach Prüfer:in und Beisitz | `klasse.vorsitz_id`, `klasse.jahrgangsvorstand_id`; `pruefungsfach.pruefer_id`, `beisitz_id` |
| Wie wird die Note für BET/UFW berechnet? | 2/6 × BET + 4/6 × UFW; ab ,6 aufrunden, sonst abrunden | Sicht `v_note_bet_ufw` und Funktion `backend/noten.py` |

**Formel BET/UFW.** 2/6 × BET + 4/6 × UFW ist dasselbe wie (BET + 2 × UFW) / 3. Bei einer Division durch 3 kann nur ,0 / ,33 / ,67 herauskommen. Nur ,67 liegt ab ,6, darum wird nur dann aufgerundet. Gerechnet wird mit ganzen Zahlen, damit keine Rundungsfehler entstehen. Beispiele: BET 1, UFW 2 → 1,67 → **2**; BET 2, UFW 1 → 1,33 → **1**. Alle 25 Kombinationen sind getestet. BET und UFW kommen als Jahresnoten aus dem Jahreszeugnis (Tabelle `jahresnote`, Kurzbezeichnungen `BPG_BET` und `BPG_UFW` wie in den Notenlisten der Schule).

## Entscheidungen zu Julians Wunschliste (PR #55)

| Wunsch | Entscheidung | Begründung |
|---|---|---|
| 3.1 `quelle_*` | übernommen: `quelle_pruefer`, `quelle_beisitz`, `quelle_note` (für MP), `quelle_betreuer`, `quelle_note_da` | Der Import darf eigene Werte korrigieren, händische Einträge aber nie überschreiben. Die Oberfläche setzt beim Speichern `manuell`. |
| 3.2 `lehrperson.personen_id` | übernommen, optional und eindeutig | Abgleich mit Sokrates, auch wenn sich ein Name ändert |
| 3.3 Kürzel eindeutig | übernommen (Index, leere Kürzel erlaubt) | Prüfer und Beisitz kommen im Import als Kürzel |
| 3.4 Prüfung „Diplomarbeit, Präsentation und Diskussion“ | als `anmeldung_diplomarbeit.note_da`, **nicht** als Zeile in `pruefungsfach` | Die sechs Prüfungsfächer (3+3 bzw. 4+2) bleiben genau sechs, und der Team-Import löscht die Note nicht beim erneuten Import. Die Note hängt an der Person und ihrer Diplomarbeit. |
| 3.5 `anmeldung.import_lauf_id` | übernommen | Kennzahl „Aktualität“ je Anmeldung |
| 3.6 Geburtsdatum, Geschlecht, E-Mail | Spalten bleiben, werden vom Import nicht mehr befüllt | Datenminimierung; die E-Mail kann händisch ergänzt werden |

## Sonderformen (SB-09)

Quelle: `Allgemeine_Infos_sRDP_Studierende.pdf` (Kursmaterialien der Abteilung, Sonderformen).

| | Tagesschule | Aufbaulehrgang | Kolleg |
|---|---|---|---|
| Prüfung | Reife- und Diplomprüfung | Reife- und Diplomprüfung | Diplomprüfung |
| Klausuren | 3 oder 4 | 3 oder 4 (AM, Fachtheorie, D/E) | **1** (Fachtheorie) |
| Mündlich | 3 oder 2 | 3 oder 2 | **2** |
| Schwerpunktfach | BET/UFW | **nur BET** | **nur BET** |
| Wahlfächer (BI) | R, ETH, GGP, NAWI, SWP1/NWES | R, ETH, **UFW**, SWP1/NWES | **UFW**, SWP1/NWES |
| Jahrgangsvorstand | JV | STUKO (Studienkoordination) | STUKO |

Folgen für das Datenmodell:
- Die Prüfungsfächer stehen als Zeilen, nicht als feste Spalten. Darum passen auch 1 + 2 Prüfungen (Kolleg) ohne Umbau.
- Neu: `klasse.schulform`. Die Formel BET/UFW (Sicht `v_note_bet_ufw`) gilt nur für die Tagesschule, weil dort BET und UFW gemeinsam geprüft werden.
- STUKO wird in `klasse.jahrgangsvorstand_id` gespeichert (gleiche Rolle in der Kommission). **Annahme**, bitte mit dem Abteilungsvorstand bestätigen.

## Konsistenz beim Ändern und Löschen (SB-07)

Die Datenbank prüft Fremdschlüssel (`PRAGMA foreign_keys = ON`). Dabei gilt:

| Was gelöscht wird | Was passiert | Warum |
|---|---|---|
| Anmeldung | Prüfungsfächer, Jahresnoten und die Zuordnung zur Diplomarbeit werden **mitgelöscht** | Sie sind Teil der Anmeldung |
| Importlauf | Seine Meldungen werden mitgelöscht | Teil des Protokolls |
| Lehrperson, die prüft, beisitzt, betreut oder Vorsitz/Jahrgangsvorstand ist | **abgelehnt**; die Oberfläche bietet stattdessen „deaktivieren“ an | Sonst zeigen Zuweisungen ins Leere |
| Kandidat:in mit Anmeldung, Klasse mit Anmeldungen, Prüfungsjahr mit Klassen, Diplomarbeit mit Teammitgliedern | **abgelehnt** | Wird noch gebraucht |
| Ändern auf eine nicht vorhandene Lehrperson, Klasse usw. | **abgelehnt** | Kein Verweis ins Leere |

Getestet in `tests/test_konsistenz.py` (15 Tests). Dabei wurde ein Fehler gefunden und behoben: Die Oberfläche
prüfte beim Löschen einer Lehrperson nur Prüfer und Beisitz, nicht Vorsitz und Jahrgangsvorstand. Das Löschen
stürzte dann ab, jetzt erscheint eine verständliche Meldung.

## Bestehende Datenbanken

`webapp/db.py` ergänzt neue Spalten und den Index auf `lehrperson.personen_id` beim Start automatisch. Geprüft mit einer gefüllten Demo-Datenbank aus dem Stand vor Version 1.2: alle Kandidat:innen, Prüfungsfächer, Zuweisungen und Noten bleiben erhalten.

## Noch offen

- Räume und Vorbereitungsräume für die Planung (siehe `Abgleich_Teilsysteme.md`).
- Datenmodell mit den Teilsystemen umstellen: Julian schreibt in dieses Schema (Schritt 2 aus PR #55), die Oberfläche setzt `quelle_* = 'manuell'` beim Speichern.
- `note_jn` für BET/UFW aus `v_note_bet_ufw` befüllen, sobald die Jahresnoten importiert werden (Import der Notenlisten).
- Ob der Vorsitz eine externe Person sein kann (dann als Lehrperson in den Stammdaten anlegen).
