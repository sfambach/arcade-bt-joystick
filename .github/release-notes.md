Hardware update after review. All boards are still **untested**.

| Board | Revision | Files |
|---|---|---|
| Main board (100 × 60 mm) | 0.3 | `joystick-hauptplatine-gerber.zip`, `joystick-hauptplatine-stueckliste.csv` |
| Retro add-on board (35 × 60 mm) | 0.2 | `joystick-zusatzplatine-gerber.zip`, `joystick-zusatzplatine-stueckliste.csv` |
| Retro add-on board with CPLD (alternative to the one above) | 0.3 | `joystick-zusatzplatine-cpld-gerber.zip`, `joystick-zusatzplatine-cpld-stueckliste.csv` |
| RGB button board (SJ@JX buttons) | 0.4 | `taster-rgb-sjjx-smd-gerber.zip`, `-bom.csv`, `-cpl.csv` (JLCPCB assembly) |
| Battery tray | – | `akkurahmen-606090.stl` |

Pre-release (0.x = before the first ordered build). Changes since v0.1:
- Button and joystick connectors: JST XH 2.5 mm through-hole instead of JST GH SMD (main board J1–J7, button board J1).
- Main ↔ add-on link widened to 2×10: pins 11–19 carry the spare ESP32-S3 pins IO35–40, IO42, IO47, IO48.
- Main board test points TP2–TP9 (+5V, +3V3, VBAT, KEY, EN, LED data, 2× GND loop); expected values in `test/README.md`.
- New CPLD add-on board 0.3: EPM3064A (or XC9572XL on the back, fit only one), same connectors and firmware; logic in `cpld/`.
- Firmware and step-by-step bring-up tests (`firmware/`, `test/`).

Upload the Gerber ZIPs to JLCPCB as they are. Board thickness: button board **1.2 mm** (fits the original LED board slot), all others 1.6 mm. Main and add-on board are hand-assembled (no CPL).
