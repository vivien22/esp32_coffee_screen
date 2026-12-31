# Review of the boards against the firmware (2026-12-28)

Made before the port of `coffee_screen`, by four separate reviews: outputs and power, buses, inputs, consistency of the documents. Compared: the
nets of the ordered `.kicad_pcb` files (unchanged since the tag `ordered-2026-12`), the data sheets, the spec, the test program and the present
machine firmware. **Nothing was measured: no board was available.** "Checked" = read again in the source or the data sheet
by a second reader; "calculated" = by one review only.

**Result: no wiring fault, nothing to change on the boards.** Every fault found is in the firmware or in a document.

## For the firmware

| # | Finding | Evidence | What to do | Status |
|---|---|---|---|---|
| F1 | **A crash does not release the SSR pins.** After a panic, a task or interrupt watchdog or `esp_restart()`, only the CPUs are reset: an SSR that was on stays on through the core dump and the boot | checked: `esp_restart_noos` of the installed library (Arduino 2.0.17) ends with `esp_cpu_reset`; TRM 7.1.3 | GPIO 6, 7, 8 low at the start of the panic, in a shutdown handler, and first in `setup()` | done in `test/`; **to do in the port**, and to check again with another version of the core |
| F2 | **An AW9523 that restarts alone reads as start pushed, steam on, machine on**: its pins come back as outputs at 0 and all contacts are active low. It is on 3V3P, the ESP32 on 3V3, so one can restart without the other | checked: AW9523B p. 10, table 1; nets. Not tried | read the configuration with the inputs; if lost: ignore the levels, outputs off, configure, ask for each button to be released first | spec corrected; **to do in the port** |
| F3 | **A silent ADS1115 would leave the last pressure valid for ever**, and the overpressure stop blind: `PressureSensor` has no limit of age. The timer of the Nano R4 cannot stop, an I2C ADC can | checked: `PressureSensor.cpp`, `update()` / `addWindow()` | no window for 100 ms: pressure invalid; pump stopped if it runs | **to do in the port** |
| F4 | A window of 20 ms made of free-running conversions lets part of the 50 Hz ripple through: the clock of the ADS1115 is good to 10 % only, and ALRT is not wired | calculated: 9 to 11 % left at worst; one conversion at 128 SPS: 76 % | single conversions at 860 SPS started by a timer of the ESP32, 8 per window (every 2.5 ms); +5 V rail once a second | **to do in the port**, to measure |
| F5 | Internal pull-ups on the flow inputs would raise the low level of the Digmesa to 0.81 V, against a limit of 0.825 V | calculated | inputs without pull-up, set after the counter is configured | done in `test/`; **to do in the port** |
| F6 | INT of the AW9523 stays low if P1 changes and only P0 is read | data sheet, one review | read both ports, or mask P1; keep the slow poll | spec corrected; `test/` reads both |
| F7 | Echo unplugged floats (R64 not fitted with the HC-SR04P) | nets | refuse a pulse under 150 us; ask for several readings that agree | **to do in the port** |
| F8 | TB9 / TB10 stay on through a reset of the ESP32 | known, RST not wired | no load there that must stop at a crash | known |

## At the bench
- **Step 6.12:** the page proposes a dimmer level of 20 %, and the pump gives no water up to 40 %: 100 % is now written in the plan.
- **Dimmer at 0 Hz:** the test program does not send it the RESET command, `coffee_screen` does: what to do is now in step 6.12.
- **Crash test, new, not in the plan:** LED on TB3, a pulse, then an `abort()` and a blocked task: the LED must go off at once. To do before the 230 V.
- **R6 (flow In), 4.7 k or 1 k:** sensor on 5 V, 1 k from its signal to +5 V, turned slowly. Low level under 0.5 V: fit 1 k, as for R9. If not, keep 4.7 k.
- **SSR input current:** no data sheet found for the ones in use. Measure it at 5 V; above 25 mA, lower R1 to R3 to 680 ohm.
- **Contacts:** a closed one gives 0.30 V, for a limit of 0.4 V. If one chatters: 470 ohm at R25, R27, R29, R31.
- After the move, `c zero` again: the dividers shift the zero of the pressure.

## Time on the I2C bus at 100 kHz (calculated)
Pressure 6.9 ms per 20 ms, dimmer 0.5 ms, expander 0.2 ms: about 38 % busy. From the start button to the order to the SSR: about 31 ms, 30 of them the
debounce of today. Overpressure stop: 100 to 120 ms, as today. Keep 100 kHz: the DimmerLink is given for no more.

## Found right
GPIO, expander bits, I2C addresses, connectors and the 20 ribbon wires; the 23 pads of the XIAO against the files of Seeed; SSRs off with the ribbon
unplugged, the XIAO absent, on USB alone and while flashing; I2C levels and pull-ups; SPI modes; range and dividers of the ADS1115; polarity of the
contacts; R9 = 1 k; quantities ordered.

## Not checked
Output type of the USN-HS06PD, delay of the HC-SR04P, real thresholds of the AW9523 at 3.3 V, capacitance of the ribbon, the dimmer under a busy bus, and how long
an SSR would stay on at a crash without F1.
