First ordered build. All boards are still **untested** on hardware.

| Board | Revision | Files |
|---|---|---|
| Main board (100 × 60 mm) | 1.0 | `Arcade-Joystick-Hauptplatine-v1.0.zip`, `joystick-hauptplatine-stueckliste.csv` |
| Retro add-on board (35 × 60 mm) | 1.0 | `Arcade-Joystick-Retro-Zusatzplatine-v1.0.zip`, `joystick-zusatzplatine-stueckliste.csv` |
| Retro add-on board with CPLD (alternative to the one above) | 1.0 | `Arcade-Joystick-CPLD-Zusatzplatine-v1.0.zip`, `joystick-zusatzplatine-cpld-stueckliste.csv` |
| RGB button board (SJ@JX buttons) | 1.0 | `Arcade-Joystick-RGB-Taster-Platine-v1.0.zip`, `taster-rgb-sjjx-smd-bom.csv`, `-cpl.csv` (JLCPCB assembly) |
| Battery tray | – | `akkurahmen-606090.stl` |

Changes since 0.4:
- Version 1.0 for all boards (first ordered build); Gerber ZIPs named after the board and its version.
- Main board: power tracks widened (+BATT, SW, +5V 1.0 mm; VBUS 0.5 mm; +3V3 0.5 mm). Until now every track was 0.25 mm, because KiCad 7 did not pass the power netclass to the router. Outline, holes and placement unchanged; DRC 0 unconnected.

Upload the Gerber ZIPs to JLCPCB as they are. Board thickness: button board **1.2 mm** (fits the original LED board slot), all others 1.6 mm. Main and add-on boards are hand-assembled (no CPL). Main board serial number marker: choose "2D barcode&Number", Data Matrix, 5 × 5 mm, "Specify Position".
