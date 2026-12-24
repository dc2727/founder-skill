# reel

Ein Befehl in deiner Produkt-Repo, am Ende fertige Reels. Das Paket liest dein Geschäftsmodell aus Code und Dokumenten, findet die Painpoints deiner Zielgruppe und entwickelt daraus Ideen, Keywords, Skripte und Videos. Jeder Schritt liegt in einer lokalen Oberfläche, und nichts geht ohne deine Freigabe weiter.

```bash
cd mein-produkt
claude "/reel"
```

```
Produkt → Painpoints → Ideen → Keywords → Skripte → Videos → Auswertung
   du        du          du       du         du       du
```

Bei Painpoints, Ideen und Skripten wählst du mehrere aus. Aus jedem freigegebenen Skript wird ein eigenes Videoprojekt.

## Voraussetzungen

- Claude Code und Python ab 3.9, sonst nichts.
- Für Oberfläche und Video die lokale Video-Pipeline in `~/claude-videos/pipeline`. Sie gehört nicht zu diesem Repo. Liegt sie woanders, setz `REEL_PIPELINE` auf ihren Ordner. Das Paket ergänzt sie beim Start und ändert dort keine Datei.

## Installieren

```bash
git clone https://github.com/dc2727/founder-skill
bash founder-skill/reel/install.sh
```

Das verlinkt Skills und Prüfer nach `~/.claude`. Danach heißt der Befehl überall `/reel`. Neue Fassung: `git pull` im Ordner genügt.

Ohne Terminal geht es als Plugin, dann heißt der Befehl `/reel:reel`:

```
/plugin marketplace add dc2727/founder-skill
/plugin install reel@founder-skill
```

## Benutzen

| Befehl | Was passiert |
|---|---|
| `/reel` | Startet die Oberfläche und arbeitet am nächsten offenen Schritt dieser Repo |
| `/reel neu` | Zweite Kampagne für dasselbe Produkt |
| `/reel zahlen` | Wertet veröffentlichte Reels aus und schlägt die nächste Runde vor |
| `/reel stand` | Zeigt, was offen ist |

Hast du vorher das Paket [founder-skill](../README.md) laufen lassen, nutzt `/reel` die Ergebnisse in `founder/`: Zielgruppe, Angebot, Preis, Wettbewerb.

## Ohne Pipeline

Fehlt die Video-Pipeline, laufen Recherche und Skripte trotzdem. Claude arbeitet dieselben Schritte mit denselben Skills ab, legt die Ergebnisse als JSON in einen Arbeitsordner und zeigt sie dir im Chat zur Freigabe. Diese Befehle brauchen keine Pipeline:

```bash
python3 reel/motor/reel.py quellen --repo .          # Dateien, aus denen man das Produkt versteht
python3 reel/motor/reel.py belege produkt.json       # steht jede Aussage wirklich in der Repo?
python3 reel/motor/reel.py suche "haushaltsbuch"     # Suchvorschläge
python3 reel/motor/reel.py check skripte.json        # Skript nach festen Regeln prüfen
python3 reel/motor/reel.py zahlen zahlen.csv --nach hook_art
```

## Was drin ist

| Ordner | Inhalt |
|---|---|
| `skills/` | Der Befehl `reel`, ein Skill je Schritt, drei Methoden für Ideen (`konzept-…`), die auch in `/video` funktionieren |
| `agents/` | Fünf Prüfer: Belege, Markt, Verkauf, Suche, Zahlen. Dazu nutzt die Kampagne die Prüfer der Video-Pipeline |
| `wissen/` | [Was belegt ist](wissen/belege.md), [Einstiege](wissen/hooks.md), [Plattformen und Recht](wissen/plattformen.md), [Mythen](wissen/mythen.md), [Herkunft](wissen/repos.md) |
| `motor/` | Programm und Oberfläche |
| `beispiel/` | Eine komplette Kampagne für ein erfundenes Produkt |

## Was es nicht tut

- **Keine Prognosen.** Punkte und Noten sortieren Entwürfe. Welches Reel zieht, weiß vorher niemand, auch dieses Paket nicht.
- **Kein Hochladen.** Du veröffentlichst selbst. Es gibt eine Prüfliste für KI-Label, Impressum, Musik und Preise.
- **Kein Scraping** und keine kostenpflichtigen Dienste. Suchvorschläge kommen von DuckDuckGo. Google und YouTube nur mit `--auch-google`, weil Google diese Adresse nie freigegeben hat.
- **Keine erfundenen Belege.** Jede Aussage über dein Produkt hat eine Fundstelle, die das Programm nachschlägt. Lücken werden dir gezeigt.

## Erweitern

Neue Methode für Ideen: `skills/konzept-<name>/SKILL.md`. Neuer Prüfer: `agents/video-<name>.md`. Danach `install.sh` noch einmal ausführen. Beide erscheinen in der Oberfläche unter „Wer arbeitet mit“.

Tests: `python3 -m unittest discover -s reel/tests`. Mit `REEL_PIPELINE` laufen auch die Tests gegen die echte Pipeline.
