#pragma once
#include "config.h"

struct DisplayData {
  uint32_t measurement;            // laufende Nummer der Messung
  float    batteryVolts;           // < 0 = keine Akkumessung
  bool     batteryLow;
  int      percent[NUM_POTS];      // -1 = Sensorfehler
  bool     watered[NUM_POTS];      // in dieser Runde gegossen
  bool     blocked[NUM_POTS];      // gesperrt (zu oft ohne Erfolg gegossen)
  uint8_t  wateringsToday[NUM_POTS];
};

// Zeichnet alles neu und schickt das Display danach schlafen.
void displayShow(const DisplayData& d);
