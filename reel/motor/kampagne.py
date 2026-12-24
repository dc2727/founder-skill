"""Kampagne: die Marketing-Schritte vor dem Video. Hängt sich zur Laufzeit an kern.py der Video-Pipeline."""

import re
import subprocess
from pathlib import Path

import belege
import messung

PAKET = Path(__file__).resolve().parent.parent
SCHRITTE = ("produkt", "painpoints", "ideen", "keywords", "skripte", "auswertung")
# Schritte, bei denen der Nutzer mehrere Einträge auswählt: Schritt -> Liste im Inhalt
AUSWAHL = {"painpoints": "painpoints", "ideen": "ideen", "skripte": "skripte"}
EINZAHL = {"painpoints": "Painpoint", "ideen": "Idee", "skripte": "Skript"}
STANDARD = {
    "produkt": {"titel": "Produkt", "skills": [], "pruefer": ["video-beleg"]},
    "painpoints": {"titel": "Painpoints", "skills": [], "pruefer": ["video-markt", "video-zuschauer"]},
    "ideen": {"titel": "Ideen", "skills": ["konzept-schmerz-loesung", "konzept-beweis", "konzept-gegenstand",
                                          "konzept-geschichte", "konzept-mythos"],
              "pruefer": ["video-hook", "video-verkauf", "video-zuschauer"]},
    "keywords": {"titel": "Keywords", "skills": [], "pruefer": ["video-suche"]},
    "skripte": {"titel": "Skripte", "skills": [], "pruefer": ["video-hook", "video-sprache", "video-fakten", "video-verkauf"]},
    "auswertung": {"titel": "Auswertung", "skills": [], "pruefer": ["video-zahlen"]},
}
BEWUSSTSEIN = ("unbewusst", "problem", "loesung", "produkt")
ZIELE = ("reichweite", "vertrauen", "handlung")

kern = None  # wird in anschliessen() gesetzt


# ---------- Anschluss ----------

def anschliessen(kern_modul):
    """Ergänzt kern um die Kampagne. Alles, was die Video-Pipeline schon konnte, bleibt unverändert."""
    global kern
    if getattr(kern_modul, "_reel_angeschlossen", False):
        return
    kern = kern_modul
    alt = {n: getattr(kern, n) for n in ("config", "_inhalt_pruefen", "reaktion", "optionen", "einstellungen", "projekt")}

    def config():
        daten = alt["config"]()
        daten["schritte"] = dict(STANDARD, **daten["schritte"])
        return daten

    def inhalt_pruefen(schritt, daten):
        if schritt in PRUEFUNG:
            kern._pruefe(isinstance(daten, dict), "Der Inhalt muss ein JSON-Objekt sein.")
            PRUEFUNG[schritt](daten)
            return []
        return alt["_inhalt_pruefen"](schritt, daten)

    def reagieren(slug, schritt, art, version=None, text="", kommentare=None, auswahl=None, quelle="chat"):
        zustaendig = reaktion if schritt in AUSWAHL else alt["reaktion"]
        return zustaendig(slug, schritt, art, version, text, kommentare, auswahl, quelle)

    def optionen():
        daten = alt["optionen"]()
        for art, muster in (("skills", "skills/konzept-*/SKILL.md"), ("pruefer", "agents/video-*.md")):
            da = {o["name"] for o in daten[art]}
            eigene = [kern._kopf(d) for d in sorted(PAKET.glob(muster))]
            daten[art] = sorted(daten[art] + [o for o in eigene if o["name"] and o["name"] not in da], key=lambda o: o["name"])
        return daten

    def einstellungen(slug, schritt, skills, pruefer):
        alt["einstellungen"](slug, schritt, skills, pruefer)
        if schritt == "ideen":
            kern._pruefe(skills, "Für Ideen muss mindestens eine Methode aktiv sein.")
            with kern._sperre(slug) as pfad:
                projekt = kern._lesen(pfad / "projekt.json")
                kern._schritt(projekt, schritt)[1]["skills"] = list(dict.fromkeys(skills))
                kern._speichern(pfad, projekt)

    def projekt(slug):
        daten = alt["projekt"](slug)
        for schritt in daten["schritte"]:
            for version in schritt["versionen"]:
                if schritt["id"] in PRUEFUNG:
                    version["inhalt"] = anreichern(schritt["id"], version["inhalt"], (daten.get("repo") or {}).get("pfad"))
        return daten

    kern.SCHRITTE["kampagne"] = SCHRITTE
    kern.config, kern._inhalt_pruefen, kern.reaktion = config, inhalt_pruefen, reagieren
    kern.optionen, kern.einstellungen, kern.projekt = optionen, einstellungen, projekt
    kern._reel_angeschlossen = True


# ---------- Validierung ----------

def _werte(eintrag, namen, wo):
    werte = eintrag.get("werte")
    kern._pruefe(isinstance(werte, dict), "{}: „werte“ fehlt.".format(wo))
    for name in namen:
        w = werte.get(name)
        kern._pruefe(isinstance(w, int) and not isinstance(w, bool) and 1 <= w <= 5,
                     "{}: „werte.{}“ muss eine ganze Zahl von 1 bis 5 sein.".format(wo, name))


def _texte(daten, feld, wo="Inhalt", leer=False):
    liste = daten.get(feld)
    kern._pruefe(isinstance(liste, list) and (liste or leer) and all(isinstance(t, str) and t.strip() for t in liste),
                 "{}: „{}“ muss eine Liste mit Texten sein.".format(wo, feld))


def _empfehlung(daten, liste):
    ids = [str(e["id"]) for e in liste]
    kern._pruefe(isinstance(daten.get("empfehlung"), list) and daten["empfehlung"]
                 and all(str(e) in ids for e in daten["empfehlung"]), "„empfehlung“ muss vorhandene Einträge nennen, zum Beispiel [\"{}\"].".format(ids[0]))
    kern._text(daten, "begruendung")


def _produkt(d):
    kern._text(d, "produkt", "einzeiler", "mechanismus", "angebot", "ton", "kennzeichen")
    kern._pruefe(isinstance(d.get("aufruf"), dict), "„aufruf“ fehlt (ziel, text).")
    kern._text(d["aufruf"], "ziel", "text", wo="Aufruf")
    belege = kern._liste(d, "belege")
    kern._ids(belege, "Belege")
    for b in belege:
        kern._text(b, "aussage", "quelle", wo="Beleg {}".format(b["id"]))
    segmente = kern._liste(d, "segmente")
    kern._ids(segmente, "Segmente")
    for s in segmente:
        kern._text(s, "name", "situation", "heute", wo="Segment {}".format(s["id"]))
    _texte(d, "zeigbar")
    _texte(d, "tabu", leer=True)
    _texte(d, "luecken", leer=True)


def _painpoints(d):
    liste = kern._liste(d, "painpoints")
    kern._ids(liste, "Painpoints")
    for p in liste:
        wo = "Painpoint {}".format(p["id"])
        kern._text(p, "titel", "segment", "situation", "schmerz", "folge", "heute", "loesung", "beleg", wo=wo)
        kern._pruefe(p.get("bewusstsein") in BEWUSSTSEIN, "{}: „bewusstsein“ muss eins davon sein: {}.".format(wo, ", ".join(BEWUSSTSEIN)))
        _werte(p, ("haeufigkeit", "schmerz", "zahlung", "zeigbar"), wo)
        kern._pruefe(isinstance(p.get("zitate"), list), "{}: „zitate“ muss eine Liste sein (leer, wenn es keine gibt).".format(wo))
        for z in p["zitate"]:
            kern._pruefe(isinstance(z, dict), "{}: Jedes Zitat ist ein Objekt mit text und quelle.".format(wo))
            kern._text(z, "text", "quelle", wo=wo + ", Zitat")
    _empfehlung(d, liste)


def _ideen(d):
    liste = kern._liste(d, "ideen")
    kern._ids(liste, "Ideen")
    for i in liste:
        wo = "Idee {}".format(i["id"])
        kern._text(i, "painpoint", "format", "titel", "hook", "erstes_bild", "kern", "aufloesung", "sendegrund", "reihe", "warum", wo=wo)
        _texte(i, "ablauf", wo)
        kern._pruefe(i.get("ziel") in ZIELE, "{}: „ziel“ muss eins davon sein: {}.".format(wo, ", ".join(ZIELE)))
        _werte(i, ("stopp", "bleiben", "teilen", "produkt", "machbar"), wo)
    _empfehlung(d, liste)


def _keywords(d):
    kern._text(d, "abgerufen")
    liste = kern._liste(d, "keywords")
    for k in liste:
        kern._text(k, "idee", "haupt", "quelle", "gesprochen", "bildtext", "caption_anfang", wo="Keyword {}".format(k.get("idee")))
        _texte(k, "neben", "Keyword {}".format(k["idee"]), leer=True)
        _texte(k, "hashtags", "Keyword {}".format(k["idee"]), leer=True)
    kern._pruefe(len({k["idee"] for k in liste}) == len(liste), "Jede Idee kommt bei den Keywords genau einmal vor.")


def _skripte(d):
    liste = kern._liste(d, "skripte")
    kern._ids(liste, "Skripte")
    for r in liste:
        wo = "Skript {}".format(r["id"])
        kern._text(r, "idee", "titel", "keyword", "beitragstext", "aufruf", wo=wo)
        kern._pruefe(r.get("ziel") in ZIELE, "{}: „ziel“ muss eins davon sein: {}. Übernimm es aus der Idee.".format(wo, ", ".join(ZIELE)))
        kern._zahl(r, "dauer_s", wo=wo)
        saetze = kern._liste(r, "saetze", wo=wo)
        kern._ids(saetze, wo + ", Sätze")
        for s in saetze:
            kern._text(s, "text", "funktion", "bild", wo="{} Satz {}".format(wo, s["id"]))
        hooks = kern._liste(r, "hooks", wo=wo)
        kern._ids(hooks, wo + ", Hooks")
        for h in hooks:
            kern._text(h, "gesprochen", "bildtext", "bild", wo="{} Hook {}".format(wo, h["id"]))
            kern._pruefe(h.get("art") in messung.HOOK_ARTEN, "{} Hook {}: „art“ muss eins davon sein: {}.".format(wo, h["id"], ", ".join(messung.HOOK_ARTEN)))
        kern._pruefe(str(r.get("produkt_ab_satz")) in [str(s["id"]) for s in saetze],
                     "{}: „produkt_ab_satz“ nennt den Satz, ab dem man das Produkt sieht.".format(wo))
        _texte(r, "bildtexte", wo)
        k = r.get("kennzeichnung")
        kern._pruefe(isinstance(k, dict) and isinstance(k.get("ki"), bool) and isinstance(k.get("werbung"), bool),
                     "{}: „kennzeichnung“ braucht ki und werbung, jeweils true oder false, dazu grund.".format(wo))
        kern._text(k, "grund", wo=wo + ", Kennzeichnung")
    _empfehlung(d, liste)


def _auswertung(d):
    for r in kern._liste(d, "reels"):
        kern._text(r, "id", "plattform", wo="Reel")
    kern._text(d, "urteil")
    for b in kern._liste(d, "befunde"):
        kern._text(b, "text", wo="Befund")
        kern._pruefe(b.get("staerke") in ("muster", "hinweis", "offen"), "„staerke“ muss muster, hinweis oder offen sein.")
    _texte(d, "naechste_runde")


PRUEFUNG = {"produkt": _produkt, "painpoints": _painpoints, "ideen": _ideen, "keywords": _keywords,
            "skripte": _skripte, "auswertung": _auswertung}


def anreichern(schritt, inhalt, repo=None):
    """Ergänzt berechnete Werte für die Anzeige. Gespeichert werden sie nie, damit sie immer stimmen."""
    inhalt = dict(inhalt)
    if schritt == "produkt" and repo and Path(repo).is_dir():  # sonst ist die Repo umgezogen und nichts geprüft
        inhalt["belege"] = belege.pruefen(inhalt, repo)
    elif schritt == "painpoints":
        inhalt["painpoints"] = sorted((dict(p, punkte=messung.painpoint_punkte(p), belegt=messung.belegt(p))
                                       for p in inhalt["painpoints"]), key=lambda p: -p["punkte"])
    elif schritt == "ideen":
        inhalt["ideen"] = sorted((dict(i, punkte=messung.ideen_punkte(i)) for i in inhalt["ideen"]), key=lambda i: -i["punkte"])
    elif schritt == "skripte":
        inhalt["skripte"] = [dict(r, messwerte=messung.skript_messen(r), hinweise_messung=messung.skript_pruefen(r))
                             for r in inhalt["skripte"]]
    elif schritt == "auswertung":
        mal = messung.vielfache(inhalt["reels"])
        inhalt["vergleiche"] = [v for feld in ("hook_art", "format", "painpoint") for v in messung.vergleich(inhalt["reels"], feld)]
        inhalt["reels"] = [dict(messung.reel_rechnen(r), vielfaches=mal.get(str(r["id"]))) for r in inhalt["reels"]]
    return inhalt


# ---------- Übergänge ----------

def neu(titel, repo):
    """Legt eine Kampagne an und merkt sich die Produkt-Repo."""
    slug = kern.neu(titel, "kampagne")
    with kern._sperre(slug) as pfad:
        projekt = kern._lesen(pfad / "projekt.json")
        projekt["repo"], projekt["videos"] = repo_kennung(repo), {}
        kern._speichern(pfad, projekt)
    return slug


def _ids(schritt, inhalt):
    return [str(e["id"]) for e in inhalt[AUSWAHL[schritt]]]


def _auswahl_lesen(auswahl):
    if isinstance(auswahl, str):
        auswahl = [a.strip() for a in auswahl.split(",") if a.strip()]
    kern._pruefe(auswahl is None or (isinstance(auswahl, list) and all(isinstance(a, (str, int)) for a in auswahl)),
                 "Die Auswahl ist ungültig.")
    return [str(a) for a in auswahl or []]


def reaktion(slug, schritt, art, version=None, text="", kommentare=None, auswahl=None, quelle="chat"):
    """Wie kern.reaktion, aber mit mehreren gewählten Einträgen."""
    kern._pruefe(art in ("feedback", "freigabe"), "Unbekannte Reaktion.")
    kern._pruefe(isinstance(text, str) and len(text) <= 20000, "Der Text ist ungültig oder zu lang.")
    kommentare = kommentare or []
    kern._pruefe(isinstance(kommentare, list) and len(kommentare) <= 200, "Die Anmerkungen sind ungültig.")
    for k in kommentare:
        kern._pruefe(isinstance(k, dict) and all(isinstance(k.get(f), str) and k[f].strip() and len(k[f]) <= 5000 for f in ("ziel", "text")),
                     "Jede Anmerkung braucht eine Stelle und einen Text.")
    gewuenscht = _auswahl_lesen(auswahl)
    with kern._sperre(slug) as pfad:
        projekt = kern._lesen(pfad / "projekt.json")
        nummer, s = kern._schritt(projekt, schritt)
        kern._pruefe(s["versionen"], "Zu diesem Schritt gibt es noch keine Version.")
        neueste = s["versionen"][-1]
        if version is not None and version != neueste["v"]:
            raise kern.PipelineFehler("Es gibt schon eine neuere Version (v{}). Sieh sie dir zuerst an.".format(neueste["v"]), 409)
        if s["status"] not in (("wartet",) if art == "freigabe" else ("wartet", "freigegeben")):
            raise kern.PipelineFehler("{} wartet gerade nicht auf dich.".format(s["titel"]), 409)
        ids = _ids(schritt, kern._lesen(kern._versionspfad(pfad, schritt, neueste["v"]) / "inhalt.json"))
        fremd = [a for a in gewuenscht if a not in ids]
        kern._pruefe(not fremd, "Das gibt es in dieser Version nicht: {}.".format(", ".join(fremd)))
        kern._pruefe(art == "feedback" or gewuenscht, "Wähle zuerst mindestens einen Eintrag aus.")
        gewaehlt = [i for i in ids if i in gewuenscht] or None
        if art == "feedback":
            kern._pruefe(text.strip() or kommentare, "Schreib dazu, was anders werden soll.")
            kern._spaetere_veralten(projekt, nummer)
        neueste["feedback"] = {"zeit": kern._jetzt(), "art": art, "text": text.strip(),
                               "kommentare": [{"ziel": k["ziel"].strip(), "text": k["text"].strip()} for k in kommentare],
                               "auswahl": gewaehlt, "quelle": quelle, "abgeholt": False}
        s["auswahl"] = gewaehlt
        s["status"] = "freigegeben" if art == "freigabe" else "feedback"
        kern._speichern(pfad, projekt)
        kern._loggen(pfad, "{} v{} freigegeben: {}".format(s["titel"], neueste["v"], ", ".join(gewaehlt)) if art == "freigabe"
                     else "Dein Feedback zu {} v{} ist da".format(s["titel"], neueste["v"]))


def gewaehlt(slug, schritt):
    """Die Einträge, mit denen es weitergeht. Ohne Auswahl (alte Oberfläche) gilt die Empfehlung."""
    pfad = kern._projektpfad(slug)
    _, s = kern._schritt(kern._lesen(pfad / "projekt.json"), schritt)
    if s["status"] != "freigegeben":
        raise kern.PipelineFehler("Erst muss der Schritt {} freigegeben sein.".format(s["titel"]), 409)
    inhalt = kern._lesen(kern._versionspfad(pfad, schritt, s["versionen"][-1]["v"]) / "inhalt.json")
    if schritt not in AUSWAHL:
        return inhalt
    ids = [str(e) for e in s["auswahl"] or inhalt["empfehlung"]]
    return [e for e in inhalt[AUSWAHL[schritt]] if str(e["id"]) in ids]


# ---------- Vom Skript zum Video ----------

def videos(slug, nur=None, stil="zach-3d-films", figur=None):
    """Legt je freigegebenem Skript ein Videoprojekt an, das direkt bei der Stimme weitergeht."""
    skripte = gewaehlt(slug, "skripte")
    nur = _auswahl_lesen(nur)
    fremd = [n for n in nur if n not in [str(r["id"]) for r in skripte]]
    kern._pruefe(not fremd, "Nicht freigegeben oder unbekannt: {}.".format(", ".join(fremd)))
    ideen = {str(i["id"]): i for i in gewaehlt(slug, "ideen")}
    punkte = {str(p["id"]): p for p in gewaehlt(slug, "painpoints")}
    produkt = gewaehlt(slug, "produkt")
    segmente = {str(s["id"]): s for s in produkt["segmente"]}
    pfad = kern._projektpfad(slug)
    v_skripte = len(kern._schritt(kern._lesen(pfad / "projekt.json"), "skripte")[1]["versionen"])
    ergebnis = []
    for r in skripte:
        if nur and str(r["id"]) not in nur:
            continue
        schluessel = "v{}-{}".format(v_skripte, r["id"])
        vorhanden = kern._lesen(pfad / "projekt.json").get("videos", {}).get(schluessel)
        if vorhanden and (kern.video_home() / "projekte" / vorhanden / "projekt.json").is_file():
            ergebnis.append({"skript": r["id"], "slug": vorhanden, "neu": False})
            continue
        idee = ideen.get(str(r["idee"]), {})
        punkt = punkte.get(str(idee.get("painpoint")), {})
        segment = segmente.get(str(punkt.get("segment")), {})
        hook = r["hooks"][0]["gesprochen"]
        neuer = kern.neu(r["titel"])
        _schon_frei(neuer, "idee", {
            "idee": "{} {}".format(hook, idee.get("kern", "")).strip(),
            "zielgruppe": "{}: {}".format(segment["name"], segment["situation"]) if segment else str(punkt.get("segment", "siehe Kampagne")),
            "ziel": r["aufruf"], "laenge_s": r["dauer_s"], "stil": stil, "figur": figur, "ton": produkt["ton"],
            "hinweise": ["Aus der Kampagne {}, Skript {}. Suchbegriff: {}.".format(slug, r["id"], r["keyword"])]})
        _schon_frei(neuer, "konzept", {
            "varianten": [{"id": "A", "titel": r["titel"], "skill": idee.get("format", "konzept-schmerz-loesung"), "hook": hook,
                           "kern": idee.get("kern") or r["titel"], "ablauf": idee.get("ablauf") or [s["bild"] for s in r["saetze"]],
                           "warum": idee.get("warum") or "In der Kampagne freigegeben.", "stil": stil}],
            "empfehlung": "A", "begruendung": "In der Kampagne freigegeben."}, auswahl="A")
        _schon_frei(neuer, "skript", {
            "saetze": r["saetze"], "dauer_s": r["dauer_s"], "beitragstext": r["beitragstext"], "bildtexte": r["bildtexte"],
            "hinweise": ["Beim Hochladen: KI-Label {}, Werbung {}. {}".format("an" if r["kennzeichnung"]["ki"] else "aus",
                                                                       "an" if r["kennzeichnung"]["werbung"] else "aus", r["kennzeichnung"]["grund"])]
            + ["Zweiter Einstieg zum Testen: {} (Bildtext: {})".format(h["gesprochen"], h["bildtext"]) for h in r["hooks"][1:]]
            + [str(t) for t in r.get("hinweise", [])]})
        for ziel, eintrag in ((neuer, ("kampagne", {"slug": slug, "skript": r["id"]})), (slug, None)):
            with kern._sperre(ziel) as ort:
                projekt = kern._lesen(ort / "projekt.json")
                if eintrag:
                    projekt[eintrag[0]] = eintrag[1]
                else:
                    projekt.setdefault("videos", {})[schluessel] = neuer
                kern._speichern(ort, projekt)
        kern.log(slug, "Video angelegt: {}".format(r["titel"]))
        ergebnis.append({"skript": r["id"], "slug": neuer, "neu": True})
    return ergebnis


def _schon_frei(slug, schritt, inhalt, auswahl=None):
    """Übernimmt einen Schritt, den der Nutzer in der Kampagne schon freigegeben hat."""
    kern.abgeben(slug, schritt, inhalt, notiz="Aus der Kampagne übernommen")
    with kern._sperre(slug) as pfad:
        projekt = kern._lesen(pfad / "projekt.json")
        _, s = kern._schritt(projekt, schritt)
        s["status"], s["auswahl"] = "freigegeben", auswahl
        s["versionen"][-1]["feedback"] = {"zeit": kern._jetzt(), "art": "freigabe", "text": "", "kommentare": [],
                                          "auswahl": auswahl, "quelle": "kampagne", "abgeholt": True}
        kern._speichern(pfad, projekt)


# ---------- Produkt-Repo ----------

PRODUKT_ZEICHEN = ("README*", "package.json", "pyproject.toml", "founder", "Package.swift", "pubspec.yaml", "Cargo.toml", "go.mod")


def repo_kennung(repo):
    """Ordner, Remote und Lage des Produkts, damit /reel dieselbe Kampagne wiederfindet.

    In einer Repo mit mehreren Produkten zählt der nächste Ordner nach oben, der wie ein eigenes Produkt aussieht.
    """
    ort = Path(repo).expanduser().resolve()

    def git(*args):
        r = subprocess.run(["git", "-C", str(ort)] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           universal_newlines=True)
        return r.stdout.strip() if r.returncode == 0 else ""
    wurzel = Path(git("rev-parse", "--show-toplevel") or ort).resolve()
    produkt = next((o for o in [ort] + list(ort.parents)
                    if o == wurzel or (wurzel in o.parents and any(any(o.glob(z)) for z in PRODUKT_ZEICHEN))), wurzel)
    remote = re.sub(r"^(https?://)[^/@]*@", r"\1", git("remote", "get-url", "origin"))  # nie Zugangsdaten speichern
    return {"pfad": str(produkt), "remote": re.sub(r"\.git$", "", remote), "ordner": str(produkt.relative_to(wurzel))}


def zu_repo(repo):
    """Kampagnen dieser Repo, neueste zuerst."""
    k = repo_kennung(repo)
    treffer = []
    for datei in (kern.video_home() / "projekte").glob("*/projekt.json"):
        projekt = kern._lesen(datei)
        r = projekt.get("repo") or {}
        if projekt.get("art") == "kampagne" and (
                r.get("pfad") == k["pfad"] or (k["remote"] and (r.get("remote"), r.get("ordner")) == (k["remote"], k["ordner"]))):
            treffer.append(projekt)
    return [p["slug"] for p in sorted(treffer, key=lambda p: p["geaendert"], reverse=True)]
