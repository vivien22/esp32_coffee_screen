#include "max31865.h"
#include <Arduino.h>
#include <SPI.h>
#include <math.h>
#include "board_config.h"
#include "event_log.h"
#include "guard.h"
#include "pins.h"

static const uint8_t REG_CONFIG = 0x00, REG_RTD = 0x01, REG_HIGH = 0x03, REG_LOW = 0x05, REG_FAULT = 0x07;
static const uint8_t WRITE = 0x80;
static const uint8_t BIAS = 0x80, ONE_SHOT = 0x20, THREE_WIRE = 0x10, FAULT_TEST = 0x04, FAULT_CLEAR = 0x02, FILTER_50HZ = 0x01;
static const uint8_t BASE = BIAS | FILTER_50HZ | (cfg::RTD_THREE_WIRE ? THREE_WIRE : 0);

static const uint32_t BIAS_MS = 10, TEST_MS = 5, CONVERSION_MS = 70, PAUSE_MS = 80, ABSENT_MS = 1000;

enum Step : uint8_t { SETUP, TEST, CONVERT, READ };
static bool started = false;
static Step step = SETUP;
static uint32_t nextAt = 0;
static uint8_t testFaults = 0;
static RtdView view = {};

// Mode 1, the display is in mode 0: each access is a transaction of its own (spec "J1")
static void transfer(uint8_t reg, uint8_t *data, uint8_t size) {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE1));
  digitalWrite(pin::MAX_CS, LOW);
  SPI.transfer(reg);
  for (uint8_t i = 0; i < size; i++) {
    data[i] = SPI.transfer(data[i]);
  }
  digitalWrite(pin::MAX_CS, HIGH);
  SPI.endTransaction();
}
static void write8(uint8_t reg, uint8_t value) { transfer(reg | WRITE, &value, 1); }
static uint8_t read8(uint8_t reg) { uint8_t v = 0; transfer(reg, &v, 1); return v; }
static uint16_t read16(uint8_t reg) { uint8_t d[2] = {0, 0}; transfer(reg, d, 2); return static_cast<uint16_t>((d[0] << 8) | d[1]); }
static void write16(uint8_t reg, uint16_t value) {
  uint8_t d[2] = {static_cast<uint8_t>(value >> 8), static_cast<uint8_t>(value)};
  transfer(reg | WRITE, d, 2);
}

static uint16_t threshold(float ohms) { return static_cast<uint16_t>(static_cast<uint16_t>(ohms / cfg::RTD_RREF * 32768.0f) << 1); }

// Callendar-Van Dusen, solved for T: exact over 0 C, about 0.5 C off at -50 C
static float celsius(float ohms) {
  const float a = 3.9083e-3f, b = -5.775e-7f;
  return (-a + sqrtf(a * a - 4.0f * b * (1.0f - ohms / cfg::RTD_R0))) / (2.0f * b);
}

static void tellGuard() {
  guardSetBoilerTemp(!view.present || !view.valid ? BoilerTemp::UNKNOWN
                     : view.celsius >= cfg::BOILER_MAX_C ? BoilerTemp::HOT : BoilerTemp::OK);
}

void rtdStart() {
  started = true;
  step = SETUP;
  nextAt = millis();
}

void rtdStop() {
  started = false;
  view = {};
  tellGuard();
}

const RtdView &rtdView() { return view; }

void rtdUpdate(uint32_t now) {
  if (!started || static_cast<int32_t>(now - nextAt) < 0) {
    return;
  }
  switch (step) {
    case SETUP: {
      const uint16_t high = threshold(cfg::RTD_FAULT_HIGH_OHM), low = threshold(cfg::RTD_FAULT_LOW_OHM);
      write16(REG_HIGH, high);
      write16(REG_LOW, low);
      const bool present = read16(REG_HIGH) == high && read16(REG_LOW) == low;
      if (present != view.present) {
        view = {};
        view.present = present;
        logf(present ? "MAX31865 found" : "FAULT: the MAX31865 does not answer any more");
        tellGuard();
      }
      if (!present) {
        nextAt = now + ABSENT_MS;
        return;
      }
      write8(REG_CONFIG, BASE | FAULT_CLEAR);
      step = TEST;
      nextAt = now + BIAS_MS;
      return;
    }
    case TEST:   // checks the voltages of the inputs: open or shorted probe
      write8(REG_CONFIG, BASE | FAULT_TEST);
      step = CONVERT;
      nextAt = now + TEST_MS;
      return;
    case CONVERT:
      testFaults = read8(REG_FAULT);
      write8(REG_CONFIG, BASE | ONE_SHOT);
      step = READ;
      nextAt = now + CONVERSION_MS;
      return;
    case READ: {
      const uint8_t before = view.faults;
      const uint16_t rtd = read16(REG_RTD);
      view.raw = rtd >> 1;
      view.faults = testFaults | ((rtd & 1) ? read8(REG_FAULT) : 0);
      view.ohms = view.raw / 32768.0f * cfg::RTD_RREF;
      view.celsius = celsius(view.ohms);
      view.valid = view.faults == 0 && view.ohms > cfg::RTD_FAULT_LOW_OHM && view.ohms < cfg::RTD_FAULT_HIGH_OHM;
      view.readings++;
      if (view.faults != before) {
        logf(view.faults ? "FAULT: PT100, fault bits 0x%02X" : "PT100: faults gone (0x%02X)", view.faults);
      }
      tellGuard();
      step = SETUP;
      nextAt = now + PAUSE_MS;
      return;
    }
  }
}
