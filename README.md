# Bewässerungssystem – 4 Kübel, Solar, E-Paper

Ein ESP32 wacht jede Stunde auf und misst die Bodenfeuchte in 4 Kübeln. Danach zeigt er alle Werte auf einem E-Paper-Display an und legt sich wieder schlafen. Strom liefern ein 20-W-Solarmodul, ein Victron-Laderegler und ein Lithium-Akku.

## Eigene Trägerplatine (Alternative)

Statt MOSFET-Modul, Step-down-Wandler, WAGO-Klemmen und Kabelverhau gibt es eine fertige Platine zum Bestellen bei JLCPCB.
Das ESP32 DevKit wird aufgesteckt, alles andere kommt an Schraubklemmen. Details, Bestellanleitung und Prüfpunkte stehen in
[hardware/README.md](hardware/README.md).

![Trägerplatine](hardware/vorschau_oben.png)

Mit der Platine entfallen in der Stückliste: MOSFET-Modul, Step-down-Wandler, Widerstände, Freilaufdioden und WAGO-Klemmen.

## Stückliste

| Teil | Anzahl | Hinweis |
|---|---|---|
| ESP32 DevKit (ESP32-WROOM-32) | 1 | |
| Kapazitiver Bodenfeuchtesensor DFRobot Gravity **SEN0193** | 4 | Offiziell 3,3–5,5 V. Billige „v1.2“-Klone haben oft einen NE555 und liefern bei 3,3 V kein Signal. Anschluss nach Farbe: rot → V, schwarz → G, blau → S |
| 4-fach-MOSFET-**Leistungs**modul | 1 | Muss mit 3,3-V-Signal schalten und je Kanal ≥ 2 A können (z. B. mit LR7843/AOD4184). Ein reiner Optokoppler-Signalwandler (PC817, ca. 50 mA) reicht **nicht** |
| 12-V-Tauchpumpe, bürstenlos | 4 (+1 Ersatz) | z. B. DC30A-1230: 240 L/h, 3 m Förderhöhe, max. 0,4 A, IP68. **Keine** großen Membranpumpen (bis 5 A) |
| Freilaufdiode 1N5819 (bedrahtet) | 4 | Je eine an jede Pumpe, in die WAGO-Klemmen geklemmt (Strich an +) |
| WAGO 221-413 (3 Leiter) | 8 | 2 pro Pumpe: Zuleitung + Pumpenader + Diodenbein, kein Löten |
| Waveshare 2,9″ e-Paper Module V2 (296×128, s/w), Art.-Nr. 12956 | 1 | Nicht „(B)“ (dreifarbig), nicht „Raw“. Anderes Modell → `src/display.cpp` anpassen |
| Solarmodul 20 W mono, 12 V | 1 | z. B. Offgridtec 20 W MONO (Art.-Nr. 3-01-001560): Vmp 20 V, Voc 24 V, 42 × 36 cm. Nach Süden, ca. 30° geneigt (passt für April bis September), schattenfrei |
| Solarkabel 2 × 2,5 mm² (2 Adern in einem Mantel) | 1 | Falls am Modul kein Kabel dran ist, z. B. mit Aderendhülsen für den Regler. Hat das Modul MC4-Stecker: MC4-Verlängerung mit einem offenen Ende |
| Victron SmartSolar MPPT 75/10 | 1 | Der Load-Ausgang schaltet bei leerem Akku automatisch ab. Vorher per App einstellen, siehe [Laderegler einstellen](#laderegler-einstellen) |
| LiFePO4-Akku 12,8 V mit BMS | 1 | z. B. Offgridtec 12/18 (18 Ah, Art.-Nr. 2-01-020670). Verbrauch ca. 0,8 Ah/Tag (ESP32-Board ~0,35 Ah + Victron-Eigenverbrauch ~0,45 Ah), reicht ohne Sonne ca. 3 Wochen |
| Step-down-Wandler 12 V → 5 V | 1 | Versorgt den ESP32 über den 5V/VIN-Pin |
| Widerstände 100 kΩ + 22 kΩ | je 1 | Spannungsteiler für die Akkumessung |
| Widerstände 10 kΩ | 4 | Pull-down an den MOSFET-Eingängen (falls nicht auf dem Modul) |
| Flachsicherung 3 A + Halter (-F1) | 1 | Am Akku-Pluspol, siehe [Sicherungen](#sicherungen) |
| Flachsicherung 2 A + Halter (-F2) | 1 | Am LOAD-Ausgang des Reglers |
| Wassertank mit **lichtdichtem Deckel** | 1 | Regentonne oder Kanister, 30–60 L |
| Netzbeutel / Filterbeutel für Pumpen | 4 | Teichpumpen-Filterbeutel oder feines Netz, siehe [Wassertank und Pumpen](#wassertank-und-pumpen) |
| Schlauch | 4 Stränge | Durchmesser passend zum Pumpenausgang (meist 8 mm), offenes Ende im Kübel, **keine** feinen Tropfer |
| Sensorkabel LiYCY 3 × 0,25 mm² (geschirmt) | 4 Stück | Je Kübel eins: Weg Gehäuse ↔ Kübel + 0,5 m, siehe [Kabel](#kabel-und-verlängerungen) |
| Gummikabel H05RN-F 2 × 0,75 mm² | nach Bedarf | Nur falls das Pumpenkabel (meist ca. 1 m) nicht bis zum Gehäuse reicht |
| Einzelader H07V-K 1 × 2,5 mm² (1 Ader), rot + schwarz | je ca. 1 m | Akku ↔ Regler, mit Ringkabelschuhen passend zur Polschraube des Akkus |
| Einzelader H07V-K 1 × 1,5 mm² (1 Ader), rot + schwarz | je ca. 1 m | LOAD des Reglers → Platine (J1) |
| Aderendhülsen-Set + Crimpzange | 1 | Für alle Kabelenden an Schraubklemmen, Quetschen statt Löten |
| Abzweigdose IP65 + WAGO 221 | nach Bedarf | Für Verlängerungsstellen, **außerhalb** des Tanks |
| Box IKEA SAMLA 22 l, transparent (Art.-Nr. 801.029.76) + Deckel (904.550.86) | 1 | 39 × 28 × 28 cm, ca. 6 €. Akku, Victron, Platine und Sicherungen passen hinein, das Display sieht man durch die Wand. Nicht wasserdicht, steht im **Gewächshaus**, siehe [Gehäuse](#gehäuse) |
| Kabelverschraubungen M12 / M16 | 9–10 | Optional, mit großen Unterlegscheiben. Größe nach Kabeldurchmesser, siehe [Gehäuse](#gehäuse) |
| Schutzlack, z. B. Kontakt Chemie „Plastik 70“ (Spray) | 1 | Gegen Kondenswasser auf der Platine, Stecker und Klemmen vorher abkleben |
| Polfett | 1 | Für Akkupole und Kabelschuhe, gegen Korrosion |
| Min/Max-Thermometer | 1 | Optional: ein paar Tage in die Box legen, um die Temperatur im Gewächshaus zu prüfen |

## Verdrahtung

```
ESP32            Anschluss
-----            ---------
GPIO 32  <----  Sensor Kübel 1  (AOUT)
GPIO 33  <----  Sensor Kübel 2  (AOUT)
GPIO 34  <----  Sensor Kübel 3  (AOUT)
GPIO 35  <----  Sensor Kübel 4  (AOUT)
GPIO 21  ---->  VCC aller 4 Sensoren (nur während der Messung an)
GND      -----  GND aller Sensoren

GPIO 25  ---->  MOSFET-Modul IN1  -> Pumpe 1
GPIO 26  ---->  MOSFET-Modul IN2  -> Pumpe 2
GPIO 27  ---->  MOSFET-Modul IN3  -> Pumpe 3
GPIO 13  ---->  MOSFET-Modul IN4  -> Pumpe 4
                (je 10 kΩ von INx nach GND)

GPIO 36 (VP) <- Mitte Spannungsteiler:  Akku+ --100k--+--22k-- GND

E-Paper:  VCC 3V3 | GND | DIN 23 | CLK 18 | CS 5 | DC 17 | RST 16 | BUSY 4 | PWR 3V3 (nur bei 9-adrigem Kabel)
```

Stromversorgung:

```
Solarmodul ──> Victron MPPT ──[-F1 3 A]──> Akku +
                    │
                    └─ LOAD+ ──[-F2 2 A]──┬──> Step-down 5 V ──> ESP32 (5V/VIN + GND)
                                          └──> MOSFET-Modul (Pumpen-Versorgung 12 V)
```

### Sicherungen

| BMK | Wo | Wert | Schützt |
|---|---|---|---|
| -F1 | Plusleitung Akku ↔ Regler, **höchstens 20 cm vom Akku-Pluspol** | 3 A (Pumpen über 1 A: 5 A) | Akkuleitung bei Kurzschluss |
| -F2 | Direkt am **LOAD+** des Reglers | 2 A (Pumpen über 1 A: 3 A) | Verteilung, Pumpen, Elektronik |
| – | Solarmodul ↔ Regler | keine | Ein 20-W-Modul liefert höchstens ≈ 1,3 A Kurzschlussstrom |

- -F2 ist immer kleiner als -F1. So brennt bei einem Fehler auf der Lastseite zuerst -F2 durch, und der Akku bleibt am Regler.
- Für die Größe gilt etwa: Pumpenstrom × 2 (wegen des Anlaufstroms). Der Strom steht auf dem Typenschild oder im Angebot der Pumpe.
- Es läuft immer nur eine Pumpe gleichzeitig, deshalb zählt nur der Strom **einer** Pumpe plus etwa 0,1 A für die Elektronik.

Mit den empfohlenen Pumpen (max. 0,4 A) passen -F1 3 A und -F2 2 A.

### Anschlussreihenfolge

1. **Akku** an den Victron (dann -F1 einsetzen). Er erkennt so die 12 V, ca. 10 s warten.
2. Laderegler in der App einstellen (nächster Abschnitt).
3. **Platine** an LOAD (dann -F2 einsetzen).
4. **Zuletzt das Solarmodul.**

Beim Abbauen genau andersherum: zuerst das Solarmodul abklemmen.

### Laderegler einstellen

Ab Werk lädt der Victron mit 14,4 V / 13,8 V, das passt nicht zum LiFePO4-Akku. Einmal per Bluetooth mit der App **VictronConnect** ändern:

| Einstellung | Wert | Warum |
|---|---|---|
| Batterievoreinstellung | **LiFePO4** | Lädt mit 14,2 V, Erhaltung 13,5 V, Temperaturkompensation aus. Die Werte mit dem Datenblatt des Akkus vergleichen |
| Lastausgang | **Benutzerdefinierter Algorithmus 1:** aus unter **12,0 V**, ein über **13,0 V** | Ab Werk steht er auf „BatteryLife“. Dann verschiebt der Regler die Abschaltgrenze selbst und kann den ESP32 zu früh ausschalten |

**Wichtig:**
- Die Masse (GND) von ESP32, Step-down, MOSFET-Modul und Akku muss verbunden sein.
- Ohne Pull-down-Widerstände an den MOSFET-Eingängen können die Pumpen beim Einschalten kurz anlaufen.
- Der ADC-Pin darf nie mehr als 3,3 V sehen. Mit 100k/22k ergibt ein voller Akku (14,6 V) etwa 2,6 V.

## Kabel und Verlängerungen

| Verbindung | Kabel | Hinweis |
|---|---|---|
| Sensoren → Platine (J6–J9) | LiYCY 3 × 0,25 mm², geschirmt | Pro Kübel ein eigenes Kabel. Den Schirm nur auf der Platinenseite mit an **G** klemmen |
| Pumpen → Platine (J2–J5) | H05RN-F 2 × 0,75 mm² | 0,4 A: auf 10 m nur ca. 0,2 V Verlust, reicht bis ca. 15 m |
| Akku ↔ Victron (mit -F1) | 2 Einzeladern 1 × 2,5 mm² (rot +, schwarz −) | So kurz wie möglich |
| Victron LOAD → Platine J1 (mit -F2) | 2 Einzeladern 1 × 1,5 mm² (rot +, schwarz −) | In eine Schraubklemme der Platine passt eine Ader bis 2,5 mm² |
| Solarmodul → Victron | Solarkabel 2 × 2,5 mm² (2 Adern) oder 2 Einzeladern 1 × 4 mm² (rot +, schwarz −) | Bei MC4-Steckern sind es immer Einzeladern |
| Display | **nicht verlängern** | Mitgeliefertes Kabel (ca. 20 cm). Über 30–50 cm wird die Datenleitung unzuverlässig, Display direkt neben der Platine an die Boxwand |

- **Länge:** den echten Kabelweg messen (am Boden, an der Wand), nicht die Luftlinie, plus ca. 0,5 m Reserve.
- **Verbinden ohne Löten:** Aderendhülsen an alle Enden, Verlängerungen mit WAGO 221 in einer Abzweigdose IP65.
  Die Verbindung zur Pumpe liegt außerhalb des Tanks, über dem Rand, **nie im Wasser**.
- Sensor- und Pumpenkabel nicht im selben Mantel führen, sonst stört das Pumpen die Messung.
- PVC-Kabel (LiYCY) werden in der Sonne mit den Jahren spröde: draußen in ein Kabelschutzrohr oder in den Schatten.
- Die Sensoren erst **mit** der fertigen Verlängerung kalibrieren (siehe [Sensoren kalibrieren](#sensoren-kalibrieren-einmalig)).

## Gehäuse

Das System läuft nur **von April bis September**. Dafür reicht eine durchsichtige Kunststoffbox: IKEA SAMLA 22 l mit Deckel (39 × 28 × 28 cm).
Für die Platine selbst gibt es zusätzlich ein Gehäuse zum 3D-Drucken: eine einfache Box mit geschlossenem Deckel, der einrastet (STEP und STL). Die Kabel kommen durch flache Schlitze heraus, das Display sitzt daneben: [hardware/gehaeuse_varianten/e_einfach](hardware/gehaeuse_varianten/e_einfach/README.md).
Die Box steht **im Gewächshaus**, dort ist sie vor Regen geschützt. Dafür gibt es Kondenswasser und Hitze, siehe [Im Gewächshaus](#im-gewächshaus).

```
          Deckel oben
   ┌──────────────────────────────┐
   │ [Platine + Display]          │  Platine innen an die Seitenwand,
   │  Display schaut nach außen   │  Display direkt dahinter (Kabel nur ca. 20 cm)
   │                              │
   │ [Victron]       ┌──────────┐ │  Victron an die andere Wand
   │  F1  F2         │  Akku    │ │  Akku stehend auf dem Boden, 181 × 77 × 170 mm
   │                 │  18 Ah   │ │
   └──o──o──o──o─────┴──────────┴─┘
      Kabellöcher unten in der Seitenwand, 1 Loch im Boden zum Ablaufen
```

- **Regen:** Die Box ist nicht dicht. Im Gewächshaus ist das kein Problem. Steht sie doch einmal draußen, muss sie **unter ein Dach**.
  Auf zwei Ziegelsteine stellen, damit sie nicht im Wasser steht.
- **Kabel** durch gebohrte Löcher **unten** in der Seitenwand führen (Stufenbohrer), dann läuft kein Wasser an den Kabeln hinein.
  Mit Kabelverschraubungen wird es sauberer (9 Stück, mit MC4-Einzeladern 10). An einer glatten Stelle ohne Rippen bohren und
  innen und außen eine große Unterlegscheibe unterlegen, die Wand ist dünn. Der Kabeldurchmesser muss in den Klemmbereich passen:

  | Kabel | Durchmesser ca. | Verschraubung |
  |---|---|---|
  | Sensorkabel LiYCY 3 × 0,25 mm² | 5–6 mm | M12 oder M16 |
  | Pumpenkabel H05RN-F 2 × 0,75 mm² | 6–8 mm | M16 |
  | Solarkabel 2 × 2,5 mm² (2 Adern in einem Mantel) | 8–10 mm | M16 oder M20 |
  | Solarkabel 2 Einzeladern 1 × 4 mm² (MC4) | je 5–6 mm | 2 × M12 |
- **Schatten:** In der Sonne wird es in der Box schnell über 45 °C, das schadet dem Akku. Polypropylen wird in der Sonne außerdem spröde.
- Victron und Platine mit kurzen Schrauben oder doppelseitigem Montageband an die Wand, den Akku mit einem Klettband sichern.

### Im Gewächshaus

**Kondenswasser:** Nachts kühlt es ab, morgens ist die Luft feucht, und kalte Teile beschlagen. Der schlafende ESP32 wärmt sich nicht selbst.

- Den Deckel **nicht abdichten**. Feuchte Luft muss auch wieder hinaus können. Kabelverschraubungen sind in Ordnung.
- Ein Ablaufloch (ca. 5 mm) im Boden lassen.
- Die Platine **senkrecht** an die Wand, damit Tropfen ablaufen.
- **Schutzlack** auf die Platine sprühen (z. B. Kontakt Chemie „Plastik 70“). Vorher Schraubklemmen, ESP32-Buchsenleisten und Display-Stecker mit Klebeband abdecken.
- **Polfett** auf die Akkupole und die Kabelschuhe, gegen Korrosion.
- Nicht neben den Gießschlauch oder dahin, wo gesprüht wird.
- Silicagel hilft in einer Box mit losem Deckel kaum, es ist nach wenigen Tagen voll.

**Hitze:** Im Sommer wird es im Gewächshaus schnell 45–50 °C warm.

| Teil | verträgt bis ca. |
|---|---|
| LiFePO4-Akku, Laden | 45 °C, darüber schaltet das BMS ab oder er altert schnell |
| E-Paper-Display | 50 °C |
| ESP32, Victron | 60 °C und mehr, unkritisch |

- Die Box **unter einen Tisch** stellen, im Schatten und auf Ziegelsteinen. Unten ist es am kühlsten, oben unter dem Dach am heißesten.
- Ein weißes Tuch oder Alufolie über die Box legen. Die Seite mit dem Display bleibt frei.
- Für ein paar Tage ein **Min/Max-Thermometer** in die Box legen. Wird es regelmäßig über 45 °C, die Box besser **draußen an die Nordseite** unter ein Dach hängen und die Kabel ins Gewächshaus führen.
- Das **Solarmodul gehört nach draußen**. Hinter Glas oder Folie liefert es deutlich weniger, und Hitze senkt die Leistung zusätzlich.

### Winterpause (Oktober bis März)

1. Pumpen aus dem Tank nehmen, Tank leeren (Frost).
2. Zuerst das Solarmodul abklemmen, dann die **Sicherung -F1 ziehen.** Der Victron braucht sonst weiter ca. 0,45 Ah pro Tag und zieht den Akku über den Winter leer.
3. Akku ausbauen und **im Haus** lagern, am besten halb voll (ca. 13,2 V). Einmal zur Halbzeit nachmessen.
4. Im April: Akku einbauen, -F1 einsetzen, danach das Solarmodul anklemmen, Pumpen zurück in die Netzbeutel, Probelauf mit EN-Taste.

## Wassertank und Pumpen

```
        Deckel (lichtdicht)
   ┌──────────────────────────┐
   │   o  <- Luftloch 1–2 mm im Schlauch, knapp über dem Wasserspiegel
   │ ~~~~~~~~~~~~~~~~~~~~~~~~ │  Wasserspiegel
   │                          │
   │   [Pumpe im Netzbeutel]  │  4 Pumpen, je ein Schlauch zu ihrem Kübel
   │   ▓▓ Ziegelstein ▓▓      │  5–10 cm über dem Boden
   │ ...Schlamm/Sand.......... │
   └──────────────────────────┘
```

- **Deckel drauf:** Ohne Licht wachsen keine Algen, und Laub und Mücken bleiben draußen.
- **Pumpen in Netzbeutel:** Jede Pumpe kommt in einen eigenen Netz- oder Filterbeutel, z. B. einen Teichpumpen-Filterbeutel.
  Der Beutel hält Blätter, Algenfäden und groben Dreck vom Ansauggitter fern.
- **Pumpen nicht auf den Boden legen:** Auf einen Ziegelstein stellen oder aufhängen. Sand und Schlamm setzen sich unten ab.
- **Saugheber verhindern:** Liegt das Schlauchende im Kübel tiefer als der Wasserspiegel im Tank, läuft der Tank nach dem Abschalten leer.
  Abhilfe: ein **1–2-mm-Loch in den Schlauch**, im Tank knapp über dem Wasserspiegel. Dann kommt Luft rein und der Fluss reißt ab.
- **Regentonne am Fallrohr:** Einen Laubfilter oder Regensammler mit Sieb davor setzen, dann kommt Laub vom Dach gar nicht erst in die Tonne.

**Pflege**
- **Netzbeutel alle 4–8 Wochen ausspülen.** Ein zugesetzter Beutel lässt kaum Wasser durch, dann läuft die Pumpe fast trocken.
- **Tank leer werden lassen vermeiden.** Bürstenlose Tauchpumpen werden vom Wasser gekühlt und geschmiert.
- **Vor dem Frost** die Pumpen herausnehmen, den Tank leeren und spülen.

**Wassermenge einstellen:** Jede Pumpe einmal 8 s in einen Messbecher laufen lassen.
Dann `PUMP_SECONDS` in `config.h` an die Kübelgröße anpassen, typisch sind 5–20 s.

## Software einrichten

1. [VS Code](https://code.visualstudio.com/) installieren, dort die Erweiterung **PlatformIO IDE** hinzufügen.
2. Diesen Ordner in VS Code öffnen (*Datei → Ordner öffnen*).
3. ESP32 per USB anschließen und unten in der blauen Leiste auf **→ (Upload)** klicken.
4. Mit dem **Stecker-Symbol (Serial Monitor)** die Ausgaben ansehen.

Alle Einstellungen stehen in [`include/config.h`](include/config.h).

### Sensoren kalibrieren (einmalig)

Die Sensoren nur bis zur Markierung in die Erde stecken. Die Elektronik oben ist nicht wasserdicht: gegen Regen abdecken,
z. B. mit einem Schrumpfschlauch oder einer kleinen Kappe, oder mit klarem Nagellack oder Silikon versiegeln.

1. In `config.h` `CALIBRATION_MODE = true` setzen und hochladen.
2. Im Serial Monitor die Rohwerte ablesen:
   - Sensor **trocken in der Luft** → Wert bei `SENSOR_DRY` eintragen
   - Sensor **bis zur Markierung in einem Glas Wasser** → Wert bei `SENSOR_WET` eintragen
3. `CALIBRATION_MODE = false` setzen und wieder hochladen.

### Akkumessung abgleichen (einmalig)

Der ESP32 misst Spannungen nur auf einige Prozent genau. Bei LiFePO4 machen schon 0,2 V viel aus, denn unter 12,8 V wird nicht gegossen.

1. Mit dem Multimeter an J1 zwischen + und − messen, zum Beispiel 13,30 V.
2. Den Wert auf dem Display oder im Serial Monitor ablesen, zum Beispiel 13,05 V.
3. In `config.h` `BATTERY_CORRECTION` = Multimeter ÷ Anzeige eintragen, hier 13,30 ÷ 13,05 = `1.019f`, und neu hochladen.

### Testen nur am USB-Kabel

Ohne Akku misst der ESP32 0 V und lässt die Pumpen deshalb aus. Zum Testen `BATTERY_MONITOR_ENABLED = false` setzen. Zum Schluss wieder auf `true` stellen.

## Gießregel

```
Kübel unter 50 %?
   ├─ nein → nichts tun, nach 60 min wieder messen
   └─ ja   → gießen (8 s) → 10 min warten → neu messen
                                            ├─ jetzt ≥ 50 % → fertig
                                            └─ immer noch < 50 % → nochmal gießen …
```

Alle Werte stehen in [`include/config.h`](include/config.h): `MOISTURE_THRESHOLD` (50 %), `PUMP_SECONDS` (8 s) und `SOAK_MINUTES` (10 min).

Ist ein Kübel nach `MAX_CYCLES_IN_A_ROW` (4) Gießvorgängen am Stück immer noch zu trocken, stimmt etwas nicht: Der Tank ist leer, der Schlauch ist ab oder der Sensor steckt nicht in der Erde. Dann wird der Kübel **gesperrt** und das Display zeigt `!`. Die Sperre endet, sobald der Kübel wieder feucht ist oder nach 24 h.

## Was das Display zeigt

```
Messung 42                     Akku 13.2V
------------------------------------------
Kuebel 1     62%  [██████|█████   ]
Kuebel 2     38%  [████  |        ]  💧 1x
Kuebel 3     55%  [██████|█       ]
Kuebel 4     21%  [██    |        ]  !  4x
```

- Der senkrechte Strich im Balken markiert die Gießschwelle.
- 💧 bedeutet, dass der Kübel in dieser Runde gegossen wurde. `1x` zählt die Gießvorgänge der letzten 24 h.
- `!` hinter dem Balken: Der Kübel ist gesperrt (siehe Gießregel).
- „Fehler“ statt Prozentwert: Der Sensor liefert unplausible Werte oder sein Kabel ist ab (ab Platine v1.1).
- `!` hinter der Akkuspannung bedeutet, dass der Akku zu schwach ist. Dann laufen keine Pumpen.

## Sicherheitsfunktionen

- Es läuft immer nur eine Pumpe, und jede nur eine feste Zeit (`PUMP_SECONDS`).
- Pro Kübel wird höchstens `MAX_CYCLES_IN_A_ROW`-mal am Stück (4) und `MAX_WATERINGS_PER_DAY`-mal am Tag (8) gegossen.
- Liefert ein Sensor einen unplausiblen Wert, wird der Kübel nicht gegossen und das Display zeigt „Fehler“.
- Bei schwachem Akku wird nicht gegossen.
- Startet der ESP32 mitten in einer Gießrunde ungeplant neu, setzt er eine Stunde aus. Passiert das zweimal hintereinander, sind alle Kübel für 24 h gesperrt (`!`), damit der Tank nicht leerläuft. Dann die Stromversorgung prüfen und die EN-Taste drücken.
  Wer selbst mitten im Gießen EN drückt oder den Strom abzieht, löst die Pause auch aus. Nochmal EN drücken, nachdem das Display neu gezeichnet ist.
- Die Pumpen-Pins werden im Deep Sleep fest auf LOW gehalten.

## Ideen für später

- Füllstand im Wassertank überwachen (Trockenlaufschutz für die Pumpen)
- Akkustand direkt vom Victron-Regler über VE.Direct auslesen
- WLAN: Uhrzeit per NTP holen, Werte an Home Assistant oder MQTT senden
