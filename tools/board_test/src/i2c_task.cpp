#include "i2c_task.h"
#include <Arduino.h>
#include <esp_task_wdt.h>
#include "ads1115.h"
#include "aw9523.h"
#include "event_log.h"
#include "guard.h"
#include "i2c_bus.h"
#include "pins.h"

static const uint32_t PASS_MS = 10;
static const uint8_t RAIL_PASSES = 5;       // passes in a row that agree before 3V3P is said present or lost
static const uint32_t PROBE_MS = 1000;      // an absent module is looked for this often
static const uint32_t RECOVER_MS = 500;
static const uint8_t SCAN_PER_PASS = 4;

static Aw9523 expander;
static Ads1115 adc;
static DimmerLink dimmer;

static TaskHandle_t task = nullptr;
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
static I2cView view = {};                   // under the lock
static volatile bool scanAsked = false;
static volatile bool clearAsked = false;
static volatile uint32_t intEdges = 0;

static bool rail = false;
static uint8_t railDiffers = 0;
static uint32_t errors = 0;
static uint32_t expanderProbeAt = 0, adcProbeAt = 0, recoverAt = 0;
static uint32_t expanderFailedAt = 0, dimmerFailedAt = 0;
static bool stuck = false;
static bool wrongIdSaid = false;

static uint8_t scanNext = 0;                // 0: no scan in progress
static uint8_t scanFound[16];
static uint32_t scans = 0;
static uint8_t lastFound[16];

static bool reached(uint32_t now, uint32_t at) { return static_cast<int32_t>(now - at) >= 0; }

static void IRAM_ATTR onInt() {
  intEdges++;
  BaseType_t woken = pdFALSE;
  if (task != nullptr) {
    vTaskNotifyGiveFromISR(task, &woken);
  }
  if (woken) {
    portYIELD_FROM_ISR();
  }
}

// When to look again for a module that failed: at once, as its output must go back to 0; but once a second if it fails again and
// again (a bad contact), or the log would be full of it
static uint32_t probeAfterFailure(uint32_t now, uint32_t &failedAt) {
  const bool again = failedAt != 0 && now - failedAt < PROBE_MS * 2;
  failedAt = now;
  return again ? now + PROBE_MS : now;
}

static void moduleFailed(const char *what) {
  errors++;
  guardAllOff(OffReason::I2C_ERROR);
  logf("FAULT: %s: all off, disarmed", what);
}

static void railUp(uint32_t now) {
  logf("3V3P present: starting the modules");
  if (!busBegin()) {
    logf("FAULT: I2C bus stuck (SDA %d, SCL %d)", digitalRead(pin::I2C_SDA_), digitalRead(pin::I2C_SCL_));
  }
  expanderProbeAt = adcProbeAt = now;
  dimmer.setAbsent(now);
  attachInterrupt(digitalPinToInterrupt(pin::AW_INT), onInt, FALLING);
  guardSetRail(true);
}

static void railDown(uint32_t now) {
  guardSetRail(false);
  detachInterrupt(digitalPinToInterrupt(pin::AW_INT));
  busEnd();
  expander.setAbsent();
  adc.setAbsent();
  dimmer.setAbsent(now);   // it is not updated again before railUp()
  scanNext = 0;
  stuck = false;
  logf("3V3P absent (machine supply off, or XIAO alone): the module pins are released");
}

static void watchRail(uint32_t now) {
  // At rest between two transactions both lines are high when 3V3P is there; both low: the pull-ups have no supply
  if (busLinesHigh() == rail) {
    railDiffers = 0;
  } else if (++railDiffers >= RAIL_PASSES) {
    railDiffers = 0;
    rail = !rail;
    rail ? railUp(now) : railDown(now);
  }
}

static void updateExpander(uint32_t now) {
  if (!expander.present()) {
    if (reached(now, expanderProbeAt)) {
      expanderProbeAt = now + PROBE_MS;
      const Aw9523::Result result = expander.begin();
      if (result == Aw9523::Result::OK) {
        logf("AW9523 found: reset, outputs at 0");
        wrongIdSaid = false;
      } else if (result == Aw9523::Result::WRONG_ID && !wrongIdSaid) {
        wrongIdSaid = true;
        logf("FAULT: the chip at 0x58 is not an AW9523 (wrong ID)");
      }
    }
  } else {
    const GuardView allowed = guardView();
    const uint16_t outputs = static_cast<uint16_t>((allowed.on[OUT_SPARE1] ? 1u << pin::AW_SPARE_OUT1 : 0u) |
                                                   (allowed.on[OUT_SPARE2] ? 1u << pin::AW_SPARE_OUT2 : 0u));
    const Aw9523::Result result = expander.update(outputs, now);
    if (result != Aw9523::Result::OK) {
      expander.setAbsent();
      expanderProbeAt = probeAfterFailure(now, expanderFailedAt);   // its soft reset is what switches TB9 / TB10 off
      moduleFailed(result == Aw9523::Result::LOST_CONFIG ? "the AW9523 lost its configuration (it restarted?)"
                                                         : "I2C error with the AW9523, TB9 / TB10 not sure until it is found again");
    }
  }
  guardSetDevice(OUT_SPARE1, expander.present());
  guardSetDevice(OUT_SPARE2, expander.present());
}

static void updateDimmer(uint32_t now) {
  const bool wasPresent = dimmer.present();
  const DimmerLink::Result result = dimmer.update(guardView().dimmerLevel, now);
  if (result == DimmerLink::Result::BUS_ERROR) {
    dimmer.setAbsent(probeAfterFailure(now, dimmerFailedAt));
    moduleFailed("I2C error with the dimmer, its level is not sure until it is found again");
  } else if (result == DimmerLink::Result::WRONG_LEVEL) {
    moduleFailed("the dimmer does not read back the level it was given");
  } else if (!wasPresent && dimmer.present()) {
    logf("Dimmer found: waiting for ready, then level 0");
  }
  guardSetDevice(OUT_DIMMER, dimmer.usable());
}

static void updateAdc(uint32_t now) {
  if (!adc.present()) {
    if (reached(now, adcProbeAt)) {
      adcProbeAt = now + PROBE_MS;
      if (adc.begin()) {
        logf("ADS1115 found");
      }
    }
  } else if (!adc.update(now)) {
    errors++;
    adc.setAbsent();
    adcProbeAt = now + PROBE_MS;
    logf("FAULT: I2C error with the ADS1115");
  }
}

static void updateScan() {
  if (scanAsked && scanNext == 0) {
    scanAsked = false;
    scanNext = 0x08;
    memset(scanFound, 0, sizeof(scanFound));
  }
  for (uint8_t i = 0; i < SCAN_PER_PASS && scanNext != 0; i++) {
    if (busProbe(scanNext)) {
      scanFound[scanNext / 8] |= 1u << (scanNext % 8);
    }
    if (++scanNext > 0x77) {
      scanNext = 0;
      memcpy(lastFound, scanFound, sizeof(lastFound));
      scans++;
      logf("I2C scan finished");
    }
  }
}

static void recoverBus(uint32_t now) {
  // Both lines low is a missing 3V3P, seen by watchRail(); one low is a stuck slave
  if (!reached(now, recoverAt) || !busLinesHigh()) {
    return;
  }
  recoverAt = now + RECOVER_MS;
  const bool wasStuck = stuck;
  stuck = !busRecoverIfStuck();
  if (stuck && !wasStuck) {
    moduleFailed("I2C bus stuck, 9 clocks did not free it");
  } else if (!stuck && wasStuck) {
    logf("I2C bus free again");
  }
}

static void publish() {
  I2cView v;
  v.busStuck = stuck;
  v.errors = errors;
  v.awPresent = expander.present();
  v.awLevels = expander.levels();
  for (uint8_t i = 0; i < 16; i++) {
    v.awChanges[i] = expander.changes(i);
  }
  v.intLow = rail && digitalRead(pin::AW_INT) == LOW;
  v.intCount = intEdges;
  v.adsPresent = adc.present();
  v.adsReady = adc.ready();
  for (uint8_t i = 0; i < 4; i++) {
    v.adsRaw[i] = adc.raw(i);
    v.adsVolts[i] = adc.volts(i);
  }
  v.dimmerPresent = dimmer.present();
  v.dimmerUsable = dimmer.usable();
  v.dimmerAsked = dimmer.asked();
  for (uint8_t i = 0; i < DimmerLink::VALUE_COUNT; i++) {
    v.dimmerValues[i] = dimmer.value(i);
  }
  v.scanning = scanAsked || scanNext != 0;
  v.scans = scans;
  memcpy(v.found, lastFound, sizeof(v.found));
  portENTER_CRITICAL(&lock);
  view = v;
  portEXIT_CRITICAL(&lock);
}

static void i2cTask(void *) {
  esp_task_wdt_add(nullptr);
  pinMode(pin::AW_INT, INPUT);
  for (;;) {
    guardBusAlive();
    esp_task_wdt_reset();
    const uint32_t now = millis();
    watchRail(now);
    if (clearAsked) {
      clearAsked = false;
      expander.clearChanges();
      intEdges = 0;
    }
    if (rail) {
      recoverBus(now);
      if (!stuck) {
        updateExpander(now);
        updateDimmer(now);
        updateAdc(now);
        updateScan();
      }
    } else {
      scanAsked = false;
    }
    publish();
    vTaskDelay(1);                                        // a storm on INT must not starve the loop
    ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(PASS_MS - 1)); // woken at once by INT
  }
}

void i2cTaskStart() {
  busPinsRelease();
  xTaskCreatePinnedToCore(i2cTask, "i2c", 6144, nullptr, 5, &task, 1);
}

I2cView i2cView() {
  portENTER_CRITICAL(&lock);
  const I2cView copy = view;
  portEXIT_CRITICAL(&lock);
  return copy;
}

void i2cRequestScan() { scanAsked = true; }
void i2cClearChanges() { clearAsked = true; }
