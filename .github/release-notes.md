Hardware update after review. All boards are still **untested**.

| Board | Revision | Files |
|---|---|---|
| Main board (100 × 60 mm) | 0.4 | `joystick-hauptplatine-gerber.zip`, `joystick-hauptplatine-stueckliste.csv` |
| Retro add-on board (35 × 60 mm) | 0.2 | `joystick-zusatzplatine-gerber.zip`, `joystick-zusatzplatine-stueckliste.csv` |
| Retro add-on board with CPLD (alternative to the one above) | 0.3 | `joystick-zusatzplatine-cpld-gerber.zip`, `joystick-zusatzplatine-cpld-stueckliste.csv` |
| RGB button board (SJ@JX buttons) | 0.4 | `taster-rgb-sjjx-smd-gerber.zip`, `-bom.csv`, `-cpl.csv` (JLCPCB assembly) |
| Battery tray | – | `akkurahmen-606090.stl` |

Pre-release (0.x = before the first ordered build). Changes since 0.3:
- Main board 0.4: optional ADS1115 module (I²C IO47/IO48) for analog inputs; analog stick socket J8 (X, Y, button IO3), single channels J9/J10; fire button on J7 (IO39).
- Main board 0.4: single-gate 74AHCT1G125 as LED level shifter; debounce caps next to their sockets; more space around USB-C for hand soldering.
- Main board 0.4: sockets renumbered (J8–J10 analog, J11 add-on link, J12 USB-C, J13 battery); final routing, DRC 0 unconnected.
- Add-on link J11: pin 15 now carries IO39 (fire button), pins 18/19 the I²C bus (IO47/IO48); the CPLD design keeps them as inputs, so it does not load them.
- JLCPCB serial number marker (Data Matrix 5 × 5 mm): choose "2D barcode&Number", Data Matrix, 5 × 5 mm, "Specify Position".
- Interactive assembly plan (InteractiveHtmlBom) for the main board.
- Button board gerber job file now carries the 1.2 mm board thickness.

Upload the Gerber ZIPs to JLCPCB as they are. Board thickness: button board **1.2 mm** (fits the original LED board slot), all others 1.6 mm. Main and add-on board are hand-assembled (no CPL).
