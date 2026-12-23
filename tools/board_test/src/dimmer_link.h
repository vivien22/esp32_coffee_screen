// DimmerLink (J9), in I2C mode at 0x50. One bus transaction at most per update().
// A register is read TWICE: a read of this module answers the register asked the time before (spec "J9 (pump dimmer)").
#pragma once

#include <stdint.h>

class DimmerLink {
  public:
    enum class Result : uint8_t { OK, BUS_ERROR, WRONG_LEVEL };
    // Registers of the display, in the order they are polled
    enum Value : uint8_t { STATUS, ERROR_CODE, VERSION, LEVEL, FREQUENCY, CURVE, CALIBRATION, VALUE_COUNT };

    // level: what the guard allows now, 0 most of the time. An absent module is looked for once a second.
    Result update(uint8_t level, uint32_t now);
    void setAbsent(uint32_t probeAt);

    bool present() const { return phase_ != Phase::ABSENT; }
    bool usable() const { return phase_ == Phase::RUN; }        // ready, and its level was confirmed at 0
    int16_t value(uint8_t which) const { return values_[which]; }   // -1: not read yet
    uint8_t asked() const { return asked_; }

  private:
    enum class Phase : uint8_t { ABSENT, WAIT_READY, ZEROING, RUN };
    void startRead(Value what, uint32_t at);
    Result writeLevel(uint8_t level, uint32_t now);
    Result readDone(uint8_t value, uint32_t now);

    Phase phase_ = Phase::ABSENT;
    uint32_t nextAt_ = 0;
    uint8_t asked_ = 0;
    bool reading_ = false;
    Value what_ = STATUS;
    uint8_t step_ = 0;
    int16_t values_[VALUE_COUNT] = {-1, -1, -1, -1, -1, -1, -1};
};
