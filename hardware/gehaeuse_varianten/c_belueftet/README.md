# Gehäuse-Variante C: belüftet, mit Schnappdeckel

![Teile](vorschau.png)

Oben links das Unterteil, oben rechts der Deckel in Drucklage, unten links zusammengebaut,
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
  (89,5 × 38 mm). Im Rahmen ist 1 mm Platz für eine Klarsichtscheibe vor dem Display.

## Außenmaße

| Teil | Maß |
|---|---|
| Unterteil | 112 × 86 × 35,6 mm |
| Mit Deckel | 122 × 96 × 37,6 mm |
| Platz über der Platine | 27 mm bis zur Deckelunterseite |

## Montage

1. Platine mit 4 Blechschrauben 2,9 × 9,5 mm (oder Kunststoffschrauben M3 × 8) auf die Abstandshalter (5 mm hoch) schrauben.
2. ESP32 aufstecken, Display-Kabel auf J10 stecken.
3. Display mit der Anzeige nach unten in den Rahmen im Deckel legen, mit doppelseitigem Klebeband oder
   einem Tropfen Heißkleber sichern. Optional vorher eine Klarsichtscheibe (ca. 90 × 38 mm, bis 1 mm dick,
   z. B. aus einer Verpackung oder einem Bilderrahmen) in den Rahmen legen. Dann läuft kein Wasser durch das Fenster.
4. Kabel anklemmen und von oben in die Aussparungen legen: hinten 12 V und Pumpen, vorne die Sensoren.
   Das USB-Kabel geht rechts hinaus (Aussparung 14 mm breit).
5. Deckel aufsetzen und andrücken, bis die 4 Haken einrasten. **Abnehmen:** erst eine Seite kräftig nach oben ziehen,
   dann die andere. Die Rastfläche ist 45° schräg, die Haken geben nach.
6. Das Gehäuse **liegend** aufstellen (Deckel oben), am besten im Schatten, z. B. unter dem Tisch.
   Für ein Brett gibt es 2 Löcher (4,5 mm) im Boden. Senkrecht an die Wand gehängt wirkt die Belüftung nicht wie gedacht.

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
| Deckel ohne Schrauben, rastet ein | Haken stehen beim Druck senkrecht, sie biegen quer zu den Schichten. Daher lang und weich ausgelegt (Dehnung ca. 1 %) |
| Wasser von oben tropft am Deckelrand ab | Der Deckel ist flach, Wasser bleibt auf ihm stehen und kann durch das Fenster auf das Display laufen (dagegen hilft die Klarsichtscheibe) |
| Kabel liegen locker, nichts zu schrauben oder zu bohren | Größer als das Referenzgehäuse (Deckel 122 × 96 mm) |
| Nur 2 Teile, keine Stützen | Funktioniert nur liegend wie gedacht |

## Geprüft und nicht geprüft

**Geprüft (im Skript):**

- Beide STL-Dateien sind geschlossen (0 offene Kanten).
- Überhänge: Im Unterteil nur kurze Brücken über den Schlitzen (3 mm) und den Rastfenstern (9 mm).
  Am Deckel nur die 45°-Rastfläche der Haken (Stufen von 0,2 mm).
- Freiräume mit den Maßen aus KiCad und den Platzhaltern:

| Stelle | Freiraum |
|---|---|
| ESP32-Oberkante bis Display-Stecker (Display 3 mm + Stecker 6 mm angenommen) | 3,5 mm |
| Höchstes KiCad-Bauteil unter dem Display bis Display-Stecker | 6,9 mm |
| Dupont-Stecker J10 bis Deckel (für den Kabelbogen) | 10 mm |
| Schraubklemmen bis Deckel | 17 mm |
| Haken, ganz eingebogen, bis zum nächsten Bauteil (Dupont J10) | 2,8 mm |
| USB-Stecker (11 × 8 mm angenommen) bis Aussparung seitlich / unten / Tropfkante | 1,5 / 2,5 / 6,5 mm |
| Platine bis Wand links/rechts, vorne/hinten | 4 mm / 1 mm |

**Nicht geprüft:**

- Nicht gedruckt. Ob die Haken mit 1 mm Eingriff gut halten und sich gut lösen, zeigt erst ein Probedruck.
  Zu stramm: `HK_E` kleiner (z. B. 1,1). Zu locker: `HK_E` größer oder `HK_PLAY` auf 0,1.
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
