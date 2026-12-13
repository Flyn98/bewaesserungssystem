# Gehäuse für die Trägerplatine (3D-Druck)

> **Hinweis:** Das ist das erste, einfache Gehäuse. Empfohlen ist inzwischen die belüftete Variante mit Schnappdeckel, Ablauflöchern und Beschriftung: [../gehaeuse_varianten/c_belueftet](../gehaeuse_varianten/c_belueftet/README.md) (Vergleich: [BEWERTUNG.md](../gehaeuse_varianten/BEWERTUNG.md)). Hier liegt die USB-Aussparung knapp (0,6 mm unter dem Stecker) und es fehlen Ablauflöcher.

![Gehäuse](vorschau.png)

Links das Unterteil (mit Platine), rechts der Deckel, so wie er gedruckt wird (Innenseite oben).

![Gehäuse mit Platine](vorschau_mit_platine.png)

Unterteil mit eingebauter Platine und aufgestecktem ESP32, links von vorne (Sensoren), rechts von hinten (Pumpen).
Schraubklemmen und ESP32 sind vereinfacht als Blöcke gezeichnet. Erzeugt mit `vorschau_platine.py`.

| Datei | Inhalt |
|---|---|
| `unterteil.stl` | Wanne mit 4 Abstandshaltern für die Platine |
| `deckel.stl` | Aufsteckdeckel mit Fenster und Halterahmen für das Display |
| `gehaeuse.py` | Erzeugt beide STL-Dateien und die Vorschau. Alle Maße stehen oben im Skript |

**Außenmaß:** 106 × 86 mm, 36,6 mm hoch (mit Deckel 38,6 mm).

## Was das Gehäuse kann

- **Kabel kommen locker heraus:** Oben in den Wänden sind offene Aussparungen bis knapp über die Platine.
  Du legst die Kabel einfach hinein und setzt den Deckel auf. Kein Spritzwasserschutz, nicht IP54.
  - **hinten:** 5 Aussparungen für 12 V (J1) und die Pumpen (J2–J5)
  - **vorne:** eine lange Aussparung für die 4 Sensoren (J6–J9)
  - **rechts:** Aussparung für das USB-Kabel des ESP32 (Firmware aufspielen, Serieller Monitor)
- **Platine:** liegt auf 4 Abstandshaltern, 5 mm über dem Boden, und wird mit 4 Blechschrauben festgeschraubt.
- **Display:** sitzt im Deckel in einem Halterahmen (für das Modul 89,5 × 38 mm) hinter einem Fenster von 80 × 33 mm.
  Mit einem Streifen doppelseitigem Klebeband oder einem Tropfen Heißkleber sichern.
  Das 20-cm-Kabel reicht von J10 bis zum Display im Deckel.
- **Deckel:** wird nur aufgesteckt. Ein umlaufender Rand hält ihn mit 0,3 mm Spiel. Sitzt er zu locker, ein Stück Klebeband an den Rand.
- **Wandbefestigung:** 2 Löcher (4,5 mm) im Boden, unter der Platine.

## Drucken

| Einstellung | Wert |
|---|---|
| Material | **PETG** oder ASA. **Kein PLA**: Es wird im Gewächshaus ab ca. 50 °C weich |
| Schichthöhe | 0,2 mm |
| Wände | 3 Perimeter |
| Füllung | 20 % |
| Stützstrukturen | keine nötig. Unterteil mit dem Boden aufs Bett, Deckel mit der Außenseite aufs Bett, so wie die STL-Dateien liegen |

Ohne eigenen 3D-Drucker kannst du die beiden STL-Dateien bei einem Druckdienst bestellen, zum Beispiel bei JLC3DP (gehört zu JLCPCB).
Das geht im selben Konto wie die Platine. Material nach Angebot wählen, aber nicht PLA.

## Was du dazu brauchst

| Teil | Anzahl |
|---|---|
| Blechschraube 2,9 × 9,5 mm (oder Kunststoffschraube M3 × 8 für Thermoplaste) | 4, Platine festschrauben |
| Doppelseitiges Klebeband | 1 Streifen, Display im Deckel |
| Schrauben + Dübel für die Wand | 2, optional |

## Vor dem Drucken prüfen

- **Display:** Das Fenster ist großzügig (80 × 33 mm) und mittig auf den Halterahmen gesetzt. Hast du das Display schon,
  lege es probehalber auf und prüfe, ob die Anzeigefläche ganz im Fenster liegt. Sonst in `gehaeuse.py` `WIN_W`, `WIN_H`
  oder die Lage `EPD_CY` anpassen.
- **Höhe:** `HEADROOM = 28` mm Platz über der Platine. Das reicht für das aufgesteckte ESP32 (ca. 22 mm) und die Display-Stecker.

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" hardware\gehaeuse\gehaeuse.py
```

Das Skript nutzt nur das Python von KiCad (numpy und PIL), es muss nichts installiert werden.
Es prüft auch, ob die Körper geschlossen sind („offene Kanten = 0“), sonst gibt es Probleme beim Druck.
