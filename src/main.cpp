// =====================================================================
//  Bewässerungssystem – ESP32
//
//  Ablauf:
//    aufwachen -> Akku messen -> 4 Bodenfeuchtesensoren messen
//    -> trockene Kübel nacheinander gießen -> E-Paper aktualisieren
//    -> Deep Sleep: 10 min, wenn gegossen wurde (dann Nachkontrolle
//       und ggf. nochmal gießen), sonst 60 min
//
//  Das E-Paper behält sein Bild ohne Strom, der ESP32 schläft fast
//  die ganze Zeit. So reicht ein kleines Solarmodul.
// =====================================================================
#include <Arduino.h>
#include <Preferences.h>
#include <driver/gpio.h>
#include <esp_sleep.h>
#include <esp_system.h>

#include "config.h"
#include "display.h"

// Überlebt den Deep Sleep (geht nur bei Stromausfall verloren)
RTC_DATA_ATTR static uint32_t bootCount = 0;
RTC_DATA_ATTR static uint32_t minutesToday = 0;      // Minuten seit Tagesbeginn
RTC_DATA_ATTR static uint32_t lastSleepMinutes = 0;  // Länge des letzten Schlafs
RTC_DATA_ATTR static uint8_t wateringsToday[NUM_POTS] = {0};
RTC_DATA_ATTR static uint8_t cyclesInRow[NUM_POTS] = {0};  // Gießvorgänge am Stück
RTC_DATA_ATTR static bool blocked[NUM_POTS] = {false};

static void resetDay() {
  memset(wateringsToday, 0, sizeof wateringsToday);
  memset(cyclesInRow, 0, sizeof cyclesInRow);
  memset(blocked, 0, sizeof blocked);
}

// ---------------------------------------------------------------------
//  Schutz bei Absturz oder Stromausfall mitten im Gießen
//
//  Ein ungeplanter Neustart löscht die Zähler im RTC-Speicher. Ohne diesen
//  Schutz würde der ESP32 danach sofort wieder gießen, bei jedem Absturz
//  neu, bis der Tank leer ist. Deshalb steht im Flash, ob eine Gießrunde
//  begonnen und nicht beendet wurde, und wie oft das hintereinander war.
// ---------------------------------------------------------------------
static void wateringRoundBegin() {
  Preferences p;
  p.begin("giessen", false);
  p.putBool("offen", true);
  p.end();
}

// Runde ohne Neustart zu Ende. Gezählt wird erst wieder ab 0, wenn dabei
// auch gegossen wurde. Eine reine Messrunde beweist noch nichts.
static void wateringRoundEnd(bool wateredOk) {
  Preferences p;
  p.begin("giessen", false);
  p.putBool("offen", false);
  if (wateredOk) p.putUChar("abbrueche", 0);
  p.end();
}

// Nach einem Kaltstart: Wie viele Gießrunden wurden hintereinander
// abgebrochen? 0 = alles normal, die letzte Runde lief bis zum Ende.
static uint8_t interruptedRounds() {
  Preferences p;
  p.begin("giessen", false);
  uint8_t n = 0;
  if (p.getBool("offen", false)) {
    n = p.getUChar("abbrueche", 0);
    if (n < 255) n++;
    p.putUChar("abbrueche", n);  // "offen" bleibt, bis eine Runde zu Ende läuft
  }
  p.end();
  return n;
}

// ---------------------------------------------------------------------
//  Pumpen
// ---------------------------------------------------------------------
static void pumpsOff() {
  for (uint8_t i = 0; i < NUM_POTS; i++) {
    gpio_hold_dis((gpio_num_t)PUMP_PINS[i]);
    pinMode(PUMP_PINS[i], OUTPUT);
    digitalWrite(PUMP_PINS[i], LOW);
  }
}

// Hält die Pumpen-Pins auch im Deep Sleep sicher auf LOW
static void holdPumpsOffDuringSleep() {
  for (uint8_t i = 0; i < NUM_POTS; i++) {
    digitalWrite(PUMP_PINS[i], LOW);
    gpio_hold_en((gpio_num_t)PUMP_PINS[i]);
  }
  gpio_deep_sleep_hold_en();
}

static void runPump(uint8_t i) {
  Serial.printf("  Pumpe %u an fuer %u s\n", i + 1, PUMP_SECONDS[i]);
  digitalWrite(PUMP_PINS[i], HIGH);
  delay((uint32_t)PUMP_SECONDS[i] * 1000UL);
  digitalWrite(PUMP_PINS[i], LOW);
}

// ---------------------------------------------------------------------
//  Messen
// ---------------------------------------------------------------------
static int readRawAverage(uint8_t pin) {
  uint32_t sum = 0;
  for (uint8_t s = 0; s < SENSOR_SAMPLES; s++) {
    sum += analogRead(pin);
    delay(5);
  }
  return sum / SENSOR_SAMPLES;
}

static int rawToPercent(int raw, uint8_t i) {
  if (raw < SENSOR_RAW_MIN_VALID || raw > SENSOR_RAW_MAX_VALID) return -1;
  long p = (long)(SENSOR_DRY[i] - raw) * 100L / (SENSOR_DRY[i] - SENSOR_WET[i]);
  return constrain(p, 0L, 100L);
}

static void readAllSensors(int raw[], int percent[]) {
  pinMode(SENSOR_POWER_PIN, OUTPUT);
  digitalWrite(SENSOR_POWER_PIN, HIGH);
  delay(SENSOR_WARMUP_MS);
  for (uint8_t i = 0; i < NUM_POTS; i++) {
    raw[i] = readRawAverage(SENSOR_PINS[i]);
    percent[i] = rawToPercent(raw[i], i);
  }
  digitalWrite(SENSOR_POWER_PIN, LOW);
}

// Liefert -1, wenn die Akkumessung abgeschaltet ist
static float readBatteryVolts() {
  if (!BATTERY_MONITOR_ENABLED) return -1.0f;
  uint32_t mv = 0;
  for (uint8_t s = 0; s < 16; s++) {
    mv += analogReadMilliVolts(BATTERY_PIN);
    delay(2);
  }
  return (mv / 16.0f) / 1000.0f * BATTERY_DIVIDER * BATTERY_CORRECTION;
}

static bool batteryOkForPumps(float volts) {
  return !BATTERY_MONITOR_ENABLED || volts >= BATTERY_MIN_FOR_PUMPS;
}

// ---------------------------------------------------------------------
//  Kalibriermodus: gibt alle 2 s die Rohwerte aus, gießt nie
// ---------------------------------------------------------------------
[[noreturn]] static void calibrationLoop() {
  Serial.println("\n*** KALIBRIERMODUS – es wird nicht gegossen ***");
  Serial.println("Sensor in Luft = SENSOR_DRY, in Wasser = SENSOR_WET\n");
  int raw[NUM_POTS], pct[NUM_POTS];
  for (;;) {
    readAllSensors(raw, pct);
    for (uint8_t i = 0; i < NUM_POTS; i++) {
      Serial.printf("K%u: roh %4d = %3d%%   ", i + 1, raw[i], pct[i]);
    }
    Serial.printf("| Akku %.2f V\n", readBatteryVolts());
    delay(2000);
  }
}

// ---------------------------------------------------------------------
void setup() {
  pumpsOff();  // allererste Aktion: Pumpen sicher aus

  Serial.begin(115200);
  delay(50);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);  // Messbereich bis ca. 3,1 V

  if (CALIBRATION_MODE) calibrationLoop();

  // Kaltstart (Strom an / Reset) -> Zähler zurücksetzen
  bool pauseWatering = false;
  if (esp_reset_reason() != ESP_RST_DEEPSLEEP) {
    bootCount = 0;
    minutesToday = 0;
    lastSleepMinutes = 0;
    resetDay();

    const uint8_t n = interruptedRounds();
    if (n > 0) {
      Serial.printf("\nLetzte Gießrunde wurde abgebrochen (%u-mal in Folge)\n", n);
      pauseWatering = true;  // diese Runde nur messen
    }
    if (n >= MAX_INTERRUPTED_ROUNDS) {
      Serial.println("-> alle Kuebel fuer 24 h gesperrt (Stromversorgung pruefen)");
      for (uint8_t i = 0; i < NUM_POTS; i++) blocked[i] = true;
    }
  }
  bootCount++;

  // Nach 24 h Tageszähler und Sperren zurücksetzen
  minutesToday += lastSleepMinutes;
  if (minutesToday >= 24UL * 60UL) {
    minutesToday %= 24UL * 60UL;
    resetDay();
  }

  Serial.printf("\n=== Messung %lu ===\n", (unsigned long)bootCount);

  float vbat = readBatteryVolts();
  Serial.printf("Akku: %.2f V\n", vbat);

  int raw[NUM_POTS], percent[NUM_POTS];
  readAllSensors(raw, percent);

  bool watered[NUM_POTS] = {false};
  bool anyWatered = false;
  for (uint8_t i = 0; i < NUM_POTS; i++) {
    Serial.printf("Kuebel %u: roh %d -> %d%%\n", i + 1, raw[i], percent[i]);

    if (percent[i] < 0) {
      Serial.println("  Sensorfehler -> nicht gießen");
      continue;
    }
    if (pauseWatering) {
      Serial.println("  Pause nach Abbruch -> nicht gießen");
      continue;
    }
    if (percent[i] >= MOISTURE_THRESHOLD[i]) {
      cyclesInRow[i] = 0;  // feucht genug -> Serie beendet
      blocked[i] = false;
      continue;
    }
    if (blocked[i]) {
      Serial.println("  gesperrt -> nicht gießen (Tank/Schlauch/Sensor prüfen)");
      continue;
    }
    if (cyclesInRow[i] >= MAX_CYCLES_IN_A_ROW || wateringsToday[i] >= MAX_WATERINGS_PER_DAY) {
      Serial.println("  trotz Gießen zu trocken -> gesperrt");
      blocked[i] = true;
      continue;
    }
    if (!batteryOkForPumps(vbat)) {
      Serial.println("  Akku zu schwach -> nicht gießen");
      continue;
    }

    if (cyclesInRow[i] > 0) Serial.println("  nach Wartezeit immer noch zu trocken");
    if (!anyWatered) wateringRoundBegin();
    runPump(i);
    cyclesInRow[i]++;
    wateringsToday[i]++;
    watered[i] = true;
    anyWatered = true;
    delay(PUMP_PAUSE_MS);
    vbat = readBatteryVolts();  // nach jeder Pumpe neu prüfen
  }

  DisplayData d{};
  d.measurement = bootCount;
  d.batteryVolts = vbat;
  d.batteryLow = BATTERY_MONITOR_ENABLED && vbat < BATTERY_MIN_FOR_PUMPS;
  for (uint8_t i = 0; i < NUM_POTS; i++) {
    d.percent[i] = percent[i];
    d.watered[i] = watered[i];
    d.blocked[i] = blocked[i];
    d.wateringsToday[i] = wateringsToday[i];
  }
  displayShow(d);
  if (anyWatered || pauseWatering) wateringRoundEnd(anyWatered);

  // Nach dem Gießen kurz warten und nachmessen, sonst normaler Abstand
  const uint32_t sleepMinutes = anyWatered ? SOAK_MINUTES : SLEEP_MINUTES;
  lastSleepMinutes = sleepMinutes;

  holdPumpsOffDuringSleep();
  Serial.printf("Schlafe %lu min\n", (unsigned long)sleepMinutes);
  Serial.flush();
  esp_sleep_enable_timer_wakeup((uint64_t)sleepMinutes * 60ULL * 1000000ULL);
  esp_deep_sleep_start();
}

void loop() {}  // wird nie erreicht
