# Gehäuse-Variante A: kompakt mit Schiebedeckel

![Teile](vorschau.png)

Oben links das Unterteil, oben rechts der Deckel so, wie er gedruckt wird. Unten links ist der Deckel halb herausgezogen,
unten rechts ein Schnitt durch das ESP32-Modul mit eingebautem Deckel und Display.

![Unterteil mit Platine](vorschau_mit_platine.png)

Unterteil mit Platine (KiCad-3D-Export), ohne Deckel. Schraubklemmen, ESP32 und die Dupont-Stecker auf J10 sind als einfache Blöcke gezeichnet.

## Idee

So klein wie möglich und ohne Werkzeug zu öffnen:

- Der **Deckel** ist eine flache Platte, die von **hinten** (Pumpen-Seite) in zwei Nuten der Seitenwände geschoben wird.
- Das **Display** klebt in einem Rahmen unter dem Deckel, hinter einem Fenster von 80 × 33 mm.
  Beim Einschieben fährt es nur über die niedrigen Pumpenklemmen und kommt über dem Rand des ESP32 zum Liegen (1,1 mm Luft).
- Die **Rückwand ist niedrig**, damit das Display darüber passt. Eine Schürze am Deckel schließt den Spalt darüber
  und ist zugleich der Griff zum Herausziehen.
- **Vorne rastet der Deckel ein**: eine federnde Zunge in der Deckelplatte mit einer kleinen Nase, die in eine Mulde
  oben in der Vorderwand fällt.
- Die **Kabel** liegen locker in offenen Aussparungen: 5 hinten (12 V, Pumpen), 4 vorne (Sensoren).
  Der Deckel bzw. die Schürze schließt die Aussparungen oben. USB erreichst du durch ein Fenster in der rechten Wand.

## Maße

| | |
|---|---|
| Außenmaß | **107 × 85 × 35,4 mm** (der Deckel liegt innen, kein Überstand) |
| Platine | 4 mm über dem Boden, 0,5 mm Luft zu den Wänden |
| Platz über der Platine | 23,6 mm bis zur Deckelunterseite |
| Material | Unterteil ca. 40 cm³ (ca. 51 g PETG), Deckel ca. 15 cm³ (ca. 19 g) |

## Montage

1. Optional das Unterteil an die Wand schrauben: 2 Löcher mit 4,5 mm im Boden. Sie liegen unter der Platine an Stellen
   ohne Lötstellen. Die Schraubenköpfe dürfen höchstens 3 mm hoch sein.
2. Die Platine mit 4 Blechschrauben 2,9 × 6,5 mm (nicht länger, die Bohrung ist 5 mm tief) auf die Abstandshalter schrauben, dann das ESP32 aufstecken.
3. Die Kabel anklemmen und in die Aussparungen legen.
4. Das Display mit doppelseitigem Klebeband in den Rahmen unter dem Deckel kleben: Anzeige zum Fenster, Modul hinten an die Schürze.
   Das Dupont-Kabel von J10 aufs Display stecken.
5. Den Deckel von hinten in die Nuten schieben, bis die Nase vorne einrastet. Das Kabel faltet sich dabei über dem ESP32.
   **Öffnen:** an der Schürze nach hinten ziehen. Bei Bedarf vorher die Zungenspitze vorne in der Mulde leicht anheben.

Hinter dem Gehäuse brauchst du ca. 9 cm Platz zum Herausziehen. Hängt das Gehäuse an der Wand, montiere es am besten
mit der Pumpen-Seite nach oben, dann hält auch die Schwerkraft den Deckel.

## Drucken

| Einstellung | Wert |
|---|---|
| Material | **PETG** oder ASA, **kein PLA** (wird ab ca. 50 °C weich) |
| Schichthöhe | 0,2 mm (alle Höhen und Spiele sind auf 0,2-mm-Schichten ausgelegt) |
| Wände / Füllung | 3 Perimeter, 20 % |
| Stützen | **keine**. Unterteil mit dem Boden aufs Bett, Deckel mit der Außenseite aufs Bett, so wie die STL-Dateien liegen |

Die Decke der Deckelnuten und das Dach des USB-Fensters sind 45°-Treppen, das druckt sich ohne Stützen.
Spiel: 0,3 mm seitlich in der Nut, 0,2–0,4 mm über der Deckelplatte, 0,4 mm um das Display.
Bei JLC3DP kannst du die beiden STL-Dateien direkt hochladen (PETG oder ein anderes Material außer PLA wählen).

## Vor- und Nachteile

**Vorteile**
- Kleinste Variante: 3,2 mm niedriger als das Referenzgehäuse, kein Deckelrand außen
- Ohne Werkzeug zu öffnen, keine Schrauben am Deckel
- Wenig Material, 2 einfache Teile
- 4 Ablauflöcher (3 mm) im Boden für Kondenswasser

**Nachteile**
- Der Deckel geht nur nach hinten heraus. Dafür brauchst du Platz hinter dem Gehäuse.
- Das Display hängt am Deckel. Beim Öffnen ziehst du es mit heraus, das 20-cm-Kabel muss locker im Gehäuse liegen.
- Die Rastung ist klein (0,6 mm Nase). Sie hält den Deckel bei Erschütterung, aber nicht gegen kräftiges Ziehen.
- Die Aussparungen vorne sind groß (12 × 22 mm), da kann Schmutz hinein. Kein Spritzwasserschutz.
- Nur 1,1 mm Luft zwischen Display und ESP32-Modul. Ist dein Display dicker als 9 mm (Modul mit Stecker), wird es eng.

## Was geprüft ist und was nicht

**Geprüft** (rechnerisch im Skript und an den Vorschaubildern):
- Beide STL-Dateien sind geschlossen (0 offene Kanten) und ohne Überhänge über 45°.
- Freiräume mit den Maßen aus der Bauteilliste:
  - Display über dem ESP32-Modul 1,1 mm, über den Pumpenklemmen 4,6 mm.
  - Beim Einschieben mindestens 1,0 mm über allen Bauteilen und über der Rückwand.
  - Deckel über den Dupont-Steckern auf J10 6,6 mm, über den Sensorklemmen 13,6 mm.
- Die Deckelplatte greift 1,1 mm in jede Nut, mindestens 0,8 mm, wenn sie ganz zur Seite rutscht.
- Das USB-Fenster ist 15 × 12 mm groß und sitzt mittig um die Buchse. Von der Buchse bis zur Außenwand sind es 4 mm.

**Nicht geprüft:**
- Kein Probedruck: Gleitet der Deckel leicht, und rastet die Nase spürbar ein?
- Wo die Anzeigefläche auf dem Display-Modul liegt und wo der Stecker auf der Rückseite sitzt.
  Das Fenster ist großzügig. Wenn es nicht passt, `WIN_DX`/`WIN_DY` in `gehaeuse.py` anpassen.
- Echte Höhen des ESP32-Boards (angenommen: Oberkante 13,5 mm über der Platine) und des Displays (angenommen: 9 mm mit Stecker).
- Ob dein USB-Stecker schlank genug ist (passt für übliche Micro-USB- und USB-C-Stecker bis ca. 13 × 10 mm).

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" -X utf8 hardware\gehaeuse_varianten\a_kompakt\gehaeuse.py
```

Das Skript erzeugt `unterteil.stl`, `deckel.stl`, `vorschau.png` und `vorschau_mit_platine.png` und gibt die Prüfwerte aus.
Mit `--schnell` lässt es die Platinen-Vorschau weg (dann ohne kicad-cli). Alle Maße stehen oben im Skript.
Es nutzt `Solid`, `write_stl`, `render` und `check_closed` aus `hardware/gehaeuse/gehaeuse.py` und `load_glb` aus `vorschau_platine.py`.
