#include "display.h"

#include <GxEPD2_BW.h>
#include <Fonts/FreeSans9pt7b.h>
#include <Fonts/FreeSansBold9pt7b.h>

// ---------------------------------------------------------------------
//  Display-Typ: Waveshare 2.9" V2 (296 x 128, schwarz/weiß).
//  Anderes Modell? Passende Klasse aus der GxEPD2-Liste eintragen, z. B.
//    GxEPD2_290_BS       (2.9", DEPG0290BS)
//    GxEPD2_420_GDEY042T81 (4.2")
//  Das Layout unten ist für 296 x 128 gemacht.
// ---------------------------------------------------------------------
using EpdDriver = GxEPD2_290_T94_V2;
static GxEPD2_BW<EpdDriver, EpdDriver::HEIGHT> display(
    EpdDriver(EPD_CS, EPD_DC, EPD_RST, EPD_BUSY));

static void printRightAligned(const char* text, int16_t rightX, int16_t baselineY) {
  int16_t x1, y1;
  uint16_t w, h;
  display.getTextBounds(text, 0, baselineY, &x1, &y1, &w, &h);
  display.setCursor(rightX - w - x1, baselineY);
  display.print(text);
}

// Kleiner Wassertropfen als "wurde gegossen"-Symbol
static void drawDrop(int16_t cx, int16_t bottomY) {
  const int16_t r = 5;
  const int16_t cy = bottomY - r;
  display.fillCircle(cx, cy, r, GxEPD_BLACK);
  display.fillTriangle(cx - r, cy - 1, cx + r, cy - 1, cx, cy - 2 * r - 3, GxEPD_BLACK);
}

void displayShow(const DisplayData& d) {
  display.init(115200, true, 2, false);
  display.setRotation(1);  // quer
  display.setFullWindow();
  display.setTextColor(GxEPD_BLACK);

  const int16_t W = display.width();
  char buf[32];

  display.firstPage();
  do {
    display.fillScreen(GxEPD_WHITE);

    // --- Kopfzeile ---------------------------------------------------
    display.setFont(&FreeSansBold9pt7b);
    snprintf(buf, sizeof buf, "Messung %lu", (unsigned long)d.measurement);
    display.setCursor(4, 16);
    display.print(buf);

    if (d.batteryVolts < 0) {
      snprintf(buf, sizeof buf, "Akku --");
    } else {
      snprintf(buf, sizeof buf, d.batteryLow ? "Akku %.1fV !" : "Akku %.1fV", d.batteryVolts);
    }
    printRightAligned(buf, W - 4, 16);
    display.drawFastHLine(0, 22, W, GxEPD_BLACK);

    // --- Eine Zeile pro Kübel ---------------------------------------
    const int16_t barX = 140, barW = 100, barH = 12;
    for (uint8_t i = 0; i < NUM_POTS; i++) {
      const int16_t y = 42 + i * 24;  // Grundlinie

      display.setFont(&FreeSans9pt7b);
      display.setCursor(4, y);
      display.print(POT_NAMES[i]);

      display.setFont(&FreeSansBold9pt7b);
      if (d.percent[i] < 0) {
        printRightAligned("Fehler", barX - 8, y);
      } else {
        snprintf(buf, sizeof buf, "%d%%", d.percent[i]);
        printRightAligned(buf, barX - 8, y);
      }

      // Balken mit Markierung der Gießschwelle
      const int16_t top = y - barH + 1;
      display.drawRect(barX, top, barW, barH, GxEPD_BLACK);
      if (d.percent[i] > 0) {
        display.fillRect(barX + 2, top + 2, (barW - 4) * d.percent[i] / 100, barH - 4, GxEPD_BLACK);
      }
      const int16_t tx = barX + barW * MOISTURE_THRESHOLD[i] / 100;
      display.drawFastVLine(tx, top - 3, barH + 6, GxEPD_BLACK);

      // gesperrt: "!" / gerade gegossen: Tropfen / heute gegossen: Anzahl
      if (d.blocked[i]) {
        display.setFont(&FreeSansBold9pt7b);
        display.setCursor(barX + barW + 8, y);
        display.print("!");
      } else if (d.watered[i]) {
        drawDrop(barX + barW + 12, y);
      }
      if (d.wateringsToday[i] > 0) {
        display.setFont(&FreeSans9pt7b);
        snprintf(buf, sizeof buf, "%ux", d.wateringsToday[i]);
        printRightAligned(buf, W - 4, y);
      }
    }
  } while (display.nextPage());

  display.hibernate();
}
