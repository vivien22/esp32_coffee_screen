#include "event_log.h"
#include <Arduino.h>
#include <stdarg.h>

static LogLine lines[LOG_LINES];
static uint32_t last = 0;
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;

void logf(const char *format, ...) {
  char text[LOG_LENGTH];
  va_list arguments;
  va_start(arguments, format);
  vsnprintf(text, sizeof(text), format, arguments);
  va_end(arguments);

  portENTER_CRITICAL(&lock);
  last++;
  LogLine &line = lines[last % LOG_LINES];
  line.number = last;
  line.ms = millis();
  memcpy(line.text, text, sizeof(text));
  portEXIT_CRITICAL(&lock);
}

uint32_t logLast() {
  portENTER_CRITICAL(&lock);
  const uint32_t number = last;
  portEXIT_CRITICAL(&lock);
  return number;
}

bool logGet(uint32_t number, LogLine &line) {
  portENTER_CRITICAL(&lock);
  line = lines[number % LOG_LINES];
  portEXIT_CRITICAL(&lock);
  return number != 0 && line.number == number;
}

void logPrintNew() {
  static uint32_t printed = 0;
  const uint32_t newest = logLast();
  if (newest - printed > LOG_LINES) {
    printed = newest - LOG_LINES;
  }
  LogLine line;
  while (printed < newest) {
    printed++;
    if (logGet(printed, line)) {
      Serial.printf("[%lu.%03lu] %s\n", static_cast<unsigned long>(line.ms / 1000), static_cast<unsigned long>(line.ms % 1000), line.text);
    }
  }
}
