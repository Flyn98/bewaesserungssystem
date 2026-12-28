# Was auf der Platine ist – Teil für Teil

Die Reihenfolge folgt dem Platinenbild ([vorschau_oben.png](vorschau_oben.png)) von oben links nach unten rechts.

## 1. Stromeingang (oben links)

| Teil | Was es ist | Wofür |
|---|---|---|
| **J1** | Schraubklemme 12 V | Kabel vom LOAD-Ausgang des Victron (mit Sicherung F2 im Plus) |
| **C10** (10 µF) | Kondensator | Puffer: fängt den Spannungseinbruch ab, wenn eine Pumpe anläuft |
| **D5** (SS34) | Diode | Verpolschutz für die Elektronik, lässt Strom nur in richtiger Richtung durch |

Werden + und − vertauscht, bleibt der ESP32 heil. Über die Pumpenkanäle fließt dann aber Strom, und die Sicherung F2 brennt durch.
Das ist gewollt: Danach muss nur die Sicherung getauscht werden.

## 2. Spannungsregler 12 V → 5 V (links Mitte)

| Teil | Was es ist | Wofür |
|---|---|---|
| **U1** (AP63205) | Schaltregler | 12 V → 5 V mit ca. 90 % Wirkungsgrad (ein Linearregler würde den Rest verheizen) |
| **C1** (10 µF) | Kondensator | Puffer am Eingang, sitzt direkt an U1 (Vorgabe im Datenblatt) |
| **L1** (4,7 µH) | Spule | Energiespeicher des Schaltreglers, glättet den Strom |
| **C2** (100 nF) | Kondensator | „Bootstrap“: Hilfsspannung für den inneren Schalter von U1 (Datenblatt) |
| **C3, C4** (22 µF) | Kondensatoren | Glätten die 5 V für den ESP32 |

## 3. Akkumessung (Mitte)

| Teil | Was es ist | Wofür |
|---|---|---|
| **R13** (100 kΩ) + **R14** (22 kΩ) | Spannungsteiler | Teilt die Akkuspannung (bis 14,6 V) auf unter 3 V für den ESP32; 12,8 V → 2,3 V. Dauerstrom nur ca. 0,1 mA |
| **C5** (100 nF) | Kondensator | Hält den Messwert stabil |

Damit gießt der ESP32 nicht mehr, wenn der Akku unter 12,8 V fällt.

## 4. Pumpenkanäle (oben, 4 × gleich)

Beispiel Kanal 1, die Kanäle 2–4 sind identisch aufgebaut:

| Teil | Was es ist | Wofür |
|---|---|---|
| **J2** | Schraubklemme | Pumpe + und − |
| **Q1** (AO3400A) | MOSFET | Elektronischer Schalter: 3,3 V vom ESP32 → Pumpen-Minus wird mit Masse verbunden, Pumpe läuft. Schaltet ab 2,5 V voll durch |
| **R1** (100 Ω) | Gate-Widerstand | Bremst den Stromstoß beim Umschalten, schont den ESP32-Pin |
| **R5** (10 kΩ) | Pull-down | Hält den MOSFET sicher aus, solange der ESP32 startet, neu startet oder geflasht wird |
| **D1** (SS34) | Freilaufdiode | Schließt die Spannungsspitze beim Abschalten des Motors kurz, schützt den MOSFET |
| **D6** (LED grün) + **R9** (4,7 kΩ) | Kontrollleuchte | Leuchtet, wenn die Pumpe Strom bekommt; R9 begrenzt den LED-Strom auf ca. 2 mA |

## 5. Sensoren (unten, 4 × gleich)

| Teil | Was es ist | Wofür |
|---|---|---|
| **J6** | Schraubklemme 3-polig | **V** Versorgung, **G** Masse, **S** Signal |
| **R15** (1 kΩ) + **C6** (100 nF) | Filter | Glättet das Sensorsignal, schützt den ESP32-Eingang vor Spitzen aus dem Kabel |
| **R19** (1 MΩ) | Pull-down | Zieht das Signal auf 0, wenn das Sensorkabel ab ist. Das Display zeigt dann „Fehler“, und der Kübel wird nicht gegossen |

Die Versorgung **V** kommt von GPIO21. Die Sensoren sind also nur während der Messung eingeschaltet, das spart Strom.

## 6. Display und ESP32 (rechts)

| Teil | Wofür |
|---|---|
| **J10** | Stiftleiste 9-polig für das Waveshare-Kabel (Belegung steht aufgedruckt). Pin 9 **PWR** ist fest mit 3,3 V verbunden, für neuere Displays mit 9-adrigem Kabel. Hat dein Kabel nur 8 Adern, bleibt PWR einfach frei |
| **J11, J12** | Buchsenleisten 15-polig: ESP32 DevKit wird eingesteckt und ist leicht tauschbar |

## 7. Sonstiges

| Teil | Wofür |
|---|---|
| **H1–H4** | Befestigungslöcher M3 |
| GND-Fläche oben/unten | Verbindet alle Minus-Anschlüsse großflächig, gut gegen Störungen |
| Leiterbahnen | 1 mm für 12 V/Pumpen (≈ 2,5 A), 0,5 mm für 5 V, 0,3 mm für Signale |

## Alle 22 Widerstände auf einen Blick

| Widerstände | Wert | Anzahl | Aufgabe |
|---|---|---|---|
| R1–R4 | 100 Ω | 4 | ESP32-Pin beim Schalten schonen |
| R5–R8 | 10 kΩ | 4 | Pumpen beim Start sicher aus |
| R9–R12 | 4,7 kΩ | 4 | Strom für die Kontroll-LEDs begrenzen |
| R13, R14 | 100 kΩ / 22 kΩ | 2 | Akkuspannung messbar machen |
| R15–R18 | 1 kΩ | 4 | Sensorsignal filtern, Eingang schützen |
| R19–R22 | 1 MΩ | 4 | Loses Sensorkabel erkennen |

---

# Welches ESP32-Board kaufen?

Die Platine passt auf ein **ESP32 DevKit V1 (DOIT) mit 30 Pins** und **25,4 mm Reihenabstand**.
Die Nachbauten unterscheiden sich beim Reihenabstand (0,9″, 1,0″ oder 1,1″). Deshalb erst das Board kaufen, nachmessen, dann die Platine bestellen.

**Vorschlag:** [eBay: Nodemcu ESP32 WROOM-32 DEVKIT V1, 30 Pin](https://www.ebay.de/itm/266490363591)
(Stand Dezember 2026: ca. 12 € pro Stück, Versand aus Spanien, ca. 1 Woche). Jedes andere Angebot mit „DevKit V1“ und „30 Pin“ geht genauso.
Am besten 2 Stück kaufen, eins als Ersatz. **Das Board vor der Platine kaufen**, damit du vor der Bestellung nachmessen kannst.

| Muss passen | Finger weg |
|---|---|
| „ESP32 DevKit V1“ / „DOIT“, **30 Pin** | 38 Pin (DevKitC, NodeMCU-32S) |
| ESP-WROOM-32 | ESP32-S3, ESP32-C3, „D1 Mini ESP32“ |
| ca. **51 × 28 mm** | ca. 25 mm breite Boards (schmaler Reihenabstand) |

Ob CP2102 oder CH340 und ob USB-C oder Micro-USB, ist egal.

**Nach dem Kauf prüfen:**
1. Reihenabstand messen (Pinmitte links zu Pinmitte rechts). Bei 22,86 mm in `generate.py` `DEVKIT_ROW_SPACING = 22.86` setzen und neu erzeugen.
2. Beschriftung bei Antenne oben vergleichen:
   - links: EN, VP, VN, D34, D35, D32, D33, D25, D26, D27, D14, D12, D13, GND, VIN
   - rechts: D23, D22, TX0, RX0, D21, D19, D18, D5, TX2, RX2, D4, D2, D15, GND, 3V3

Diese Boards ziehen im Tiefschlaf ca. 10 mA (USB-Chip, Regler, Power-LED), also rund 0,25 Ah pro Tag.
Mit 20-W-Modul und Akku ist das kein Problem.
