---
name: reel-produkt
description: Liest aus einer Produkt-Repo das Geschäftsmodell für eine Reel-Kampagne heraus, mit Fundstelle für jede Aussage. Use inside the /reel pipeline for the produkt step, or when the user wants a marketing brief built from a codebase.
---

# Produkt aus der Repo lesen

Ziel: Am Ende weiß jeder spätere Schritt, was das Produkt wirklich kann, für wen es ist und was wir nie behaupten dürfen.

## Lesen
1. `quellen` aus `lage` der Reihe nach. Gibt es `founder/` (Ergebnisse des Pakets founder-skill), steht dort das meiste: `customer.json`, `offer.md`, `pricing.md`, `competitors.md`, `marketing.md`. Übernimm es, aber prüf jede Aussage über Funktionen am Code.
2. Dann dorthin, wo die Wahrheit steht: Preise im Code, Texte der Oberfläche (`de.json`, Onboarding), Store-Texte, Datenschutzseite, Schalter für unfertige Funktionen.
3. Zuletzt das, was es nicht kann: offene Aufgaben, bekannte Fehler, „demnächst“.

Dokumente beschreiben oft den Plan, Code den Stand. Widersprechen sie sich, gilt der Code, und der Widerspruch kommt in `luecken`.

## Schreiben
- **einzeiler:** Was hört auf, wenn man es benutzt? Ein Satz ohne Fachwort. Test: Setz den Namen eines Konkurrenten ein. Passt der Satz noch, ist er zu allgemein.
- **mechanismus:** Wie es das schafft, in einer sichtbaren Handlung. Nicht „KI analysiert“, sondern was man tut und was dann da steht.
- **kennzeichen:** Die eine Szene, die nur dieses Produkt hat und die man ohne Ton versteht. Sie kommt später in fast jedes Reel. In den Fällen, die funktioniert haben, war das Produkt der Moment und nicht der Abspann.
- **segmente:** zwei bis vier Menschen in einer Situation, keine Altersgruppen. `heute` = was sie jetzt stattdessen tun, auch wenn es „nichts“ ist.
- **belege:** jede Aussage, die in einem Reel vorkommen darf. `quelle` ist `datei:zeile`, `wortlaut` ein kurzes wörtliches Stück von dort. Mindestens ein Beleg mit `"art": "grenze"`: was das Produkt nicht kann oder was man selbst tun muss.
- **aufruf:** genau eine Handlung, die heute funktioniert. Gibt es noch keinen Link, ist das eine Lücke.
- **tabu:** Was naheliegt, aber nicht belegt oder nicht erlaubt ist: Ersparnis ohne Messung, Heilversprechen, „DSGVO-konform“, Vergleiche mit Namen, erfundene Kundenstimmen. Bei Gesundheit, Geld, Recht und Kindern `<paket>/wissen/plattformen.md` lesen, Abschnitt „Recht“.
- **luecken:** Was nur der Nutzer weiß. Höchstens fünf, als Frage. Er beantwortet sie in der Oberfläche.

## Prüfen, bevor du abgibst
```bash
REEL belege produkt.json --repo .
```
Der Befehl schlägt jeden Wortlaut in der Repo nach. Exit 1 heißt: Fundstelle falsch oder erfunden.

Nie übernehmen: Schlüssel, Kundennamen, interne Adressen, Umsätze. Datenform: `<paket>/beispiel/produkt.json`, die Repo dazu liegt in `<paket>/beispiel/repo/`.
