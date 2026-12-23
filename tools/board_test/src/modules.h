// The module pins of the XIAO other than the SSRs and the I2C bus: inputs without pull-up while 3V3P is absent (spec "Firmware
// notes", USB alone: driven high they would feed the unpowered modules), started when it appears.
#pragma once

#include <stdint.h>

void modulesRelease();               // at the start, and when 3V3P goes away
void modulesUpdate(uint32_t now);    // from the loop: follows 3V3P, runs the MAX31865 and the sensors
