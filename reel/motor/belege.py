"""Prüft die Belege des Produkt-Schritts gegen die Repo: Steht der Wortlaut wirklich dort?"""

import re
from pathlib import Path

GROSS = 2000000  # größere Dateien sind keine Quelle, sondern Daten


def _flach(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def stand(beleg, wurzel):
    """belegt, verschoben, fehlt, extern oder ungeprueft"""
    quelle, wortlaut = beleg["quelle"].strip(), _flach(beleg.get("wortlaut") or "")
    if re.match(r"https?://", quelle):
        return "extern"
    treffer = re.match(r"(.+?)(?::(\d+))?$", quelle)
    wurzel = Path(wurzel).resolve()
    datei = (wurzel / treffer.group(1)).resolve()
    if wurzel not in datei.parents or not datei.is_file() or datei.stat().st_size > GROSS:
        return "fehlt"
    if not wortlaut:
        return "ungeprueft"
    zeilen = datei.read_text(encoding="utf-8", errors="replace").splitlines()
    if treffer.group(2):
        nummer = int(treffer.group(2))
        if wortlaut in _flach(" ".join(zeilen[max(0, nummer - 1):nummer + 4])):
            return "belegt"
    return ("verschoben" if treffer.group(2) else "belegt") if wortlaut in _flach(" ".join(zeilen)) else "fehlt"


def pruefen(produkt, wurzel):
    return [dict(b, stand=stand(b, wurzel)) for b in produkt["belege"]]
