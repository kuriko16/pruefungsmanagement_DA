# Abgleich des Datenmodells mit den Teilsystemen (SB-08)

Sirin Ben Hamza · Stand 15.12.2026 · Datenmodell Version 1.3

Geprüft wurde im Code, welche Tabellen und Spalten jedes Teilsystem liest oder schreibt, und ob es sie im
gemeinsamen Schema (`backend/schema.sql`) gibt. Ergebnisse der Teammitglieder selbst (Rückmeldung) stehen in
der letzten Spalte und werden ergänzt.

## Ergebnis je Teilsystem

| Teilsystem | Stand geprüft | Verwendet | Fehlt im Schema? | Befund | Rückmeldung |
|---|---|---|---|---|---|
| **Import (Julian)** | PR #54, #55 | Kandidat, Klasse, Anmeldung, Prüfungsfach, Diplomarbeit, Lehrperson, Importprotokoll | nein, seit Version 1.2 | Wunschliste aus PR #55 vollständig umgesetzt (quelle_*, Sokrates-ID der Lehrperson, eindeutiges Kürzel, Note der Diplomarbeit, letzter Import). Offen: Umstellung des Imports auf das gemeinsame Schema (Schritt 2). | abgestimmt (PR #55) |
| **Oberfläche (Mikail)** | `main`, PR #52 | alle Tabellen inkl. `themengebiet` | nein | Alle verwendeten Spalten sind im Schema. **Fehler behoben:** Lehrpersonen, die Vorsitz oder Jahrgangsvorstand einer Klasse sind, ließen sich nicht löschen und führten zu einem Absturz; jetzt erscheint eine Meldung. **Offen:** Beim Speichern von Prüfer, Beisitz und Note sollte `quelle_* = 'manuell'` gesetzt werden, sonst greift der Schutz vor dem Überschreiben nicht. | ausständig |
| **Unterlagen (Yilmaz)** | `main` | Prüfungsjahr, Klasse, Kandidat, Anmeldung, Prüfungsfach, Lehrperson, Diplomarbeit | nein | Alle verwendeten Spalten sind im Schema. Für die Kommissionsübersicht stehen Vorsitz und Jahrgangsvorstand jetzt bei der Klasse (`klasse.vorsitz_id`, `jahrgangsvorstand_id`). | ausständig |
| **Planung (Klenti)** | `integration/rdp-demo` | Prüfungsjahr, Klasse, Kandidat, Anmeldung, Prüfungsfach (mündlich), Lehrperson, `pruefungstag` | **Räume** | Vorsitz und Jahrgangsvorstand sind in der Planung Platzhalter, sie stehen jetzt bei der Klasse. **Räume und Vorbereitungsräume** sind ebenfalls Platzhalter und fehlen im Schema. **Religion:** Die Planung erkennt nicht-katholische Religion am Fachnamen („islamische Religion“ usw.). eduFLOW liefert aber nur „Religion“, die Regel würde mit echten Daten nie greifen. Lösung in Version 1.3: `pruefungsfach.frueh_einplanen`, händisch vom Abteilungsvorstand gesetzt. | ausständig |

## Nächste Schritte daraus

1. **Mikail:** `quelle_* = 'manuell'` beim Speichern setzen; Vorsitz und Jahrgangsvorstand je Klasse und „früh einplanen“ je Religionsprüfung in der Oberfläche eingeben lassen.
2. **Klenti:** `klasse.vorsitz_id`, `jahrgangsvorstand_id` und `pruefungsfach.frueh_einplanen` statt Platzhalter bzw. Fachnamen verwenden.
3. **Sirin mit Klenti:** Räume ins Datenmodell aufnehmen. Vorschlag aus Sirins Entwurf eines erweiterten Modells (noch nicht im Repository): Tabelle `raum` und ein Prüfungsblock je Klasse und Halbtag mit Prüfungs- und Vorbereitungsraum.
4. **Julian:** Schritt 2 aus PR #55 (Import schreibt in das gemeinsame Schema).
5. **Alle:** Rückmeldung in die letzte Spalte dieser Tabelle eintragen.
