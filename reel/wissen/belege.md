# Was belegt ist

Stand: 24.12.2026. Jede Regel des Pakets, die nach Tatsache klingt, steht hier mit Quelle. Was hier fehlt, ist Handwerk oder Vermutung.

**Stärke:** A = Plattform, Gesetz oder begutachtete Studie · B = großer Datensatz, nur Zusammenhang · C = Einzelfall oder Anbieterangabe · D = Handwerk, ohne Beleg · R = eigene Rechnung.
**Geprüft:** ✓ = Zahl oder Wortlaut am Stichtag ein zweites Mal auf der Originalseite nachgelesen.

## Die drei wichtigsten Einsichten

1. **Niemand kann vorhersagen, welches Reel zieht.** Ein öffentlich dokumentierter Hook-Prüfer trennt gute von absichtlich schlechten Einstiegen ordentlich (AUC 0,83), Treffer und Flops desselben Kontos aber kaum (0,56, Münzwurf wäre 0,50). C, [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill), `skills/ig-reel/hookscore.py`. Darum sind Noten hier ein Filter gegen Schrott, keine Prognose.
2. **Mehr Versuche helfen, weil Ausreißer selten sind, nicht weil Übung den Durchschnitt hebt.** Siehe „Wie oft ein Treffer kommt“.
3. **Das Produkt ist der Moment, nicht der Abspann.** Siehe „Was bei anderen funktioniert hat“.

## Verteilung

| Aussage | Zahl | Stärke | Quelle |
|---|---|---|---|
| Instagram gewichtet Wiedergabezeit, Likes und Weiterschicken je Reichweite, Weiterschicken etwas mehr bei neuen Zuschauern | keine veröffentlicht | A, nur über Dritte gelesen | [onlinemarketing.de](https://onlinemarketing.de/social-media-marketing/instagram-algorithmus-2025) |
| Vorhergesagt wird unter anderem Wegwischen unter 3 s und zu über 95 % gesehen, verglichen mit gleich langen Reels | | A | [Meta-Systemkarte](https://transparency.meta.com/features/explaining-ranking/ig-reels-chaining/) |
| Instagram zeigt Klickköder, Interaktionsköder und Gewinnspiele seltener neuen Leuten | | A ✓ | [Instagram-FAQ](https://creators.instagram.com/faq) |
| Konten mit überwiegend fremdem Material werden neuen Leuten nicht empfohlen | 30-Tage-Fenster | A ✓ | [Instagram](https://creators.instagram.com/original-content-guidelines) |
| Auf Instagram wischen bei kleinen Konten rund zwei von drei in den ersten 3 s weg. Das ist normal | 65,5 % bei 1.000 bis 5.000 Followern | B ✓, 9,8 Mio. Reels | [Socialinsider](https://www.socialinsider.io/blog/instagram-reels-statistics/) |
| Reels werden im Schnitt 8,5 s gesehen. Daher muss bei Ziel Handlung das Produkt vorher im Bild sein | 8,5 s | B ✓, 24,4 Mio. Posts | [Metricool](https://metricool.com/press-release-instagram-study-2026/) |
| Instagram: 30 bis 60 s hat die höchste Reichweitenrate, ab 90 s fällt sie deutlich | 5,6 %, dann 4,3 % und 3,5 % | B ✓ | Socialinsider, wie oben |
| TikTok: über 60 s erreicht mehr als 30 bis 60 s | +43 % im Median | B ✓, 1,1 Mio. Videos, März 2025 | [Buffer](https://buffer.com/resources/longer-tiktoks-get-more-views-data/) |

## Wie oft ein Treffer kommt

| Aussage | Zahl | Stärke | Quelle |
|---|---|---|---|
| Unter 1.000 Followern ist wenig normal | Median 531 (TikTok), 319 (Reels) | B, 3,3 Mio. Videos | [viral.app](https://viral.app/blog/guides/how-many-views-is-viral) |
| Etwa eins von zwanzig erreicht das Zehnfache des eigenen Medians | 5 %, zwei kleinere Datensätze 4,8 und 6,7 % | B | ebenda |
| Häufiger posten hebt den Median nicht, nur die Spitzen | Median 489, 506, 487, 459. Beste 10 % von 3.722 auf 14.401 | B ✓, 11,4 Mio. TikToks | [Buffer](https://buffer.com/resources/how-often-should-you-post-on-tiktok/) |
| Chance auf mindestens einen solchen Treffer | 10 Reels 40 %, 14 Reels 51 %, 30 Reels 79 % | R, bei 5 % je Reel | |
| Zwei gleich gute Einstiege mit je einem Reel: Einer wirkt trotzdem doppelt so stark | in rund 64 % der Fälle | R, Simulation mit der Streuung von oben | |
| Dasselbe mit acht Reels je Seite | in rund 22 % der Fälle, dreifach in rund 6 % | R | |

Aus den letzten beiden Zeilen kommen die Grenzen in `motor/messung.py`: mindestens acht Reels je Gruppe, „Muster“ erst ab dreifachem Median. Die Streuung ist angenommen. Nach 30 eigenen Reels lohnt es sich, sie neu zu rechnen.

## Aufbau und Text

| Aussage | Zahl | Stärke | Quelle |
|---|---|---|---|
| Anzeigen mit Geschichte halten länger fest als solche ohne | 50.000 Anzeigen | C ✓, Vorabdruck, Meta | [arXiv 2601.07850](https://arxiv.org/abs/2601.07850) |
| Haken, Problem, Vorführung, Lösung hält etwas länger | +4 bis +6 % Verweildauer | C, nur im Volltext, bezahlte Anzeigen | ebenda |
| Aussagen als Einstieg liegen knapp vor Fragen. Ein Aufruf hilft am Ende, am Anfang nicht | siehe `hooks.md`. Ende: Instagram +8 %, TikTok +4 % | B ✓, 1,2 Mio. Posts | [Vista Social](https://vistasocial.com/research/social-media-content-performance/) |
| Direkte Ansprache, eigener Ton und klarer Einstieg hängen mit Erfolg zusammen, Schnitttempo kaum | 9.649 Videos | C, Vorabdruck | [arXiv 2606.16053](https://arxiv.org/pdf/2606.16053) |
| Mittlere Zahl an Schnitten und mittlere Bildfülle wirken am besten | 2.511 Produktvideos | A, nur Kurzfassung | DOI 10.1108/INTR-07-2023-0521 |
| Gefühl wird geteilt, reine Information kaum. Früh und groß gezeigte Marke senkt das Teilen | 109 Marken | A, vor der Zeit der Kurzvideos | [Journal of Marketing](https://www.ama.org/2020/06/11/what-drives-virality-sharing-of-online-digital-content-the-critical-role-of-information-emotion-and-brand-prominence/) |
| Ob das Produkt die Blicke bekommt, sagt Verkäufe besser voraus als Likes | | A, nur Kurzfassung | [Marketing Science 44(2)](https://ideas.repec.org/a/inm/ormksc/v44y2025i2p247-267.html) |
| Humor hebt Aufmerksamkeit, senkt aber Glaubwürdigkeit | 369 Korrelationen | A, nur Kurzfassung | [Eisend 2009](https://link.springer.com/article/10.1007/s11747-008-0096-y) |
| Deutsche sprechen in Videos rund 2,2 Wörter pro Sekunde | 130 je Minute, mittlere Hälfte 107 bis 170 | B, 166 Videos | [SozAI](https://sozai.app/de/speaking-rate-by-language/) |

Handwerk ohne Beleg (D): höchstens 14 Wörter je Satz, 7 Wörter im ersten Bildtext, Suchbegriff bis Sekunde 10, „aber“ und „deshalb“ zwischen den Bildern, die Grenze im letzten Drittel. Sie stehen im Prüfer, weil sie Texte verständlicher machen, nicht weil sie Aufrufe bringen.

## Was bei anderen funktioniert hat

Fast alle Zahlen stammen von den Firmen selbst (C). Veröffentlicht werden Erfolge, also sind es obere Werte.

| Fall | Was gezogen hat | Was es gebracht hat |
|---|---|---|
| [Knowunity](https://viral.app/blog/insights/knowunity-studytok-grade-rescue), Schüler-App | Eine Formatfamilie („Comeback nach schlechter Note“) mit 18 Folgen, 3,5-mal so viel wie der Rest | 181 Videos, Median 4.124. Fünf davon brachten 78 % aller Aufrufe |
| [Cal AI](https://www.revenuecat.com/blog/growth/jake-castillo-cal-ai-sub-club-podcast-2026), Kalorien-Scan | Scan und Ergebnis als Moment im Alltag, über bezahlte Creator | Anfangs etwa 1 % der Zuschauer. Ein Video mit 100 Mio. Aufrufen ohne Produktmoment brachte kaum Nutzer |
| [Pushcroll](https://superwall.com/blog/our-app-makes-usd30k-month-profit-using-this-simple-strategy-copy-us), Bildschirmzeit | Liegestütze am unpassenden Ort, dann kurze Vorführung | 30.000 $ Gewinn im Monat ohne Werbebudget. Bezahlter Test mit Verlust |
| [Tolan](https://virlo.ai/resources/tolan-app-marketing), animierte Figur | Gesprochener Dialog zwischen Mensch und Figur | 35 der 49 Videos über 100.000 Aufrufe. Das eigene Markenkonto blieb klein |
| [SeaTable](https://t3n.de/news/seatable-tiktok-case-study-1477428/), deutsche Büro-Software | Sketche „Chef gegen Praktikant“, die Software läuft im Hintergrund | 700.000 Aufrufe pro Woche, in guten Wochen rund 25 Anmeldungen |

Für die Planung: Konsum-App eher 0,05 bis 0,2 % der Aufrufe, Software für Firmen eher 0,005 bis 0,02 % (R, vorsichtig aus den Fällen abgeleitet).

## Was niemand belegt hat

- Dass animierte oder per Code erzeugte Reels besser oder schlechter laufen als gefilmte. Es gibt keinen geprüften Fall eines solchen Kontos, das Kunden brachte.
- Welche deutschen Einstiege ziehen. Alle Datensätze sind englisch oder gemischt.
- Dass irgendein Skill-Paket die Aufrufe steigert, dieses eingeschlossen. Kein Repo zeigt einen Vergleich mit Kontrollgruppe.
- Feste Sekunden für einen zweiten Haken, Schleifen am Ende, beste Uhrzeiten.
