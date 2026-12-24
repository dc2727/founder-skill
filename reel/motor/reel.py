#!/usr/bin/env python3
"""Reel-Kampagnen aus einer Produkt-Repo: Produkt, Painpoints, Ideen, Keywords, Skripte, Videos, Auswertung.

Alle Befehle der Video-Pipeline (start, abgeben, pruefung, vorlegen, warte, log, stand, feedback, freigeben)
funktionieren hier genauso und kennen zusätzlich die Kampagnen-Schritte.
"""

import argparse
import json
import os
import shlex
import sys
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import basis  # noqa: E402
import belege  # noqa: E402
import kampagne  # noqa: E402
import messung  # noqa: E402

DURCHREICHEN = ("start", "abgeben", "pruefung", "vorlegen", "warte", "log", "stand", "feedback", "freigeben")
# Dateien, aus denen man ein Geschäftsmodell liest, in Lesereihenfolge.
QUELLEN = ("founder/*.md", "founder/*.json", "README*", "docs/**/*.md", "CLAUDE.md", "AGENTS.md", "**/*[Pp]itch*.md",
           "**/*[Pp]ricing*", "**/*[Pp]reis*", "**/*[Ff]eature*.md", "**/*[Ff]aq*", "**/*[Ll]anding*", "fastlane/metadata/**/*.txt",
           "**/[Hh]ero*", "**/{de,en}.json", "**/index.html", "package.json", "pyproject.toml", "**/Info.plist")
AUSLASSEN = {"node_modules", ".git", "dist", "build", ".next", "vendor", "venv", ".venv", "Pods", "DerivedData", "coverage"}


def _json(daten):
    print(json.dumps(daten, ensure_ascii=False, indent=1))


def _lesen(pfad):
    if pfad == "-":
        return json.load(sys.stdin)
    with open(pfad, encoding="utf-8") as datei:
        return json.load(datei)


def quellen(wurzel, hoechstens=40):
    """Dateien der Repo, die etwas über Produkt, Zielgruppe und Preis sagen."""
    wurzel, gefunden = Path(wurzel), []
    dateien = []
    for ort, ordner, namen in os.walk(str(wurzel)):
        ordner[:] = sorted(o for o in ordner if o not in AUSLASSEN and not o.startswith("."))
        dateien += [Path(ort, n).relative_to(wurzel) for n in sorted(namen)]
    muster = [m for q in QUELLEN for m in ([q.replace("{de,en}", x) for x in ("de", "en")] if "{" in q else [q])]
    for m in muster:
        for d in dateien:
            passt = d.match(m) or (m.startswith("**/") and d.match(m[3:])) or ("/**/" in m and d.match(m.replace("/**/", "/")))
            if passt and d not in gefunden:
                gefunden.append(d)
    return [{"datei": str(d), "zeichen": (wurzel / d).stat().st_size} for d in gefunden[:hoechstens] if (wurzel / d).is_file()]


def lage(kern, pipeline, repo, oeffnen):
    """Alles, was /reel zum Loslegen braucht, in einem Aufruf. Startet dabei die Oberfläche."""
    import dienst
    adresse, frisch = dienst.starten(kern, pipeline)
    kampagnen = kampagne.zu_repo(repo)
    ziel = adresse + ("#/" + kampagnen[0] if kampagnen else "")
    if oeffnen and frisch:
        webbrowser.open(ziel)
    kennung = kampagne.repo_kennung(repo)
    return {"oberflaeche": ziel, "repo": kennung["pfad"], "paket": str(kampagne.PAKET),
            "befehl": "python3 " + shlex.quote(str(Path(__file__).resolve())),
            "kampagnen": [kern.stand(s)[0] for s in kampagnen], "quellen": quellen(kennung["pfad"])}


def _parser():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    b = p.add_subparsers(dest="befehl", required=True)
    for name, hilfe in (("lage", "Oberfläche starten, Kampagnen und Quellen dieser Repo zeigen"),
                        ("ui", "Nur die Oberfläche starten")):
        x = b.add_parser(name, help=hilfe)
        x.add_argument("--repo", default=".")
        x.add_argument("--nicht-oeffnen", action="store_true")
    n = b.add_parser("neu", help="Kampagne anlegen")
    n.add_argument("titel")
    n.add_argument("--repo", default=".")
    q = b.add_parser("quellen", help="Dateien der Repo, aus denen man das Geschäftsmodell liest")
    q.add_argument("--repo", default=".")
    e = b.add_parser("belege", help="Steht jeder Beleg aus produkt.json wirklich in der Repo? (Exit 1, wenn einer fehlt)")
    e.add_argument("datei")
    e.add_argument("--repo", default=".")
    s = b.add_parser("suche", help="Suchvorschläge zu einem oder mehreren Begriffen")
    s.add_argument("begriffe", nargs="+")
    s.add_argument("--sprache", default="de")
    s.add_argument("--land", default="de")
    s.add_argument("--hoechstens", type=int, default=60)
    s.add_argument("--auch-google", action="store_true", help="zusätzlich Google und YouTube fragen (Adresse von Google nicht freigegeben)")
    c = b.add_parser("check", help="Skripte nach festen Regeln prüfen (Exit 1 bei wichtigen Befunden)")
    c.add_argument("datei", nargs="?", default="-")
    g = b.add_parser("gewaehlt", help="Freigegebene Einträge eines Kampagnen-Schritts als JSON")
    g.add_argument("slug")
    g.add_argument("schritt", choices=kampagne.SCHRITTE)
    v = b.add_parser("videos", help="Aus freigegebenen Skripten Videoprojekte anlegen")
    v.add_argument("slug")
    v.add_argument("--nur", help="zum Beispiel R1,R3")
    v.add_argument("--stil", default="zach-3d-films")
    v.add_argument("--figur")
    r = b.add_parser("zahlen", help="Raten je Reel ausrechnen (JSON-Liste oder CSV mit Kopfzeile)")
    r.add_argument("datei")
    r.add_argument("--nach", help="Gruppen vergleichen: hook_art, format, painpoint, thema ...")
    d = b.add_parser("server")
    d.add_argument("--port", type=int, required=True)
    return p


def _zahlen(pfad):
    if not pfad.lower().endswith(".csv"):
        return _lesen(pfad)
    import csv
    with open(pfad, encoding="utf-8-sig", newline="") as datei:
        kopf = datei.readline()
        datei.seek(0)
        zeilen = list(csv.DictReader(datei, delimiter=";" if kopf.count(";") > kopf.count(",") else ","))

    def wert(t):
        t = (t or "").strip()
        try:
            return float(t.replace(",", ".")) if "." in t or "," in t else int(t)
        except ValueError:
            return t or None
    return [{k.strip().lower(): wert(w) for k, w in z.items() if k} for z in zeilen]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    befehl = argv[0] if argv else ""
    try:
        # Diese Befehle brauchen keine Pipeline, damit Recherche und Skripte überall funktionieren.
        if befehl not in DURCHREICHEN:
            args = _parser().parse_args(argv)
            if befehl == "suche":
                import suche
                ergebnis = suche.vorschlaege(args.begriffe, args.sprache, args.land, args.auch_google)
                ergebnis["vorschlaege"] = ergebnis["vorschlaege"][:args.hoechstens]
                print(json.dumps({k: w for k, w in ergebnis.items() if k != "vorschlaege"}, ensure_ascii=False))
                for v in ergebnis["vorschlaege"]:
                    print("{}\t{}".format(v["begriff"], ", ".join("{} {}".format(q, n) for q, n in sorted(v["quellen"].items()))))
                return 0 if ergebnis["vorschlaege"] else 1
            if befehl == "quellen":
                _json(quellen(kampagne.repo_kennung(args.repo)["pfad"]))
                return 0
            if befehl == "belege":
                liste = belege.pruefen(_lesen(args.datei), kampagne.repo_kennung(args.repo)["pfad"])
                for eintrag in liste:
                    print("{}\t{}\t{}\t{}".format(eintrag["id"], eintrag["stand"], eintrag["quelle"], eintrag["aussage"]))
                return 1 if any(eintrag["stand"] in ("fehlt", "ungeprueft") for eintrag in liste) else 0
            if befehl == "check":
                daten = _lesen(args.datei)
                funde = [f for r in (daten["skripte"] if "skripte" in daten else [daten]) for f in messung.skript_pruefen(r)]
                _json(funde)
                return 1 if any(f["schwere"] != "tipp" for f in funde) else 0
            if befehl == "zahlen":
                reels = _zahlen(args.datei)
                _json(messung.vergleich(reels, args.nach) if args.nach else [messung.reel_rechnen(r) for r in reels])
                return 0
        kern, server, pipeline = basis.laden()
    except basis.BasisFehlt as fehler:
        print(fehler, file=sys.stderr)
        return 3
    except (OSError, ValueError, KeyError, TypeError) as fehler:
        print("Aktion fehlgeschlagen: {}".format(fehler), file=sys.stderr)
        return 2
    kampagne.anschliessen(kern)
    if befehl in DURCHREICHEN:
        return pipeline.main(argv)
    try:
        if befehl == "server":
            import dienst
            dienst.laufen(server, args.port)
        elif befehl == "lage":
            _json(lage(kern, pipeline, args.repo, not args.nicht_oeffnen))
        elif befehl == "ui":
            print(lage(kern, pipeline, args.repo, not args.nicht_oeffnen)["oberflaeche"])
        elif befehl == "neu":
            print(kampagne.neu(args.titel, args.repo))
        elif befehl == "gewaehlt":
            _json(kampagne.gewaehlt(args.slug, args.schritt))
        elif befehl == "videos":
            _json(kampagne.videos(args.slug, args.nur, args.stil, args.figur))
    except kern.PipelineFehler as fehler:
        print(fehler.text, file=sys.stderr)
        return 2
    except (OSError, ValueError) as fehler:
        print("Aktion fehlgeschlagen: {}".format(fehler), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
