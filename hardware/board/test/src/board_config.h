// Constants to edit in the code: resistor values, sensor scales, safety times.
#pragma once

#include <stdint.h>

namespace cfg {

constexpr const char *HOST_NAME = "coffee-board-test";   // http://coffee-board-test.local, and the name of the access point

// ---------- Dividers in front of the ADS1115 (spec "ADS1115 (U5)" and "J12"). R33 to R36: values measured with the multimeter before
// soldering (2026-12-31); R66 and R67: nominal.
constexpr float R33 = 9980.0f, R34 = 12000.0f;   // A0, pressure
constexpr float R35 = 9970.0f, R36 = 12000.0f;   // A1, +5 V rail
constexpr float R66 = 10000.0f, R67 = 12000.0f;   // A3, 5 V input of J12
constexpr float DIVIDER_A0 = R34 / (R33 + R34);
constexpr float DIVIDER_A1 = R36 / (R35 + R36);
constexpr float DIVIDER_A2 = 1.0f;                // A2, 3.3 V input of J12: 1 k in series, no divider
constexpr float DIVIDER_A3 = R67 / (R66 + R67);

// ---------- Pressure (spec "Firmware notes", Pressure): ratiometric, 10 to 90 % of the +5 V rail = 0 to 12 bar
constexpr float PRESSURE_FULL_SCALE_BAR = 12.0f;
constexpr float PRESSURE_RATIO_MIN = 0.05f, PRESSURE_RATIO_MAX = 0.95f;   // outside: sensor fault, not a pressure
constexpr float RAIL_MIN_V = 4.5f, RAIL_MAX_V = 5.5f;                     // outside: the pressure is invalid too

// ---------- MAX31865
// 428 ohms is the value coffee_screen uses with this module (Tuning.h, RREF); the nominal value of the Adafruit board is 430.
constexpr float RTD_RREF = 428.0f;
constexpr float RTD_R0 = 100.0f;       // PT100
constexpr bool RTD_THREE_WIRE = false; // 2-wire probe (spec "Dimensions and mounting", MAX31865)
constexpr float RTD_FAULT_LOW_OHM = 60.0f, RTD_FAULT_HIGH_OHM = 200.0f;   // about -100 and +266 C: a short, an open probe

// ---------- Flow sensors, weighed on 2026-12-02 (spec "Circuits", Flow Out sensor)
constexpr float FLOW_IN_PULSES_PER_ML = 11.81f;
constexpr float FLOW_OUT_PULSES_PER_ML = 30.68f;

// ---------- Water level: speed of sound at about 20 C
constexpr float SOUND_MM_PER_US = 0.343f;

// ---------- Safety times (repeated in README.md: change both)
constexpr uint32_t ARM_MS = 60000;            // the arming ends this long after it was given, whatever happens
constexpr uint32_t HEARTBEAT_MS = 1000;       // no sign of life of the page that armed for this long: all off
constexpr uint32_t BUS_STALL_MS = 500;        // the I2C task has not come round for this long: all off
constexpr uint32_t WATCHDOG_S = 3;            // task watchdog on the output task and on the I2C task
constexpr uint32_t LOOP_STALL_MS = 30000;     // the web / display loop is stuck: restart
constexpr float BOILER_MAX_C = 100.0f;        // no boiler pulse at or over this temperature

}  // namespace cfg
