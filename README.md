# Arcade BT Joystick

An arcade joystick that works as a Bluetooth LE gamepad and as a wired USB HID gamepad. It is built around an ESP32-S3 module with RGB-lit arcade buttons and a plug-in retro add-on board.

Project page (German): https://www.fambach.net/?p=10364

## Boards

| Board | Folder | Revision | Size | Manufacturing data |
|---|---|---|---|---|
| Main board (ESP32-S3, IP5306 charger/boost, USB-C, 7 button sockets, optional ADS1115 analog inputs, test points) | `hardware/hauptplatine/` | 1.0 | 100 × 60 mm | `hardware/hauptplatine/fertigung/` |
| Retro add-on board (2× 74HC595 → 3× 74LVC07A, 2×10 retro port) | `hardware/zusatzplatine/` | 1.0 | 35 × 60 mm | `hardware/zusatzplatine/fertigung/` |
| Retro add-on board with CPLD (EPM3064A, or XC9572XL on the back), same connectors | `hardware/zusatzplatine-cpld/` | 1.0 | 35 × 60 mm | `hardware/zusatzplatine-cpld/fertigung/` |
| RGB button board for "SJ@JX" arcade buttons (2× SK6812MINI) | `hardware/smd/` | 1.0 | round | `hardware/smd/fertigung/` |

Each `fertigung/` folder holds the Gerber/drill ZIP for JLCPCB (named `Arcade-Joystick-<board>-v<version>.zip`, so the logistics can match a JLCPCB order to its revision) and the bill of materials. The main board and the add-on board are assembled by hand in v1, so they have no pick-and-place file; the button board has BOM and CPL for JLCPCB assembly.

All boards are untested.

## Notes

- **ESP32-S3 module:** a WROOM-1-sized N8R2 module with both a PCB antenna and an IPEX socket, selected by a 0 Ω bridge on the module. The footprint keeps the antenna keep-out.
- **Battery:** flat 1S LiPo 606090 under the board, wires soldered on the top side. The printed tray is in `3d-print/`.
- **Mounting:** M3 holes in all four corners of both boards.
- **IP5306:** shuts the boost converter off below about 50 mA; the firmware keeps it awake through Q1 on the KEY pin.

## Generating the files

The KiCad projects are generated from Python (KiCad 7 `pcbnew` API, Freerouting 1.9.0):

```sh
sh hardware/hauptplatine/generator/build.sh        # schematics + netlist check (both boards)
sh hardware/hauptplatine/generator/route.sh        # main board: placement, routing, ground pour, silkscreen, DRC
sh hardware/hauptplatine/generator/fertigung.sh    # main board: Gerber ZIP, BOM, images
sh hardware/hauptplatine/generator/route_zusatz.sh       # add-on board
sh hardware/hauptplatine/generator/fertigung_zusatz.sh
sh hardware/generator/build.sh smd && python3 hardware/generator/outputs.py smd   # button board
```

The design notes in the sub-folder READMEs are kept in German.

## Folders

- `hardware/` – schematics, layouts, generators, manufacturing data
- `3d-print/` – printable case "Kompakt-Pult" (top shell + bottom plate) and battery tray / board mount (OpenSCAD + STL/3MF)
- `firmware/` – ESP32-S3 firmware: USB + Bluetooth LE gamepad, RGB button lights, retro port, Wi-Fi OTA (PlatformIO)
- `test/` – step-by-step bring-up tests for the main and add-on board
- `cpld/` – logic for the CPLD add-on board (EPM3064A or XC9572XL)

## License

Hardware: [CERN-OHL-S-2.0](LICENSE). Firmware and tests: PolyForm Noncommercial 1.0.0, see [LICENSE-SOFTWARE.md](LICENSE-SOFTWARE.md). Libraries keep their own licenses.

## Authors

- **Stefan Fambach** (SteFam) – idea and concept, review and testing – https://www.fambach.net
- **Claude** (Anthropic AI) – implementation, via Claude Code

## AI disclosure

This project is built with AI assistance. Stefan Fambach had the idea, wrote the concept and reviews and tests every change; the implementation (schematics, layouts, generators and documentation) is written largely by Claude (Anthropic) via Claude Code.
