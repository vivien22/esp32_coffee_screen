// ADS1115 (U5): the four inputs in turn, single-ended, +/- 4.096 V, 128 samples per second (spec "Firmware notes", Pressure).
#pragma once

#include <stdint.h>

class Ads1115 {
  public:
    bool begin();                // false: no answer
    bool update(uint32_t now);   // two transactions at most; false: bus error, or a conversion that never ends
    void setAbsent() { present_ = false; }

    bool present() const { return present_; }
    bool ready() const { return present_ && cycles_ > 0; }   // every channel was read once
    int16_t raw(uint8_t channel) const { return raw_[channel & 3]; }
    float volts(uint8_t channel) const { return average_[channel & 3] * VOLTS_PER_COUNT; }   // averaged, at the pin

  private:
    static constexpr float VOLTS_PER_COUNT = 4.096f / 32768.0f;
    bool start();
    bool present_ = false;
    bool converting_ = false;
    uint8_t channel_ = 0;
    uint32_t startedAt_ = 0;
    uint32_t cycles_ = 0;
    int16_t raw_[4] = {};
    float average_[4] = {};
};

// The pressure and the rail, with the plausibility rules of the spec
struct Pressure {
  enum class State : uint8_t { OK, NO_ADC, BAD_RAIL, SENSOR_FAULT } state;
  float ratio;   // signal / rail
  float bar;     // means something only if state is OK
};
Pressure pressureFrom(bool adcReady, float voltsA0, float voltsA1);
const char *pressureText(Pressure::State state);
