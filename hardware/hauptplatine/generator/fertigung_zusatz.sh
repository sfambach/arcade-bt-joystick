#!/bin/sh
# Fertigungsdaten Zusatzplatine: Gerber + Bohrdaten (ZIP), Stückliste, Bilder: sh generator/fertigung_zusatz.sh
# v1 bestückt Stefan selbst, daher keine CPL für JLC.
set -e
cd "$(dirname "$0")"
N=joystick-zusatzplatine
PCB=../../zusatzplatine/layout/$N.kicad_pcb
O=../../zusatzplatine/fertigung
rm -rf $O/gerber; mkdir -p $O/gerber ../../zusatzplatine/bilder
kicad-cli pcb export gerbers -o $O/gerber/ -l F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask $PCB >/dev/null
kicad-cli pcb export drill -o $O/gerber/ --excellon-separate-th $PCB >/dev/null
rm -f $O/$N-gerber.zip; (cd $O/gerber && zip -q ../$N-gerber.zip *)
DESIGN=design_zusatz python3 bom.py $O/$N-stueckliste.csv
T=${TMPDIR:-/tmp}/zusatz-render; mkdir -p $T
python3 ../../generator/render.py $PCB $T/p >/dev/null
cp $T/p-oben.png ../../zusatzplatine/bilder/platine-oben.png; cp $T/p-unten.png ../../zusatzplatine/bilder/platine-unten.png
ls $O ../../zusatzplatine/bilder
