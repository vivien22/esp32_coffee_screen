// SafetyCore: the rules that decide whether an output may be on. Pure logic, no Arduino: tested on the PC (host/test_safety.cpp).
// Not thread-safe: guard.cpp puts a lock around it.
//
//   - Nothing can be switched on unless armed. Arming gives a token to ONE page; it ends after armMs, or when that page is silent
//     for heartbeatMs. Whatever ends the arming switches every output off.
//   - A command carries a hold time. The output goes off by itself when it is over. A command to an output that is already on is
//     refused, so a hold time cannot be stretched, and each output rests between two pulses.
//   - One SSR at a time. The dimmer may be on with the pump SSR: they are in series (spec "J9 (pump dimmer)").
#pragma once

#include <stdint.h>

enum Output : uint8_t { OUT_PUMP, OUT_BOILER, OUT_VALVE, OUT_SPARE1, OUT_SPARE2, OUT_DIMMER, OUT_COUNT };

struct OutputLimits {
  const char *key;     // the name in the commands of the page
  const char *name;
  uint32_t defaultMs;
  uint32_t maxMs;
  uint32_t restMs;     // off for at least this long between two pulses
  bool ssr;
};
extern const OutputLimits OUTPUT_LIMITS[OUT_COUNT];
constexpr uint32_t MIN_HOLD_MS = 20;

enum class Refusal : uint8_t {
  OK, UNKNOWN_OUTPUT, NO_RAIL, DISARMED, NOT_YOUR_ARMING, BAD_HOLD, BAD_LEVEL, ALREADY_ON, RESTING, OTHER_SSR_ON, DEVICE_ABSENT,
  NO_TEMPERATURE, TOO_HOT
};
enum class OffReason : uint8_t {
  HOLD_OVER, ALL_OFF, DISARM, REARMED, ARM_EXPIRED, HEARTBEAT_LOST, I2C_ERROR, BUS_STALLED, RAIL_LOST, TEMPERATURE
};
enum class BoilerTemp : uint8_t { UNKNOWN, OK, HOT };   // UNKNOWN: module absent, probe fault, not read yet

const char *refusalText(Refusal refusal);
const char *offReasonText(OffReason reason);

struct SafetyTimes {
  uint32_t armMs;
  uint32_t heartbeatMs;
  uint32_t busStallMs;
};

struct SafetyEvent {
  enum Kind : uint8_t { OUTPUT_OFF, DISARMED } kind;
  Output output;       // OUTPUT_OFF only
  OffReason reason;
  uint32_t onMs;       // OUTPUT_OFF: how long it was on
};

class SafetyCore {
  public:
    explicit SafetyCore(const SafetyTimes &times) : times_(times) {}

    // ---- commands
    Refusal arm(uint32_t token, uint32_t now);   // token: not 0, chosen by the caller
    void heartbeat(uint32_t token, uint32_t now);
    // allowNoTemperature: the user says there is no PT100 on the bench; it does not lift the TOO_HOT rule
    Refusal request(uint8_t output, uint32_t token, uint32_t holdMs, uint8_t level, bool allowNoTemperature, uint32_t now);
    void allOff(OffReason reason, uint32_t now); // every output off AND disarmed

    // ---- what the hardware says
    void setRail(bool present, uint32_t now);    // 3V3P, the supply of the modules
    void setDevice(uint8_t output, bool present) { if (output < OUT_COUNT) out_[output].device = present; }
    void setBoilerTemp(BoilerTemp state) { boilerTemp_ = state; }
    void busAlive(uint32_t now) { busAt_ = now; busStarted_ = true; }

    // Every few ms: applies every rule
    void tick(uint32_t now);

    // ---- state
    bool isOn(uint8_t output) const { return output < OUT_COUNT && out_[output].on; }
    uint8_t dimmerLevel() const { return out_[OUT_DIMMER].on ? level_ : 0; }
    uint32_t remainingMs(uint8_t output, uint32_t now) const;
    bool armed() const { return armed_; }
    bool rail() const { return rail_; }
    uint32_t armLeftMs(uint32_t now) const;
    bool takeEvent(SafetyEvent &event);          // the oldest event not taken yet

  private:
    struct State {
      bool on = false;
      bool device = false;
      bool everOn = false;
      uint32_t onAt = 0;
      uint32_t holdMs = 0;
      uint32_t offAt = 0;
    };
    void switchOff(uint8_t output, OffReason reason, uint32_t now);
    void push(const SafetyEvent &event);

    const SafetyTimes times_;
    State out_[OUT_COUNT];
    uint8_t level_ = 0;
    bool boilerNoTemperature_ = false;
    BoilerTemp boilerTemp_ = BoilerTemp::UNKNOWN;

    bool armed_ = false;
    uint32_t token_ = 0;
    uint32_t armedAt_ = 0;
    uint32_t heartbeatAt_ = 0;
    bool rail_ = false;
    bool busStarted_ = false;
    uint32_t busAt_ = 0;

    static constexpr uint8_t EVENTS = 16;
    SafetyEvent events_[EVENTS];
    uint8_t eventFirst_ = 0;
    uint8_t eventCount_ = 0;
};
