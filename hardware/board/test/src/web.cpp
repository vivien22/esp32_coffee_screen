#include "web.h"
#include <Arduino.h>
#include <WebServer.h>
#include <math.h>
#include <stdarg.h>
#include "ads1115.h"
#include "board_config.h"
#include "display.h"
#include "event_log.h"
#include "guard.h"
#include "i2c_task.h"
#include "max31865.h"
#include "net.h"
#include "page.h"
#include "pins.h"
#include "sensors.h"

// The server of the Arduino core serves one connection at a time and waits 5 s for the request on each. Browsers open spare
// connections with nothing in them: one of these would silence the heartbeat and disarm. An empty connection is dropped sooner here.
class BoardServer : public WebServer {
  public:
    using WebServer::WebServer;
    void update() {
      if (_currentStatus == HC_WAIT_READ && !_currentClient.available() && millis() - _statusChange > EMPTY_MS) {
        _currentClient = WiFiClient();
        _currentStatus = HC_NONE;
      }
      handleClient();
    }
  private:
    static const uint32_t EMPTY_MS = 150;
};
static BoardServer server(80);
static const char *resetReason = "?";

static const uint32_t LOOP_WINDOW_MS = 5000;
static uint32_t loopMax = 0, loopMaxBefore = 0, loopWindowAt = 0;

// ---------- JSON, in a fixed buffer

static char buffer[8192];
static size_t used = 0;

static void add(const char *format, ...) __attribute__((format(printf, 1, 2)));
static void add(const char *format, ...) {
  if (used >= sizeof(buffer) - 1) {
    return;
  }
  va_list arguments;
  va_start(arguments, format);
  const int n = vsnprintf(buffer + used, sizeof(buffer) - used, format, arguments);
  va_end(arguments);
  if (n > 0) {
    used += static_cast<size_t>(n);
  }
}
// Drops the comma after the last element, then closes
static void close(const char *end) {
  if (used > 0 && used < sizeof(buffer) && buffer[used - 1] == ',') {
    used--;
  }
  add("%s", end);
}
static const char *yes(bool value) { return value ? "true" : "false"; }
static void addNumber(const char *key, float value, bool valid, int decimals) {
  if (valid && isfinite(value)) {
    add("\"%s\":%.*f,", key, decimals, static_cast<double>(value));
  } else {
    add("\"%s\":null,", key);
  }
}
static unsigned long ul(uint32_t value) { return value; }

static void sendBuffer() {
  server.sendHeader("Cache-Control", "no-store");
  if (used >= sizeof(buffer)) {
    server.send(500, "text/plain", "answer too long");
    return;
  }
  server.send(200, "application/json", buffer);
}

static void reply(bool ok, const char *error) {
  used = 0;
  add("{\"ok\":%s,\"error\":\"%s\"}", yes(ok), error);
  sendBuffer();
}

static uint32_t argument(const char *name) { return strtoul(server.arg(name).c_str(), nullptr, 10); }

// ---------- State

static void addAdc(const I2cView &i2c) {
  static const struct { const char *name; float divider; } CHANNELS[4] = {
      {"A0 pressure (J6)", cfg::DIVIDER_A0}, {"A1 +5 V rail", cfg::DIVIDER_A1},
      {"A2 3.3 V input (J12)", cfg::DIVIDER_A2}, {"A3 5 V input (J12)", cfg::DIVIDER_A3}};
  add("\"adc\":{\"present\":%s,\"ch\":[", yes(i2c.adsPresent));
  for (uint8_t i = 0; i < 4; i++) {
    add("{\"name\":\"%s\",\"raw\":%d,", CHANNELS[i].name, i2c.adsRaw[i]);
    addNumber("pin", i2c.adsVolts[i], i2c.adsReady, 4);
    addNumber("volts", i2c.adsVolts[i] / CHANNELS[i].divider, i2c.adsReady, 3);
    addNumber("divider", CHANNELS[i].divider, true, 4);
    close("},");
  }
  close("],");
  const Pressure pressure = pressureFrom(i2c.adsReady, i2c.adsVolts[0], i2c.adsVolts[1]);
  addNumber("bar", pressure.bar, pressure.state == Pressure::State::OK, 2);
  addNumber("ratio", pressure.ratio, pressure.ratio != 0.0f, 3);
  add("\"pressure\":\"%s\"},", pressureText(pressure.state));
}

static void addInputs(const I2cView &i2c, bool rail) {
  add("\"int\":{\"low\":%s,\"count\":%lu},\"inputs\":[", yes(i2c.intLow), ul(i2c.intCount));
  for (const PinRow &row : PIN_TABLE) {
    if (row.dir != Dir::IN || row.active == Active::NONE) {
      continue;
    }
    const bool expander = row.chip == Chip::AW9523;
    const bool known = expander ? i2c.awPresent : rail;
    const bool high = expander ? (i2c.awLevels >> row.number) & 1 : digitalRead(row.number) == HIGH;
    const bool active = high == (row.active == Active::HIGH_LEVEL);
    add("{\"name\":\"%s\",\"at\":\"%s\",\"level\":%s,\"text\":\"%s\",", row.signal, row.connector,
        !known ? "null" : high ? "1" : "0", !known ? "absent" : active ? row.whenActive : "-");
    if (expander) {
      add("\"changes\":%lu,", ul(i2c.awChanges[row.number]));
    }
    close("},");
  }
  close("],");
}

static void addOutputs(const GuardView &guard, const I2cView &i2c) {
  static const uint8_t AW_BITS[2] = {pin::AW_SPARE_OUT1, pin::AW_SPARE_OUT2};
  static const char *const CONNECTORS[OUT_COUNT] = {"TB2", "TB3", "TB4", "TB9", "TB10", "J9"};
  add("\"outputs\":[");
  for (uint8_t i = 0; i < OUT_COUNT; i++) {
    const OutputLimits &limits = OUTPUT_LIMITS[i];
    const bool available = limits.ssr ? guard.rail : i == OUT_DIMMER ? i2c.dimmerUsable : i2c.awPresent;
    const char *pad = "null";
    if (limits.ssr) {
      pad = guardSsrPad(i) ? "1" : "0";
    } else if (i != OUT_DIMMER && i2c.awPresent) {
      pad = (i2c.awLevels >> AW_BITS[i - OUT_SPARE1]) & 1 ? "1" : "0";
    }
    add("{\"key\":\"%s\",\"name\":\"%s\",\"at\":\"%s\",\"on\":%s,\"left\":%lu,\"def\":%lu,\"max\":%lu,\"pad\":%s,\"available\":%s},",
        limits.key, limits.name, CONNECTORS[i], yes(guard.on[i]), ul(guard.remainingMs[i]), ul(limits.defaultMs), ul(limits.maxMs),
        pad, yes(available));
  }
  close("],");
}

static void addTemperature() {
  static const char *const FAULTS[8] = {nullptr, nullptr, "over/under voltage", "RTDIN- low (FORCE- open)", "REFIN- low (FORCE- open)",
                                        "REFIN- high", "RTD low (short)", "RTD high (open)"};
  const RtdView &rtd = rtdView();
  const bool read = rtd.present && rtd.readings > 0;
  add("\"rtd\":{\"present\":%s,\"valid\":%s,\"raw\":%u,\"wires\":\"%s\",", yes(rtd.present), yes(rtd.valid), rtd.raw,
      cfg::RTD_THREE_WIRE ? "3" : "2 or 4");
  addNumber("ohms", rtd.ohms, read, 2);
  addNumber("celsius", rtd.celsius, rtd.valid, 2);
  addNumber("rref", cfg::RTD_RREF, true, 1);
  add("\"bits\":%u,\"faults\":[", rtd.faults);
  for (uint8_t i = 2; i < 8; i++) {
    if (rtd.faults & (1u << i)) {
      add("\"%s\",", FAULTS[i]);
    }
  }
  close("]},");
}

static void addSensors(bool rail) {
  static const char *const NAMES[2] = {"In (J7)", "Out (J8)"};
  static const float PER_ML[2] = {cfg::FLOW_IN_PULSES_PER_ML, cfg::FLOW_OUT_PULSES_PER_ML};
  add("\"flow\":[");
  for (uint8_t i = 0; i < 2; i++) {
    const FlowView f = flowView(i);
    add("{\"name\":\"%s\",\"pulses\":%lu,\"level\":%s,", NAMES[i], ul(f.pulses), !rail ? "null" : f.level ? "1" : "0");
    addNumber("hz", f.hertz, rail, 1);
    addNumber("ml", f.pulses / PER_ML[i], true, 1);
    addNumber("mls", f.hertz / PER_ML[i], rail, 2);
    close("},");
  }
  close("],");

  const EncoderView e = encoderView();
  add("\"encoder\":{\"present\":%s,\"ga\":%d,\"gb\":%d,\"steps\":%ld,\"detents\":%ld,\"direction\":%d,\"pushed\":%s,\"pushes\":%lu,"
      "\"missed\":%lu},", yes(rail), e.ga, e.gb, static_cast<long>(e.steps), static_cast<long>(e.detents), e.direction, yes(e.pushed),
      ul(e.pushes), ul(e.missed));

  static const char *const STATES[4] = {"not measured", "ok", "timeout: no echo pulse (sensor absent?)", "timeout: nothing in range"};
  const LevelView &l = levelView();
  add("\"level\":{\"text\":\"%s\",\"good\":%lu,\"failed\":%lu,", STATES[static_cast<uint8_t>(l.state)], ul(l.good), ul(l.failed));
  const bool ok = l.state == LevelView::State::OK;
  addNumber("us", l.echoUs, ok, 0);
  addNumber("mm", l.mm, ok, 1);
  close("},");
}

static void addI2c(const I2cView &i2c) {
  add("\"scan\":{\"busy\":%s,\"count\":%lu,\"stuck\":%s,\"errors\":%lu,\"found\":[", yes(i2c.scanning), ul(i2c.scans),
      yes(i2c.busStuck), ul(i2c.errors));
  for (uint8_t a = 0x08; a <= 0x77; a++) {
    if (i2c.found[a / 8] & (1u << (a % 8))) {
      add("%u,", a);
    }
  }
  close("]},");
  static const char *const KEYS[DimmerLink::VALUE_COUNT] = {"status", "error", "version", "level", "hz", "curve", "calibrated"};
  add("\"dimmer\":{\"present\":%s,\"usable\":%s,\"asked\":%u,", yes(i2c.dimmerPresent), yes(i2c.dimmerUsable), i2c.dimmerAsked);
  for (uint8_t i = 0; i < DimmerLink::VALUE_COUNT; i++) {
    if (i2c.dimmerValues[i] >= 0) {
      add("\"%s\":%d,", KEYS[i], i2c.dimmerValues[i]);
    } else {
      add("\"%s\":null,", KEYS[i]);
    }
  }
  close("},");
}

// The page asks for the state several times a second; with its token, the request is its heartbeat
static void onState() {
  if (server.hasArg("t")) {
    guardHeartbeat(argument("t"));
  }
  const GuardView guard = guardView();
  const I2cView i2c = i2cView();
  used = 0;
  add("{\"build\":\"" __DATE__ " " __TIME__ "\",\"uptime\":%lu,\"reset\":\"%s\",\"heap\":%lu,\"mode\":\"%s\",\"ip\":\"%s\",\"rssi\":%d,",
      ul(millis()), resetReason, ul(ESP.getFreeHeap()), netMode(), netAddress(), netRssi());
  addNumber("loop", max(loopMax, loopMaxBefore) / 1000.0f, true, 1);
  addNumber("chip", temperatureRead(), true, 1);
  add("\"rail\":%s,\"armed\":%s,\"armLeft\":%lu,\"log\":%lu,", yes(guard.rail), yes(guard.armed), ul(guard.armLeftMs), ul(logLast()));
  addAdc(i2c);
  addInputs(i2c, guard.rail);
  addOutputs(guard, i2c);
  addTemperature();
  addSensors(guard.rail);
  addI2c(i2c);
  add("\"display\":{\"started\":%s,\"pattern\":\"%s\",\"backlight\":%u}}", yes(displayStarted()), displayPatternName(),
      displayBacklightPercent());
  sendBuffer();
}

// Log lines after "since", as many as fit. The texts are written by this program: no quote nor backslash in them.
static void onLog() {
  uint32_t number = argument("since");
  const uint32_t newest = logLast();
  if (number > newest) {
    number = 0;   // the board restarted
  }
  if (newest - number > LOG_LINES) {
    number = newest - LOG_LINES;
  }
  used = 0;
  add("[");
  LogLine line;
  while (number < newest && used < sizeof(buffer) - LOG_LENGTH - 64) {
    number++;
    if (logGet(number, line)) {
      add("{\"n\":%lu,\"ms\":%lu,\"text\":\"%s\"},", ul(line.number), ul(line.ms), line.text);
    }
  }
  close("]");
  sendBuffer();
}

// ---------- Commands (POST)

static void onArm() {
  uint32_t token;
  const Refusal refusal = guardArm(token);
  guardLogEvents();
  if (refusal != Refusal::OK) {
    logf("Arm refused: %s", refusalText(refusal));
    reply(false, refusalText(refusal));
    return;
  }
  logf("ARMED for %lu s", ul(cfg::ARM_MS / 1000));
  used = 0;
  add("{\"ok\":true,\"token\":%lu}", ul(token));
  sendBuffer();
}

static void onAllOff() {
  guardAllOff(OffReason::ALL_OFF);
  logf("ALL OFF asked by the page");
  reply(true, "");
}

static void onDisarm() {
  guardAllOff(OffReason::DISARM);
  reply(true, "");
}

static void onOutput() {
  const String key = server.arg("o");
  uint8_t output = 0;
  while (output < OUT_COUNT && key != OUTPUT_LIMITS[output].key) {
    output++;
  }
  const uint32_t ms = argument("ms");
  const uint32_t level = argument("level");
  const bool noTemperature = argument("notemp") == 1;
  const Refusal refusal = guardRequest(output, argument("t"), ms, level > 100 ? 0 : static_cast<uint8_t>(level), noTemperature);
  const char *name = output < OUT_COUNT ? OUTPUT_LIMITS[output].name : "?";
  if (refusal == Refusal::OK) {
    if (output == OUT_DIMMER) {
      logf("%s ON at %lu %% for %lu ms", name, ul(level), ul(ms));
    } else {
      logf("%s ON for %lu ms%s", name, ul(ms), output == OUT_BOILER && noTemperature ? " (without a temperature)" : "");
    }
  } else {
    logf("%s refused: %s", name, refusalText(refusal));
  }
  reply(refusal == Refusal::OK, refusal == Refusal::OK ? "" : refusalText(refusal));
}

static void onDisplay() {
  if (!displayStarted()) {
    reply(false, "3V3P absent: display not started");
    return;
  }
  if (server.hasArg("light")) {
    const uint32_t percent = argument("light");
    displayBacklight(percent > 100 ? 100 : static_cast<uint8_t>(percent));
    logf("Backlight %u %%", displayBacklightPercent());
  }
  if (server.hasArg("pattern")) {
    if (!displayPattern(server.arg("pattern").c_str())) {
      reply(false, "unknown pattern");
      return;
    }
    logf("Display: %s", displayPatternName());
  }
  reply(true, "");
}

static void onReset() {
  const String what = server.arg("what");
  if (what == "flow") {
    flowReset();
    logf("Flow counters reset");
  } else if (what == "encoder") {
    encoderReset();
    logf("Encoder counters reset");
  } else if (what == "inputs") {
    i2cClearChanges();
    logf("Input change counters reset");
  } else {
    reply(false, "unknown counter");
    return;
  }
  reply(true, "");
}

static void onScan() {
  if (!guardRail()) {
    reply(false, "3V3P absent: no bus to scan");
    return;
  }
  i2cRequestScan();
  logf("I2C scan asked");
  reply(true, "");
}

void webStart() {
  server.on("/", HTTP_GET, [] { server.send_P(200, "text/html; charset=utf-8", PAGE); });
  server.on("/state", HTTP_GET, onState);
  server.on("/log", HTTP_GET, onLog);
  server.on("/arm", HTTP_POST, onArm);
  server.on("/disarm", HTTP_POST, onDisarm);
  server.on("/alloff", HTTP_POST, onAllOff);
  server.on("/out", HTTP_POST, onOutput);
  server.on("/display", HTTP_POST, onDisplay);
  server.on("/reset", HTTP_POST, onReset);
  server.on("/scan", HTTP_POST, onScan);
  server.onNotFound([] { server.send(404, "text/plain", "not found"); });
  server.begin();
}

void webUpdate() { server.update(); }
void webSetResetReason(const char *text) { resetReason = text; }

void webLoopTime(uint32_t now, uint32_t us) {
  if (now - loopWindowAt >= LOOP_WINDOW_MS) {
    loopWindowAt = now;
    loopMaxBefore = loopMax;
    loopMax = 0;
  }
  loopMax = max(loopMax, us);
}
