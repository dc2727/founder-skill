---
name: reel-ideen
description: Entwickelt aus freigegebenen Painpoints mehrere Reel-Ideen, die sich wirklich unterscheiden, und siebt die schwachen aus. Use inside the /reel pipeline for the ideen step, or when the user wants short-form video ideas for a specific customer pain.
---

# Vom Painpoint zur Idee

Hier entscheidet sich mehr als beim Feilen am Text: Das Thema schlägt die Formulierung, und welche Idee zieht, weiß vorher niemand. Darum viele echte Unterschiede statt vieler Varianten.

## So geht es
1. `REEL gewaehlt <slug> painpoints` und `REEL gewaehlt <slug> produkt` lesen. Gibt es eine frühere Kampagne dieser Repo mit `auswertung`, zuerst deren `naechste_runde`.
2. **Das Naheliegende sperren.** Schreib je Painpoint die Idee auf, die jeder hätte (jemand sitzt genervt am Laptop, dann kommt die App). Die ist verboten.
3. Jede aktive Methode laden (`skills` beim Schritt, die `konzept-…`-Skills) und mit jeder je Painpoint zwei bis drei Ideen schreiben. Erst sammeln, danach in einem eigenen Durchgang sieben.
4. **Sieben.** Eine Idee fliegt raus, wenn
   - du in einer Minute keine drei verschiedenen ersten Sätze dafür findest,
   - ohne Ton nicht zu sehen ist, worum es geht,
   - das Kennzeichen des Produkts nur am Ende drangeklebt ist,
   - sie mit dem Namen eines Konkurrenten genauso ginge,
   - die Lösung mehr behauptet als die Belege,
   - eine andere Idee dieselbe Szene hat.
5. Übrig bleiben sechs bis neun, höchstens drei je Painpoint. Zwei bis vier empfehlen, davon mindestens eine mit Ziel `handlung`.

## Was in jeder Idee steht
- **hook** und **erstes_bild** ergänzen sich. Das Bild zeigt etwas, das der Satz nicht erklärt.
- **ablauf:** vier bis sechs Bilder. Zwischen zwei Bildern muss „aber“ oder „deshalb“ passen. Passt nur „und dann“, fehlt die Spannung.
- **aufloesung:** löst genau das ein, was der Hook verspricht.
- **sendegrund:** Welcher Person schickt man das, und was denkt sie? „Alle, die …“ ist keine Antwort. Weiterschicken gehört laut Instagram zu den drei wichtigsten Signalen und zählt vor allem bei neuen Zuschauern.
- **reihe:** Wie Folge zwei und drei aussehen. Ein Format, das man zwanzigmal drehen kann, ist mehr wert als ein einzelner Einfall. Jede Folge braucht aber einen anderen Ausgang, sonst gilt sie als Schablone.
- **ziel:** `reichweite` erzählt das Problem, das Produkt ist Teil der Szene. `vertrauen` zeigt, wie es geht, mit Grenze. `handlung` zeigt das Produkt in den ersten acht Sekunden.
- **werte** 1 bis 5 ehrlich vergeben: `stopp`, `bleiben`, `teilen`, `produkt`, `machbar`. Eine 5 heißt: besser als alles, was du in dieser Nische kennst. Sie sortieren nur.

Machbar heißt: Die Pipeline kann es animieren oder eine echte Aufnahme der App reicht. Keine echten Personen nachbilden, keine fremden Ausschnitte.
Humor geht über das Problem, nie über den Kunden. Datenform: `<paket>/beispiel/ideen.json`.
