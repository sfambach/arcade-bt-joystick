#!/bin/sh
# Schaltplan Hauptplatine erzeugen und prüfen: sh generator/build.sh
set -e
cd "$(dirname "$0")"
python3 mklib.py ../lib/hauptplatine.kicad_sym
python3 mksch.py ../kicad/joystick-hauptplatine.kicad_sch
cd ../kicad
kicad-cli sch export netlist -o /tmp/main.net joystick-hauptplatine.kicad_sch >/dev/null
python3 ../generator/verify.py /tmp/main.net
kicad-cli sch export pdf -o joystick-hauptplatine-schaltplan.pdf joystick-hauptplatine.kicad_sch >/dev/null
python3 ../generator/bom.py joystick-hauptplatine-bom.csv
# Retro-Zusatzplatine
cd ../generator
DESIGN=design_zusatz python3 mksch.py ../../zusatzplatine/kicad/joystick-zusatzplatine.kicad_sch
cd ../../zusatzplatine/kicad
kicad-cli sch export netlist -o /tmp/zusatz.net joystick-zusatzplatine.kicad_sch >/dev/null
DESIGN=design_zusatz python3 ../../hauptplatine/generator/verify.py /tmp/zusatz.net
kicad-cli sch export pdf -o joystick-zusatzplatine-schaltplan.pdf joystick-zusatzplatine.kicad_sch >/dev/null
DESIGN=design_zusatz python3 ../../hauptplatine/generator/bom.py joystick-zusatzplatine-bom.csv
