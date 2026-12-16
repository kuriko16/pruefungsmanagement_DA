"""Themengebiete pro Prüfungsfach pflegen (MS-05).

Themengebiete gelten pro Prüfungsjahr und Fach. Man kann sie für ein Fach bearbeiten
oder in einem Schritt für mehrere Fächer ergänzen bzw. von einem Fach in andere übernehmen.
"""
from contextlib import closing

from flask import Blueprint, flash, redirect, render_template, request, url_for

import db

themen = Blueprint("themen", __name__)


def jahr_id(con):
    jahre = con.execute("SELECT id, bezeichnung FROM pruefungsjahr ORDER BY bezeichnung DESC").fetchall()
    gewaehlt = request.cookies.get("jahr")
    for j in jahre:
        if j["bezeichnung"] == gewaehlt:
            return j["id"]
    return jahre[0]["id"] if jahre else None


def faecher(con, jid):
    """Alle mündlichen Fächer, die im Prüfungsjahr vorkommen, plus Fächer, die schon Themen haben."""
    return [r[0] for r in con.execute("""
        SELECT DISTINCT pf.fach FROM pruefungsfach pf JOIN anmeldung a ON a.id = pf.anmeldung_id
        JOIN klasse k ON k.id = a.klasse_id WHERE pf.art = 'muendlich' AND k.pruefungsjahr_id = ?
        UNION SELECT fach FROM themengebiet WHERE pruefungsjahr_id = ? ORDER BY 1""", (jid, jid))]


def anhaengen(con, jid, fach, titel):
    nr = con.execute("SELECT COALESCE(MAX(nr), 0) + 1 FROM themengebiet WHERE pruefungsjahr_id=? AND fach=?",
                     (jid, fach)).fetchone()[0]
    con.execute("INSERT OR IGNORE INTO themengebiet(pruefungsjahr_id, fach, nr, titel) VALUES (?,?,?,?)",
                (jid, fach, nr, titel))


@themen.route("/themengebiete", methods=["GET", "POST"])
def seite():
    with closing(db.verbinden()) as con:
        jid = jahr_id(con)
        alle = faecher(con, jid)
        fach = request.values.get("fach") or (alle[0] if alle else "")

        if request.method == "POST":
            aktion = request.form.get("aktion")
            if aktion == "neu":
                ziele = request.form.getlist("ziele") or [fach]
                titel = [t.strip() for t in request.form.get("titel", "").splitlines() if t.strip()]
                for f in ziele:
                    for t in titel:
                        anhaengen(con, jid, f, t)
                flash(f"{len(titel)} Themengebiet(e) bei {len(ziele)} Fach/Fächern ergänzt.", "ok")
            elif aktion == "speichern":
                for tid, t in zip(request.form.getlist("id"), request.form.getlist("titel_alt")):
                    if t.strip():
                        con.execute("UPDATE themengebiet SET titel=? WHERE id=?", (t.strip(), tid))
                flash("Änderungen gespeichert.", "ok")
            elif aktion == "loeschen":
                con.execute("DELETE FROM themengebiet WHERE id=?", (request.form["id"],))
                flash("Themengebiet gelöscht.", "ok")
            elif aktion == "uebernehmen":
                quelle = [r["titel"] for r in con.execute(
                    "SELECT titel FROM themengebiet WHERE pruefungsjahr_id=? AND fach=? ORDER BY nr", (jid, fach))]
                ziele = [f for f in request.form.getlist("ziele") if f != fach]
                for f in ziele:
                    for t in quelle:
                        anhaengen(con, jid, f, t)
                flash(f"Themengebiete von {fach} in {len(ziele)} Fach/Fächer übernommen.", "ok")
            con.commit()
            return redirect(url_for("themen.seite", fach=fach))

        liste = con.execute("SELECT * FROM themengebiet WHERE pruefungsjahr_id=? AND fach=? ORDER BY nr",
                            (jid, fach)).fetchall()
        anzahl = dict(con.execute("SELECT fach, COUNT(*) FROM themengebiet WHERE pruefungsjahr_id=? GROUP BY fach",
                                  (jid,)).fetchall())
    return render_template("themengebiete.html", faecher=alle, fach=fach, liste=liste, anzahl=anzahl)
