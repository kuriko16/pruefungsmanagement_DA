# Automatisiertes Planungssystem für die mündliche RDP

**Verantwortlich:** Klenti Zoto  
**Entwicklungsstand:** V0.3  
**Stand:** 12.12.2026

## Zielsetzung

Ziel des Planungsmoduls ist die Automatisierung der Terminvergabe für mündliche Reife- und Diplomprüfungen. Der bisher manuell erstellte Prüfungszeitplan soll anhand vorhandener Prüfungsdaten automatisch generiert werden.

## Technische Umsetzung

Das Planungsmodul wurde in Python entwickelt und verwendet die gemeinsame SQLite-Datenbank. Die automatische Terminvergabe erfolgt mittels eines Greedy-Algorithmus.

Priorisierte Prüfungen werden zuerst bearbeitet. Für jede Prüfung wird der früheste zulässige Termin gesucht. Nicht einplanbare Prüfungen werden mit den jeweiligen Fehlerursachen separat ausgegeben.

## Modulstruktur

| Datei | Verantwortlichkeit |
|---|---|
| modelle.py | Datenklassen für Prüfungen, Halbtage und Termine |
| planung.py | Greedy-Algorithmus, Konfliktprüfung und Export |
| datenbank.py | Lesender SQLite-Datenbankzugriff |
| integration.py | Verbindung zwischen Datenbank und Algorithmus |
| prioritaeten.py | Priorisierung nichtkatholischer Religionsprüfungen |
| anpassungen.py | Manuelle Terminverschiebung mit Konfliktprüfung |
| excel_export.py | Erstellung der Prüfungshalbtagübersichten |
| test_planung.py | Automatisierte Softwaretests |

## Berücksichtigte Restriktionen

- Keine zeitliche Doppelbelegung von Kandidaten
- Keine zeitliche Doppelbelegung von Lehrpersonen
- Keine zeitliche Doppelbelegung von Prüfungsräumen
- Berücksichtigung der Vorbereitungskapazität
- Einhaltung vorgegebener Prüfungstage
- Berücksichtigung von Verfügbarkeitsintervallen, sofern bereitgestellt
- Bevorzugte Planung bekannter nichtkatholischer Religionsprüfungen
- Erkennung unvollständiger Prüfungszuweisungen

## Testlauf mit synthetischen Daten

| Kennzahl | Ergebnis |
|---|---:|
| Eingelesene mündliche Prüfungen | 97 |
| Vollständige Prüfungszuweisungen | 29 |
| Erfolgreich eingeplante Prüfungen | 29 |
| Unvollständige Prüfungszuweisungen | 68 |
| Erkannte Konflikte im erzeugten Plan | 0 |
| Automatisierte Testmethoden | 22 |

Alle vollständig zugewiesenen Prüfungen konnten im bisherigen Demodatensatz erfolgreich eingeplant werden.

## Programmausführung

Datenbankgestützte Prüfungsplanung:

`python -m backend.planung.integration`

Automatisierte Tests:

`python -m unittest discover -s backend/planung -p test_planung.py -v`

## Integration

Das Planungsmodul wurde auf einem separaten Integrationsbranch mit der gemeinsamen Flask-Weboberfläche verbunden. Der erzeugte Prüfungsplan kann im Browser angezeigt und als Excel-Datei heruntergeladen werden.

## Aktuelle Einschränkungen

Der Greedy-Algorithmus garantiert keine global optimale Lösung. Prüfungsräume, zusätzliche Kommissionsmitglieder und bestimmte Zeitparameter sind derzeit als Demoannahmen hinterlegt.

## Weitere Entwicklung bis April 2027

- Tatsächliche Raum- und Kommissionszuordnungen
- Verwaltung von Lehrerverfügbarkeiten
- Pausen und Aufsichtsplanung
- Dauerhafte Speicherung manueller Terminänderungen
- Bedienung manueller Terminänderungen über die Weboberfläche
- Vergleich zwischen Greedy und Constraint-Programmierung
- Erweiterte Integrations- und Performancetests
- Abstimmung der endgültigen Planungsregeln mit dem Auftraggeber