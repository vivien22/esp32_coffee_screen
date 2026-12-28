# Board test

A program for the XIAO ESP32-S3 Plus that tests the carrier and interconnect boards from a web page: rails and ADC, inputs, outputs,
temperature, flow, encoder, water level, display, I2C scan, dimmer. It is only a test tool, not the port of `coffee_screen`.
Every module is optional: what is not found is shown as "absent", so the XIAO can be tried alone on the USB, then with the boards
partly assembled.

## Build and flash
PlatformIO, versions pinned in `platformio.ini`. From this folder:

    pio run                   # build
    pio run -t upload         # flash over USB (if it does not start: hold BOOT, press and release RESET, release BOOT)
    pio device monitor        # log, address of the page
    ./host/run.sh             # host test of the safety rules (needs g++)

No update over Wi-Fi, no file upload, nothing saved by the program.

## Reach the page
- With `src/wifi_secrets.h` (copy `src/wifi_secrets.example.h`; ignored by git): the board joins your network, 15 s per network tried.
- Without it, or if no network answers: access point `coffee-board-test`, page at http://192.168.4.1. Its password is new at each
  start and is shown on the display and, every 10 s, on the serial port (never on the page or in the log).
- The address is on the display and on the serial port; also http://coffee-board-test.local.

The page has no login: anyone on the same Wi-Fi can arm the outputs. Use it on a trusted network.

## Preview without hardware
`python host/preview.py` (Python 3, nothing to install) serves the real page of `src/page.h` with a simulated board on
http://127.0.0.1:8080/ (another port if it is taken: it is printed). A banner says that it is a simulation.
With `--absent` it shows the XIAO alone: no 3V3P, every module absent.

## Safety rules
The rules are in `src/safety_core.cpp` (pure logic, host-tested); the times are in `src/board_config.h`.
- Nothing switches on before **Arm outputs**. The arming ends **60 s** after it was given (arm again to go on) and belongs to the page
  that asked for it. Whatever ends it switches everything off.
- Each command carries a hold time (20 ms at least); the board switches off by itself when it is over. A longer hold than the maximum
  is refused, and so is a command to an output already on.

| Output | Default | Maximum | Rest between two pulses |
|---|---|---|---|
| Pump SSR, valve SSR | 500 ms | 5 s | 1 s |
| Boiler SSR | 500 ms | 3 s | 10 s |
| Spare outputs TB9, TB10 | 500 ms | 10 s | 1 s |
| Dimmer (level back to 0) | 1 s | 5 s | 1 s |

- One SSR at a time. The dimmer may run with the pump SSR: they are in series, the pump needs both.
- Page silent for **1 s** (closed, hidden, Wi-Fi lost): all off, disarmed. "ALL OFF" works from any page, armed or not.
- Any I2C error with the AW9523 or the dimmer, a level the dimmer does not read back, an AW9523 that lost its configuration, a stuck
  bus, or 3V3P lost: all off, disarmed. An I2C error with the ADS1115 only marks it absent.
- Boiler: refused without a valid temperature (a box on the page lifts this when there is no PT100 on the bench) and always refused at
  100 C or more; switched off if that happens during a pulse.
- The three SSR pins are written by one task of high priority, every 2 ms; the web server or the display cannot delay it. Task watchdog
  of 3 s on this task and on the I2C task; I2C task late by 500 ms: all off; web / display loop stuck for 30 s: restart.
- 3V3P is detected on SDA / SCL. While it is absent, every pin that goes to a module is an input and the outputs are refused, so
  with the XIAO alone they cannot be tried. The SSR pins are the exception: driven low, which feeds nothing.
- Pressure: a signal outside 5 to 95 % of the rail (nominal range 10 to 90 %, i.e. 0.5 to 4.5 V) is a sensor fault, and a rail outside
  4.5 to 5.5 V makes the pressure invalid. No value in bar is shown then.

## Pins
`src/pins.h` is the only place with pin numbers and directions. Source: `hardware/board/docs/carrier_spec.md`, cross-checked with the net
tables of `build_carrier.py` and `build_interconnect.py`. The free pins of J12, for which the spec gives no direction, are inputs.

## Outputs during a reset
| Output | At power-up | During a reset of the ESP32, or in its bootloader |
|---|---|---|
| Pump, boiler, valve SSR (GPIO 6, 7, 8) | off: pins floating, 10 k base resistors to GND. The only glitch is low, about 60 us (ESP32-S3 data sheet, table 2-2) | RESET button, bootloader, flashing over USB: off, pins floating. **Crash or restart by the program: the pins keep their level**, so `src/guard.cpp` puts them low first (shutdown handler, and `esp_panic_handler` wrapped at the link) |
| TB9, TB10 (AW9523) | off: outputs at 0 at address 0x58 | **keep their state**: the AW9523 reset pin is not wired. The program resets the chip at its start |
| Dimmer | 0 expected (not documented) | **keeps its level**; set to 0 at the start. The pump SSR in series is off |
| Backlight (GPIO 10) | may glow | may glow |
| Display RES (GPIO 43) | carries the boot log of the ROM: harmless | same |

So do not leave a load on TB9 / TB10 that must not stay on while the board is flashed or stuck in its bootloader.

## Dimmer
The DimmerLink ships in UART mode and is absent from the I2C scan until it is switched once with the UART frame `02 5B` (spec, "J9 (pump
dimmer)"). This program does not do that.

## Not verified
**No hardware was available: nothing here has run on a board.** Verified: it builds, the safety rules pass their host test, and the page
works in a browser with made-up data. Everything electrical is to be checked, first with no 230 V on the SSRs and the dimmer:
- the SSRs going off at a crash (`guard.cpp`): force an `abort()` and a task watchdog during a pulse, with an LED on TB3;
- the detection of 3V3P, the I2C bus and its recovery, every driver, the display, the times in practice;
- `RTD_RREF` = 428 ohm (value used by `coffee_screen`; nominal 430) and the divider values: enter the measured R33 to R36 in
  `src/board_config.h`;
- the hold times, the rests and the 100 C limit are choices of this program, not values of the spec.
