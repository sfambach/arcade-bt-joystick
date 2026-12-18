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

Then flash [`../firmware`](../firmware).

## Faults and where to look

| Symptom | Check |
|---|---|
| No serial port | USB-C D+/D− and USBLC6 (U4), BOOT button, 3V3 regulator |
| Button never changes | pull-up network RN1/RN2, 22 µF/100 nF filter, solder joint on J1–J6 |
| No LED lights | 74AHCT125 supply (5 V), 330 Ω series resistor, JP bridges on the button boards |
| Board switches off on battery | Q1 and the KEY line of the IP5306; `t05` |
| Retro line never LOW | OE (IO41), 595 clock lines, 74LVC07A supply (3V3) |
