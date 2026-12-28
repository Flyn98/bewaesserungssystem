# Gehäuse-Variante C: belüftet, mit Schnappdeckel

**Empfohlenes Gehäuse.** Diese Variante hat die Bewertung gewonnen ([BEWERTUNG.md](../BEWERTUNG.md)).
Danach wurden die Verbesserungen aus der Bewertung eingebaut:

- Haken weicher (Nase 1,0 statt 1,3 mm, 2 mm länger, Kehle an der Wurzel): Dehnung ca. 0,8 % statt 1,4 %.
- 1,5 mm mehr Höhe über der Platine, falls das ESP32 auf höheren Buchsenleisten sitzt.
- Klarsichtscheibe vor dem Display gehört jetzt fest dazu.
- Beschriftung auf dem Deckel: 12V, P1–P4 hinten, S1–S4 vorne, USB rechts.
- Befestigung über 2 Laschen außen statt Löchern unter der Platine; die Schrauben sind auch mit eingebauter Platine erreichbar.

![Teile](vorschau.png)

Oben links das Unterteil, oben rechts der Deckel in Drucklage, unten links zusammengebaut (mit Beschriftung),
unten rechts ein Schnitt durch die linke Wand (Haken eingerastet, Tropfkante außen).

![Unterteil mit Platine](vorschau_mit_platine.png)

Klemmen, ESP32 und Dupont-Stecker sind als Blöcke gezeichnet, der Rest kommt aus dem KiCad-Modell.

## Idee

Im Gewächshaus sind Kondenswasser und Hitze das Problem, nicht Regen. Deshalb ist das Gehäuse
**gut durchlüftet** statt dicht:

- **Luft rein:** Schlitze unten in der linken und rechten Wand, auf Höhe der Platine.
  Neben der Platine ist links und rechts je 4 mm Platz, dort steigt die Luft auch von unten hoch.
- **Luft raus:** Schlitze oben in der linken und rechten Wand, unter dem Deckelrand. Dazu die
  offenen Kabelaussparungen vorne, hinten und rechts.
- **Kein Wasser von oben:** Alle Öffnungen sitzen in senkrechten Wänden. Der Deckel steht ringsum
  5 mm über und hat eine 5 mm tiefe Tropfkante: Wasser auf dem Deckel tropft neben dem Gehäuse ab.
- **4 Ablauflöcher** (4 mm) im Boden, falls doch Wasser hineinkommt.
- **Deckel ohne Werkzeug:** 4 Schnapphaken am Deckel rasten in Fenster in der linken und rechten Wand ein.
  Die Haken rechts sitzen unsymmetrisch, der Deckel passt nur richtig herum.
- **Display** im Deckel hinter einem Fenster von 80 × 33 mm, in einem Halterahmen für das Modul
  (89,5 × 38 mm). Davor sitzt eine Klarsichtscheibe (bis 1 mm), damit kein Kondenswasser durchs Fenster läuft.
- **Beschriftung** vertieft auf dem Deckel über den Kabelaussparungen: „12V“, „P1“–„P4“, „S1“–„S4“, „USB“.
  Gleiche Nummern wie auf der Platine (PUMPE 1–4 = J2–J5, SENSOR 1–4 = J6–J9).

## Außenmaße

| Teil | Maß |
|---|---|
| Unterteil | 112 × 86 × 37,1 mm (mit Befestigungslaschen 132 mm breit) |
| Mit Deckel | 122 × 96 × 39,1 mm |
| Platz über der Platine | 28,5 mm bis zur Deckelunterseite |

## Montage

1. Platine mit 4 Blechschrauben 2,9 × 6,5 mm (nicht länger, die Bohrung ist 5 mm tief) auf die Abstandshalter (5 mm hoch) schrauben.
2. ESP32 aufstecken, Display-Kabel auf J10 stecken.
3. Zuerst die **Klarsichtscheibe** in den Rahmen im Deckel legen: 90 × 38,5 mm, 0,5–1 mm dick, PET oder Acryl
   (z. B. aus einer Blisterverpackung, einer Prospekthülle aus PET oder dem Kunststoffglas eines Bilderrahmens, mit der Schere
   bzw. Cutter zuschneiden). Ringsum mit einer dünnen Raupe Silikon oder transparentem Klebeband abdichten.
   Dann das Display mit der Anzeige nach unten darauflegen und mit doppelseitigem Klebeband oder einem Tropfen Heißkleber sichern.
4. Kabel anklemmen und von oben in die Aussparungen legen: hinten 12 V und Pumpen, vorne die Sensoren.
   Das USB-Kabel geht rechts hinaus (Aussparung 14 mm breit).
5. Deckel aufsetzen und andrücken, bis die 4 Haken einrasten. **Abnehmen:** erst eine Seite kräftig nach oben ziehen,
   dann die andere. Die Rastfläche ist 45° schräg, die Haken geben nach.
6. Das Gehäuse **liegend** aufstellen (Deckel oben), am besten im Schatten, z. B. unter dem Tisch.
   Zum Festschrauben (z. B. auf ein Brett oder den Boden der SAMLA-Box) gibt es links und rechts je eine Lasche
   mit 4,5-mm-Loch für Schrauben bis 4 mm, am besten bei abgenommenem Deckel. Senkrecht an die Wand gehängt wirkt die Belüftung nicht wie gedacht.

## Drucken

| Einstellung | Wert |
|---|---|
| Material | **PETG** (hält die Schichten gut zusammen, wichtig für die Haken) oder ASA. Kein PLA |
| Schichthöhe | 0,2 mm |
| Wände | 3 Perimeter (0,45 mm Düse), die Haken sind 1,8 mm = 4 Bahnen dick |
| Füllung | 20 % |
| Stützen | **keine**. Unterteil mit dem Boden aufs Bett, Deckel mit der Außenseite aufs Bett, so wie die STL-Dateien liegen |

Bei JLC3DP einfach beide STL-Dateien hochladen, Material nach Angebot, aber nicht PLA.

## Vor- und Nachteile

| Vorteile | Nachteile |
|---|---|
| Luft zieht durch, weniger Kondenswasser und Wärmestau | Staub, Insekten und Sprühnebel kommen hinein |
| Deckel ohne Schrauben, rastet ein | Haken stehen beim Druck senkrecht, sie biegen quer zu den Schichten. Daher lang und weich ausgelegt (Dehnung ca. 0,8 %, Kehle an der Wurzel) |
| Wasser von oben tropft am Deckelrand ab | Der Deckel ist flach, Wasser bleibt auf ihm stehen; die eingeklebte Klarsichtscheibe hält es vom Display fern |
| Kabel liegen locker, nichts zu schrauben oder zu bohren | Größer als das Referenzgehäuse (Deckel 122 × 96 mm) |
| Nur 2 Teile, keine Stützen | Funktioniert nur liegend wie gedacht |

## Geprüft und nicht geprüft

**Geprüft (im Skript):**

- Beide STL-Dateien sind geschlossen (0 offene Kanten).
- Überhänge: Im Unterteil nur kurze Brücken über den Schlitzen (3 mm) und den Rastfenstern (9 mm), die Laschen liegen auf dem Bett.
  Am Deckel nur die 45°-Rastfläche der Haken und die Kehle (Stufen von 0,2 mm); die Schrift liegt auf der Bettseite (Striche 1 mm).
- Beschriftung in einer Draufsicht geprüft: von vorne lesbar, über den richtigen Klemmen.
- Freiräume mit den Maßen aus KiCad und den Platzhaltern:

| Stelle | Freiraum |
|---|---|
| ESP32-Oberkante bis Display-Stecker (Display 3 mm + Stecker 6 mm angenommen) | 5,0 mm (auch bei 2 mm höherem ESP32 noch 3 mm) |
| Höchstes KiCad-Bauteil unter dem Display bis Display-Stecker | 8,4 mm |
| Dupont-Stecker J10 bis Deckel (für den Kabelbogen) | 11,5 mm |
| Schraubklemmen bis Deckel | 18,5 mm |
| Haken, ganz eingebogen, bis zum nächsten Bauteil (Dupont J10) | 3,1 mm |
| USB-Stecker (11 × 8 mm angenommen) bis Aussparung seitlich / unten / Tropfkante | 1,5 / 2,5 / 8,0 mm |
| Platine bis Wand links/rechts, vorne/hinten | 4 mm / 1 mm |

**Nicht geprüft:**

- Nicht gedruckt. **Zuerst nur den Deckel probedrucken** und auf das Unterteil stecken (oder beide, der Deckel ist billig).
  Ob die Haken mit 0,7 mm Eingriff gut halten und sich gut lösen, zeigt erst der Probedruck.
  Zu locker: `HK_E` größer (z. B. 1,2) oder `HK_PLAY` auf 0,1. Zu stramm: `HK_E` auf 0,9.
- Lage der Anzeigefläche auf dem Display-Modul: Das Fenster ist großzügig und mittig. Passt es nicht,
  in `gehaeuse.py` `WIN_DX`, `WIN_DY` (Versatz des Fensters) oder `WIN_W_`, `WIN_H_` ändern.
- Wo der Stecker auf der Display-Rückseite sitzt. Gerechnet ist mit dem ungünstigsten Fall (über dem ESP32).
- Ob die Luft wirklich zieht (keine Strömungsrechnung). Offene Fläche: unten ca. 5,8 cm², oben ca. 3,0 cm²
  plus Kabelaussparungen.
- Maße des echten USB-Steckers und der Kabel.

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" -X utf8 hardware\gehaeuse_varianten\c_belueftet\gehaeuse.py
```

Erzeugt `unterteil.stl`, `deckel.stl`, `vorschau.png` und `vorschau_mit_platine.png` und gibt die Prüfwerte aus.
Nutzt Funktionen aus `hardware/gehaeuse/gehaeuse.py` und `vorschau_platine.py`, braucht nur das Python von KiCad.
