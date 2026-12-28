# Gehäuse-Variante E: einfache Box mit geschlossenem Deckel

![Teile](vorschau.png)

![Unterteil mit Platine](vorschau_mit_platine.png)

Klemmen, ESP32, Stecker und Kabel sind als Blöcke gezeichnet.

Zwei Teile, keine Schrauben am Deckel, kein Fenster:

- **Unterteil:** Wanne mit 4 Abstandshaltern für die Platine und 4 Ablauflöchern (4 mm) im Boden.
- **Deckel:** glatte, geschlossene Platte. Drei Laschen schließen die Kabelöffnungen bis auf flache Schlitze. Er passt nur in einer Richtung (die kleine Lasche gehört zur USB-Öffnung).
- **Verschluss:** Am Rand des Deckels sitzen 4 kleine Rastnasen, 2 links und 2 rechts. Beim Zudrücken gibt die Wand kurz nach,
  dann rasten die Nasen 0,5 mm tief in Mulden in der Wand ein.

![Schnitt durch eine Rastnase](schnitt_verschluss.png)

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
| Schichthöhe | 0,2 mm (die Schrägen der Rastnasen sind darauf abgestimmt) |
| Wände / Füllung | 3 Perimeter / 20 % |
| Stützen | **keine**, nur die Rastnasen und Mulden haben kleine 45°-Schrägen |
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
3. Deckel gerade von oben aufsetzen und links und rechts andrücken, bis er einrastet.
4. **Öffnen:** links oben ist eine kleine Kerbe unter dem Deckelrand. Dort mit Fingernagel oder Schraubendreher hochhebeln.

## Geprüft und nicht geprüft

- Geprüft: STL und STEP sind geschlossene Körper mit gleichen Maßen (STEP mit KiCad eingelesen und nachgemessen). Deckel und Unterteil
  überschneiden sich nicht, und die Nasen halten den Deckel, sobald man ihn anhebt. Platine, Klemmen, ein bis zu 2 mm höheres ESP32, Dupont-Stecker, Kabel (8 mm hinten, 6 mm vorne) und ein
  USB-Stecker von 11 × 8 mm passen bei geschlossenem Deckel.
- Nicht geprüft: Die Box ist noch nicht gedruckt. Wie fest der Deckel einrastet, hängt vom Drucker ab. Zu locker: in `box.py`
  `LIP_CLEAR` auf 0,2 setzen, zu stramm: auf 0,4. Danach reicht es, den Deckel neu zu drucken.

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" -X utf8 hardware\gehaeuse_varianten\e_einfach\box.py
```
