"""Suchvorschläge sammeln: Was tippen Leute wirklich ein? Standard ist DuckDuckGo, ohne Schlüssel.

Google und YouTube antworten über eine Adresse, die Google nie freigegeben hat. Sie laufen darum nur mit --auch-google.
"""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

GOOGLE = "https://suggestqueries.google.com/complete/search?client=firefox&ie=utf8&oe=utf8&hl={hl}&gl={gl}&q={q}"
QUELLEN = {"duckduckgo": "https://duckduckgo.com/ac/?q={q}&kl={gl}-{hl}", "google": GOOGLE, "youtube": GOOGLE + "&ds=yt"}
# Kurze Saat bringt am meisten, lange Fragen fast nichts.
MUSTER = {"de": ("{}", "{} ohne", "{} app", "wie {}", "{} oder"), "en": ("{}", "{} without", "{} app", "how to {}", "{} vs")}
ABRUFE_MAX = 20
PAUSE_S = 0.5


def _holen(quelle, anfrage, sprache, land):
    url = QUELLEN[quelle].format(q=urllib.parse.quote(anfrage), hl=sprache, gl=land)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "reel-suche/1"}), timeout=8) as a:
        daten = json.loads(a.read(200000).decode("utf-8", "replace"))
    treffer = [d.get("phrase", "") for d in daten if isinstance(d, dict)] if quelle == "duckduckgo" else (daten[1] if len(daten) > 1 else [])
    return [t for t in treffer if isinstance(t, str) and t]


def _gehoert_dazu(text, begriffe):
    """Vorschläge ohne ein Wort der Saat sind Rauschen."""
    worte = [w for b in begriffe for w in re.findall(r"\w{4,}", b.lower())]
    return not worte or any(w[:max(4, len(w) - 2)] in text for w in worte)


def vorschlaege(begriffe, sprache="de", land="de", auch_google=False, holen=_holen):
    """Je Vorschlag: in welchen Quellen er auftaucht und wie weit oben. Das zeigt Formulierungen, keine Suchmenge."""
    muster = MUSTER.get(sprache, MUSTER["en"])
    offen = [(q, m.format(b)) for m in muster for b in begriffe for q in (QUELLEN if auch_google else ("duckduckgo",))]
    gefunden, fehler = {}, {}
    for nummer, (quelle, anfrage) in enumerate(offen[:ABRUFE_MAX]):
        if quelle in fehler:
            continue  # nach einer Absage nicht weiter anklopfen
        if nummer:
            time.sleep(PAUSE_S)
        try:
            treffer = holen(quelle, anfrage, sprache, land)
        except (OSError, ValueError, urllib.error.URLError) as problem:
            fehler[quelle] = str(problem)[:120]
            continue
        for platz, text in enumerate(treffer, 1):
            text = text.lower().strip()
            if _gehoert_dazu(text, begriffe):
                e = gefunden.setdefault(text, {"quellen": {}, "anfragen": set()})
                e["quellen"][quelle] = min(platz, e["quellen"].get(quelle, 99))
                e["anfragen"].add(anfrage)
    liste = [{"begriff": t, "quellen": e["quellen"], "anfragen": len(e["anfragen"])} for t, e in gefunden.items()]
    liste.sort(key=lambda e: (-len(e["quellen"]), -e["anfragen"], min(e["quellen"].values()), e["begriff"]))
    return {"abgerufen": date.today().isoformat(), "sprache": sprache, "land": land, "vorschlaege": liste,
            "ausgelassen": max(0, len(offen) - ABRUFE_MAX), "nicht_erreichbar": fehler}
