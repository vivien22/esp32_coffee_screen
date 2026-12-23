#include "modules.h"
#include <Arduino.h>
#include <SPI.h>
#include "display.h"
#include "guard.h"
#include "max31865.h"
#include "pins.h"
#include "sensors.h"

static bool running = false;

void modulesRelease() {
  static const uint8_t PINS[] = {pin::LCD_RES, pin::LCD_CS, pin::LCD_DC, pin::LCD_BLK, pin::MAX_CS, pin::SPI_SCK_, pin::SPI_MOSI_,
                                 pin::SPI_MISO_, pin::LEVEL_TRIG, pin::LEVEL_ECHO, pin::ENC_GA, pin::ENC_GB, pin::FLOW_IN,
                                 pin::FLOW_OUT, pin::AW_INT};
  for (const uint8_t p : PINS) {
    pinMode(p, INPUT);
  }
}

static void start() {
  // Both chips deselected before the first clock
  digitalWrite(pin::MAX_CS, HIGH);
  pinMode(pin::MAX_CS, OUTPUT);
  digitalWrite(pin::LCD_CS, HIGH);
  pinMode(pin::LCD_CS, OUTPUT);
  SPI.begin(pin::SPI_SCK_, pin::SPI_MISO_, pin::SPI_MOSI_, -1);
  sensorsStart();
  rtdStart();
  displayStart();
}

static void stop() {
  displayStop();
  rtdStop();
  sensorsStop();
  SPI.end();
  modulesRelease();
}

void modulesUpdate(uint32_t now) {
  const bool rail = guardRail();
  if (rail != running) {
    running = rail;
    rail ? start() : stop();
    return;
  }
  if (running) {
    rtdUpdate(now);
    sensorsUpdate(now);
  }
}
