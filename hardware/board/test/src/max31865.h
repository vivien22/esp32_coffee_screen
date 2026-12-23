// MAX31865 (U2) and its PT100: a non-blocking cycle of fault detection, then one conversion, about 6 times a second.
#pragma once

#include <stdint.h>

struct RtdView {
  bool present;        // the threshold registers read back what was written
  bool valid;          // a reading without fault, in range
  uint16_t raw;        // 15 bits
  float ohms;
  float celsius;
  uint8_t faults;      // fault status register (0x07)
  uint32_t readings;
};

void rtdStart();                 // 3V3P is there, SPI is started
void rtdStop();                  // 3V3P is gone
void rtdUpdate(uint32_t now);    // from the loop (shares the SPI bus with the display); gives its state to the guard
const RtdView &rtdView();
