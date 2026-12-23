#include "sensors.h"
#include <Arduino.h>
#include <driver/gpio.h>
#include <driver/pcnt.h>
#include <esp_timer.h>
#include "board_config.h"
#include "event_log.h"
#include "pins.h"

static bool started = false;

// ---------- Flow: hardware counter, rising edges, glitch filter 10 us (spec "Firmware notes", Flow sensors)

static const int16_t PCNT_LIMIT = 32767;              // the counter goes back to 0 there
static const uint16_t PCNT_FILTER = 800;              // in APB cycles (80 MHz): 10 us
static const uint8_t FLOW_PINS[2] = {pin::FLOW_IN, pin::FLOW_OUT};
static const pcnt_unit_t FLOW_UNITS[2] = {PCNT_UNIT_0, PCNT_UNIT_1};
static const uint32_t FLOW_WINDOW_MS = 1000;

static struct {
  int16_t last;
  uint32_t pulses;
  uint32_t windowPulses;
  float hertz;
} flow[2];
static uint32_t flowWindowAt = 0;
static bool pcntConfigured = false;

static void flowStart() {
  for (uint8_t i = 0; i < 2; i++) {
    if (!pcntConfigured) {
      pcnt_config_t config = {};
      config.pulse_gpio_num = FLOW_PINS[i];
      config.ctrl_gpio_num = PCNT_PIN_NOT_USED;
      config.lctrl_mode = PCNT_MODE_KEEP;
      config.hctrl_mode = PCNT_MODE_KEEP;
      config.pos_mode = PCNT_COUNT_INC;
      config.neg_mode = PCNT_COUNT_DIS;
      config.counter_h_lim = PCNT_LIMIT;
      config.counter_l_lim = 0;
      config.unit = FLOW_UNITS[i];
      config.channel = PCNT_CHANNEL_0;
      if (pcnt_unit_config(&config) != ESP_OK) {
        logf("FAULT: pulse counter %d not configured", i);
      }
      // the driver turns a pull-up on: it would move the levels of the divider (10 k / 18 k)
      gpio_set_pull_mode(static_cast<gpio_num_t>(FLOW_PINS[i]), GPIO_FLOATING);
      pcnt_set_filter_value(FLOW_UNITS[i], PCNT_FILTER);
      pcnt_filter_enable(FLOW_UNITS[i]);
    }
    pcnt_counter_pause(FLOW_UNITS[i]);
    pcnt_counter_clear(FLOW_UNITS[i]);
    pcnt_counter_resume(FLOW_UNITS[i]);
    flow[i].last = 0;
    flow[i].windowPulses = flow[i].pulses;
    flow[i].hertz = 0.0f;
  }
  pcntConfigured = true;
  flowWindowAt = millis();
}

static void flowUpdate(uint32_t now) {
  for (uint8_t i = 0; i < 2; i++) {
    int16_t count = 0;
    pcnt_get_counter_value(FLOW_UNITS[i], &count);
    int32_t delta = count - flow[i].last;
    if (delta < 0) {
      delta += PCNT_LIMIT;
    }
    flow[i].last = count;
    flow[i].pulses += static_cast<uint32_t>(delta);
  }
  const uint32_t elapsed = now - flowWindowAt;
  if (elapsed >= FLOW_WINDOW_MS) {
    flowWindowAt = now;
    for (auto &f : flow) {
      f.hertz = (f.pulses - f.windowPulses) * 1000.0f / elapsed;
      f.windowPulses = f.pulses;
    }
  }
}

FlowView flowView(uint8_t which) {
  const uint8_t i = which & 1;
  return {flow[i].pulses, flow[i].hertz, digitalRead(FLOW_PINS[i]) == HIGH};
}

void flowReset() {
  for (auto &f : flow) {
    f.pulses = 0;
    f.windowPulses = 0;
  }
}

// ---------- Encoder: interrupts, as the knob's push is on GA (spec "Firmware notes", Encoder). GA and GB low when closed:
//   left (1,1)(0,1)(0,0)(1,0)(1,1), right (1,1)(1,0)(0,0)(0,1)(1,1), push (1,1)(0,1)(1,1)

static portMUX_TYPE encoderLock = portMUX_INITIALIZER_UNLOCKED;
static volatile uint8_t encoderState = 3;      // GA << 1 | GB
static volatile int32_t steps = 0;
static volatile int32_t detents = 0;
static volatile int8_t sinceRest = 0;
static volatile int8_t direction = 0;
static volatile uint32_t missed = 0;
static volatile uint32_t gbMoves = 0;

static const uint32_t PUSH_MS = 30, RELEASE_MS = 20;
static bool pushed = false;
static uint32_t pushes = 0;
static bool gaWasLow = false;
static uint32_t gaSince = 0;
static uint32_t gbMovesAtPress = 0;

static void IRAM_ATTR onEncoder() {
  // index: old state << 2 | new state. +1 right, -1 left, 2: an edge was missed
  static const DRAM_ATTR int8_t TABLE[16] = {0, 1, -1, 2, -1, 0, 2, 1, 1, 2, 0, -1, 2, -1, 1, 0};
  portENTER_CRITICAL_ISR(&encoderLock);
  const uint8_t now = static_cast<uint8_t>((gpio_get_level(static_cast<gpio_num_t>(pin::ENC_GA)) << 1) |
                                           gpio_get_level(static_cast<gpio_num_t>(pin::ENC_GB)));
  const uint8_t old = encoderState;
  const int8_t move = TABLE[(old << 2) | now];
  if ((old ^ now) & 1) {
    gbMoves = gbMoves + 1;
  }
  encoderState = now;
  if (move == 2) {
    missed = missed + 1;
  } else {
    steps = steps + move;
    sinceRest = static_cast<int8_t>(sinceRest + move);
  }
  if (now == 3) {   // at rest: a whole cycle is a detent
    if (sinceRest >= 4) {
      detents = detents + 1;
      direction = 1;
    } else if (sinceRest <= -4) {
      detents = detents - 1;
      direction = -1;
    }
    sinceRest = 0;
  }
  portEXIT_CRITICAL_ISR(&encoderLock);
}

static void pushUpdate(uint32_t now) {
  const bool gaLow = digitalRead(pin::ENC_GA) == LOW;
  if (gaLow != gaWasLow) {
    gaWasLow = gaLow;
    gaSince = now;
    if (gaLow && !pushed) {
      gbMovesAtPress = gbMoves;
    }
  }
  if (!pushed && gaLow && now - gaSince >= PUSH_MS && gbMoves == gbMovesAtPress && digitalRead(pin::ENC_GB) == HIGH) {
    pushed = true;
    pushes++;
  } else if (pushed && !gaLow && now - gaSince >= RELEASE_MS) {
    pushed = false;
  }
}

EncoderView encoderView() {
  portENTER_CRITICAL(&encoderLock);
  EncoderView v = {false, false, steps, detents, direction, pushed, pushes, missed};
  portEXIT_CRITICAL(&encoderLock);
  v.ga = digitalRead(pin::ENC_GA) == HIGH;
  v.gb = digitalRead(pin::ENC_GB) == HIGH;
  return v;
}

void encoderReset() {
  portENTER_CRITICAL(&encoderLock);
  steps = 0;
  detents = 0;
  direction = 0;
  missed = 0;
  portEXIT_CRITICAL(&encoderLock);
  pushes = 0;
}

// ---------- Water level: Trig 10 us, Echo timed by interrupt (spec "Firmware notes", Water level)

static const uint32_t PING_MS = 250;
static const uint32_t ECHO_TIMEOUT_US = 60000;   // the pulse is 25 ms at most in the spec; some modules hold Echo longer with no target

static volatile bool listening = false;
static volatile int64_t riseUs = 0;
static volatile int64_t fallUs = 0;
static bool pinging = false;
static int64_t pingUs = 0;
static uint32_t pingAt = 0;
static LevelView levelNow = {};

static void IRAM_ATTR onEcho() {
  if (!listening) {
    return;
  }
  const int64_t now = esp_timer_get_time();
  if (gpio_get_level(static_cast<gpio_num_t>(pin::LEVEL_ECHO))) {
    if (riseUs == 0) {
      riseUs = now;
    }
  } else if (riseUs != 0 && fallUs == 0) {
    fallUs = now;
  }
}

static void levelUpdate(uint32_t now) {
  if (!pinging) {
    if (now - pingAt < PING_MS) {
      return;
    }
    pingAt = now;
    noInterrupts();
    riseUs = 0;
    fallUs = 0;
    interrupts();
    digitalWrite(pin::LEVEL_TRIG, HIGH);
    delayMicroseconds(10);
    digitalWrite(pin::LEVEL_TRIG, LOW);
    delayMicroseconds(2);   // the wires of Trig and Echo are side by side: Echo is ignored until Trig is over
    listening = true;
    pingUs = esp_timer_get_time();
    pinging = true;
    return;
  }
  noInterrupts();
  const int64_t rise = riseUs, fall = fallUs;
  interrupts();
  if (fall != 0) {
    levelNow.state = LevelView::State::OK;
    levelNow.echoUs = static_cast<uint32_t>(fall - rise);
    levelNow.mm = levelNow.echoUs * cfg::SOUND_MM_PER_US / 2.0f;
    levelNow.good++;
  } else if (esp_timer_get_time() - pingUs > ECHO_TIMEOUT_US) {
    levelNow.state = rise == 0 ? LevelView::State::NO_ECHO : LevelView::State::TOO_LONG;
    levelNow.echoUs = 0;
    levelNow.mm = 0.0f;
    levelNow.failed++;
  } else {
    return;
  }
  listening = false;
  pinging = false;
}

const LevelView &levelView() { return levelNow; }

// ----------

void sensorsStart() {
  started = true;
  flowStart();

  encoderState = static_cast<uint8_t>((digitalRead(pin::ENC_GA) << 1) | digitalRead(pin::ENC_GB));
  sinceRest = 0;
  attachInterrupt(digitalPinToInterrupt(pin::ENC_GA), onEncoder, CHANGE);
  attachInterrupt(digitalPinToInterrupt(pin::ENC_GB), onEncoder, CHANGE);

  digitalWrite(pin::LEVEL_TRIG, LOW);
  pinMode(pin::LEVEL_TRIG, OUTPUT);
  pinging = false;
  pingAt = millis();
  attachInterrupt(digitalPinToInterrupt(pin::LEVEL_ECHO), onEcho, CHANGE);
}

void sensorsStop() {
  if (started) {
    detachInterrupt(digitalPinToInterrupt(pin::ENC_GA));
    detachInterrupt(digitalPinToInterrupt(pin::ENC_GB));
    detachInterrupt(digitalPinToInterrupt(pin::LEVEL_ECHO));
    pcnt_counter_pause(FLOW_UNITS[0]);
    pcnt_counter_pause(FLOW_UNITS[1]);
  }
  started = false;
  listening = false;
  pushed = false;
  levelNow = {};
  flow[0].hertz = flow[1].hertz = 0.0f;
}

void sensorsUpdate(uint32_t now) {
  if (!started) {
    return;
  }
  flowUpdate(now);
  pushUpdate(now);
  levelUpdate(now);
}
