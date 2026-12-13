"""Notenberechnung für das Schwerpunktfach BET/UFW.

Vorgabe (Mag. Kalinka, 13.12.2026):
    Note = 2/6 * BET + 4/6 * UFW
    Kommt eine Kommanote heraus, wird ab ,6 aufgerundet, sonst abgerundet.

Umsetzung ohne Kommazahlen:
    2/6 * BET + 4/6 * UFW = (BET + 2 * UFW) / 3
    Der Rest der Division durch 3 ist 0, 1 oder 2, also ,0 / ,33 / ,67.
    Nur ,67 liegt ab ,6, darum wird nur bei Rest 2 aufgerundet.

Dieselbe Rechnung steht als Sicht v_note_bet_ufw in backend/schema.sql.
"""


def note_bet_ufw(bet: int, ufw: int) -> int:
    """Note für BET/UFW aus der Note in Betriebstechnik (BET) und in
    Unternehmensführung und Wirtschaftsrecht (UFW) berechnen."""
    for name, note in (("BET", bet), ("UFW", ufw)):
        if isinstance(note, bool) or not isinstance(note, int) or not 1 <= note <= 5:
            raise ValueError(f"Note {name} muss eine ganze Zahl von 1 bis 5 sein, nicht {note!r}")
    ganz, rest = divmod(bet + 2 * ufw, 3)
    return ganz + 1 if rest == 2 else ganz
