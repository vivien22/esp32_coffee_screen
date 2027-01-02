#include "aw9523.h"
#include <Arduino.h>
#include "i2c_bus.h"
#include "pins.h"

// Registers: AW9523B data sheet V1.1.1, table 4
static const uint8_t REG_INPUT = 0x00;      // P0, P1
static const uint8_t REG_OUTPUT = 0x02;
static const uint8_t REG_CONFIG = 0x04;     // 1 = input
static const uint8_t REG_INT = 0x06;        // 1 = no interrupt
static const uint8_t REG_ID = 0x10;
static const uint8_t REG_RESET = 0x7F;
static const uint8_t ID = 0x23;

static const uint32_t CHECK_MS = 500;
// Only the four contacts pull INT, as in coffee_screen: the spare inputs float when their resistors are not fitted (the boards of 2027-01), and
// held INT low. Their levels are read all the same.
static const uint16_t INT_CONTACTS = (1u << pin::AW_START) | (1u << pin::AW_SELECT) | (1u << pin::AW_STEAM) | (1u << pin::AW_ONOFF);

static bool write8(uint8_t reg, uint8_t value) {
  const uint8_t data[] = {reg, value};
  return busWrite(i2caddr::AW9523, data, sizeof(data));
}
static bool write16(uint8_t reg, uint16_t value) {
  return write8(reg, static_cast<uint8_t>(value)) && write8(reg + 1, static_cast<uint8_t>(value >> 8));
}
static bool read16(uint8_t reg, uint16_t &value) {
  uint8_t data[2];
  if (!busReadRegister(i2caddr::AW9523, reg, data, 2)) {
    return false;
  }
  value = static_cast<uint16_t>(data[0] | (data[1] << 8));
  return true;
}

Aw9523::Result Aw9523::begin() {
  present_ = false;
  uint8_t id = 0;
  if (!busReadRegister(i2caddr::AW9523, REG_ID, &id, 1)) {
    return Result::BUS_ERROR;
  }
  if (id != ID) {
    return Result::WRONG_ID;
  }
  // The chip keeps its outputs through a reset of the ESP32 (its RST is not wired): the soft reset puts them back to 0
  if (!write8(REG_RESET, 0x00)) {
    return Result::BUS_ERROR;
  }
  vTaskDelay(pdMS_TO_TICKS(2));
  // P0 stays open drain and has no output here; P1 is push-pull (needed by Q4 / Q5)
  if (!write16(REG_OUTPUT, 0) || !write16(REG_CONFIG, static_cast<uint16_t>(~AW_OUTPUT_MASK)) || !write16(REG_INT, static_cast<uint16_t>(~INT_CONTACTS)) ||
      !read16(REG_INPUT, levels_)) {
    return Result::BUS_ERROR;
  }
  written_ = 0;
  checkedAt_ = millis();
  present_ = true;
  return Result::OK;
}

Aw9523::Result Aw9523::update(uint16_t outputs, uint32_t now) {
  outputs &= AW_OUTPUT_MASK;
  if (outputs != written_) {
    if (!write16(REG_OUTPUT, outputs)) {
      return Result::BUS_ERROR;
    }
    written_ = outputs;
  }
  uint16_t levels;
  if (!read16(REG_INPUT, levels)) {   // also clears INT
    return Result::BUS_ERROR;
  }
  const uint16_t changed = levels ^ levels_;
  for (uint8_t i = 0; i < 16; i++) {
    if (changed & (1u << i)) {
      changes_[i]++;
    }
  }
  levels_ = levels;

  // A chip that restarted by itself has every pin as an output again
  if (now - checkedAt_ >= CHECK_MS) {
    checkedAt_ = now;
    uint16_t config, output;
    if (!read16(REG_CONFIG, config) || !read16(REG_OUTPUT, output)) {
      return Result::BUS_ERROR;
    }
    if (config != static_cast<uint16_t>(~AW_OUTPUT_MASK) || output != written_) {
      return Result::LOST_CONFIG;
    }
  }
  return Result::OK;
}
