# CPLD logic for the retro add-on board 0.3

`retro_port.v` makes the CPLD board behave exactly like the 74HC595 + 74LVC07A board, so the firmware does
not change: 16 bits are shifted in on `sh`, latched on `st`, and each set bit pulls its retro line LOW
(open drain) while `oe_n` is LOW. The host return lines are passed to the ESP at 3.3 V.

| File | For |
|---|---|
| `retro_port.v` | logic, both chips |
| `epm3064a.qsf` | pin assignments, EPM3064ATC44 (U1, top side), Quartus II 13.0sp1 |
| `xc9572xl.ucf` | pin constraints, XC9572XL-VQ44 (U2, back side, alternative), Xilinx ISE 14.7 |

Fit **only one** of U1/U2. Both pin files are generated from the board design, do not edit them by hand.

Programming: from the ESP over IO35–IO38 with the SVF player in `test/src/t11_cpld.cpp` (see `test/README.md`),
or on J3 with a USB-Blaster (EPM3064A) or a Xilinx cable. Logic simulated with Icarus Verilog; neither the
board nor the SVF player is tested on hardware yet.
