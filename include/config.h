#pragma once
#include <Arduino.h>

// =====================================================================
//  Alle Einstellungen an einer Stelle. Nach dem Ändern neu hochladen.
// =====================================================================

constexpr uint8_t NUM_POTS = 4;

// Namen auf dem Display (keine Umlaute – die Display-Schrift kann sie nicht)
const char* const POT_NAMES[NUM_POTS] = {"Kuebel 1", "Kuebel 2", "Kuebel 3", "Kuebel 4"};

// ---------------------------------------------------------------------
//  Pins
// ---------------------------------------------------------------------
// Bodenfeuchtesensoren: nur ADC1-Pins (ADC2 geht nicht zusammen mit WLAN)
constexpr uint8_t SENSOR_PINS[NUM_POTS] = {32, 33, 34, 35};

// Versorgung der Sensoren (nur während der Messung an -> spart Strom)
constexpr uint8_t SENSOR_POWER_PIN = 21;

// Eingänge des 4-fach-MOSFET-Moduls (HIGH = Pumpe läuft)
constexpr uint8_t PUMP_PINS[NUM_POTS] = {25, 26, 27, 13};

// Akkuspannung über Spannungsteiler 100k / 22k
constexpr uint8_t BATTERY_PIN = 36;  // "VP"

// E-Paper (SPI: SCK = 18, MOSI/DIN = 23)
constexpr uint8_t EPD_CS   = 5;
constexpr uint8_t EPD_DC   = 17;
constexpr uint8_t EPD_RST  = 16;
constexpr uint8_t EPD_BUSY = 4;

// ---------------------------------------------------------------------
//  Kalibrierung der Sensoren (Rohwerte 0..4095)
//  -> CALIBRATION_MODE = true setzen, Sensor in Luft (trocken) und in
//     ein Glas Wasser (nass) halten und die Werte hier eintragen.
// ---------------------------------------------------------------------
constexpr bool CALIBRATION_MODE = false;

constexpr int SENSOR_DRY[NUM_POTS] = {2900, 2900, 2900, 2900};  // in Luft
constexpr int SENSOR_WET[NUM_POTS] = {1300, 1300, 1300, 1300};  // in Wasser

// Rohwerte außerhalb dieses Bereichs gelten als Sensorfehler -> nicht gießen
constexpr int SENSOR_RAW_MIN_VALID = 200;
constexpr int SENSOR_RAW_MAX_VALID = 4000;

constexpr uint16_t SENSOR_WARMUP_MS = 500;
constexpr uint8_t  SENSOR_SAMPLES   = 16;

// ---------------------------------------------------------------------
//  Gießen
// ---------------------------------------------------------------------
// Ablauf: Kübel unter MOISTURE_THRESHOLD -> gießen -> SOAK_MINUTES warten
// -> neu messen -> immer noch darunter? -> nochmal gießen, sonst fertig.

// Unter diesem Feuchtewert (%) wird gegossen
constexpr uint8_t MOISTURE_THRESHOLD[NUM_POTS] = {50, 50, 50, 50};

// So lange läuft die Pumpe pro Gießvorgang (Sekunden)
constexpr uint16_t PUMP_SECONDS[NUM_POTS] = {8, 8, 8, 8};

// Wartezeit nach dem Gießen, bis das Wasser eingezogen ist (Minuten)
constexpr uint32_t SOAK_MINUTES = 10;

// Sicherheitsgrenzen: Ist ein Kübel nach so vielen Gießvorgängen am Stück
// immer noch zu trocken, stimmt etwas nicht (Tank leer, Schlauch ab,
// Sensor nicht in der Erde). Dann wird er gesperrt, bis er wieder feucht
// ist oder ein neuer Tag beginnt. Das Display zeigt dann "!".
constexpr uint8_t MAX_CYCLES_IN_A_ROW   = 4;
constexpr uint8_t MAX_WATERINGS_PER_DAY = 8;

// Startet der ESP32 mitten im Gießen ungeplant neu (Absturz, Spannung weg),
// setzt er eine Stunde aus. Passiert das so oft hintereinander, sperrt er
// alle Kübel für 24 h. EN-Taste drücken hebt die Sperre auf.
constexpr uint8_t MAX_INTERRUPTED_ROUNDS = 2;

// Pause zwischen zwei Pumpen (immer nur eine Pumpe gleichzeitig)
constexpr uint16_t PUMP_PAUSE_MS = 2000;

// ---------------------------------------------------------------------
//  Zeitplan
// ---------------------------------------------------------------------
constexpr uint32_t SLEEP_MINUTES = 60;  // normaler Messabstand (ohne Gießen)

// ---------------------------------------------------------------------
//  Akku (12 V LiFePO4 angenommen)
// ---------------------------------------------------------------------
// false = keine Akkumessung (z. B. zum Testen nur am USB-Kabel)
constexpr bool  BATTERY_MONITOR_ENABLED = true;
constexpr float BATTERY_DIVIDER = (100.0f + 22.0f) / 22.0f;
constexpr float BATTERY_CORRECTION = 1.00f;  // Feinabgleich mit Multimeter
// Darunter laufen keine Pumpen mehr (LiFePO4 12,8 V ≈ 15–20 %)
constexpr float BATTERY_MIN_FOR_PUMPS = 12.8f;
