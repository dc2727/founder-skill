---
name: reel-painpoints
description: Findet belegte Painpoints einer Zielgruppe in deren eigenen Worten und verbindet sie mit dem, was das Produkt wirklich löst. Use inside the /reel pipeline for the painpoints step, or when the user wants customer pain points, voice-of-customer research or review mining for a product.
---

# Painpoints in den Worten der Leute

Der Satz eines Betroffenen ist der Rohstoff für alles Weitere. Ohne Fundstelle ist ein Painpoint eine Vermutung und heißt auch so.

## Wo suchen, in dieser Reihenfolge
1. **Eigene Quellen in der Repo:** Bewertungen, Support-Notizen, Issues, `founder/customer.json`. Namen weglassen.
2. **Bewertungen von drei bis fünf Alternativen**, die mit zwei bis vier Sternen zuerst. Dort steht, was fast gut war. Am besten gehen App-Store-Seiten.
3. **Orte, an denen die Zielgruppe über ihren Alltag redet**, nicht über Software: Foren, Kommentare, Fragen. Such mit Alltagswörtern: `"<Thema>" "nervt"`, `"jedes Mal"`, `"gibt es eine Alternative"`, `"bin umgestiegen"`.
4. **Was der Nutzer einfügt.** Reddit, Trustpilot, gutefrage und viele Kommentarspalten sperren Programme. Nicht umgehen. Schreib in `begruendung`, welche zwei Seiten sich für fünf Minuten Handarbeit lohnen.

Suchanfragen enthalten nur allgemeine Wörter. Kein Produktname, nichts aus der Repo.

## So geht es
1. Zitate **unverändert** sammeln, höchstens 25 Wörter, mit Adresse. Tippfehler bleiben. Lies immer den ganzen Beitrag: Der Ausschnitt muss dasselbe sagen wie das Ganze. Hat die Person ihr Problem längst gelöst oder meint sie es anders, taugt das Zitat nicht als Beleg, sondern gehört als Gegenbeleg in die `begruendung`.
2. Jedes einsortieren: Problem, Ärger mit einer Alternative, Auslöser, Wunsch, Lob, Einwand.
3. Ähnliche bündeln. Der Titel ist ein Satz, den die Leute sagen würden, kein Schlagwort.
4. Je Bündel eine **Situation** schreiben: Ort, Zeit, Gegenstand, was gerade schiefgeht. Kannst du sie nicht filmen, ist sie noch zu allgemein.
5. Mit dem Produkt verbinden: `loesung` in einem Satz, `beleg` mit der Nummer aus dem Produkt-Schritt. Gibt es keinen passenden Beleg, fliegt der Painpoint raus, egal wie stark er ist.
6. Aufhören, wenn zehn neue Funde nichts Neues bringen, oder bei 50 Funden.

Vorgelegt werden vier bis sieben, empfohlen zwei bis drei. Findest du unter fünf echte Zitate, sag das in `begruendung` deutlich.

## Bewerten (`werte`, 1 bis 5)
- `haeufigkeit`: 1 = ein Fund, 3 = mehrere Funde in zwei Quellen, 5 = taucht überall auf. Zehn Leute in einem Thread sind eine Quelle.
- `schmerz`: 1 = stört, 3 = kostet Geld, Zeit oder Nerven, 5 = Leute haben gehandelt, gekündigt oder sich selbst etwas gebaut.
- `zahlung`: Gibt jemand heute schon Geld oder viel Zeit dafür aus? Ohne Hinweis eine 1 oder 2. Aus Ärger folgt keine Kaufbereitschaft.
- `zeigbar`: 5 = ein Bild genügt.

Das Programm rechnet daraus Punkte. Ohne zwei verschiedene Quellen gibt es höchstens 60.

`bewusstsein` steuert später den Einstieg: `unbewusst` → Gegenstand oder Geschichte, `problem` → Szene, `loesung` → Vergleich oder Vorführung, `produkt` → Einwand. Kalte Zuschauer sind meist in den ersten zwei Stufen.

**Zitate bleiben intern.** Im Video steht nur die umschriebene Situation. Erfundene Kundenstimmen sind verboten, auch im Text zum Beitrag. Datenform: `<paket>/beispiel/painpoints.json`.
