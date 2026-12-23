// The I2C bus of the boards (GPIO 40 / 41, 100 kHz) and the detection of 3V3P. Used by the I2C task only.
#pragma once

#include <stddef.h>
#include <stdint.h>

// 3V3P read on the pull-ups R15 / R16. Before the bus is started: SDA and SCL as inputs (spec "Firmware notes", USB alone).
void busPinsRelease();
bool busLinesHigh();       // SDA or SCL high: 3V3P is present (one of them low is a stuck slave, not a missing supply)

bool busBegin();           // clears a stuck bus, then starts Wire. false: SDA stays low
void busEnd();
bool busRecoverIfStuck();  // SDA or SCL low at rest: tries to clear it. false: still stuck

// One transaction each, bounded by I2C_TIMEOUT_MS. false: no acknowledge, timeout
constexpr uint16_t I2C_TIMEOUT_MS = 20;
bool busProbe(uint8_t address);
bool busWrite(uint8_t address, const uint8_t *data, size_t size);
bool busReadRegister(uint8_t address, uint8_t reg, uint8_t *data, size_t size);
bool busReadByte(uint8_t address, uint8_t &value);   // no register address sent
