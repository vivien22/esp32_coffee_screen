#include "ads1115.h"
#include "board_config.h"
#include "i2c_bus.h"
#include "pins.h"

static const uint8_t REG_CONVERSION = 0x00;
static const uint8_t REG_CONFIG = 0x01;
static const uint32_t CONVERSION_MS = 10;   // 7.8 ms at 128 SPS, + 10 % (clock tolerance), + the wake-up: not asked before
static const uint32_t GIVE_UP_MS = 100;     // the module of 2027-01-02 takes 31 ms (four times the data sheet): the chip says when it is done
static const uint8_t DONE = 0x80;           // OS, in the first byte of the configuration: no conversion under way

// OS = start, MUX = AINx against GND, PGA = +/- 4.096 V, single shot, 128 SPS, comparator off
bool Ads1115::start() {
  const uint16_t config = static_cast<uint16_t>(0x8000 | ((4 + channel_) << 12) | (1 << 9) | (1 << 8) | (4 << 5) | 3);
  const uint8_t data[] = {REG_CONFIG, static_cast<uint8_t>(config >> 8), static_cast<uint8_t>(config)};
  return busWrite(i2caddr::ADS1115, data, sizeof(data));
}

bool Ads1115::begin() {
  present_ = busProbe(i2caddr::ADS1115);
  converting_ = false;
  channel_ = 0;
  cycles_ = 0;
  return present_;
}

bool Ads1115::update(uint32_t now) {
  if (!converting_) {
    startedAt_ = now;
    converting_ = true;
    return start();
  }
  if (now - startedAt_ < CONVERSION_MS) {
    return true;
  }
  uint8_t data[2];
  if (!busReadRegister(i2caddr::ADS1115, REG_CONFIG, data, 2)) {
    return false;
  }
  if (!(data[0] & DONE)) {
    return now - startedAt_ < GIVE_UP_MS;
  }
  if (!busReadRegister(i2caddr::ADS1115, REG_CONVERSION, data, 2)) {
    return false;
  }
  const int16_t raw = static_cast<int16_t>((data[0] << 8) | data[1]);
  raw_[channel_] = raw;
  average_[channel_] = cycles_ == 0 ? raw : average_[channel_] + (raw - average_[channel_]) / 8.0f;
  converting_ = false;
  channel_ = (channel_ + 1) & 3;
  if (channel_ == 0) {
    cycles_++;
  }
  return true;
}

Pressure pressureFrom(bool adcReady, float voltsA0, float voltsA1) {
  Pressure p = {Pressure::State::NO_ADC, 0.0f, 0.0f};
  if (!adcReady) {
    return p;
  }
  const float rail = voltsA1 / cfg::DIVIDER_A1;
  if (rail < cfg::RAIL_MIN_V || rail > cfg::RAIL_MAX_V) {
    p.state = Pressure::State::BAD_RAIL;
    return p;
  }
  p.ratio = (voltsA0 / cfg::DIVIDER_A0) / rail;
  if (p.ratio < cfg::PRESSURE_RATIO_MIN || p.ratio > cfg::PRESSURE_RATIO_MAX) {
    p.state = Pressure::State::SENSOR_FAULT;
    return p;
  }
  p.state = Pressure::State::OK;
  p.bar = (p.ratio - 0.1f) / 0.8f * cfg::PRESSURE_FULL_SCALE_BAR;
  return p;
}

const char *pressureText(Pressure::State state) {
  switch (state) {
    case Pressure::State::OK: return "ok";
    case Pressure::State::NO_ADC: return "ADS1115 absent";
    case Pressure::State::BAD_RAIL: return "invalid: 5 V rail outside 4.5 to 5.5 V";
    case Pressure::State::SENSOR_FAULT: return "SENSOR FAULT: signal outside 5 to 95 % of the rail (unplugged, cut or short)";
  }
  return "?";
}
