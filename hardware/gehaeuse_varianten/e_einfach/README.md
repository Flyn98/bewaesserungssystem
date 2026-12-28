# Gehäuse-Variante E: einfache Box mit geschlossenem Deckel

![Teile](vorschau.png)

![Unterteil mit Platine](vorschau_mit_platine.png)

Klemmen, ESP32, Stecker und Kabel sind als Blöcke gezeichnet.

Zwei Teile, keine Haken, keine Schrauben am Deckel, kein Fenster:

- **Unterteil:** Wanne mit 4 Abstandshaltern für die Platine und 4 Ablauflöchern (4 mm) im Boden.
- **Deckel:** glatte, geschlossene Platte. Ein Rand steckt innen in der Wanne, drei Laschen schließen die Kabelöffnungen
  bis auf flache Schlitze. Er passt nur in einer Richtung (die kleine Lasche gehört zur USB-Öffnung).

Außenmaß geschlossen: **106 × 86 × 32,6 mm**, Wände, Boden und Deckel 2 mm.

## Dateien zum Drucken

| Teil | STEP | STL |
|---|---|---|
| Unterteil | [unterteil.step](unterteil.step) | [unterteil.stl](unterteil.stl) |
| Deckel | [deckel.step](deckel.step) | [deckel.stl](deckel.stl) |

STEP und STL haben die gleichen Maße, eine Sorte reicht. Alle Dateien liegen schon richtig: Unterteil mit dem Boden, Deckel mit
der glatten Seite aufs Druckbett.

| Einstellung | Wert |
|---|---|
| Material | PETG oder ASA (Gewächshaus bis ca. 50 °C), kein PLA |
| Schichthöhe | 0,2 mm |
| Wände / Füllung | 3 Perimeter / 20 % |
| Stützen | **keine**, es gibt weder Überhänge noch Brücken |
| Material gesamt | höchstens ca. 76 g PETG |

Hebt sich eine Ecke vom Bett ab: Brim von 5 mm einschalten.

## Kabel

| Seite | Öffnung | Für |
|---|---|---|
| hinten | 81,5 × 10 mm | 12 V und 4 Pumpen (Kabel bis 8 mm) |
| vorne | 86 × 10 mm | 4 Sensoren und das Displaykabel |
| rechts | 14 × 13 mm | USB-Stecker des ESP32 |

Das **Display** sitzt nicht im Deckel. Sein Kabel geht vorne rechts hinaus, das Display kommt dann z. B. außen an oder auf die SAMLA-Box.
Soll es im Gehäusedeckel sitzen, die [Variante C](../c_belueftet/README.md) nehmen.

## Zusammenbauen

1. Platine mit 4 **Blechschrauben 2,9 × 6,5 mm** auf die Abstandshalter schrauben. Keine längeren: Die Bohrungen sind nur 5 mm tief.
2. ESP32 und Displaykabel aufstecken, Kabel anklemmen und in die Öffnungen legen.
3. Deckel gerade von oben aufsetzen.

## Geprüft und nicht geprüft

- Geprüft: STL und STEP sind geschlossene Körper mit gleichen Maßen (STEP mit KiCad eingelesen und nachgemessen). Deckel und Unterteil
  überschneiden sich nicht. Platine, Klemmen, ein bis zu 2 mm höheres ESP32, Dupont-Stecker, Kabel (8 mm hinten, 6 mm vorne) und ein
  USB-Stecker von 11 × 8 mm passen bei geschlossenem Deckel.
- Nicht geprüft: Die Box ist noch nicht gedruckt. Ob der Deckel gut klemmt, hängt vom Drucker ab. Zu locker: in `box.py`
  `LIP_CLEAR` auf 0,2 setzen, zu stramm: auf 0,4.

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" -X utf8 hardware\gehaeuse_varianten\e_einfach\box.py
```
