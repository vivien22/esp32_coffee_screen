// The I2C task: the only user of the bus. It watches 3V3P, applies the spare outputs and the dimmer level the guard allows, reads the
// AW9523, the ADS1115 and the DimmerLink. An error of the AW9523 or of the dimmer switches everything off and disarms.
#pragma once

#include <stdint.h>
#include "dimmer_link.h"

struct I2cView {
  bool busStuck;
  uint32_t errors;            // failed transactions with a module that was there
  bool awPresent;
  uint16_t awLevels;
  uint32_t awChanges[16];
  bool intLow;
  uint32_t intCount;          // falling edges of INT
  bool adsPresent, adsReady;
  int16_t adsRaw[4];
  float adsVolts[4];
  bool dimmerPresent, dimmerUsable;
  uint8_t dimmerAsked;
  int16_t dimmerValues[DimmerLink::VALUE_COUNT];
  bool scanning;
  uint32_t scans;             // finished
  uint8_t found[16];          // addresses of the last scan, one bit each
};

void i2cTaskStart();
I2cView i2cView();
void i2cRequestScan();
void i2cClearChanges();       // the change counters of the inputs and of INT
