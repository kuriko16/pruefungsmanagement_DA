"""Automatische Tests für die Weboberfläche (mit Demodaten, eigene Test-Datenbank).

Ausführen:  python -m pytest tests -q
"""
import io
import os
import sys
import tempfile
from pathlib import Path

import openpyxl
import pytest

PROJEKT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def client():
    tmp = tempfile.mkdtemp()
    os.environ["PM_DB"] = str(Path(tmp) / "test.db")   # nie die echte Datenbank verwenden
    sys.path[:0] = [str(PROJEKT / "webapp"), str(PROJEKT / "tools"), str(PROJEKT / "backend")]
    import demodaten
    import app as webapp
    dateien = [demodaten.schreibe_xlsx(k, demodaten.erzeuge_klasse(k, demodaten.random.Random(1), iter(range(10000001, 10099999))), Path(tmp))
               for k in demodaten.KLASSEN]
    webapp.app.config["TESTING"] = True
    c = webapp.app.test_client()
    c.dateien = dateien
    return c


def importiere(client, dateien):
    daten = {"jahr": "2026/27", "dateien": [(io.BytesIO(d.read_bytes()), d.name) for d in dateien]}
    return client.post("/import", data=daten, content_type="multipart/form-data")


def test_import_ueber_button(client):
    r = importiere(client, client.dateien)
    assert r.status_code == 200
    seite = r.get_data(as_text=True)
    assert "R05" in seite            # nicht verbindliche Anmeldung wird gemeldet
    assert "importiert" in seite


def test_alle_seiten_laden(client):
    for url in ["/", "/kandidaten", "/zuweisung", "/lehrpersonen", "/import", "/anmeldung/1", "/themengebiete", "/zeitplan"]:
        assert client.get(url).status_code == 200, url


def test_zuweisung_note_und_reimport_bleiben_erhalten(client):
    client.post("/lehrpersonen", data={"aktion": "neu", "nachname": "Test", "vorname": "Prüfer", "kuerzel": "tst"})
    import db
    con = db.verbinden()
    lehrer = con.execute("SELECT id FROM lehrperson WHERE nachname='Test'").fetchone()[0]
    fach = con.execute("SELECT id FROM pruefungsfach WHERE anmeldung_id=1 ORDER BY id LIMIT 1").fetchone()[0]
    a = con.execute("SELECT * FROM kandidat k JOIN anmeldung a ON a.personen_id=k.personen_id WHERE a.id=1").fetchone()
    con.close()
    client.post("/anmeldung/1", data={"nachname": a["nachname"], "vorname": a["vorname"],
                                      f"pruefer_{fach}": lehrer, f"tag_{fach}": "2027-06-10", f"note_mp_{fach}": "2"})
    importiere(client, client.dateien)          # gleicher Import noch einmal
    con = db.verbinden()
    z = con.execute("SELECT * FROM pruefungsfach WHERE id=?", (fach,)).fetchone()
    con.close()
    assert (z["pruefer_id"], z["pruefungstag"], z["note_mp"]) == (lehrer, "2027-06-10", 2)


def test_ungueltige_note_wird_abgelehnt(client):
    import db
    con = db.verbinden()
    fach = con.execute("SELECT id FROM pruefungsfach WHERE anmeldung_id=2 LIMIT 1").fetchone()[0]
    a = con.execute("SELECT k.* FROM kandidat k JOIN anmeldung a ON a.personen_id=k.personen_id WHERE a.id=2").fetchone()
    con.close()
    r = client.post("/anmeldung/2", data={"nachname": a["nachname"], "vorname": a["vorname"], f"note_mp_{fach}": "7"},
                    follow_redirects=True)
    assert "ungültig" in r.get_data(as_text=True)


def test_sammelzuweisung_und_filter(client):
    import db
    con = db.verbinden()
    klasse = con.execute("SELECT id FROM klasse WHERE name='5CHWIL'").fetchone()[0]
    lehrer = con.execute("SELECT id FROM lehrperson WHERE nachname='Test'").fetchone()[0]
    con.close()
    client.post("/zuweisung", data={"klasse": klasse, "gruppe": ["schriftlich|Fachtheorie"],
                                    "pruefer": [lehrer], "beisitz": [""], "tag": ["2027-05-06"]})
    con = db.verbinden()
    offen = con.execute("""SELECT COUNT(*) FROM pruefungsfach pf JOIN anmeldung a ON a.id=pf.anmeldung_id
                           WHERE a.klasse_id=? AND pf.fach='Fachtheorie' AND pf.pruefer_id IS NULL""", (klasse,)).fetchone()[0]
    con.close()
    assert offen == 0
    seite = client.get(f"/kandidaten?lehrer={lehrer}").get_data(as_text=True)
    assert "Treffer" in seite and "Keine Treffer" not in seite


def test_druckauswahl_und_pdf_ausgabe(client, monkeypatch):
    import dokumente_routen

    importiere(client, client.dateien)
    monkeypatch.setattr(dokumente_routen, "libreoffice_pfad", lambda: None)
    html = client.get("/dokumente").get_data(as_text=True)
    assert "drucken.js" in html
    assert 'data-drucken="uebersicht.pdf"' not in html
    assert 'data-drucken="zeitplan.pdf"' not in html
    for datei in ("pruefungszettel.pdf", "kommission.pdf"):
        assert f'data-drucken="{datei}"' in html
        assert f'value="{datei}" formtarget="_blank"' in html
        antwort = client.get("/dokumente/download", query_string={"klasse": 1, "ausgabe": datei})
        assert antwort.mimetype == "application/pdf" and antwort.data.startswith(b"%PDF-")
        assert antwort.headers["Content-Disposition"].startswith("inline")
        assert antwort.headers["Cache-Control"] == "no-store"
    monkeypatch.setattr(dokumente_routen, "libreoffice_pfad", lambda: "soffice")
    html = client.get("/dokumente").get_data(as_text=True)
    assert 'data-drucken="uebersicht.pdf"' in html
    assert 'data-drucken="zeitplan.pdf"' in html
    fehler = client.get("/dokumente/download?klasse=99999&ausgabe=kommission.pdf", follow_redirects=True)
    assert fehler.mimetype == "text/html" and b"meldung fehler" in fehler.data


def test_export_excel(client):
    r = client.get("/export/uebersicht")
    wb = openpyxl.load_workbook(io.BytesIO(r.data))
    assert {"5AHWIM", "5BHWII", "5CHWIL"} <= set(wb.sheetnames)
    ws = wb["5CHWIL"]
    assert ws["E7"].value == "Prüfungen schriftlich"
    assert any(c.value == "Test" for c in ws[10])   # Prüfer-Nachname steht in Zeile 10


def test_loeschen(client):
    r = client.post("/anmeldung/3/loeschen", follow_redirects=True)
    assert "gelöscht" in r.get_data(as_text=True)
    assert client.get("/anmeldung/3", follow_redirects=True).status_code == 200


def test_themengebiete_fuer_mehrere_faecher(client):
    client.post("/themengebiete", data={"aktion": "neu", "fach": "Religion", "titel": "Ethik\nWeltreligionen",
                                        "ziele": ["Religion", "Ethik"]})
    client.post("/themengebiete", data={"aktion": "neu", "fach": "Religion", "titel": "Ethik"})  # doppelt -> ignoriert
    import db
    con = db.verbinden()
    zeilen = con.execute("SELECT fach, nr, titel FROM themengebiet ORDER BY fach, nr").fetchall()
    con.close()
    assert [tuple(z) for z in zeilen] == [("Ethik", 1, "Ethik"), ("Ethik", 2, "Weltreligionen"),
                                          ("Religion", 1, "Ethik"), ("Religion", 2, "Weltreligionen")]
    assert "Weltreligionen" in client.get("/themengebiete?fach=Ethik").get_data(as_text=True)


def test_zeitplan_aus_zuweisung(client):
    import db
    con = db.verbinden()
    klasse = con.execute("SELECT id FROM klasse WHERE name='5AHWIM'").fetchone()[0]
    client.post("/lehrpersonen", data={"aktion": "neu", "nachname": "Test", "vorname": "Beisitz"})
    p = con.execute("SELECT id FROM lehrperson WHERE nachname='Test' AND vorname='Prüfer'").fetchone()[0]
    b = con.execute("SELECT id FROM lehrperson WHERE nachname='Test' AND vorname='Beisitz'").fetchone()[0]
    faecher = [r[0] for r in con.execute("""SELECT DISTINCT fach FROM pruefungsfach pf JOIN anmeldung a ON a.id=pf.anmeldung_id
                                            WHERE a.klasse_id=? AND art='muendlich'""", (klasse,))]
    con.close()
    client.post("/zuweisung", data={"klasse": klasse, "gruppe": [f"muendlich|{f}" for f in faecher],
                                    "pruefer": [p] * len(faecher), "beisitz": [b] * len(faecher),
                                    "tag": ["2027-06-14"] * len(faecher), "ueberschreiben": "1"})
    seite = client.get("/zeitplan?klasse=5AHWIM").get_data(as_text=True)
    assert "14.06.2027" in seite and "Test Prüfer" in seite
    r = client.get("/zeitplan/excel")
    wb = openpyxl.load_workbook(io.BytesIO(r.data))
    assert "Gesamtplan" in wb.sheetnames and wb["Gesamtplan"].max_row > 1
