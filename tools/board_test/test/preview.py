#!/usr/bin/env python3
"""Shows the page of the board test program without any hardware: python test/preview.py [--absent] [--port 8080]

The page is the real one, read from src/page.h at each load. The board is simulated: same routes, same JSON and same rules as
src/web.cpp and src/safety_core.cpp. The output table, the refusal texts, the pins and the times are read from the sources; the
logic is written again here, so a change of the rules in safety_core.cpp must be repeated in Board.
--absent: the XIAO alone on the USB, no 3V3P and no module.
"""
import argparse
import json
import math
import os
import random
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
LABEL = "PREVIEW - simulated board, no hardware"
BANNER = ('<div style="position:fixed;bottom:0;left:0;right:0;z-index:9;background:#7a1fa2;color:#fff;text-align:center;'
          'font-weight:700;padding:6px">%s</div>' % LABEL)


def source(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return f.read()


def need(pattern, text):
    found = re.findall(pattern, text)
    if not found:
        raise SystemExit("preview.py: the sources changed, nothing matches " + pattern)
    return found


def page():
    html = re.search(r'R"PAGE\((.*)\)PAGE"', source("page.h"), re.S).group(1)
    html = html.replace("<title>", "<title>%s - " % LABEL, 1).replace("<body>", '<body style="padding-bottom:70px">' + BANNER, 1)
    if html.count(LABEL) != 2:
        raise SystemExit("preview.py: the label could not be put in the page")
    return html


CORE = source("safety_core.cpp")
CONFIG = source("board_config.h")
LIMITS = [dict(key=k, name=n, default=int(d), max=int(m), rest=int(r), ssr=s == "true") for k, n, d, m, r, s in
          need(r'\{"(\w+)",\s*"([^"]+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(true|false)\}', CORE)]
REFUSED = dict(need(r'Refusal::(\w+): return "([^"]+)"', CORE))
REASON = dict(need(r'OffReason::(\w+): return "([^"]+)"', CORE))
MIN_HOLD = int(need(r"MIN_HOLD_MS = (\d+)", source("safety_core.h"))[0])
ARM_MS = int(need(r"ARM_MS = (\d+)", CONFIG)[0])
HEARTBEAT_MS = int(need(r"HEARTBEAT_MS = (\d+)", CONFIG)[0])
RREF = float(need(r"RTD_RREF = ([\d.]+)f", CONFIG)[0])
# signal, chip, active level, connector, meaning, of the inputs shown on the page (web.cpp, addInputs)
INPUTS = need(r'\{"([^"]+)", Chip::(\w+), [^"]*?Dir::IN, Active::(HIGH|LOW)_LEVEL, "([^"]+)", "([^"]+)"', source("pins.h"))
LOW_AT_REST = {"Level Echo", "Flow In", "Flow Out", "Machine ON/OFF"}   # the machine is on
PATTERNS = re.findall(r'\{"(\w+)", \w+\}', source("display.cpp"))
CONNECTORS = ["TB2", "TB3", "TB4", "TB9", "TB10", "J9"]
DIVIDER = 12 / 22
LOG_LINES = 80


def unsigned(text):
    """strtoul of the firmware: the digits at the start, 0 without any."""
    m = re.match(r"\s*([+-]?)(\d+)", text)
    if not m:
        return 0
    value = min(int(m.group(2)), 0xFFFFFFFF)
    return -value & 0xFFFFFFFF if m.group(1) == "-" else value


class Board:
    def __init__(self, absent):
        self.lock = threading.RLock()
        self.rail = not absent
        self.start = time.monotonic()
        self.log_lines = []
        self.logged = 0
        self.token = 0
        self.armed = False
        self.armed_at = self.heartbeat_at = 0
        self.out = [dict(on=False, on_at=0, hold=0, off_at=None) for _ in LIMITS]
        self.level = 0
        self.pattern, self.light = "info", 80
        self.scans, self.scan_until = 0, 0
        self.log("Board test, built PREVIEW, reset: power on")
        if self.rail:
            for text in ("3V3P present: starting the modules", "AW9523 found: reset, outputs at 0",
                         "Dimmer found: waiting for ready, then level 0", "ADS1115 found", "MAX31865 found"):
                self.log(text)
        self.log("Page: simulated by test/preview.py")

    def now(self):
        return int((time.monotonic() - self.start) * 1000) + 1500

    def log(self, text):
        self.logged += 1
        self.log_lines = (self.log_lines + [dict(n=self.logged, ms=self.now(), text=text)])[-LOG_LINES:]

    # ---------- The rules of SafetyCore
    def switch_off(self, i, reason, now):
        o = self.out[i]
        if o["on"]:
            o.update(on=False, off_at=now)
            self.log("%s OFF after %d ms: %s" % (LIMITS[i]["name"], now - o["on_at"], REASON[reason]))

    def all_off(self, reason):
        now = self.now()
        for i in range(len(LIMITS)):
            self.switch_off(i, reason, now)
        if self.armed:
            self.armed = False
            self.log("DISARMED: " + REASON[reason])
        self.token = 0

    def tick(self):
        now = self.now()
        for i, o in enumerate(self.out):
            if o["on"] and now - o["on_at"] >= o["hold"]:
                self.switch_off(i, "HOLD_OVER", now)
        if self.armed and now - self.heartbeat_at >= HEARTBEAT_MS:
            self.all_off("HEARTBEAT_LOST")
        elif self.armed and now - self.armed_at >= ARM_MS:
            self.all_off("ARM_EXPIRED")
        if self.scan_until and now >= self.scan_until:
            self.scan_until = 0
            self.scans += 1
            self.log("I2C scan finished")

    def request(self, i, token, hold, level):
        if i is None:
            return "UNKNOWN_OUTPUT"
        self.tick()
        limits, o, now = LIMITS[i], self.out[i], self.now()
        if not self.rail:
            return "NO_RAIL"
        if not self.armed:
            return "DISARMED"
        if token != self.token:
            return "NOT_YOUR_ARMING"
        if not MIN_HOLD <= hold <= limits["max"]:
            return "BAD_HOLD"
        if limits["key"] == "dimmer" and not 1 <= level <= 100:
            return "BAD_LEVEL"
        if o["on"]:
            return "ALREADY_ON"
        if o["off_at"] is not None and now - o["off_at"] < limits["rest"]:
            return "RESTING"
        if limits["ssr"] and any(l["ssr"] and x["on"] for l, x in zip(LIMITS, self.out)):
            return "OTHER_SSR_ON"
        if limits["key"] == "dimmer":
            self.level = level
        o.update(on=True, on_at=now, hold=hold)
        return "OK"

    # ---------- The commands of web.cpp
    @staticmethod
    def reply(error=""):
        return {"ok": not error, "error": error}

    def command(self, path, arg):
        if path == "/arm":
            if not self.rail:
                self.log("Arm refused: " + REFUSED["NO_RAIL"])
                return self.reply(REFUSED["NO_RAIL"])
            if self.armed:
                self.all_off("REARMED")
            self.armed, self.token = True, random.randint(1, 0xFFFFFFFF)
            self.armed_at = self.heartbeat_at = self.now()
            self.log("ARMED for %d s" % (ARM_MS // 1000))
            return {"ok": True, "token": self.token}
        if path == "/disarm":
            self.all_off("DISARM")
            return self.reply()
        if path == "/alloff":
            self.log("ALL OFF asked by the page")
            self.all_off("ALL_OFF")
            return self.reply()
        if path == "/out":
            i = next((n for n, l in enumerate(LIMITS) if l["key"] == arg.get("o", "")), None)
            hold, level = unsigned(arg.get("ms", "")), unsigned(arg.get("level", ""))
            refusal = self.request(i, unsigned(arg.get("t", "")), hold, level)
            name = "?" if i is None else LIMITS[i]["name"]
            if refusal != "OK":
                self.log("%s refused: %s" % (name, REFUSED[refusal]))
                return self.reply(REFUSED[refusal])
            at = " at %d %%" % level if LIMITS[i]["key"] == "dimmer" else ""
            alone = LIMITS[i]["key"] == "boiler" and unsigned(arg.get("notemp", "")) == 1
            self.log("%s ON%s for %d ms%s" % (name, at, hold, " (without a temperature)" if alone else ""))
            return self.reply()
        if path == "/display":
            if not self.rail:
                return self.reply("3V3P absent: display not started")
            if "light" in arg:
                self.light = min(unsigned(arg["light"]), 100)
                self.log("Backlight %d %%" % self.light)
            if "pattern" in arg:
                if arg["pattern"] not in PATTERNS:
                    return self.reply("unknown pattern")
                self.pattern = arg["pattern"]
                self.log("Display: " + self.pattern)
            return self.reply()
        if path == "/reset":
            said = {"flow": "Flow counters reset", "encoder": "Encoder counters reset", "inputs": "Input change counters reset"}
            if arg.get("what") not in said:
                return self.reply("unknown counter")
            self.log(said[arg["what"]])
            return self.reply()
        if path == "/scan":
            if not self.rail:
                return self.reply("3V3P absent: no bus to scan")
            self.scan_until = self.now() + 300
            self.log("I2C scan asked")
            return self.reply()
        return None

    # ---------- The state, key by key as onState() writes it
    def state(self):
        now, r = self.now(), self.rail
        wave = math.sin(now / 7000.0)

        def some(value, digits):
            return round(value, digits) if r else None

        rail5 = 5.01 + 0.004 * wave + random.uniform(-0.002, 0.002)
        signal = rail5 * (0.1003 + random.uniform(-0.0002, 0.0002))   # 0 bar
        volts = [signal, rail5, 0.002, 0.003]
        dividers = [DIVIDER, DIVIDER, 1.0, DIVIDER]
        names = ["A0 pressure (J6)", "A1 +5 V rail", "A2 3.3 V input (J12)", "A3 5 V input (J12)"]
        channels = [dict(name=n, raw=round(v * d / 4.096 * 32768) if r else 0, pin=some(v * d, 4), volts=some(v, 3), divider=round(d, 4))
                    for n, v, d in zip(names, volts, dividers)]
        ratio = signal / rail5

        inputs = []
        for name, chip, active, connector, meaning in INPUTS:
            high = name not in LOW_AT_REST
            text = "absent" if not r else meaning if high == (active == "HIGH") else "-"
            row = dict(name=name, at=connector, level=int(high) if r else None, text=text)
            if chip == "AW9523":
                row["changes"] = 0
            inputs.append(row)

        outputs = []
        for i, (l, o) in enumerate(zip(LIMITS, self.out)):
            pad = None if l["key"] == "dimmer" or (not l["ssr"] and not r) else int(o["on"])
            left = max(0, o["on_at"] + o["hold"] - now) if o["on"] else 0
            outputs.append(dict(key=l["key"], name=l["name"], at=CONNECTORS[i], on=o["on"], left=left, max=l["max"], pad=pad,
                                available=r, **{"def": l["default"]}))

        celsius = 22.4 + 0.15 * wave + random.uniform(-0.03, 0.03)
        ohms = 100 * (1 + 3.9083e-3 * celsius - 5.775e-7 * celsius ** 2)
        echo = 612 + round(3 * wave) + random.randint(-1, 1)
        dimmer = dict(zip(["status", "error", "version", "level", "hz", "curve", "calibrated"],
                          [1, 0, 1, self.level if self.out[5]["on"] else 0, 50, 0, 1] if r else [None] * 7))
        return {
            "build": "PREVIEW, simulated", "uptime": now, "reset": "power on", "heap": 243000 + random.randint(-400, 400),
            "mode": "station", "ip": "127.0.0.1", "rssi": -58 + round(3 * wave) + random.randint(-1, 1),
            "loop": round(random.uniform(3, 6), 1), "chip": round(43 + wave, 1), "rail": r, "armed": self.armed,
            "armLeft": max(0, self.armed_at + ARM_MS - now) if self.armed else 0, "log": self.logged,
            "adc": {"present": r, "ch": channels, "bar": some((ratio - 0.1) / 0.8 * 12, 2), "ratio": some(ratio, 3),
                    "pressure": "ok" if r else "ADS1115 absent"},
            "int": {"low": False, "count": 0}, "inputs": inputs, "outputs": outputs,
            "rtd": {"present": r, "valid": r, "raw": round(ohms / RREF * 32768) if r else 0, "wires": "2 or 4", "ohms": some(ohms, 2),
                    "celsius": some(celsius, 2), "rref": RREF, "bits": 0, "faults": []},
            "flow": [dict(name=n, pulses=0, level=0 if r else None, hz=some(0, 1), ml=0.0, mls=some(0, 2)) for n in ("In (J7)", "Out (J8)")],
            "encoder": {"present": r, "ga": int(r), "gb": int(r), "steps": 0, "detents": 0, "direction": 0, "pushed": False, "pushes": 0,
                        "missed": 0},
            "level": {"text": "ok" if r else "not measured", "good": now // 250 if r else 0, "failed": 0, "us": echo if r else None,
                      "mm": some(echo * 0.343 / 2, 1)},
            "scan": {"busy": self.scan_until != 0, "count": self.scans, "stuck": False, "errors": 0,
                     "found": [0x48, 0x50, 0x58] if self.scans else []},
            "dimmer": dict(present=r, usable=r, asked=self.level if self.out[5]["on"] else 0, **dimmer),
            "display": {"started": r, "pattern": self.pattern, "backlight": self.light},
        }

    def log_since(self, since):
        since = 0 if since > self.logged else since
        return [line for line in self.log_lines if line["n"] > since]


class Handler(BaseHTTPRequestHandler):
    board = None

    def answer(self, code, kind, body):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def handle_request(self, method):
        url = urlsplit(self.path)
        arg = {k: v[0] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
        if method == "GET" and url.path == "/":
            return self.answer(200, "text/html; charset=utf-8", page())
        with self.board.lock:
            result = None
            if method == "GET" and url.path == "/state":
                self.board.tick()
                if self.board.armed and unsigned(arg.get("t", "")) == self.board.token:
                    self.board.heartbeat_at = self.board.now()
                result = self.board.state()
            elif method == "GET" and url.path == "/log":
                result = self.board.log_since(unsigned(arg.get("since", "")))
            elif method == "POST":
                result = self.board.command(url.path, arg)
        if result is None:
            return self.answer(404, "text/plain", "not found")
        return self.answer(200, "application/json", json.dumps(result))

    def do_GET(self):
        self.handle_request("GET")

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        self.handle_request("POST")

    def log_message(self, *_):   # no line per request; under pythonw there is no console at all
        pass


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False   # on Windows, True would let two servers share the port


def ticker(board):
    while True:
        time.sleep(0.01)
        with board.lock:
            board.tick()


def main():
    parser = argparse.ArgumentParser(description="The board test page with a simulated board")
    parser.add_argument("--absent", action="store_true", help="the XIAO alone: no 3V3P, every module absent")
    parser.add_argument("--port", type=int, default=8080)
    options = parser.parse_args()
    page()   # fails now rather than at the first load
    Handler.board = Board(options.absent)
    try:
        server = Server(("127.0.0.1", options.port), Handler)
    except OSError:
        server = Server(("127.0.0.1", 0), Handler)
    threading.Thread(target=ticker, args=(Handler.board,), daemon=True).start()
    print("%s\nhttp://127.0.0.1:%d/   (Ctrl+C to stop)" % (LABEL, server.server_address[1]), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
