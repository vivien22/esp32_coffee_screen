// Board test program: see README.md. The order of setup() matters: outputs off first, everything else after.
#include <Arduino.h>
#include <esp_system.h>
#include <esp_task_wdt.h>
#include "board_config.h"
#include "event_log.h"
#include "guard.h"
#include "i2c_task.h"
#include "modules.h"
#include "net.h"
#include "web.h"

static const char *resetReasonText() {
  switch (esp_reset_reason()) {
    case ESP_RST_POWERON: return "power on";
    case ESP_RST_EXT: return "external pin";
    case ESP_RST_SW: return "software";
    case ESP_RST_PANIC: return "PANIC";
    case ESP_RST_INT_WDT: return "INTERRUPT WATCHDOG";
    case ESP_RST_TASK_WDT: return "TASK WATCHDOG";
    case ESP_RST_WDT: return "WATCHDOG";
    case ESP_RST_DEEPSLEEP: return "deep sleep";
    case ESP_RST_BROWNOUT: return "BROWNOUT";
    default: return "unknown";
  }
}

void setup() {
  guardPinsOff();       // the three SSRs, before anything else
  modulesRelease();     // the other module pins: inputs until 3V3P is seen

  Serial.begin(115200);
  // 1 ms and not 0: with 0, HWCDC::write() of the core 2.0.17 counts its tries below zero and never ends, once its buffer is full because the
  // computer is plugged in but reads nothing. The page then froze and the board restarted, about every 4 minutes (seen on 2027-01-02).
  Serial.setTxTimeoutMs(1);
  webSetResetReason(resetReasonText());
  logf("Board test, built " __DATE__ " " __TIME__ ", reset: %s", resetReasonText());

  esp_task_wdt_init(cfg::WATCHDOG_S, true);   // true: a panic, which switches the SSRs off (guard.cpp)
  guardStart();
  i2cTaskStart();       // AW9523 soft reset, dimmer to 0, as soon as 3V3P is seen
  netStart();
  webStart();
}

void loop() {
  static uint32_t last = micros();
  guardLoopAlive();
  const uint32_t now = millis();
  modulesUpdate(now);
  netUpdate(now);
  webUpdate();
  guardLogEvents();
  logPrintNew();
  vTaskDelay(1);

  const uint32_t us = micros();
  webLoopTime(now, us - last);
  last = us;
}
