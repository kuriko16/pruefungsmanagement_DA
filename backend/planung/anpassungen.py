
"""Manuelle Terminänderungen mit Konfliktprüfung."""

from dataclasses import replace
from .planung import validate


def termin_verschieben(plan, pruefung_id, session,
                       neuer_beginn, sessions, unavailable=()):

    treffer = [
        slot for slot in plan
        if slot.exam.id == pruefung_id
    ]

    if len(treffer) != 1:
        raise ValueError('Prüfung nicht eindeutig gefunden')

    if session not in sessions:
        raise ValueError('Ungültiger Prüfungshalbtag')

    alter_termin = treffer[0]

    neuer_termin = replace(
        alter_termin,
        session=session,
        start=neuer_beginn
    )

    neuer_plan = [
        slot for slot in plan
        if slot.exam.id != pruefung_id
    ]

    neuer_plan.append(neuer_termin)

    konflikte = validate(neuer_plan, unavailable)

    if konflikte:
        meldung = '; '.join(
            f'{pid}: {grund}'
            for pid, grund in konflikte
        )

        raise ValueError(meldung)

    return sorted(
        neuer_plan,
        key=lambda x: (x.start, x.session.room)
    )
