---
name: reel-skript
description: Schreibt aus freigegebenen Reel-Ideen fertige deutsche Sprechertexte mit mehreren Einstiegen, Bild je Satz, Text im Bild und Beitragstext. Use inside the /reel pipeline for the skripte step, or when the user wants a reel, TikTok or shorts script with hooks and caption.
---

# Das Skript

Je freigegebener Idee ein Skript. Lies vorher `REEL gewaehlt <slug> ideen`, `keywords`, `painpoints`, `produkt` und einmal `<paket>/wissen/hooks.md`.

## Reihenfolge
1. **Merksatz:** Was weiß oder will der Zuschauer danach? Ein Satz. Braucht er zwei, sind es zwei Reels.
2. **Schluss zuerst.** Er löst den Hook mit demselben Gegenstand, Ort oder Wort ein.
3. **Zehn Einstiege** aus mindestens fünf Arten, dann zwei bis drei behalten, jede aus einer anderen Art (`art`). Höchstens einer ist eine Frage. Einstieg A steht als Satz 1 im Skript.
4. **Die Sätze**, je einer pro Bild.
5. **Laut lesen.** Jede Stelle, an der du neu ansetzt, umschreiben.
6. Prüfen:
   ```bash
   REEL check skripte.json
   ```
   Exit 1 heißt, es gibt wichtige Befunde. Erst beheben, dann abgeben.

## Bauplan
| Abschnitt | Zeit bei 30 s | Aufgabe |
|---|---|---|
| Hook | 0 bis 3 | Bild, Satz und Text im Bild ergänzen sich. Keiner erklärt den anderen |
| Szene | 3 bis 9 | Problem in einer Handlung. Der Suchbegriff fällt hier |
| Lösung im Bild | ab etwa 9, bei Ziel `handlung` vor Sekunde 8 | Das Kennzeichen des Produkts passiert. Man sieht es, bevor man den Namen hört |
| Beweis | Mitte | Der Eintrag, das Ergebnis, die Uhr. Eine Behauptung, ein Bild dazu |
| Grenze | letztes Drittel, wenn es passt | Was man selbst tun muss. Macht den Rest glaubhaft |
| Schluss und Aufruf | letzte 4 | Auflösung, dann genau eine Bitte |

**Länge:** 25 bis 45 Sekunden als Start, höchstens 90. Etwa 2,2 bis 2,8 Wörter pro Sekunde, also 66 bis 84 Wörter für 30 Sekunden. Zu lang heißt Sätze streichen, nie schneller sprechen.

## Sprache
- Ein Satz, ein Gedanke, höchstens 14 Wörter, der erste höchstens 12. Verb nach vorn, keine Einschübe.
- „Du“ oder „Sie“ aus dem Produkt-Schritt, einmal festgelegt.
- Zwischen zwei Sätzen passt „aber“ oder „deshalb“. Passt nur „und dann“, fehlt etwas.
- Zahlen ausgeschrieben sprechen, als Ziffer zeigen. Ein Fachwort nur, wenn die Zielgruppe es selbst sagt.
- Dasselbe Wort wiederholen statt Synonyme suchen.
- Nicht: „Hör auf zu scrollen“, „Doch was steckt dahinter?“, „Kennst du das?“, „nicht nur …, sondern auch“, Dreierreihen, „Am Ende des Tages“, eine Moral zum Schluss, eine angekündigte Wendung.

## Ehrlich bleiben
- Jede Aussage über das Produkt hat einen Beleg. Jede Zahl auch.
- Der Anbieter spricht nie wie ein Kunde. Gespielte Szenen sind als solche zu erkennen.
- **aufruf:** eine Bitte mit Grund. „An welchem Tag hast du aufgehört?“ ist gut, „Kommentiere JA“ ist ein Köder und schadet der Verbreitung. Ein Stichwort für eine Nachricht nur, wenn genau das Angekündigte kommt und jemand antwortet.
- **kennzeichnung:** `ki` ist `true`, sobald eine echt klingende KI-Stimme oder realistische KI-Bilder vorkommen. `werbung` ist `true`, wenn das Konto nicht erkennbar zur Firma gehört. In `grund` steht, warum. Regeln: `<paket>/wissen/plattformen.md`.

## Beitragstext
Zeile 1 beginnt mit dem Suchbegriff. Danach ein bis zwei Sätze mit Nutzen für jemanden, der das Video nicht gesehen hat. Dann der Aufruf, dann höchstens fünf Hashtags.

Datenform: `<paket>/beispiel/skripte.json`. `ziel` kommt aus der Idee, `produkt_ab_satz` ist der erste Satz, bei dem man das Produkt sieht, `funktion` benennt die Aufgabe des Satzes.
