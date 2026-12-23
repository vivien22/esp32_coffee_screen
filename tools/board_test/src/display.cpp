#include "display.h"
#include <Adafruit_GC9A01A.h>
#include <Adafruit_GFX.h>
#include <Arduino.h>
#include <SPI.h>
#include "pins.h"

static const uint32_t SPI_HZ = 20000000;   // spec "J1": 20 to 27 MHz to start with, 20 cm of ribbon
static const uint8_t PWM_CHANNEL = 0;
static const uint32_t PWM_HZ = 5000;       // spec "Firmware notes", Start-up 5: a few kHz, to try

static Adafruit_GC9A01A tft(&SPI, pin::LCD_DC, pin::LCD_CS, pin::LCD_RES);
static bool started = false;
static uint8_t backlight = 80;
static char line1[32] = "starting";
static char line2[48] = "";

static void centred(const char *text, int16_t y, uint8_t size, uint16_t colour) {
  tft.setTextSize(size);
  tft.setTextColor(colour);
  tft.setCursor(static_cast<int16_t>(120 - strlen(text) * 3 * size), y);
  tft.print(text);
}

static void drawInfo() {
  tft.fillScreen(GC9A01A_BLACK);
  centred("BOARD TEST", 60, 2, GC9A01A_YELLOW);
  centred(line1, 100, strlen(line1) > 17 ? 1 : 2, GC9A01A_WHITE);
  centred(line2, 135, 1, GC9A01A_WHITE);
}
static void drawBars() {
  static const uint16_t COLOURS[8] = {GC9A01A_WHITE, GC9A01A_YELLOW, GC9A01A_CYAN, GC9A01A_GREEN,
                                      GC9A01A_MAGENTA, GC9A01A_RED, GC9A01A_BLUE, GC9A01A_BLACK};
  for (uint8_t i = 0; i < 8; i++) {
    tft.fillRect(i * 30, 0, 30, 240, COLOURS[i]);
  }
}
static void drawText() {
  tft.fillScreen(GC9A01A_BLACK);
  centred("TOP", 20, 2, GC9A01A_RED);
  centred("0123456789", 70, 2, GC9A01A_WHITE);
  centred("93.5", 105, 4, GC9A01A_GREEN);
  centred("The quick brown fox jumps", 150, 1, GC9A01A_WHITE);
  centred("BOTTOM", 200, 2, GC9A01A_CYAN);
}
static void drawGrid() {
  tft.fillScreen(GC9A01A_BLACK);
  for (int16_t i = 0; i < 240; i += 20) {
    tft.drawFastHLine(0, i, 240, GC9A01A_WHITE);
    tft.drawFastVLine(i, 0, 240, GC9A01A_WHITE);
  }
  tft.drawCircle(120, 120, 119, GC9A01A_RED);
}
static void fillRed() { tft.fillScreen(GC9A01A_RED); }
static void fillGreen() { tft.fillScreen(GC9A01A_GREEN); }
static void fillBlue() { tft.fillScreen(GC9A01A_BLUE); }
static void fillWhite() { tft.fillScreen(GC9A01A_WHITE); }
static void fillBlack() { tft.fillScreen(GC9A01A_BLACK); }

static const struct {
  const char *name;
  void (*draw)();
} PATTERNS[] = {{"info", drawInfo}, {"red", fillRed}, {"green", fillGreen}, {"blue", fillBlue}, {"white", fillWhite},
                {"black", fillBlack}, {"bars", drawBars}, {"text", drawText}, {"grid", drawGrid}};
static uint8_t current = 0;

bool displayPattern(const char *name) {
  if (!started) {
    return false;
  }
  for (uint8_t i = 0; i < sizeof(PATTERNS) / sizeof(PATTERNS[0]); i++) {
    if (strcmp(name, PATTERNS[i].name) == 0) {
      current = i;
      PATTERNS[i].draw();
      return true;
    }
  }
  return false;
}

const char *displayPatternName() { return PATTERNS[current].name; }
bool displayStarted() { return started; }

void displayBacklight(uint8_t percent) {
  backlight = percent > 100 ? 100 : percent;
  if (started) {
    ledcWrite(PWM_CHANNEL, backlight * 255u / 100u);
  }
}
uint8_t displayBacklightPercent() { return backlight; }

void displayAddress(const char *first, const char *second) {
  snprintf(line1, sizeof(line1), "%s", first);
  snprintf(line2, sizeof(line2), "%s", second);
  if (started && current == 0) {
    drawInfo();
  }
}

void displayStart() {
  tft.begin(SPI_HZ);
  started = true;
  current = 0;
  drawInfo();
  ledcSetup(PWM_CHANNEL, PWM_HZ, 8);
  ledcAttachPin(pin::LCD_BLK, PWM_CHANNEL);
  displayBacklight(backlight);
}

void displayStop() {
  if (started) {
    ledcDetachPin(pin::LCD_BLK);
  }
  started = false;
}
