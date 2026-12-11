"""Zeitplan der mündlichen RDP in der Oberfläche (Klentis Planungsmodul, KZ-02/KZ-03/KZ-07).

Die Oberfläche liefert die Eingaben (Prüfer:in, Beisitz, Prüfungstag aus der Zuweisung),
backend/planung rechnet daraus einen konfliktfreien Plan. Hier wird nur angezeigt und exportiert.
"""
import sqlite3
import tempfile
from collections import defaultdict
from contextlib import closing
from dataclasses import replace
from pathlib import Path

from flask import Blueprint, render_template, request, send_file

import db
from planung.datenbank import lade_pruefungen
from planung.integration import erstelle_halbtage, konvertiere_pruefungen
from planung.planung import export, schedule, validate

zeitplan = Blueprint("zeitplan", __name__)


def jahr_lesen(con):
    jahre = [r[0] for r in con.execute("SELECT bezeichnung FROM pruefungsjahr ORDER BY bezeichnung DESC")]
    gewaehlt = request.cookies.get("jahr")
    return gewaehlt if gewaehlt in jahre else (jahre[0] if jahre else None)


def plan_erstellen(con, jahr):
    """Plan für ein Prüfungsjahr berechnen. Religion wird vorgezogen (KZ-03)."""
    pruefungen = lade_pruefungen(con, jahr)
    exams, unvollstaendig = konvertiere_pruefungen(pruefungen)
    exams = [replace(e, priority="relig" in e.subject.lower()) for e in exams]
    plan, nicht_planbar = schedule(exams, erstelle_halbtage(exams))
    return pruefungen, plan, unvollstaendig + nicht_planbar, validate(plan)


@zeitplan.get("/zeitplan")
def seite():
    with closing(db.verbinden()) as con:
        jahr = jahr_lesen(con)
        pruefungen, plan, offen, konflikte = plan_erstellen(con, jahr)
        lehrer = {str(r["id"]): f"{r['nachname']} {r['vorname']}" for r in con.execute("SELECT * FROM lehrperson")}
    namen = {str(p["pruefung_id"]): p for p in pruefungen}
    klasse = request.args.get("klasse", "")
    tage = defaultdict(list)
    for s in plan:
        if not klasse or s.exam.group == klasse:
            tage[s.start.date()].append(s)
    offen_liste = [(namen[i], grund) for i, grund in offen if not klasse or namen[i]["klasse"] == klasse]
    klassen = sorted({p["klasse"] for p in pruefungen})
    return render_template("zeitplan.html", tage=sorted(tage.items()), offen=offen_liste, lehrer=lehrer,
                           namen=namen, klassen=klassen, klasse=klasse, anzahl=len(pruefungen),
                           geplant=len(plan), n_offen=len(offen), konflikte=len(konflikte))


@zeitplan.get("/zeitplan/excel")
def excel():
    with closing(db.verbinden()) as con:
        jahr = jahr_lesen(con)
        _, plan, offen, _ = plan_erstellen(con, jahr)
    tmp = Path(tempfile.mkdtemp())
    export(plan, offen, tmp)
    name = f"Zeitplan_muendliche_RDP_{(jahr or '').replace('/', '_')}.xlsx"
    return send_file(tmp / "pruefungsplan.xlsx", as_attachment=True, download_name=name)
