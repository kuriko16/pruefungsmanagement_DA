"""Priorisierung nichtkatholischer Religionsprüfungen."""

NICHTKATHOLISCHE_RELIGION = {
    'risl',
    'rgor',
    'islamische religion',
    'griechisch-orthodoxe religion',
    'orthodoxe religion',
    'evangelische religion'
}


def hat_prioritaet(fach):
    return fach.strip().casefold() in NICHTKATHOLISCHE_RELIGION