"""Rechnet, was sich rechnen lässt: Punkte, Sprechtempo, Regeln fürs Skript, Raten je Reel. Kein Netz, keine Pipeline."""

import re
from statistics import median

# Belegstärken und Quellen zu jeder Schwelle: ../wissen/belege.md
TEMPO = (2.0, 3.4)          # Wörter pro Sekunde, gesprochenes Deutsch samt Pausen
SATZ_MAX = 14               # Wörter, ein Atemzug
HOOK_MAX = 12               # Wörter im ersten Satz
BILDTEXT_MAX = 7            # Wörter im ersten Bildtext
KEYWORD_BIS_S = 10          # Suchbegriff spätestens hier gesprochen
LAENGE = (12, 90)           # Sekunden, darüber fällt die Reichweite auf Instagram deutlich
PRODUKT_BIS_S = 8           # so lange schauen Leute im Schnitt, bei Ziel „handlung“ muss das Produkt vorher im Bild sein
HASHTAGS_MAX = 5            # Obergrenze von Instagram
HOOK_ARTEN = ("aussage", "moment", "gegenstand", "widerspruch", "vorfuehrung", "verlust", "offen")  # siehe ../wissen/hooks.md
LEERER_EINSTIEG = re.compile(
    r"^(hallo|hi|hey|moin|servus|willkommen|in diesem (video|reel)|heute (zeige|zeig|erzähle|möchte)|ich (möchte|will) euch|"
    r"wusstest du|das wusstest du nicht|die meisten machen|stopp|stop|warte mal|du wirst nicht glauben)", re.I)
WERBESPRACHE = re.compile(
    r"\b(revolutionär\w*|einzigartig\w*|innovativ\w*|ganzheitlich\w*|nahtlos\w*|game.?changer|das beste|perfekt\w*|"
    r"maßgeschneidert\w*|auf das nächste level|unglaublich\w*|mühelos\w*|bahnbrechend\w*|kinderleicht)\b", re.I)
# Aussagen, die ohne Messung oder Beleg angreifbar sind
UNBELEGT = re.compile(
    r"(\bgarantiert\b|\b(in|innerhalb von) sekunden\b|\bmit (nur )?einem (einzigen )?klick\b|\bim handumdrehen\b|\bdsgvo-konform\b|"
    r"\b(hundert|\d+) ?(%|prozent) (mehr|weniger|schneller|sicher|genau)\b|\bspar\w* (du |dir |euch |ihr |sie |ihnen )*[\w.,]+ (stunden|tage|euro)\b|\bnummer eins\b|\bnr\. ?1\b)", re.I)
# Köder nach Metas Richtlinie: Bitte um die Handlung statt um den Inhalt
KOEDER = re.compile(r"(\b(kommentier\w*|schreib\w*)\b[^.!?]{0,30}\b(ja|amen|info)\b|\bmarkier\w* (einen|eine|jemanden|deine\w*|drei|3)\b|"
                    r"\blike,? wenn\b|\bteile? (das|dieses)[^.!?]{0,20}wenn\b)", re.I)
STICHWORT = re.compile(r"\b(kommentier\w*|schreib\w*)\b[^.!?]{0,40}\b(link|kommentare?n?|schicke?)\b", re.I)
# Sich als Kunde auszugeben ist verboten (Anhang zu § 3 Abs. 3 UWG, Nr. 22 und 23c)
FALSCHER_KUNDE = re.compile(r"\b(ich habe (gerade |neulich )?(diese|eine|die) app (gefunden|entdeckt)|seit(dem)? ich (diese|die) app nutze|diese app hat mein leben)\b", re.I)


def woerter(text):
    return re.findall(r"[\wäöüÄÖÜß]+(?:[-'][\wäöüÄÖÜß]+)*", text)


# ---------- Punkte ----------

def _prozent(werte, gewichte):
    return round(100 * sum((werte[n] - 1) * g for n, g in gewichte.items()) / (4 * sum(gewichte.values())))


def belegt(p):
    """Ein Painpoint gilt als belegt, wenn mindestens zwei verschiedene Quellen ihn in eigenen Worten nennen."""
    return len({z["quelle"].split("#")[0].strip().lower() for z in p.get("zitate", [])}) >= 2


def painpoint_punkte(p):
    punkte = _prozent(p["werte"], {"haeufigkeit": 2, "schmerz": 3, "zahlung": 2, "zeigbar": 3})
    return punkte if belegt(p) else min(punkte, 60)


def ideen_punkte(i):
    return _prozent(i["werte"], {"stopp": 3, "bleiben": 3, "teilen": 2, "produkt": 2, "machbar": 1})


# ---------- Skript ----------

def _zeit_bis(skript, treffer):
    """Sekunde, in der ein Satz beginnt, für den treffer(text) gilt. None, wenn keiner passt."""
    gesamt = sum(len(woerter(s["text"])) for s in skript["saetze"]) or 1
    vorher = 0
    for s in skript["saetze"]:
        if treffer(s["text"]):
            return round(skript["dauer_s"] * vorher / gesamt, 1)
        vorher += len(woerter(s["text"]))
    return None


def _satzbeginn(skript, satz_id):
    """Sekunde, in der ein bestimmter Satz beginnt. None, wenn es ihn nicht gibt."""
    ids = [str(s["id"]) for s in skript["saetze"]]
    if str(satz_id) not in ids:
        return None
    laengen = [len(woerter(s["text"])) for s in skript["saetze"]]
    return round(skript["dauer_s"] * sum(laengen[:ids.index(str(satz_id))]) / (sum(laengen) or 1), 1)


def _enthaelt(text, begriff):
    """Alle Wörter des Suchbegriffs im Satz, Beugung am Wortende erlaubt."""
    satz = [w.lower() for w in woerter(text)]
    return all(any(w.startswith(b[:max(4, len(b) - 2)]) for w in satz) for b in (x.lower() for x in woerter(begriff)))


def skript_messen(r):
    laengen = [len(woerter(s["text"])) for s in r["saetze"]]
    gesamt = sum(laengen)
    return {"woerter": gesamt, "tempo": round(gesamt / r["dauer_s"], 2), "laengster_satz": max(laengen),
            "hook_woerter": laengen[0], "keyword_ab_s": _zeit_bis(r, lambda t: _enthaelt(t, r["keyword"])),
            "produkt_ab_s": _satzbeginn(r, r.get("produkt_ab_satz")), "saetze": len(laengen)}


def skript_pruefen(r):
    """Regeln, die ein Programm sicherer sieht als ein Prüfer. Leere Liste heißt: nichts zu beanstanden."""
    m, funde = skript_messen(r), []

    def fund(schwere, ziel, problem, vorschlag):
        funde.append({"schwere": schwere, "ziel": "Skript {} {}".format(r["id"], ziel).strip(), "problem": problem, "vorschlag": vorschlag})
    if not TEMPO[0] <= m["tempo"] <= TEMPO[1]:
        fund("wichtig", "", "{} Wörter in {} s sind {} pro Sekunde.".format(m["woerter"], r["dauer_s"], m["tempo"]),
             "Bei dieser Länge passen {} bis {} Wörter.".format(round(TEMPO[0] * r["dauer_s"]), round(TEMPO[1] * r["dauer_s"])))
    if r["dauer_s"] > LAENGE[1]:
        fund("wichtig", "", "{} Sekunden sind zu lang für neue Zuschauer.".format(r["dauer_s"]), "Auf höchstens {} Sekunden kürzen oder zwei Reels daraus machen.".format(LAENGE[1]))
    elif r["dauer_s"] < LAENGE[0]:
        fund("tipp", "", "In {} Sekunden passt kaum Problem und Lösung.".format(r["dauer_s"]), "Prüfen, ob beides wirklich zu sehen ist.")
    ab, handlung = m["produkt_ab_s"], r.get("ziel") == "handlung"
    if ab is not None and ab > (PRODUKT_BIS_S if handlung else r["dauer_s"] / 2):
        fund("wichtig" if handlung else "tipp", "Satz {}".format(r["produkt_ab_satz"]), "Das Produkt ist erst ab {} s im Bild.".format(ab),
             "Bei Ziel Handlung in die ersten {} Sekunden, sonst in die erste Hälfte.".format(PRODUKT_BIS_S))
    erster = r["saetze"][0]
    if m["hook_woerter"] > HOOK_MAX:
        fund("wichtig", "Satz {}".format(erster["id"]), "Der erste Satz hat {} Wörter.".format(m["hook_woerter"]), "Auf höchstens {} kürzen.".format(HOOK_MAX))
    if LEERER_EINSTIEG.search(erster["text"].strip()):
        fund("wichtig", "Satz {}".format(erster["id"]), "Der Einstieg sagt noch nichts zur Sache.", "Mit dem konkreten Moment oder der offenen Frage beginnen.")
    for s in r["saetze"]:
        n = len(woerter(s["text"]))
        if n > SATZ_MAX and s is not erster:
            fund("tipp", "Satz {}".format(s["id"]), "{} Wörter in einem Atemzug.".format(n), "Teilen oder auf {} Wörter kürzen.".format(SATZ_MAX))
        if re.search(r"\d", s["text"]):
            fund("tipp", "Satz {}".format(s["id"]), "Ziffern liest die Stimme oft falsch.", "Zahl ausschreiben, die Ziffer in den Bildtext setzen.")
        werbung = WERBESPRACHE.search(s["text"])
        if werbung:
            fund("wichtig", "Satz {}".format(s["id"]), "„{}“ klingt nach Werbung.".format(werbung.group(0)), "Zeigen, was passiert, statt es zu bewerten.")
    for ziel, text in [("Satz {}".format(s["id"]), s["text"]) for s in r["saetze"]] + [("Beitragstext", r["beitragstext"])]:
        if UNBELEGT.search(text):
            fund("wichtig", ziel, "„{}“ braucht eine Messung.".format(UNBELEGT.search(text).group(0)), "Zahl mit Quelle nennen oder streichen.")
        if FALSCHER_KUNDE.search(text):
            fund("wichtig", ziel, "Hier spricht der Anbieter wie ein Kunde. Das ist verboten.", "Aus Sicht des Anbieters oder der Figur erzählen.")
        if KOEDER.search(text):
            fund("wichtig", ziel, "Das ist ein Köder. Instagram empfiehlt solche Beiträge seltener.", "Eine echte Frage stellen, auf die man etwas erzählen kann.")
        elif STICHWORT.search(text):
            fund("tipp", ziel, "Ein Stichwort im Kommentar kann als Köder gelten.", "Nur behalten, wenn genau das Angekündigte kommt und jemand antwortet. Sonst: Link im Profil.")
    hashtags = re.findall(r"#[\wäöüÄÖÜß]+", r["beitragstext"])
    if len(hashtags) > HASHTAGS_MAX:
        fund("wichtig", "Beitragstext", "{} Hashtags. Instagram erlaubt {}.".format(len(hashtags), HASHTAGS_MAX), "Nur die behalten, die das Thema genau treffen.")
    if m["keyword_ab_s"] is None:
        fund("wichtig", "", "Der Suchbegriff „{}“ wird nie gesprochen.".format(r["keyword"]), "In einen der ersten Sätze einbauen, so wie man es sagt.")
    elif m["keyword_ab_s"] > KEYWORD_BIS_S:
        fund("tipp", "", "Der Suchbegriff fällt erst bei {} s.".format(m["keyword_ab_s"]), "In die ersten {} Sekunden ziehen.".format(KEYWORD_BIS_S))
    for h in r["hooks"]:
        if len(woerter(h["bildtext"])) > BILDTEXT_MAX:
            fund("tipp", "Hook {}".format(h["id"]), "Der Bildtext hat {} Wörter.".format(len(woerter(h["bildtext"]))), "Höchstens {}, sonst liest ihn keiner.".format(BILDTEXT_MAX))
    if len(r["hooks"]) < 2:
        fund("wichtig", "", "Es gibt nur einen Einstieg.", "Einen zweiten, wirklich anderen schreiben. Der Einstieg ist das, was man am billigsten testet.")
    elif len({h.get("art") for h in r["hooks"]}) < 2:
        fund("tipp", "Hook {}".format(r["hooks"][1]["id"]), "Beide Einstiege sind von derselben Art.", "Für den Vergleich eine andere Art nehmen: {}.".format(", ".join(HOOK_ARTEN)))
    if not _enthaelt(r["beitragstext"].split("\n")[0], r["keyword"]):
        fund("tipp", "Beitragstext", "Der Suchbegriff fehlt in der ersten Zeile.", "Die erste Zeile mit „{}“ beginnen.".format(r["keyword"]))
    return funde


# ---------- Reels messen ----------

REIF_TAGE = 7       # vorher sind die Aufrufe noch in Bewegung
GENUG = 8           # Reels je Gruppe, ab denen ein großer Unterschied kein Zufall mehr sein muss
KLAR, SPUERBAR = 3, 1.5


def reel_rechnen(r):
    """Raten je Reel. Fehlt eine Zahl, bleibt die Rate leer statt geschätzt."""
    aufrufe = r.get("aufrufe") or 0

    def je_tausend(feld):
        return round(1000 * r[feld] / aufrufe, 1) if aufrufe and isinstance(r.get(feld), (int, float)) else None
    raten = {"gesehen_prozent": round(100 * r["wiedergabe_s"] / r["laenge_s"]) if r.get("wiedergabe_s") and r.get("laenge_s") else None}
    for feld in ("geteilt", "gespeichert", "folgen", "klicks", "kommentare", "likes"):
        raten[feld + "_je_1000"] = je_tausend(feld)
    return dict(r, raten=raten)


def zum_vergleich(reels):
    """Nur, was man vergleichen darf: unbezahlt, mit Aufrufen und alt genug."""
    return [r for r in reels if r.get("aufrufe") and not r.get("bezahlt")
            and (not isinstance(r.get("alter_tage"), (int, float)) or r["alter_tage"] >= REIF_TAGE)]


def vielfache(reels):
    """Aufrufe geteilt durch den Median desselben Kontos auf derselben Plattform. Unter fünf Reels gibt es keinen sinnvollen Median."""
    ergebnis = {}
    for plattform in {r.get("plattform") for r in reels}:
        gruppe = [r for r in zum_vergleich(reels) if r.get("plattform") == plattform]
        if len(gruppe) >= 5:
            mitte = median(r["aufrufe"] for r in gruppe)
            ergebnis.update({str(r["id"]): round(r["aufrufe"] / mitte, 1) for r in gruppe})
    return ergebnis


def vergleich(reels, feld):
    """Vergleicht Gruppen (zum Beispiel Hook-Arten) über den Median und sagt, wie viel das wert ist.

    Bei einem Reel je Seite wirkt von zwei gleich guten Einstiegen in etwa zwei von drei Fällen einer doppelt so stark.
    Darum: Urteil erst ab GENUG Reels je Gruppe, „muster“ erst ab dreifachem Median. Herleitung: ../wissen/belege.md
    """
    ergebnis = []
    for plattform in sorted({str(r.get("plattform")) for r in reels}):
        gruppen = {}
        for r in zum_vergleich(reels):
            if str(r.get("plattform")) == plattform and r.get(feld):
                gruppen.setdefault(str(r[feld]), []).append(r["aufrufe"])
        if not gruppen:
            continue
        reihen = sorted(({"gruppe": g, "reels": len(a), "median": round(median(a))} for g, a in gruppen.items()), key=lambda x: -x["median"])
        urteil, faktor, fehlen = "offen", None, 0
        if len(reihen) > 1:
            a, b = reihen[0], reihen[1]
            faktor = round(a["median"] / b["median"], 1) if b["median"] else None
            fehlen = max(0, GENUG - min(a["reels"], b["reels"]))
            if not fehlen and faktor:
                urteil = "muster" if faktor >= KLAR else "hinweis" if faktor >= SPUERBAR else "gleich"
        ergebnis.append({"plattform": plattform, "feld": feld, "gruppen": reihen, "faktor": faktor, "staerke": urteil, "fehlen": fehlen})
    return ergebnis
