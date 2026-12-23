// The pin table: the only place where a pin number is written. Directions are fixed here, nothing at run time can change them.
// Source: hardware/board/docs/carrier_spec.md ("Pins (XIAO + AW9523)" and "Interconnect board and ribbon"), cross-checked with the
// net tables of kicad/carrier/build_carrier.py and kicad/interconnect/build_interconnect.py.
#pragma once

#include <stdint.h>

namespace pin {
// XIAO GPIO numbers
constexpr uint8_t LEVEL_TRIG = 1;
constexpr uint8_t LEVEL_ECHO = 2;
constexpr uint8_t AW_INT = 3;
constexpr uint8_t ENC_GA = 4;
constexpr uint8_t ENC_GB = 5;
constexpr uint8_t SSR_PUMP = 6;
constexpr uint8_t SSR_BOILER = 7;
constexpr uint8_t SSR_VALVE = 8;
constexpr uint8_t LCD_DC = 9;
constexpr uint8_t LCD_BLK = 10;
constexpr uint8_t SPI_MOSI_ = 11;
constexpr uint8_t SPI_SCK_ = 12;
constexpr uint8_t SPI_MISO_ = 13;
constexpr uint8_t MAX_CS = 38;
constexpr uint8_t FLOW_OUT = 39;
constexpr uint8_t I2C_SDA_ = 40;
constexpr uint8_t I2C_SCL_ = 41;
constexpr uint8_t LCD_CS = 42;
constexpr uint8_t LCD_RES = 43;
constexpr uint8_t FLOW_IN = 44;

// AW9523 bit numbers: P0_0 to P0_7 = 0 to 7, P1_0 to P1_7 = 8 to 15
constexpr uint8_t aw(uint8_t port, uint8_t bit) { return static_cast<uint8_t>(port * 8 + bit); }
constexpr uint8_t AW_START = aw(0, 0);
constexpr uint8_t AW_SELECT = aw(0, 1);
constexpr uint8_t AW_STEAM = aw(0, 2);
constexpr uint8_t AW_ONOFF = aw(0, 3);
constexpr uint8_t AW_SPARE_OUT1 = aw(1, 1);
constexpr uint8_t AW_SPARE_OUT2 = aw(1, 2);
}  // namespace pin

namespace i2caddr {   // spec "Interconnect board and ribbon", I2C over the ribbon
constexpr uint8_t ADS1115 = 0x48;
constexpr uint8_t DIMMER = 0x50;
constexpr uint8_t AW9523 = 0x58;
}  // namespace i2caddr

enum class Chip : uint8_t { XIAO, AW9523 };
enum class Dir : uint8_t { IN, OUT, BUS };
enum class Active : uint8_t { HIGH_LEVEL, LOW_LEVEL, NONE };

struct PinRow {
  const char *signal;
  Chip chip;
  uint8_t number;         // GPIO, or AW9523 bit
  Dir dir;
  Active active;
  const char *connector;
  const char *whenActive; // meaning of the active level
  const char *spec;       // section of carrier_spec.md
};

constexpr PinRow PIN_TABLE[] = {
    {"Pump SSR", Chip::XIAO, pin::SSR_PUMP, Dir::OUT, Active::HIGH_LEVEL, "TB2 (ribbon 6)", "SSR on", "Circuits, SSR (x3)"},
    {"Boiler SSR", Chip::XIAO, pin::SSR_BOILER, Dir::OUT, Active::HIGH_LEVEL, "TB3 (ribbon 7)", "SSR on", "Circuits, SSR (x3)"},
    {"Valve SSR", Chip::XIAO, pin::SSR_VALVE, Dir::OUT, Active::HIGH_LEVEL, "TB4 (ribbon 8)", "SSR on", "Circuits, SSR (x3)"},
    {"Level Trig", Chip::XIAO, pin::LEVEL_TRIG, Dir::OUT, Active::HIGH_LEVEL, "J11.2 (ribbon 15)", "10 us pulse", "J10 and J11"},
    {"Level Echo", Chip::XIAO, pin::LEVEL_ECHO, Dir::IN, Active::HIGH_LEVEL, "J11.3 (ribbon 16)", "echo", "J10 and J11"},
    {"AW9523 INT", Chip::XIAO, pin::AW_INT, Dir::IN, Active::LOW_LEVEL, "U4 (ribbon 14)", "input changed", "AW9523 I/O expander (U4)"},
    {"Encoder GA", Chip::XIAO, pin::ENC_GA, Dir::IN, Active::LOW_LEVEL, "J3.1", "contact closed / push", "J3"},
    {"Encoder GB", Chip::XIAO, pin::ENC_GB, Dir::IN, Active::LOW_LEVEL, "J3.2", "contact closed", "J3"},
    {"Flow In", Chip::XIAO, pin::FLOW_IN, Dir::IN, Active::HIGH_LEVEL, "J7.2 (ribbon 18)", "pulse", "Circuits, Flow sensor (x2)"},
    {"Flow Out", Chip::XIAO, pin::FLOW_OUT, Dir::IN, Active::HIGH_LEVEL, "J8.2 (ribbon 20)", "pulse", "Circuits, Flow sensor (x2)"},
    {"I2C SDA", Chip::XIAO, pin::I2C_SDA_, Dir::BUS, Active::NONE, "J9, J10 (ribbon 10)", "", "Circuits, I2C"},
    {"I2C SCL", Chip::XIAO, pin::I2C_SCL_, Dir::BUS, Active::NONE, "J9, J10 (ribbon 12)", "", "Circuits, I2C"},
    {"SPI SCK", Chip::XIAO, pin::SPI_SCK_, Dir::OUT, Active::NONE, "J1.6, J2", "", "J1, J2"},
    {"SPI MOSI", Chip::XIAO, pin::SPI_MOSI_, Dir::OUT, Active::NONE, "J1.5, J2", "", "J1, J2"},
    {"SPI MISO", Chip::XIAO, pin::SPI_MISO_, Dir::IN, Active::NONE, "J2", "", "J2"},
    {"MAX31865 CS", Chip::XIAO, pin::MAX_CS, Dir::OUT, Active::LOW_LEVEL, "J2", "selected", "J2"},
    {"Display CS", Chip::XIAO, pin::LCD_CS, Dir::OUT, Active::LOW_LEVEL, "J1.2", "selected", "J1"},
    {"Display DC", Chip::XIAO, pin::LCD_DC, Dir::OUT, Active::NONE, "J1.3", "", "J1"},
    {"Display RES", Chip::XIAO, pin::LCD_RES, Dir::OUT, Active::LOW_LEVEL, "J1.4", "reset", "J1"},
    {"Display BLK", Chip::XIAO, pin::LCD_BLK, Dir::OUT, Active::HIGH_LEVEL, "J1.1", "backlight on (PWM)", "J1"},

    {"Start button", Chip::AW9523, pin::AW_START, Dir::IN, Active::LOW_LEVEL, "TB6", "pressed", "Controls"},
    {"Select button", Chip::AW9523, pin::AW_SELECT, Dir::IN, Active::LOW_LEVEL, "TB7", "pressed", "Controls"},
    {"Steam switch", Chip::AW9523, pin::AW_STEAM, Dir::IN, Active::LOW_LEVEL, "TB8", "steam", "Controls"},
    {"Machine ON/OFF", Chip::AW9523, pin::AW_ONOFF, Dir::IN, Active::LOW_LEVEL, "TB5", "machine on", "Machine ON/OFF contact"},
    {"Spare in 5 V #1", Chip::AW9523, pin::aw(0, 4), Dir::IN, Active::LOW_LEVEL, "J13.2", "contact closed", "Spare inputs and outputs"},
    {"Spare in 5 V #2", Chip::AW9523, pin::aw(0, 5), Dir::IN, Active::LOW_LEVEL, "J14.2", "contact closed", "Spare inputs and outputs"},
    {"Spare in 3.3 V", Chip::AW9523, pin::aw(0, 6), Dir::IN, Active::LOW_LEVEL, "J15.2", "contact closed", "Spare inputs and outputs"},
    // The free pins of J12 have no direction in the spec. They are inputs here: each has a 10 k pull-up made for a dry contact.
    {"Free P0_7", Chip::AW9523, pin::aw(0, 7), Dir::IN, Active::LOW_LEVEL, "J12 row P0_7", "contact closed", "J12"},
    {"Free P1_0", Chip::AW9523, pin::aw(1, 0), Dir::IN, Active::LOW_LEVEL, "J12 row P1_0", "contact closed", "J12"},
    {"Free P1_3", Chip::AW9523, pin::aw(1, 3), Dir::IN, Active::LOW_LEVEL, "J12 row P1_3", "contact closed", "J12"},
    {"Free P1_4", Chip::AW9523, pin::aw(1, 4), Dir::IN, Active::LOW_LEVEL, "J12 row P1_4", "contact closed", "J12"},
    {"Free P1_5", Chip::AW9523, pin::aw(1, 5), Dir::IN, Active::LOW_LEVEL, "J12 row P1_5", "contact closed", "J12"},
    {"Free P1_6", Chip::AW9523, pin::aw(1, 6), Dir::IN, Active::LOW_LEVEL, "J12 row P1_6", "contact closed", "J12"},
    {"Free P1_7", Chip::AW9523, pin::aw(1, 7), Dir::IN, Active::LOW_LEVEL, "J12 row P1_7", "contact closed", "J12"},
    {"Spare output 1", Chip::AW9523, pin::AW_SPARE_OUT1, Dir::OUT, Active::HIGH_LEVEL, "TB9", "Q4 on", "Spare inputs and outputs"},
    {"Spare output 2", Chip::AW9523, pin::AW_SPARE_OUT2, Dir::OUT, Active::HIGH_LEVEL, "TB10", "Q5 on", "Spare inputs and outputs"},
};
constexpr uint8_t PIN_COUNT = sizeof(PIN_TABLE) / sizeof(PIN_TABLE[0]);

// The AW9523 pins that are outputs, one bit each: only the two spare transistor stages
constexpr uint16_t AW_OUTPUT_MASK = (1u << pin::AW_SPARE_OUT1) | (1u << pin::AW_SPARE_OUT2);
