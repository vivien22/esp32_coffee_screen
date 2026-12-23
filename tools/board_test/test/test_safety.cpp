// Host test of SafetyCore: every rule that switches an output off, and every refusal.
#include "safety_core.h"
#include <stdio.h>

static int failures = 0;
static int checks = 0;
#define CHECK(c) do { checks++; if (!(c)) { failures++; printf("FAIL line %d: %s\n", __LINE__, #c); } } while (0)

static const SafetyTimes TIMES = {60000, 1000, 500};
static const uint32_t T = 7;   // the token

struct Bench {
  SafetyCore core{TIMES};
  uint32_t now;
  explicit Bench(uint32_t start = 100000) : now(start) {
    core.setRail(true, now);
    for (uint8_t i = 0; i < OUT_COUNT; i++) core.setDevice(i, true);
    core.setBoilerTemp(BoilerTemp::OK);
    core.busAlive(now);
  }
  // time passes; the page and the I2C task are alive or not
  void run(uint32_t ms, bool page = true, bool bus = true) {
    for (uint32_t i = 0; i < ms; i++) {
      now++;
      if (page) core.heartbeat(T, now);
      if (bus) core.busAlive(now);
      core.tick(now);
    }
  }
  Refusal ask(uint8_t out, uint32_t ms, uint8_t level = 50, bool noTemp = false, uint32_t token = T) {
    return core.request(out, token, ms, level, noTemp, now);
  }
  bool anyOn() const { for (uint8_t i = 0; i < OUT_COUNT; i++) if (core.isOn(i)) return true; return false; }
  bool sawOff(OffReason reason) { SafetyEvent e; bool seen = false; while (core.takeEvent(e)) seen |= e.reason == reason; return seen; }
};

int main() {
  { Bench b;   // nothing without arming
    for (uint8_t i = 0; i < OUT_COUNT; i++) CHECK(b.ask(i, 100) == Refusal::DISARMED);
    CHECK(!b.anyOn()); CHECK(b.core.dimmerLevel() == 0); }

  for (uint8_t i = 0; i < OUT_COUNT; i++) {   // hold time: exact, bounded, not stretchable, then a rest
    Bench b;
    const OutputLimits &l = OUTPUT_LIMITS[i];
    CHECK(l.defaultMs <= l.maxMs);
    b.core.arm(T, b.now);
    CHECK(b.ask(i, 0) == Refusal::BAD_HOLD);
    CHECK(b.ask(i, l.maxMs + 1) == Refusal::BAD_HOLD);
    CHECK(b.ask(i, 0xFFFFFFFFu) == Refusal::BAD_HOLD);
    CHECK(b.ask(i, l.maxMs) == Refusal::OK);
    b.run(l.maxMs - 1);
    CHECK(b.core.isOn(i)); CHECK(b.core.remainingMs(i, b.now) == 1);
    CHECK(b.ask(i, l.maxMs) == Refusal::ALREADY_ON);
    b.run(1);
    CHECK(!b.core.isOn(i)); CHECK(b.sawOff(OffReason::HOLD_OVER)); CHECK(b.core.armed());
    CHECK(b.ask(i, 100) == Refusal::RESTING);
    b.run(l.restMs);
    CHECK(b.ask(i, 100) == Refusal::OK);
  }

  { Bench b;   // the page goes silent
    b.core.arm(T, b.now); CHECK(b.ask(OUT_PUMP, 5000) == Refusal::OK); CHECK(b.ask(OUT_DIMMER, 5000, 80) == Refusal::OK);
    CHECK(b.core.dimmerLevel() == 80);
    b.run(999, false); CHECK(b.anyOn());
    b.run(1, false); CHECK(!b.anyOn()); CHECK(!b.core.armed()); CHECK(b.core.dimmerLevel() == 0);
    CHECK(b.sawOff(OffReason::HEARTBEAT_LOST));
    b.core.heartbeat(T, b.now); CHECK(!b.core.armed()); }        // a late heartbeat does not arm again

  { Bench b;   // a command that comes after a silence, before any tick, is refused
    b.core.arm(T, b.now); b.now += 1500; b.core.busAlive(b.now);
    CHECK(b.ask(OUT_PUMP, 100) == Refusal::DISARMED); }

  { Bench b;   // the heartbeat of another page does not count, nor its commands
    b.core.arm(T, b.now); CHECK(b.ask(OUT_PUMP, 100, 0, false, 99) == Refusal::NOT_YOUR_ARMING);
    for (int i = 0; i < 1000; i++) { b.now++; b.core.busAlive(b.now); b.core.heartbeat(99, b.now); b.core.tick(b.now); }
    CHECK(!b.core.armed()); }

  { Bench b;   // the arming expires in the middle of a pulse
    b.core.arm(T, b.now); b.run(59000); CHECK(b.ask(OUT_VALVE, 5000) == Refusal::OK);
    b.run(999); CHECK(b.core.isOn(OUT_VALVE)); b.run(1); CHECK(!b.anyOn()); CHECK(!b.core.armed()); }

  { Bench b;   // the I2C task stalls
    b.core.arm(T, b.now); b.ask(OUT_SPARE1, 5000); b.run(500, true, false);
    CHECK(!b.anyOn()); CHECK(!b.core.armed()); CHECK(b.sawOff(OffReason::BUS_STALLED)); }

  { Bench b;   // one SSR at a time; the dimmer goes with the pump
    b.core.arm(T, b.now); CHECK(b.ask(OUT_PUMP, 1000) == Refusal::OK);
    CHECK(b.ask(OUT_BOILER, 100) == Refusal::OTHER_SSR_ON); CHECK(b.ask(OUT_VALVE, 100) == Refusal::OTHER_SSR_ON);
    CHECK(b.ask(OUT_DIMMER, 100, 30) == Refusal::OK); }

  { Bench b;   // levels, devices, unknown output, rail
    b.core.arm(T, b.now);
    CHECK(b.ask(OUT_DIMMER, 100, 0) == Refusal::BAD_LEVEL); CHECK(b.ask(OUT_DIMMER, 100, 101) == Refusal::BAD_LEVEL);
    b.core.setDevice(OUT_DIMMER, false); CHECK(b.ask(OUT_DIMMER, 100) == Refusal::DEVICE_ABSENT);
    CHECK(b.ask(OUT_COUNT, 100) == Refusal::UNKNOWN_OUTPUT);
    CHECK(b.ask(OUT_PUMP, 1000) == Refusal::OK);
    b.core.setRail(false, b.now); CHECK(!b.anyOn()); CHECK(!b.core.armed());
    CHECK(b.core.arm(T, b.now) == Refusal::NO_RAIL); }

  { Bench b;   // boiler temperature
    b.core.arm(T, b.now); b.core.setBoilerTemp(BoilerTemp::UNKNOWN);
    CHECK(b.ask(OUT_BOILER, 1000) == Refusal::NO_TEMPERATURE);
    CHECK(b.ask(OUT_BOILER, 1000, 0, true) == Refusal::OK); b.run(10); CHECK(b.core.isOn(OUT_BOILER));
    b.core.setBoilerTemp(BoilerTemp::HOT); b.run(1); CHECK(!b.core.isOn(OUT_BOILER));
    b.run(10000); CHECK(b.ask(OUT_BOILER, 1000, 0, true) == Refusal::TOO_HOT);
    b.core.setBoilerTemp(BoilerTemp::OK); CHECK(b.ask(OUT_BOILER, 1000) == Refusal::OK);
    b.core.setBoilerTemp(BoilerTemp::UNKNOWN); b.run(1); CHECK(!b.core.isOn(OUT_BOILER)); }

  { Bench b;   // ALL OFF, arming again
    b.core.arm(T, b.now); b.ask(OUT_PUMP, 1000); b.core.allOff(OffReason::ALL_OFF, b.now);
    CHECK(!b.anyOn()); CHECK(!b.core.armed());
    b.run(1000); b.core.arm(T, b.now); b.ask(OUT_PUMP, 1000); b.core.arm(8, b.now); CHECK(!b.anyOn()); CHECK(b.core.armed()); }

  { Bench b(0xFFFFFF00u);   // the wrap of millis() in the middle of a pulse
    b.core.arm(T, b.now); CHECK(b.ask(OUT_PUMP, 1000) == Refusal::OK);
    b.run(999); CHECK(b.core.isOn(OUT_PUMP)); b.run(1); CHECK(!b.anyOn()); CHECK(b.core.armed()); }

  printf("%d checks, %d failures\n", checks, failures);
  return failures != 0;
}
