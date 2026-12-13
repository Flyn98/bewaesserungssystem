# Gehäuse-Variante B: Wandmontage, Kabel nach unten

![Teile einzeln](vorschau.png)

Oben: Unterteil von vorne und Deckel von außen. Mitte: Rückseite mit den Schlüssellöchern und Deckel von innen.
Unten: Unterteil von unten (Kabelöffnungen, Ablauflöcher).

![Unterteil mit Platine](vorschau_mit_platine.png)

Unterteil mit Platine und ESP32, ohne Deckel. Klemmen und ESP32 sind als Blöcke gezeichnet, die Kabel nur schematisch
(schwarz: 12 V und Pumpen, braun: Sensoren).

## Idee

Das Gehäuse hängt senkrecht an einer Wand oder einem Pfosten. **Alle Kabel gehen unten heraus.** So läuft
Kondens- und Tropfwasser an den Kabeln nach unten weg und nicht ins Gehäuse.

- Die Platine steht senkrecht und ist **um 180° gedreht**. Die Klemmen J1–J5 (12 V und Pumpen, dicke Kabel 6–8 mm) sitzen
  **unten**. Ihre Kabel gehen gerade nach unten raus.
- Die Sensorklemmen J6–J9 (dünne Kabel 5–6 mm) sitzen **oben**. Deren Kabel gehen nach oben in einen 24 mm hohen
  **Kabelraum** über der Platine, laufen dort nach rechts um einen runden Pfosten und dann im **Kabelkanal** rechts neben
  der Platine (16 mm breit, durch eine Trennwand von der Platine getrennt) nach unten.
  Die dünneren Kabel machen also den Umweg, die dicken nicht.
- **Zugentlastung:** 6 Klötze unten innen mit einem Durchgang für Kabelbinder (bis 4,8 mm breit). Je einer pro Kabel
  J1–J5 und einer für die 4 Sensorkabel im Kanal.
- Unten sind die Öffnungen von vorne offen. Kabel einlegen, Deckel drauf, dann schließt der Deckelrand sie oben ab.
  Sechs kleine Löcher unten an der Rückwand lassen Kondenswasser ablaufen.
- **USB** des ESP32 zeigt nach links. In der linken Wand ist dafür eine Aussparung, das Kabel lässt sich bei
  aufgesetztem Deckel einstecken.
- **Display** sitzt im Deckel hinter einem Fenster von 80 × 33 mm, in einem Halterahmen für das Modul (89,5 × 38 mm).
  Mit doppelseitigem Klebeband sichern.
- Die obere Wand steht 1,5 mm über den Deckel vor (**Tropfnase**). Wasser von oben läuft dann nicht in die Fuge.

## Außenmaße

**124 mm breit × 128 mm hoch × 40 mm tief** (mit Tropfnase 41,5 mm).
Volumen: Unterteil 84 cm³, Deckel 30 cm³ (voll gerechnet; gedruckt mit 20 % Füllung deutlich weniger).

## Montage

1. Zwei Schrauben (3,5–4 mm, Kopf bis 8,5 mm) **70 mm nebeneinander** waagrecht in die Wand drehen. Den Kopf ca. 3 mm
   vorstehen lassen. Gehäuse mit den großen Löchern über die Köpfe setzen und nach unten schieben. Die Schrauben sitzen
   dann 9 mm unter der Oberkante.
2. Unten links innen ist ein Loch (4,5 mm) für eine dritte Schraube, damit das Gehäuse nicht abgehoben werden kann.
   Sie liegt unter der Platine im freien Bereich und ist auch mit eingebauter Platine erreichbar.
3. Platine mit 4 Blechschrauben auf die Abstandshalter schrauben (Platine 6 mm vor der Rückwand).
4. Kabel anklemmen. Sensorkabel nach oben, rechts um den Pfosten in den Kanal legen. Alle Kabel an den Klötzen mit
   Kabelbindern festmachen. Unter dem Gehäuse eine **Tropfschlaufe** hängen lassen.
5. Display-Kabel auf J10 stecken. Deckel aufstecken und mit 2 Schrauben festschrauben (oben links und am Pfosten).

| Teil | Anzahl |
|---|---|
| Blechschraube 2,9 × 9,5 mm | 6 (4 Platine, 2 Deckel) |
| Kabelbinder bis 4,8 mm breit | 6 |
| Schraube + Dübel für die Wand, Kopf ≤ 8,5 mm | 3 |
| Doppelseitiges Klebeband | 1 Streifen (Display) |

## Drucken

| Einstellung | Wert |
|---|---|
| Material | **PETG** oder ASA, kein PLA (wird im Gewächshaus weich) |
| Lage | so wie die STL-Dateien liegen: Unterteil mit der Rückwand aufs Bett, Deckel mit der Außenseite aufs Bett |
| Stützen | keine. Es gibt nur kurze Brücken (Kabelbinder-Durchgänge 5,5 mm, Schlüssellöcher 9 mm, Ablauflöcher 6 mm) |
| Schicht / Wände / Füllung | 0,2 mm / 3 Perimeter / 20 % |

Wände 2,0 mm, Rückwand 2,4 mm. Deckelrand mit 0,3 mm Spiel.
`unterteil.stl` ist ca. 14 MB groß, weil die Rundungen ein feines Gitter brauchen. Für Slicer und JLC3DP ist das kein Problem.

## Vor- und Nachteile

**Vorteile**
- Kein Kabel kommt von oben oder von der Seite. Wasser läuft an den Kabeln weg.
- Dicke Kabel gehen gerade zur Klemme, die Zugentlastung sitzt direkt über der Öffnung.
- Display vorne gut sichtbar, USB ohne Öffnen erreichbar.
- Keine Stützen, einfache Teile, 2 Schrauben am Deckel.

**Nachteile**
- Größer als das Referenzgehäuse (124 × 128 statt 106 × 86 mm), wegen Kabelraum oben und Kanal rechts.
- Die Sensorkabel laufen im Gehäuse bis ca. 20 cm weiter und müssen eng um den Pfosten gelegt werden (Biegeradius
  ca. 4–10 mm, für Einzeladern gut, für den Kabelmantel knapp).
- Die USB-Aussparung liegt seitlich. Bei Schlagregen oder Sprühnebel von links kann dort etwas Wasser hinein.
- Unten sind die Öffnungen recht groß (bis 23 mm hoch). Insekten können hinein.

## Was geprüft ist und was nicht

Geprüft (vom Skript, Hüllquader gegen das Zellgitter der Teile):
- Beide STL-Dateien sind geschlossen (offene Kanten = 0).
- Freiräume in mm: Klemmen zu Wänden ≥ 2,0. ESP32 zur linken Wand 2,5. Platine zu Wand und Trennwand 1,0.
  USB-Stecker (11 × 9 mm) zur Aussparung 1,5. J10 mit Dupont-Steckern zum Deckelrand 2,2.
  Display (Modul + 6 mm Stecker irgendwo auf der Rückseite) zum ESP32 5,5, zu J10 3,0, zu Trennwand und Pfosten 3,2.
  Lötstellen (2 mm) zur Rückwand 4,0.
- Platinenlage, Klemmen und ESP32 stimmen mit dem KiCad-3D-Export überein (`vorschau_mit_platine.png`).

Nicht geprüft:
- Nicht gedruckt, nicht anprobiert. Passung des Deckels (0,3 mm) und der Kabelbinder-Durchgänge ist ungetestet.
- **Lage der Anzeigefläche** auf dem Display-Modul ist unbekannt. Das Fenster ist großzügig und auf die Modulmitte
  gesetzt. Bei Bedarf `WIN_DX`, `WIN_DY` oder `WIN_W`, `WIN_H` anpassen. Die Dicke des Moduls (3 mm) ist geschätzt.
- Echte Kabeldurchmesser, Biegeradien und wie die Sensorkabel im Kanal liegen (als Quader gerechnet).
- Ob die ESP32-USB-Buchse wirklich bei px 97–99,5 endet (manche Boards stehen über).
- Festigkeit der Schlüssellöcher und Verhalten bei 50 °C (PETG sollte reichen).

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" -X utf8 hardware\gehaeuse_varianten\b_wandmontage\gehaeuse.py
```

Alle Maße stehen oben im Skript. Es nutzt `Solid`, `render` usw. aus `hardware\gehaeuse\gehaeuse.py` und für die
Vorschau mit Platine `kicad-cli` und `load_glb` aus `hardware\gehaeuse\vorschau_platine.py`.
Mit `--ohne-platine` geht es schneller (ohne `vorschau_mit_platine.png`).
