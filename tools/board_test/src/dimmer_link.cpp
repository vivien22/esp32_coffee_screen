#include "dimmer_link.h"
#include <stdlib.h>
#include "i2c_bus.h"
#include "pins.h"

static const uint8_t REGISTERS[DimmerLink::VALUE_COUNT] = {0x00, 0x02, 0x03, 0x10, 0x20, 0x11, 0x23};
static const uint8_t REG_LEVEL = 0x10;

// Times and tolerance validated on the module with the Nano R4 (coffee_screen, Tuning.h)
static const uint32_t STEP_MS = 3;           // the module needs 2 ms before a read
static const uint32_t SET_WAIT_MS = 150;     // between a level and its read back
static const uint8_t LEVEL_TOLERANCE = 2;    // 50 reads back 49
static const uint32_t PROBE_MS = 1000;
static const uint32_t POLL_MS = 100;

static bool reached(uint32_t now, uint32_t at) { return static_cast<int32_t>(now - at) >= 0; }

void DimmerLink::setAbsent(uint32_t probeAt) {
  phase_ = Phase::ABSENT;
  reading_ = false;
  asked_ = 0;
  nextAt_ = probeAt;
  for (int16_t &v : values_) {
    v = -1;
  }
}

void DimmerLink::startRead(Value what, uint32_t at) {
  reading_ = true;
  what_ = what;
  step_ = 0;
  nextAt_ = at;
}

DimmerLink::Result DimmerLink::writeLevel(uint8_t level, uint32_t now) {
  const uint8_t data[] = {REG_LEVEL, level};
  if (!busWrite(i2caddr::DIMMER, data, sizeof(data))) {
    return Result::BUS_ERROR;
  }
  asked_ = level;
  startRead(LEVEL, now + SET_WAIT_MS);
  return Result::OK;
}

DimmerLink::Result DimmerLink::readDone(uint8_t value, uint32_t now) {
  reading_ = false;
  nextAt_ = now + POLL_MS;
  values_[what_] = value;
  if (phase_ == Phase::WAIT_READY) {
    // No write before STATUS says ready (spec "J9 (pump dimmer)")
    if (what_ == STATUS && (value & 0x01)) {
      phase_ = Phase::ZEROING;
      return writeLevel(0, now);
    }
    startRead(STATUS, now + POLL_MS);
    return Result::OK;
  }
  if (what_ == LEVEL) {
    const bool matches = asked_ == 0 ? value == 0 : abs(static_cast<int>(value) - asked_) <= LEVEL_TOLERANCE;
    if (matches) {
      phase_ = Phase::RUN;
    } else {
      const bool wasRunning = phase_ == Phase::RUN;
      phase_ = Phase::ZEROING;   // writes 0 again until it reads back 0; said once, usable() stays false meanwhile
      const Result result = writeLevel(0, now);
      return result == Result::OK && wasRunning ? Result::WRONG_LEVEL : result;
    }
  }
  return Result::OK;
}

DimmerLink::Result DimmerLink::update(uint8_t level, uint32_t now) {
  if (phase_ == Phase::ABSENT) {
    if (reached(now, nextAt_)) {
      nextAt_ = now + PROBE_MS;
      if (busProbe(i2caddr::DIMMER)) {
        phase_ = Phase::WAIT_READY;
        startRead(STATUS, now + STEP_MS);
      }
    }
    return Result::OK;
  }
  // A new level, the return to 0 above all, does not wait for a read in progress
  if (phase_ == Phase::RUN && level != asked_) {
    return writeLevel(level, now);
  }
  if (!reached(now, nextAt_)) {
    return Result::OK;
  }
  if (!reading_) {
    startRead(static_cast<Value>((what_ + 1) % VALUE_COUNT), now);
  }
  if (step_ % 2 == 0) {
    if (!busWrite(i2caddr::DIMMER, &REGISTERS[what_], 1)) {
      return Result::BUS_ERROR;
    }
  } else {
    uint8_t value;
    if (!busReadByte(i2caddr::DIMMER, value)) {
      return Result::BUS_ERROR;
    }
    if (step_ == 3) {
      return readDone(value, now);
    }
  }
  step_++;
  nextAt_ = now + STEP_MS;
  return Result::OK;
}
