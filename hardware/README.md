# Trägerplatine (KiCad)

Eine Platine, 100 × 80 mm, auf die das ESP32 DevKit gesteckt wird. Alles andere schließt du mit Schraubklemmen an.
Sie ersetzt das MOSFET-Modul, den Spannungsregler, die WAGO-Klemmen und die Kabel-Verteilung.

| Ordner/Datei | Inhalt |
|---|---|
| `generate.py` | Erzeugt Schaltplan, Platine und Fertigungsdaten aus **einer** Bauteilliste |
| `kicad/bewaesserung.kicad_pro` | KiCad-Projekt (mit KiCad 10 öffnen) |
| `kicad/bewaesserung.kicad_sch` | Schaltplan |
| `kicad/bewaesserung.kicad_pcb` | Platine (geroutet, 2 Lagen, GND-Fläche oben und unten) |
| `jlcpcb/bewaesserung_gerber.zip` | Gerber- und Bohrdaten für die Leiterplatte |
| `jlcpcb/bewaesserung_bom.csv` | Stückliste für die Bestückung (mit LCSC-Nummern) |
| `jlcpcb/bewaesserung_cpl.csv` | Bestückungsplan (Lage und Drehung der Bauteile) |
| `vorschau_oben.png`, `vorschau_unten.png` | 3D-Ansicht der fertigen Platine |
| `gehaeuse_varianten/e_einfach/` | Gehäuse zum 3D-Drucken (Unterteil + Deckel, STEP und STL), siehe [README](gehaeuse_varianten/e_einfach/README.md) |

![Platine oben](vorschau_oben.png)

## Was auf der Platine ist

Ausführliche Erklärung jedes Bauteils und welches ESP32-Board passt: [BAUTEILE.md](BAUTEILE.md).

| Block | Bauteile | Funktion |
|---|---|---|
| Schraubklemmen | J1–J9 | Die Kabeleingänge zeigen alle zum Platinenrand: J1–J5 nach oben, J6–J9 nach unten |
| Eingang 12 V | J1, C10, D5 (SS34) | Akku/Laderegler-LOAD anschließen; D5 schützt die Elektronik vor Verpolung |
| 5-V-Regler | U1 AP63205WU, L1 4,7 µH, C1–C4 | 12 V → 5 V für den VIN-Pin des DevKit (bis 2 A, Wirkungsgrad ~90 %) |
| Akkumessung | R13 100k, R14 22k, C5 | 12 V → max. 2,6 V an GPIO36, passt zu `BATTERY_DIVIDER` in `config.h` |
| 4 Pumpenkanäle | Q1–Q4 AO3400A, D1–D4 SS34, R1–R8, LED D6–D9 | Low-Side-Schalter, Freilaufdiode, grüne LED leuchtet, wenn die Pumpe läuft |
| 4 Sensoren | J6–J9, R15–R18 1k, C6–C9 100 nF | Klemme V / G / S; Versorgung über GPIO21, Filter vor dem ADC |
| Display | J10 (Stiftleiste 1×9) | Waveshare 2,9″ V2 mit dem mitgelieferten Kabel. Pin 9 **PWR** liegt fest an 3,3 V, für neuere Module mit 9-adrigem Kabel. Bei 8 Adern bleibt er frei |
| ESP32 | J11, J12 (Buchsenleisten 1×15) | DevKit V1 30 Pins aufstecken, USB zeigt nach rechts |

Die Pinbelegung ist dieselbe wie in `include/config.h`, an der Firmware ändert sich nichts.

**Belastbarkeit:** AO3400A und SS34 schaffen je Kanal 3 A, die Leiterbahnen für 12 V und die Pumpen sind 1 mm breit (≈ 2,5 A).
Der 5-V-Zweig (nur für den ESP32) hat 0,5 mm, Signale 0,3 mm. Oben und unten liegt eine durchgehende GND-Fläche.
Die Sicherungen F1 (3 A) und F2 (2 A) bleiben wie im Schaltplan **außerhalb** der Platine im Kabel.

## Vor der Bestellung prüfen

1. **Reihenabstand deines DevKit messen.** Die Platine ist für 25,4 mm (Mitte Pin zu Mitte Pin der beiden Reihen) ausgelegt.
   Manche DevKits haben 22,86 mm. Dann in `generate.py` `DEVKIT_ROW_SPACING = 22.86` setzen und das Skript neu laufen lassen.
2. **Pinreihenfolge vergleichen.** Linke Reihe von der Antenne zum USB: EN, VP, VN, D34, D35, D32, D33, D25, D26, D27, D14, D12, D13, GND, VIN.
   Rechte Reihe: D23, D22, TX0, RX0, D21, D19, D18, D5, TX2, RX2, D4, D2, D15, GND, 3V3. Steht es auf deinem Board anders, nicht bestellen!
3. **Pumpenstrom:** Steht er fest und liegt über 2 A, muss F2 angepasst werden (siehe Haupt-README).

## Bestellen bei JLCPCB

1. Auf jlcpcb.com → *Order now* → `jlcpcb/bewaesserung_gerber.zip` hochladen.
   Einstellungen: 2 Lagen, 1,6 mm, HASL bleifrei, Farbe nach Wunsch. Der Rest bleibt auf Standard.
2. *PCB Assembly* einschalten: Top Side, *Standard* oder *Economic*.
3. `bewaesserung_bom.csv` als BOM und `bewaesserung_cpl.csv` als CPL hochladen.
4. Im BOM-Schritt sind die LCSC-Nummern schon eingetragen. Für folgende Teile selbst ein Bauteil auswählen oder sie abwählen und selbst stecken:
   - **J11, J12** Buchsenleiste 1×15, 2,54 mm (Female Header)
   - **J10** Stiftleiste 1×9, 2,54 mm
   - Die Schraubklemmen J1–J9 (KF301) sind Durchsteckteile. JLCPCB lötet sie mit, wenn du *Through-hole* zulässt (kostet etwas Aufpreis).
5. **In der Bestückungs-Vorschau die Drehung kontrollieren**, vor allem bei D1–D5 (Strich = Kathode), den LEDs D6–D9, Q1–Q4 und U1.
   Steht ein Teil falsch, kannst du es dort direkt drehen.
6. Bezahlen und bestellen machst du selbst.

## Neu erzeugen

```powershell
& "$env:LOCALAPPDATA\Programs\KiCad\10.0\bin\python.exe" hardware\generate.py
```

Das Skript erzeugt Schaltplan und Platine, routet mit Freerouting (`C:\Users\rathe\tools\freerouting`), prüft mit ERC/DRC
und schreibt die Dateien in `jlcpcb/`. Einzelne Schritte: `sch`, `pcb`, `route`, `check`, `fab`.
Achtung: Ein Neulauf überschreibt Änderungen, die du von Hand in KiCad gemacht hast.
