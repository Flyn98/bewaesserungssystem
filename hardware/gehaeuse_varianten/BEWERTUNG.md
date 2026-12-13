# Bewertung der Gehäuse-Entwürfe (unabhängiges Gutachten)

Verglichen: Referenzgehäuse `hardware/gehaeuse` (Ref) und die Varianten A kompakt, B wandmontage, C belüftet, D robust.

**Gewinner: C (belüftet, Schnappdeckel)**, knapp vor der Referenz. Am Ende stehen Verbesserungen, die man an C vor dem Druck machen sollte.

## Wie geprüft wurde

Die READMEs und die Prüfausgaben der Skripte habe ich nicht übernommen. Alle Werte mit **[gemessen]** stammen aus eigenen Rechnungen an den
STL-Dateien. Die Skripte liegen unter `C:\Users\rathe\AppData\Local\Temp\claude\s\042535757767\scratchpad\gutachten\` (`pruef.py`, `spezial_a.py`, `spezial2.py`):

- **Geschlossenheit:** Jede Kante muss zu genau 2 Dreiecken gehören. Zusätzlich darf keine gerichtete Kante doppelt vorkommen und kein Dreieck entartet sein.
- **Maße und Material:** Außenmaße aus der Bounding Box, Volumen aus dem Netz. Gramm PETG (1,27 g/cm³) einmal voll und einmal geschätzt für
  3 Perimeter, 4 Boden- und Deckschichten und 20 % Füllung. Für die Schätzung wurde das Netz mit 0,2 mm aufgerastert und die Hülle abgetragen.
- **Druck ohne Stützen:** Alle nach unten zeigenden Flächen oberhalb der Bettebene, in der Lage, in der die STL liegt.
  Je Fläche gilt der größte Abstand zur nächsten gestützten Kante: Bis 1 mm ist das unkritisch, eine Brücke mit Stützen auf beiden Seiten geht bis etwa 10 mm Spannweite.
- **Passform:** Den Deckel habe ich in die Einbaulage zurückgedreht. Beide Teile wurden mit 0,2 mm aufgerastert und gegen ein eigenes Bauteilmodell
  aus den Platinenfakten geprüft: Klemmen, ESP32 mit Oberkante 13,5 mm und zusätzlich 15,5 mm, J10 mit Dupont-Steckern 17 mm, USB-Stecker 11 × 8 mm bei einer
  ESP32-Höhe von −2 bis +2 mm, Display 89,5 × 38 mm mit 3 mm Modul und 6 mm Stecker an unbekannter Stelle, also 9 mm Bauhöhe. Geprüft wurden
  außerdem die Höhe der Abstandshalter, die Lötstellen gegen den Boden, die Überschneidung von Deckel und Unterteil und gerade Kabelwege
  (8 mm hinten, 6 mm vorne) aus den Klemmen durch die Wand bei geschlossenem Deckel. Bei A habe ich den Schiebeweg des Deckels über 0–90 mm simuliert.

## Ergebnis-Tabelle

| Kriterium (Gewicht) | Ref | A kompakt | B Wand | C belüftet | D robust |
|---|:-:|:-:|:-:|:-:|:-:|
| Passform / Risiko (×3) | 4 | 2 | 3 | 4 | 4 |
| Druckbarkeit / Materialkosten (×2) | 5 | 4 | 2 | 4 | 3 |
| Montage / Wartung (×2) | 4 | 2 | 2 | 4 | 3 |
| Eignung Gewächshaus (×2) | 2 | 3 | 4 | 5 | 3 |
| Einfachheit / Robustheit (×1) | 5 | 2 | 3 | 3 | 4 |
| **Gewichtete Summe (max. 50)** | **39** | **26** | **28** | **41** | **34** |
| Rang | 2 | 5 | 4 | **1** | 3 |

## Eigene Messwerte im Überblick

| | Ref | A | B | C | D |
|---|---|---|---|---|---|
| Offene Kanten (Unterteil / Deckel) [gemessen] | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Außenmaß Unterteil [gemessen] | 106 × 86 × 36,6 | 107 × 85 × 35,4 | 124 × 128 × 41,5 | 112 × 86 × 35,6 (Deckel 122 × 96) | 119,8 × 100,8 × 36,6 |
| Volumen Unterteil + Deckel [gemessen] | 37,5 + 16,2 cm³ | 40,3 + 14,9 cm³ | 83,6 + 29,9 cm³ | 36,6 + 24,5 cm³ | 58,7 + 23,4 cm³ |
| PETG voll [gemessen] | 68 g | 70 g | 144 g | 78 g | 104 g |
| PETG gedruckt, geschätzt (3 Perimeter, 20 %) [gemessen] | **62 g** | **62 g** | **124 g** | **71 g** | **87 g** |
| Größte Überhang-Spannweite [gemessen] | keine | 4 mm (Dach USB-Fenster) | 9,2 mm (Schlüssellöcher), 6 mm | 9 mm (Rastfenster), 3 mm (Schlitze) | ≤ 1 mm (Deckelschrift bettseitig: Brücken ≤ 3,2 mm) |
| Stützen nötig? | nein | nein | nein | nein | nein |
| Display (9 mm Bauhöhe) über ESP32: nominal / ESP32 +2 mm [gemessen] | 5,5 / 3,5 | **1,1 / 0 (Kollision)** | 5,5 / 3,5 | 3,5 / 1,5 | 5,5 / 3,5 |
| Luft über J10-Dupont bis Deckel [gemessen] | 11 | 6,6 | 11 | 10 | 11 |
| USB-Stecker 11 × 8 bei ESP32 −2 / 0 / +2 mm [gemessen] | **Kollision** / 0,6 / 1,5 | 1,2 / 1,9 / 0,6 | 0,2 / 1,5 / 1,5 | 0,6 / 1,5 / 1,5 | 0,2 / 1,5 / 1,0 |
| Kabel 8 mm hinten / 6 mm vorne gerade hinaus [gemessen] | ja / ja | ja / ja | ja / Umweg über Kabelkanal (gewollt) | ja / ja | ja / ja |
| Deckel überschneidet Unterteil [gemessen] | 0 | 0 | 0 | 0 | 0 |
| Abstandshalter = Platinenunterseite, Lötstellen frei [gemessen] | ja | ja | ja | ja | ja |

Alle 10 STL-Dateien sind geschlossen, liegen auf z = 0 und brauchen keine Stützen. Die Außenmaße und Volumina in den READMEs stimmen.
Die Gramm-Angaben in den READMEs gelten für 100 % Füllung.

## Die Entwürfe im Einzelnen

**Referenz (39 Punkte, Platz 2).** Das einfachste und billigste Gehäuse mit etwa 62 g [gemessen]. Es hat keine Überhänge, alle Klemmen haben ≥ 2,3 mm Abstand zur Wand,
und das Display liegt 5,5 mm über dem ESP32 [gemessen]. **Fehler:** Die Unterkante der USB-Aussparung liegt nur 0,6 mm unter dem Stecker.
Sitzt das ESP32 nur 1 mm tiefer (innerhalb der realen Toleranz), stößt der Stecker an die Wand [gemessen]. Die README nimmt für das ESP32 „ca. 22 mm“ Höhe an, das stimmt nicht.
Es ist aber unschädlich, weil der Platz darüber großzügig ist. Fürs Gewächshaus fehlt einiges: Es gibt keine Ablauflöcher, nur die 2 Befestigungslöcher unter der Platine.
Der Deckel ist bündig und hat keine Tropfkante. Wasser vom Deckelrand tropft deshalb direkt in die offenen Kabelaussparungen. Der Deckel hält nur durch Reibung.
Sein Displayrahmen ist außermittig, falsch herum aufgesetzt käme das Display über J10 zu liegen.

**A kompakt (26 Punkte, Platz 5).** Die Geometrie ist sauber: Der Schiebeweg von 0 bis 90 mm ist frei, nur die Rastnase greift auf dem letzten Millimeter wie gewollt [gemessen].
Die Nut greift 1,1 mm [gemessen], das stimmt mit der README überein. **Hauptproblem:** Das Display liegt nur 1,1 mm über dem ESP32 [gemessen, wie README].
Ist das ESP32 nur 1,1 mm höher (die reale Toleranz ist ±1–2 mm) und sitzt der Display-Stecker über dem ESP32, lässt sich der Deckel nicht mehr ganz einschieben.
Beim Schieben kann außerdem das lose Displaykabel zwischen Display und ESP32 eingeklemmt werden. Das Spiel über der Deckelplatte in der Nut beträgt nur 0,2 mm.
Für FDM ist das knapp, besonders beim Druckdienst, und der Deckel kann klemmen. Die Lippe über der Nut ist an der Innenkante nur 0,6 mm dick.
Zum Öffnen braucht man ca. 9 cm Platz hinter dem Gehäuse, was in der SAMLA-Box mit Akku ungünstig ist. Ablauflöcher sind vorhanden.

**B Wandmontage (28 Punkte, Platz 4).** Das Konzept passt gut zu einem frei hängenden Gehäuse: Die Kabel gehen nach unten, es gibt eine Tropfnase, 6 Ablauflöcher und Zugentlastung.
Display (5,5 mm) und USB (1,5 mm) haben genug Platz [gemessen]. Es ist aber mit ca. 124 g [gemessen] doppelt so schwer wie Ref oder A, und mit 124 × 128 mm das größte Gehäuse.
Die Sensorkabel (5–6 mm) müssen im Gehäuse 2 Mal um 90° gebogen werden, die zweite Biegung um einen Pfosten mit 4 mm Radius. Die README sagt selbst, dass das für den Kabelmantel knapp ist.
Die Montage hat viele Schritte: Schlüssellöcher, 6 Kabelbinder, Kabel um den Pfosten legen, 2 Deckelschrauben. In der SAMLA-Box bringt die Wandmontage wenig.
Die Brücken über den Schlüssellochtaschen sind 9,2 mm lang [gemessen], das geht noch ohne Stützen. Bei ESP32 −2 mm hat der USB-Stecker noch 0,2 mm Luft [gemessen].

**C belüftet (41 Punkte, Platz 1).** Es hat die meisten Merkmale fürs Gewächshaus: 4 Ablauflöcher mit 4 mm, Lüftungsschlitze, einen 5 mm überstehenden Deckel mit Tropfkante
und eine 1-mm-Vertiefung für eine Klarsichtscheibe vor dem Display, gegen Tropfwasser vom SAMLA-Deckel. Die Passform ist gut: Das Display liegt 3,5 mm über dem ESP32,
bei +2 mm Toleranz noch 1,5 mm [gemessen]. Bis J10 bleiben 10 mm, an den Seiten hat die Platine 4 mm Luft, und der USB-Stecker hat in allen Toleranzlagen ≥ 0,6 mm [gemessen].
Gerade Kabelwege sind frei. Der Deckel passt durch die unsymmetrischen Haken nur richtig herum, und das Material ist mit ca. 71 g [gemessen] nur wenig mehr als bei Ref.
**Abweichung zur README:** Die Haken greifen 0,9–1,0 mm ins Fenster [gemessen am Schnitt]. Gebogen wird aber an der Stelle der größten Auskragung, 13,7 mm unter der Wurzel,
nicht an der Spitze bei 16,15 mm. Die Dehnung liegt damit bei ca. **1,4 %** statt der „ca. 1 %“ aus der README. Weil die Haken quer zu den Schichten biegen,
können sie nach einigen Öffnungen anreißen. Bricht ein Haken, ist das harmlos: Zentrierlaschen und Schwerkraft halten den Deckel weiter.

**D robust (34 Punkte, Platz 3).** Der saubere Entwurf mit der besten Nutzerführung: beschriftete Schlitze (12V, P1–P4, S1–S4, USB), Kabelbinder-Stege als Zugentlastung
und Befestigungslöcher, die auch mit eingebauter Platine erreichbar sind. Display 5,5 mm, Kabel 8 mm hinten und 6 mm vorne gerade frei, USB ≥ 0,2 mm in allen Toleranzlagen [gemessen].
Es gibt keine nach unten zeigende Fläche über 1 mm [gemessen, wie README]. Dafür ist D mit ca. 87 g [gemessen] 40 % teurer als Ref. Zum Öffnen muss man 4 Schrauben lösen,
und die selbstschneidenden Gewinde im Kunststoff halten nicht beliebig oft. Vorne sind die Schlitze nur 9 mm breit: Die 3 Adern jedes Sensorkabels müssen sich auf 4,2 mm Abstand
zur Klemme auf 15,5 mm Breite auffächern, das ist fummelig. Fürs Gewächshaus gibt es Ablauflöcher, aber keine Tropfkante.

## Warum C

C ist die Referenz mit genau den Ergänzungen, die im Gewächshaus fehlen: Ablauf, Belüftung, Tropfkante und Schutz für das Displayfenster. Dazu kommt mehr Platz
an den Seiten und beim USB-Stecker. Es kostet nur ca. 9 g PETG mehr als Ref. Das einzige Bauteil mit echtem Risiko sind die Schnapphaken, und wenn einer bricht, ist das harmlos.
Die Referenz ist einfacher und billiger. Sie hat aber einen Toleranzfehler an der USB-Aussparung und nichts gegen Kondens- und Tropfwasser.
A scheidet wegen der 1,1 mm über dem ESP32 und der empfindlichen Schiebeführung aus. B ist für die SAMLA-Box zu groß und zu aufwendig.
D ist solide, aber teurer, und zum Öffnen braucht man jedes Mal einen Schraubendreher.

## Verbesserungen für C vor dem Druck

1. **Haken entschärfen:** `HK_E` von 1,3 auf 1,0 setzen, dann greift der Haken 0,7 mm ins Fenster und die Dehnung sinkt auf ca. 1 %. Oder `WIN_TOP` von 12 auf 15 mm,
   dann wird der Haken länger. An der Hakenwurzel eine kleine Kehle vorsehen. Zuerst nur einen Deckel drucken und das Einrasten testen.
2. **Klarsichtscheibe fest einplanen** und in die Teileliste aufnehmen (ca. 90 × 38 mm, ≤ 1 mm). In der SAMLA-Box tropft Kondenswasser vom Deckel, ohne Scheibe läuft es durchs Fenster auf Display und ESP32.
3. **Etwas mehr Höhe für das Display:** `HEADROOM` von 27 auf 28–29 mm erhöhen. Dann bleiben auch bei hohem ESP32 (+2 mm) und Stecker über dem ESP32 ≥ 2,5 mm Luft.
   Vor dem Druck die Lage der Anzeigefläche am echten Display prüfen (`WIN_DX`, `WIN_DY`).
4. **Beschriftung aus D übernehmen:** „12V, P1–P4, S1–S4, USB“ vertieft auf dem Deckelrand über den Aussparungen. Das kostet nichts und verhindert Verwechslungen.
5. **Befestigungslöcher verlegen:** Die 2 Löcher im Boden liegen unter der Platine und sind mit eingebauter Platine nicht erreichbar. Besser in den 4-mm-Rand neben der Platine, wie bei D,
   oder ganz weglassen, wenn das Gehäuse lose in der SAMLA-Box steht.
6. Optional: **einfache Zugentlastung** aus D oder B, zum Beispiel ein Kabelbinder-Steg unter jeder Aussparung hinten, aus D. Die Kabel sollen aber weiter locker herauskommen.

Bei der Referenz müssten mindestens die USB-Aussparung 2 mm tiefer gesetzt und Ablauflöcher ergänzt werden, falls doch sie gedruckt wird.

## Nachtrag: umgesetzt

Die Punkte 1–5 sind in `c_belueftet` eingebaut: `HK_E` 1,0, `WIN_TOP` 14 mm, Kehle an der Hakenwurzel, `HEADROOM` 28,5 mm, Klarsichtscheibe fest in der Montage, Beschriftung auf dem Deckel, Befestigungslaschen außen statt Bodenlöchern. Punkt 6 (Zugentlastung) nicht, damit die Kabel weiter locker herauskommen. Siehe `c_belueftet/README.md`.
