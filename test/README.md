# Bring-up tests

One small program per step. Run them in order on a freshly assembled board; each one checks one part
and prints what it sees on the serial monitor (115200 Bd). Pins come from `../firmware/include/config.h`.

```
cd test
pio run -e t01_esp -t upload && pio device monitor
```

First upload: the board has no program yet, so hold **BOOT**, press **RESET** (or plug in USB-C), release BOOT.

| Step | Env | Checks | Expected |
|---|---|---|---|
| 0 | – | Before power: no short between +5V / +3V3 / GND (multimeter). With battery: 5 V on J10 after pressing the on/off button. | |
| 1 | `t01_esp` | ESP32-S3 runs, flash and PSRAM size | `Flash: 8 MB`, `PSRAM: 2048 KB (ok)`, then an `alive` counter |
| 2 | `t02_inputs` | 6 buttons + 4 joystick directions | one line per press/release, no bouncing lines |
| 3 | `t03_leds` | SK6812 chain | each LED red → green → blue in turn, then all white (dim), then rainbow. Type a number to light only that LED. A LED that stays dark breaks the chain after it. |
| 4 | `t04_battery` | battery divider on IO1 | voltage within ±0.1 V of a multimeter on the cell |
| 5 | `t05_power_hold` | IP5306 keep-alive | runs on battery for > 1 min with no load. Type `0` to stop the pulses: the board switches off after ~32 s. |
| 6 | `t06_retro` | **add-on board**: 595 + 74LVC07A | a LOW walks across J2 pins RP1…RP16 (check with a LED + 1k to 3V3 or a multimeter); RX1/RX2 levels printed |
| 7 | `t07_ble` | Bluetooth | pairs as "Arcade BT Joystick (test)"; buttons and hat show up in a gamepad tester |
| 8 | `t08_usb` | USB HID | shows up as a gamepad on the PC; same buttons |
| 9 | `t09_wifi` | antenna (PCB or IPEX, set by the 0 Ω bridge) | list of networks with RSSI; compare both antenna settings |
| 10 | `t10_retro_live` | **add-on board** with a real host | inputs go straight to J2: test in a C64/PC game via the adapter cable |
| 11 | `t11_cpld` | **CPLD add-on board 0.3**: JTAG from the ESP | `IDCODE …DD` = EPM3064A, `…093` = XC9572XL. Put the SVF (Quartus: *Convert Programming Files* → .svf; ISE iMPACT → .svf) as `test/data/cpld.svf`, `pio run -e t11_cpld -t uploadfs`, then type `p`: ends with `DONE`. Then t06 and t10 as for the 595 board. |

Then flash [`../firmware`](../firmware).

## Test points (main board 0.2)

Drilled pads, labelled on the silkscreen. TP8 and TP9 are GND bridges: solder a wire loop in for the
scope ground clip. Measure against GND with the board switched on (battery or USB).

| TP | Label | Net | Expected | Tolerance | If wrong, check |
|---|---|---|---|---|---|
| TP2 | +5V | boost output / USB | 5.0 V (5.1 V on USB) | 4.75–5.25 V | IP5306 (U3), L1, C3–C7; KEY pulse (TP5) |
| TP3 | +3V3 | regulator output | 3.30 V | 3.20–3.40 V | AP2112K (U10), C40–C42; short on the 3V3 rail |
| TP4 | VBAT | battery cell | 3.3–4.2 V | – | cell, J10 polarity, IP5306 charging |
| TP5 | KEY | IP5306 KEY | idle HIGH; every 20 s a LOW pulse of 100 ms (scope) | pulse 80–150 ms | Q1, IO2 (PWR_HOLD), test `t05_power_hold` |
| TP6 | EN | ESP32 enable | 3.3 V; LOW while RESET is pressed | – | R40/C43 (RC delay), SW2 |
| TP7 | LED | LED data after the 74AHCT1G125 + 330 R | 5 V level bursts, 800 kHz (1.25 µs bit), about 0.4 ms per frame of 12 LEDs | HIGH > 4 V | U4 supply 5 V, R8, IO4; test `t03_leds` |
| TP1 | LED-Ende | data at the end of the chain | same bursts as TP7, delayed | – | first button board where TP1 stays silent; JP bridges for empty sockets |
| TP8, TP9 | GND | ground | 0 V | – | – |

Resistance checks with the board **off** and the battery disconnected: +5V–GND and +3V3–GND should read
more than 1 kΩ after the capacitors have charged; a few ohms means a short (usually a solder bridge at U1 or U3).

## Faults and where to look

| Symptom | Check |
|---|---|
| No serial port | USB-C D+/D− and USBLC6 (U4), BOOT button, 3V3 regulator |
| Button never changes | pull-up network RN1/RN2, 22 µF/100 nF filter, solder joint on J1–J6 |
| No LED lights | 74AHCT1G125 supply (5 V), 330 Ω series resistor, JP bridges on the button boards |
| Board switches off on battery | Q1 and the KEY line of the IP5306; `t05` |
| Retro line never LOW | OE (IO41), 595 clock lines, 74LVC07A supply (3V3) |
