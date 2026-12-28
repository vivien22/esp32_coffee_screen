#include "guard.h"
#include <Arduino.h>
#include <driver/gpio.h>
#include <esp_system.h>
#include <esp_task_wdt.h>
#include <soc/gpio_reg.h>
#include "board_config.h"
#include "event_log.h"
#include "pins.h"

static SafetyCore core({cfg::ARM_MS, cfg::HEARTBEAT_MS, cfg::BUS_STALL_MS});
static portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
static volatile uint32_t loopAt = 0;

static const gpio_num_t SSR_PINS[] = {static_cast<gpio_num_t>(pin::SSR_PUMP), static_cast<gpio_num_t>(pin::SSR_BOILER),
                                      static_cast<gpio_num_t>(pin::SSR_VALVE)};
static_assert(OUT_PUMP == 0 && OUT_BOILER == 1 && OUT_VALVE == 2, "SSR_PINS follows the order of the outputs");
static constexpr uint8_t SSR_COUNT = 3;

// millis() is read inside the lock: a time read before it could be older than the one another task has just stored
struct Locked {
  Locked() { portENTER_CRITICAL(&lock); now = millis(); }
  ~Locked() { portEXIT_CRITICAL(&lock); }
  uint32_t now;
};

static void ssrLow() {
  for (uint8_t i = 0; i < SSR_COUNT; i++) {
    gpio_set_level(SSR_PINS[i], 0);
  }
}

// A panic (crash, assert, task or interrupt watchdog) restarts the CPUs only: the GPIOs keep their level through the core dump and
// the start of the program, and it does not call the shutdown handlers. So the SSRs go off here, before anything else is done. The other
// core is already stopped, and cannot switch them on again. Linked in place of the original by -Wl,--wrap (platformio.ini).
static constexpr uint32_t SSR_MASK = (1UL << pin::SSR_PUMP) | (1UL << pin::SSR_BOILER) | (1UL << pin::SSR_VALVE);
static_assert(pin::SSR_PUMP < 32 && pin::SSR_BOILER < 32 && pin::SSR_VALVE < 32, "GPIO_OUT_W1TC_REG holds GPIO 0 to 31");
extern "C" void __real_esp_panic_handler(void *info);
extern "C" void IRAM_ATTR __wrap_esp_panic_handler(void *info) {
  REG_WRITE(GPIO_OUT_W1TC_REG, SSR_MASK);
  __real_esp_panic_handler(info);
}

// High = SSR on (spec "Circuits", SSR (x3): NPN stage, 10 k base to GND). The level is set before the direction: no high pulse.
// They stay driven low even when 3V3P is absent: a low level feeds nothing in the unpowered modules.
void guardPinsOff() {
  ssrLow();
  gpio_config_t config = {};
  for (uint8_t i = 0; i < SSR_COUNT; i++) {
    config.pin_bit_mask |= 1ULL << SSR_PINS[i];
  }
  config.mode = GPIO_MODE_INPUT_OUTPUT;   // input too: the pad is read back
  config.pull_up_en = GPIO_PULLUP_DISABLE;
  config.pull_down_en = GPIO_PULLDOWN_ENABLE;
  config.intr_type = GPIO_INTR_DISABLE;
  gpio_config(&config);
  ssrLow();
}

static void guardTask(void *) {
  esp_task_wdt_add(nullptr);
  for (;;) {
    bool on[SSR_COUNT];
    {
      Locked l;
      core.tick(l.now);
      for (uint8_t i = 0; i < SSR_COUNT; i++) {
        on[i] = core.isOn(i);
      }
    }
    for (uint8_t i = 0; i < SSR_COUNT; i++) {
      gpio_set_level(SSR_PINS[i], on[i] ? 1 : 0);
    }
    // The loop is stuck for good (its outputs went off long ago, with the heartbeat): start again
    if (millis() - loopAt > cfg::LOOP_STALL_MS) {
      ssrLow();
      esp_restart();
    }
    esp_task_wdt_reset();
    vTaskDelay(pdMS_TO_TICKS(2));
  }
}

void guardStart() {
  esp_register_shutdown_handler(ssrLow);
  loopAt = millis();
  xTaskCreatePinnedToCore(guardTask, "guard", 4096, nullptr, configMAX_PRIORITIES - 3, nullptr, 1);
}

Refusal guardArm(uint32_t &token) {
  do {
    token = esp_random();
  } while (token == 0);
  Locked l;
  return core.arm(token, l.now);
}
void guardHeartbeat(uint32_t token) { Locked l; core.heartbeat(token, l.now); }
Refusal guardRequest(uint8_t output, uint32_t token, uint32_t holdMs, uint8_t level, bool allowNoTemperature) {
  Locked l;
  return core.request(output, token, holdMs, level, allowNoTemperature, l.now);
}
void guardAllOff(OffReason reason) { Locked l; core.allOff(reason, l.now); }
void guardSetRail(bool present) { Locked l; core.setRail(present, l.now); }
void guardSetDevice(uint8_t output, bool present) { Locked l; core.setDevice(output, present); }
void guardSetBoilerTemp(BoilerTemp state) { Locked l; core.setBoilerTemp(state); }
void guardBusAlive() { Locked l; core.busAlive(l.now); }
void guardLoopAlive() { loopAt = millis(); }
bool guardRail() { Locked l; return core.rail(); }
bool guardSsrPad(uint8_t output) { return output < SSR_COUNT && gpio_get_level(SSR_PINS[output]) != 0; }

GuardView guardView() {
  Locked l;
  GuardView view;
  view.armed = core.armed();
  view.armLeftMs = core.armLeftMs(l.now);
  view.rail = core.rail();
  for (uint8_t i = 0; i < OUT_COUNT; i++) {
    view.on[i] = core.isOn(i);
    view.remainingMs[i] = core.remainingMs(i, l.now);
  }
  view.dimmerLevel = core.dimmerLevel();
  return view;
}

void guardLogEvents() {
  for (;;) {
    SafetyEvent event;
    {
      Locked l;
      if (!core.takeEvent(event)) {
        return;
      }
    }
    if (event.kind == SafetyEvent::OUTPUT_OFF) {
      logf("%s OFF after %lu ms: %s", OUTPUT_LIMITS[event.output].name, static_cast<unsigned long>(event.onMs), offReasonText(event.reason));
    } else {
      logf("DISARMED: %s", offReasonText(event.reason));
    }
  }
}
