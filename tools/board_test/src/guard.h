// Guard: the lock around SafetyCore, and the task that applies it to the three SSR pins every 2 ms. This task has the highest
// priority of the program and never waits for anything: neither the web server, nor the display, nor the I2C bus can delay an SSR
// that must go off. Nothing else writes these three pins.
#pragma once

#include <stdint.h>
#include "safety_core.h"

void guardPinsOff();   // the very first thing of setup()
void guardStart();     // the task, under the task watchdog

// From any task
Refusal guardArm(uint32_t &token);
void guardHeartbeat(uint32_t token);
Refusal guardRequest(uint8_t output, uint32_t token, uint32_t holdMs, uint8_t level, bool allowNoTemperature);
void guardAllOff(OffReason reason);
void guardSetRail(bool present);
void guardSetDevice(uint8_t output, bool present);
void guardSetBoilerTemp(BoilerTemp state);
void guardBusAlive();
void guardLoopAlive();

struct GuardView {
  bool armed;
  uint32_t armLeftMs;
  bool rail;
  bool on[OUT_COUNT];
  uint32_t remainingMs[OUT_COUNT];
  uint8_t dimmerLevel;
};
GuardView guardView();
bool guardRail();
bool guardSsrPad(uint8_t output);   // the level read back on the pin of an SSR
void guardLogEvents();              // the events of SafetyCore to the text log, from the loop
