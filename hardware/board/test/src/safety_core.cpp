#include "safety_core.h"

// Hold times and rests: choices of this program (the spec gives none), repeated in README.md
const OutputLimits OUTPUT_LIMITS[OUT_COUNT] = {
    // key       name              default  max    rest   ssr
    {"pump",   "Pump SSR",        500,     5000,  1000,  true},
    {"boiler", "Boiler SSR",      500,     3000,  10000, true},
    {"valve",  "Valve SSR",       500,     5000,  1000,  true},
    {"spare1", "Spare output 1",  500,     10000, 1000,  false},
    {"spare2", "Spare output 2",  500,     10000, 1000,  false},
    {"dimmer", "Dimmer",          1000,    5000,  1000,  false},
};

const char *refusalText(Refusal refusal) {
  switch (refusal) {
    case Refusal::OK: return "ok";
    case Refusal::UNKNOWN_OUTPUT: return "unknown output";
    case Refusal::NO_RAIL: return "3V3P absent: the modules have no supply";
    case Refusal::DISARMED: return "not armed";
    case Refusal::NOT_YOUR_ARMING: return "armed by another page";
    case Refusal::BAD_HOLD: return "hold time out of range";
    case Refusal::BAD_LEVEL: return "level must be 1 to 100 %";
    case Refusal::ALREADY_ON: return "already on";
    case Refusal::RESTING: return "resting after the last pulse";
    case Refusal::OTHER_SSR_ON: return "another SSR is on";
    case Refusal::DEVICE_ABSENT: return "its I2C module is absent or not ready";
    case Refusal::NO_TEMPERATURE: return "no valid temperature";
    case Refusal::TOO_HOT: return "boiler too hot for a test";
  }
  return "?";
}

const char *offReasonText(OffReason reason) {
  switch (reason) {
    case OffReason::HOLD_OVER: return "hold time over";
    case OffReason::ALL_OFF: return "ALL OFF";
    case OffReason::DISARM: return "disarmed by the page";
    case OffReason::REARMED: return "armed again";
    case OffReason::ARM_EXPIRED: return "arming expired";
    case OffReason::HEARTBEAT_LOST: return "page silent";
    case OffReason::I2C_ERROR: return "I2C error";
    case OffReason::BUS_STALLED: return "I2C task stalled";
    case OffReason::RAIL_LOST: return "3V3P lost";
    case OffReason::TEMPERATURE: return "boiler temperature invalid or too high";
  }
  return "?";
}

void SafetyCore::push(const SafetyEvent &event) {
  if (eventCount_ == EVENTS) {   // nobody reads them: the oldest goes
    eventFirst_ = (eventFirst_ + 1) % EVENTS;
    eventCount_--;
  }
  events_[(eventFirst_ + eventCount_) % EVENTS] = event;
  eventCount_++;
}

bool SafetyCore::takeEvent(SafetyEvent &event) {
  if (eventCount_ == 0) {
    return false;
  }
  event = events_[eventFirst_];
  eventFirst_ = (eventFirst_ + 1) % EVENTS;
  eventCount_--;
  return true;
}

void SafetyCore::switchOff(uint8_t output, OffReason reason, uint32_t now) {
  State &o = out_[output];
  if (!o.on) {
    return;
  }
  o.on = false;
  o.offAt = now;
  push({SafetyEvent::OUTPUT_OFF, static_cast<Output>(output), reason, now - o.onAt});
}

void SafetyCore::allOff(OffReason reason, uint32_t now) {
  for (uint8_t i = 0; i < OUT_COUNT; i++) {
    switchOff(i, reason, now);
  }
  if (armed_) {
    armed_ = false;
    push({SafetyEvent::DISARMED, OUT_COUNT, reason, 0});
  }
  token_ = 0;
}

Refusal SafetyCore::arm(uint32_t token, uint32_t now) {
  if (!rail_) {
    return Refusal::NO_RAIL;
  }
  if (token == 0) {
    return Refusal::NOT_YOUR_ARMING;
  }
  if (armed_) {
    allOff(OffReason::REARMED, now);
  }
  armed_ = true;
  token_ = token;
  armedAt_ = now;
  heartbeatAt_ = now;
  return Refusal::OK;
}

void SafetyCore::heartbeat(uint32_t token, uint32_t now) {
  if (armed_ && token == token_) {
    heartbeatAt_ = now;
  }
}

Refusal SafetyCore::request(uint8_t output, uint32_t token, uint32_t holdMs, uint8_t level, bool allowNoTemperature, uint32_t now) {
  if (output >= OUT_COUNT) {
    return Refusal::UNKNOWN_OUTPUT;
  }
  tick(now);   // a command that arrives late (Wi-Fi) must not get in before an expiry is noticed
  const OutputLimits &limits = OUTPUT_LIMITS[output];
  State &o = out_[output];
  if (!rail_) {
    return Refusal::NO_RAIL;
  }
  if (!armed_) {
    return Refusal::DISARMED;
  }
  if (token != token_) {
    return Refusal::NOT_YOUR_ARMING;
  }
  if (holdMs < MIN_HOLD_MS || holdMs > limits.maxMs) {
    return Refusal::BAD_HOLD;
  }
  if (output == OUT_DIMMER && (level < 1 || level > 100)) {
    return Refusal::BAD_LEVEL;
  }
  if (o.on) {
    return Refusal::ALREADY_ON;
  }
  if (!limits.ssr && !o.device) {
    return Refusal::DEVICE_ABSENT;
  }
  if (o.everOn && now - o.offAt < limits.restMs) {
    return Refusal::RESTING;
  }
  if (limits.ssr) {
    for (uint8_t i = 0; i < OUT_COUNT; i++) {
      if (OUTPUT_LIMITS[i].ssr && out_[i].on) {
        return Refusal::OTHER_SSR_ON;
      }
    }
  }
  if (output == OUT_BOILER) {
    if (boilerTemp_ == BoilerTemp::HOT) {
      return Refusal::TOO_HOT;
    }
    if (boilerTemp_ == BoilerTemp::UNKNOWN && !allowNoTemperature) {
      return Refusal::NO_TEMPERATURE;
    }
    boilerNoTemperature_ = allowNoTemperature;
  }
  if (output == OUT_DIMMER) {
    level_ = level;
  }
  o.on = true;
  o.everOn = true;
  o.onAt = now;
  o.holdMs = holdMs;
  return Refusal::OK;
}

void SafetyCore::setRail(bool present, uint32_t now) {
  rail_ = present;
  if (!present) {
    allOff(OffReason::RAIL_LOST, now);
  }
}

void SafetyCore::tick(uint32_t now) {
  for (uint8_t i = 0; i < OUT_COUNT; i++) {
    if (out_[i].on && now - out_[i].onAt >= out_[i].holdMs) {
      switchOff(i, OffReason::HOLD_OVER, now);
    }
  }
  if (out_[OUT_BOILER].on &&
      (boilerTemp_ == BoilerTemp::HOT || (boilerTemp_ == BoilerTemp::UNKNOWN && !boilerNoTemperature_))) {
    switchOff(OUT_BOILER, OffReason::TEMPERATURE, now);
  }
  if (!armed_) {
    return;
  }
  if (now - heartbeatAt_ >= times_.heartbeatMs) {
    allOff(OffReason::HEARTBEAT_LOST, now);
  } else if (now - armedAt_ >= times_.armMs) {
    allOff(OffReason::ARM_EXPIRED, now);
  } else if (!busStarted_ || now - busAt_ >= times_.busStallMs) {
    allOff(OffReason::BUS_STALLED, now);
  }
}

uint32_t SafetyCore::remainingMs(uint8_t output, uint32_t now) const {
  if (!isOn(output)) {
    return 0;
  }
  const uint32_t on = now - out_[output].onAt;
  return on >= out_[output].holdMs ? 0 : out_[output].holdMs - on;
}

uint32_t SafetyCore::armLeftMs(uint32_t now) const {
  const uint32_t since = now - armedAt_;
  return !armed_ || since >= times_.armMs ? 0 : times_.armMs - since;
}
