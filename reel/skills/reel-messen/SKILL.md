---
name: reel-messen
description: Wertet veröffentlichte Reels ehrlich aus und leitet daraus die nächste Runde ab, ohne Zufall mit Erfolg zu verwechseln. Enthält auch die Prüfliste vor dem Hochladen. Use for /reel zahlen, the auswertung step of the /reel pipeline, before posting a reel, or when the user shares views, watch time or shares of their videos.
---

# Hochladen und messen

## Vor dem Hochladen
Der Nutzer lädt selbst hoch. Gib ihm je Video diese Liste mit den passenden Antworten:
1. Impressum in höchstens zwei Klicks erreichbar, Firma erkennbar? Sonst „Werbung“ ins Bild. Bei TikTok den Schalter für die eigene Marke einschalten.
2. KI-Label wie in `kennzeichnung`. Fehlt es bei echt wirkendem Material, empfiehlt Instagram das Video nicht weiter. Das Label selbst kostet laut Instagram keine Reichweite.
3. Musik nur mit Lizenz für genau diese Plattform. „Trending Sounds“ sind für Firmen tabu, auch ohne Werbebudget.
4. Preis vollständig, „kostenlos“ stimmt, gezeigte Funktion gibt es genau so.
5. Kein Wasserzeichen einer anderen App, wichtiger Text im sicheren Bereich.

Einzelheiten und Prüfdatum: `<paket>/wissen/plattformen.md`. Das ist keine Rechtsberatung.

## Zahlen holen
Der Nutzer schickt Zahlen oder einen Screenshot. Je Reel, frühestens an Tag 7: `id, titel, plattform, datum, alter_tage, laenge_s, aufrufe, wiedergabe_s, halten_3s, geteilt, gespeichert, kommentare, folgen, klicks`, dazu aus der Kampagne `hook_art, format, painpoint`. Bezahlte Reels mit `bezahlt: true`. Was fehlt, bleibt leer und wird nie geschätzt.
```bash
REEL zahlen zahlen.csv
REEL zahlen zahlen.csv --nach hook_art
```

## Was die Zahlen sagen dürfen
Unter 1.000 Followern liegt der Median bei etwa 300 bis 550 Aufrufen. Etwa eins von zwanzig Videos erreicht das Zehnfache des eigenen Medians. Das ist normal und kein Fehler im Skript.

| Lage | `staerke` | Folge |
|---|---|---|
| Unter 8 Reels je Gruppe | `offen` | Weiter sammeln, nichts umstellen |
| Ab 8, Median unter 1,5-fach | `gleich` heißt im Befund `offen` | Das Einfachere nehmen |
| Ab 8, 1,5- bis 3-fach | `hinweis` | Acht weitere, dann entscheiden |
| Ab 8, mindestens 3-fach | `muster` | Format fortsetzen, jede Folge mit neuem Ausgang |

Warum so streng: Von zwei gleich guten Einstiegen mit je einem Reel wirkt in rund zwei von drei Fällen einer doppelt so stark.
- Vergleiche immer Mediane, je Plattform getrennt, nur unbezahlte Reels.
- Einstiege über `halten_3s` und Wiedergabezeit vergleichen, dafür reichen ein paar Hundert Aufrufe. Klicks und Anmeldungen brauchen Zehntausende, also nur je Woche und Konto.
- Den Kanal nicht vor 30 Reels beurteilen.

## Wo es hakt, von vorn nach hinten
| Bild | Wahrscheinliche Ursache | Nächster Versuch |
|---|---|---|
| Viele gehen in 3 s | Einstieg oder erstes Bild | Nur den Anfang tauschen |
| Bruch bei 5 bis 10 s | Das Versprechen wird nicht eingelöst | Beweis nach vorn |
| Gesehen, nicht geteilt | Kein Grund zum Weiterschicken | Andere Szene, nicht anderer Satz |
| Viele Aufrufe, keine Profilbesuche | Produkt nicht Teil der Szene | Produkt früher zeigen |
| Klicks, keine Anmeldung | Seite oder Angebot | Nicht am Reel drehen |

Woher jemand kam, zeigt am ehesten eine Pflichtfrage bei der Anmeldung („Welches Video war es?“) plus ein eigener Link je Plattform. Einem einzelnen Video keine Anmeldungen zuschreiben, solange es unter fünf sind.

## Abgeben
`urteil` in zwei Sätzen, `befunde` mit `staerke` `muster`, `hinweis` oder `offen`, `naechste_runde` mit zwei bis vier konkreten Reels. Je Runde nur eine Sache ändern. Nach drei schwachen Einstiegen zur selben Idee die Idee wechseln. Datenform: `<paket>/beispiel/auswertung.json`.
Nach der Freigabe die nächste Kampagne anlegen oder im Schritt `ideen` weitermachen, wie der Nutzer es will.
