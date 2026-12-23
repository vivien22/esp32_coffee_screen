// The round GC9A01 screen: test patterns and backlight. It cannot be read back: whether it works is for the eye to say.
#pragma once

#include <stdint.h>

void displayStart();   // 3V3P is there, SPI is started. Takes about 0.5 s (reset and start-up delays of the panel)
void displayStop();
bool displayStarted();
bool displayPattern(const char *name);          // false: unknown name, or not started
const char *displayPatternName();
void displayBacklight(uint8_t percent);
uint8_t displayBacklightPercent();
void displayAddress(const char *line1, const char *line2);   // shown by the pattern "info", drawn again if it is the current one
