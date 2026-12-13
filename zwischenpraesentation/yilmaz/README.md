# Prüfungsunterlagen zur Zwischenpräsentation am 14. Dezember 2026

**Yilmaz Yükseloglu · Folien 11 und 12 · Minute 12 bis 15**

[PowerPoint mit Notizen](Folien_11-12.pptx) · [PDF für die Vorführung](Folien_11-12.pdf) · [Sprechkarte und Fragen](Sprechkarte.pdf) · [KI-Literaturverzeichnis](KI-Literaturverzeichnis.md)

Die zwei Folien im gemeinsamen Foliensatz direkt nach Klentis Planungsalgorithmus und vor Mikails Live-Demo einsetzen. In PowerPoint die beiden Platzhalter ersetzen und die Quellformatierung beibehalten. Die Folien enthalten alle Bilder und funktionieren offline.

## Sechs Stichworte für die Generalprobe

| Zeit | Folie | Stichwort |
| --- | --- | --- |
| 0:00–0:25 | 11 | Klenti aufgreifen. Ein verrutschtes Kreuz hätte Folgen. |
| 0:25–1:00 | 11 | Links die Schulvorlage zeigen. Rechts bei Ben auf AM und Deutsch deuten. |
| 1:00–1:30 | 11 | Zehn Personen in der Übersicht, 60 Prüfungen im Detailblatt. Die ID trennt gleiche Namen. |
| 1:30–2:05 | 12 | Folie wechseln. Ben, Datum und „noch offen“ zeigen. Beide PDF-Formulare sind Entwürfe. Strg+P. |
| 2:05–2:30 | 12 | Jedes Jahr hat seine eigene v1. Bei neuem Layout v2 anlegen und die Zuordnung testen. |
| 2:30–3:00 | 12 | Beim Handzeichen zum Ausblick wechseln. Zeitplan, Word, dann direkt an Mikail übergeben. |

## Sprechtext für etwa drei Minuten

Der Text hat 382 Wörter. Einmal laut mit Stoppuhr durchgehen. Bei 1:30 auf Folie 12 wechseln. Beim Handzeichen nach 2:30 zum Ausblick übergehen. Falls der Durchlauf länger als drei Minuten dauert, den Satz über gleiche Namen weglassen.

### 0:00–0:25 · Warum ein zweites Mal tippen?

Klenti hat gerade gezeigt, wie die Prüfungen geplant werden. Jetzt braucht die Schule Unterlagen, mit denen sie am Prüfungstag arbeiten kann. Bisher tippt sie Namen und Fächer noch einmal in die Excel-Übersicht für die Reife- und Diplomprüfung. Dabei reicht schon eine verrutschte Zeile, und ein Kreuz steht bei der falschen Person.

### 0:25–1:00 · Ein Kreuz für Ben Bauer

Links seht ihr die Excel-Vorlage, die wir von der Schule bekommen haben. Wir haben die persönlichen Daten daraus entfernt. Rechts seht ihr denselben Ausschnitt nach dem Export mit erfundenen Testdaten. Schaut auf die erste Zeile. Ben Bauer ist für die schriftliche Prüfung in Angewandter Mathematik angemeldet. Darum steht bei AM ein Kreuz. Bei der schriftlichen Deutschprüfung bleibt das Feld leer. Genau diese Zuordnung liest die App für die gewählte Klasse und das Prüfungsjahr aus unserer Datenbank.

### 1:00–1:30 · Zehn Personen, 60 Prüfungen

Der Unterschied zwischen Übersicht und Prüfungsliste wird bei dieser Klasse besonders deutlich. In der Übersicht stehen zehn Personen. Im zweiten Excel-Blatt, den Prüfungsdetails, stehen für dieselben zehn Personen insgesamt sechzig Prüfungen. Dort kann Herr Angerer für jede einzelne Prüfung nachsehen, wer prüft und wer den Beisitz übernimmt. Eine Änderung trägt er in der App ein und lädt die Übersicht erneut herunter. Auch bei zwei gleichen Namen können wir die Personen über ihre jeweilige ID auseinanderhalten.

### 1:30–2:05 · Was der Prüfungszettel zeigt

Hier begegnet uns Ben wieder. Auf seinem Prüfungszettel steht Angewandte Mathematik, und als Prüfungstag ist der fünfte Mai eingetragen. Bei Beginn und Raum steht ausdrücklich „noch offen“. So sieht man sofort, was noch fehlt. Mein Export übernimmt vorhandene Angaben. Er erfindet keine Uhrzeit und berechnet auch keine Gesamtnote. Zusätzlich gibt es eine Übersicht für die Kommission. Beide PDF-Formulare sind noch Entwürfe. Im geöffneten PDF kann Herr Angerer mit der Tastenkombination Strg und P drucken.

### 2:05–2:30 · Was sich im nächsten Jahr ändert

Und was passiert, wenn die Schule nächstes Jahr die Excel-Vorlage ändert? Rechts seht ihr zwei Prüfungsjahre. Beide haben ihre eigene Version eins. Ändert sich das Layout, legen wir eine zweite Version an und prüfen, ob die Daten in den richtigen Spalten landen. So bleibt die bisherige Vorlage unverändert.

### 2:30–3:00 · Was noch fehlt und wer übernimmt

Für den mündlichen Zeitplan haben wir schon die zweite Schulvorlage. Momentan ist sie noch leer. Als Nächstes sollen dort die von Klenti berechneten Zeiten stehen. Für die Serienbriefe brauchen wir noch die Word-Vorlagen der Schule. Dann können wir auch dafür dieselben Daten verwenden. Und damit Herr Angerer das alles ohne Programmieren bedienen kann, gibt es die Oberfläche. Mikail.

## Fünf mögliche Betreuerfragen

**Was passiert, wenn die Schule die Vorlage ändert?**

Wir legen für das betreffende Prüfungsjahr eine neue Version an, zum Beispiel v2. Verschieben sich Spalten, passen wir die Zuordnung an und prüfen den Export mit Testdaten. Die v1 bleibt erhalten.

**Warum braucht die Schule Excel und PDF?**

In Excel kann die Schule die gewohnte Übersicht weiterbearbeiten. Das PDF liefert ein einheitliches Druckbild für den Prüfungstag. Änderungen, die beim nächsten Export erhalten bleiben sollen, gehören in die App.

**Wie verhindert ihr, dass sich Prüfungsjahre vermischen?**

Die App liest die Daten für das ausgewählte Jahr aus SQLite und prüft, ob die gewählte Klasse dazugehört. Dazu wählt sie die passende Vorlagenversion. Eine Klasse aus einem anderen Prüfungsjahr wird abgewiesen.

**Was passiert, wenn Angaben fehlen?**

Beim Beispiel fehlt der Raum. Der Zettel zeigt „noch offen“. Fehlende Noten erscheinen als Strich. Der Export entscheidet weder über die Zulassung noch über eine Kompensationsprüfung.

**Woher wisst ihr, dass die Liste stimmt?**

Für die Testklasse 5AHWIM vergleiche ich die zehn Personen und 60 Prüfungen mit der Datenbank. Die Tests prüfen unter anderem gleiche Namen mit verschiedenen IDs, Jahresgrenzen und die unveränderte Ausgangsvorlage.

## Drei weitere Fragen zum Üben

<details>
<summary>Was läuft auch ohne LibreOffice?</summary>

Die App erzeugt Prüfungszettel und Kommissionsübersicht direkt mit ReportLab. Excel lässt sich ebenfalls herunterladen. LibreOffice wird nur für PDF-Kopien der beiden Excel-Vorlagen gebraucht.

</details>

<details>
<summary>Welche Daten habt ihr für die Folien verwendet?</summary>

Alle gezeigten Personen, IDs, Termine und Noten stammen aus dem Testdatengenerator. Das Layout ist eine bereinigte Schulvorlage. Ein Test mit echten Prüfungsdaten beim Auftraggeber steht noch aus.

</details>

<details>
<summary>Wie habt ihr KI eingesetzt?</summary>

KI hat die Folien, den Sprechentwurf, die Fragen und den Vorschlag zum Direktdruck vorbereitet. Die verwendeten Aufgaben sind dokumentiert. Die gezeigten Daten lassen sich in der Demo nachvollziehen.

</details>

## So lässt sich das Beispiel nachstellen

1. Eine **separate Demo-Installation** mit den erfundenen Testdaten aus [tools/demodaten.py](../../tools/demodaten.py) verwenden. Keine vorhandene Schuldatenbank zurücksetzen.
2. Unter **Prüfungsunterlagen** das Prüfungsjahr **2026/27**, die Klasse **5AHWIM** und die Version **v1** wählen.
3. In der **RDP-Übersicht** auf **Excel herunterladen** klicken. Die erste Seite enthält die Klassenübersicht. Im Tabellenblatt **Prüfungsdetails** stehen 60 Prüfungen für zehn Personen. Auf Folie 11 ist ein Ausschnitt der schriftlichen Prüfungen zu sehen.
4. Zum Vergleich die [bereinigte Excel-Vorlage](../../vorlagen/2026_27/v1/uebersicht_rdp.xlsx) öffnen. Beide Excel-Ausschnitte wurden in derselben Druckansicht mit LibreOffice Calc gerendert.
5. Bei **Prüfungszettel** das PDF öffnen. Auf Seite 1 steht die schriftliche Mathematikprüfung von Ben Bauer am 05.05.2027. Beginn und Raum sind offen. Die **Kommissionsübersicht** fasst die Prüfungen pro Klasse zusammen.
6. Zum Prüfen des Druckdialogs **Drucken** verwenden, sofern verfügbar, oder im geöffneten PDF **Strg+P** drücken. Für die Probe den Dialog wieder abbrechen. Die Prüfungszettel der ganzen Klasse umfassen 60 Seiten.

**Für die Präsentation genügen die beiden fertigen Folien.** Die App erstellt Prüfungszettel und Kommissionsübersicht auch ohne LibreOffice. Die PDF-Kopie der Excel-Vorlagen ist für diesen Vortrag nicht erforderlich.

Die Bilder stammen aus der lokalen Demo auf Basis von [9abe911](https://github.com/kuriko16/pruefungsmanagement_DA/commit/9abe91191032a15cf826203e9fcf305479266d6a). Alle gezeigten Personendaten sind erfunden. Die [Beschreibung der Prüfungsunterlagen](../../docs/pruefungsunterlagen.md) erläutert die Grenzen der aktuellen Ausgabe.
