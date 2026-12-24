---
name: reel-keywords
description: Findet heraus, was die Zielgruppe wirklich in die Suche tippt, und legt je Reel-Idee fest, wo der Begriff gesprochen, gezeigt und geschrieben wird. Use inside the /reel pipeline for the keywords step, or when the user wants search terms, TikTok SEO, captions or hashtags for a reel.
---

# Keywords: gefunden werden

Der Feed bringt Zufallspublikum, die Suche bringt Leute mit genau diesem Problem. Je Reel ein Hauptbegriff, höchstens drei Nebenbegriffe.

## Suchen
1. Aus Zitaten und Situation der gewählten Painpoints je Idee zwei bis drei **kurze** Wörter nehmen, so wie Leute sie sagen. Lange Fragen liefern fast nichts.
2. ```bash
   REEL suche haushaltsbuch kassenbons
   ```
   Fragt DuckDuckGo, höchstens 20 Abrufe. `--auch-google` nimmt Google und YouTube dazu. Diese Adresse hat Google nie freigegeben, darum nur, wenn der Nutzer es will. Bei einer Absage nicht weiter probieren.
3. Gab es schon Reels: Die Google Search Console zeigt seit Juli 2026, über welche Gruppen von Google-Suchen Leute zu den eigenen Beiträgen auf TikTok, Instagram, X und YouTube kamen. Das ist besser als jeder Vorschlag. Bitte den Nutzer um den Export.
4. In der TikTok-App zeigt „Creator Search Insights“ Themen mit vielen Suchen und wenigen Videos. Das geht nur von Hand. Erwähn es in der Notiz, wenn es sich lohnt.

## Auswählen
- **Absicht vor Größe.** Wer „haushaltsbuch vorlage“ tippt, will eine Datei. Passt das Video nicht zu dem, was die Person will, nützt der Begriff nichts.
- Problem-Begriffe für `reichweite`, Lösungs- und Vergleichsbegriffe („… app“, „… ohne …“) für `vertrauen` und `handlung`.
- Zwei Ideen, ein Begriff: Sie nehmen sich gegenseitig die Plätze weg. Eine bekommt den nächstbesten.
- **Keine Suchmengen erfinden.** Vorschläge zeigen Formulierungen, keine Zahlen. In `quelle` steht, wo und wann du den Begriff gefunden hast. War er nirgends, schreib „eigene Formulierung, nicht belegt“.

## Platzieren
| Feld | Regel |
|---|---|
| `gesprochen` | Einmal in den ersten Sätzen, gebeugt ist in Ordnung. Laut lesen. Klingt es eingeklebt, umbauen |
| `bildtext` | Drei bis sechs Wörter ab dem ersten Bild |
| `caption_anfang` | Der Begriff steht im ersten Satz, danach für wen es ist |
| `hashtags` | Drei bis fünf, nur zum Thema. Kein #fyp, keine Firmenliste |

TikTok nennt selbst Gesprochenes, Text im Bild, Untertitel und Beschreibung als Stellen für den Suchbegriff. Für Instagram ist nur Geschriebenes belegt: Beschreibung, Profilname, Bio, Hashtags, Ort. Darum steht er immer auch in der Beschreibung.

Datenform: `<paket>/beispiel/keywords.json`. Für jede gewählte Idee genau ein Eintrag, `idee` ist ihre Nummer, `abgerufen` das Datum.
