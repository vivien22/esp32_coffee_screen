// The text log: the last lines in RAM, shown on the page and on the serial port. Any task may write.
#pragma once

#include <stdint.h>

constexpr uint8_t LOG_LINES = 80;
constexpr uint8_t LOG_LENGTH = 112;

struct LogLine {
  uint32_t number;   // 1, 2, 3... since the start
  uint32_t ms;
  char text[LOG_LENGTH];
};

void logf(const char *format, ...) __attribute__((format(printf, 1, 2)));
uint32_t logLast();                                  // the number of the last line, 0: none
bool logGet(uint32_t number, LogLine &line);         // false: not written yet, or overwritten
void logPrintNew();                                  // to the serial port, from the loop only
