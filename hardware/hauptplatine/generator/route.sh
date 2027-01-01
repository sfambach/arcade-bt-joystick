#!/bin/sh
# Layout Hauptplatine: Platzierung, Freerouting, Masseflächen, DRC: sh generator/route.sh
set -e
cd "$(dirname "$0")"
T=${TMPDIR:-/tmp}/main-pcb
mkdir -p $T ../layout
python3 mkpcb.py $T/unrouted.kicad_pcb
python3 -c "import pcbnew;b=pcbnew.LoadBoard('$T/unrouted.kicad_pcb');pcbnew.ExportSpecctraDSN(b,'$T/route.dsn')"
# Power nets (Stefan 01.01.2027): KiCad 7 does not write the netclass of a net into the DSN, so the power nets
# are moved into their classes here. IP5306 charges/boosts up to 2 A: +BATT, SW, +5V 1.0 mm, VBUS 0.5 mm (USB-C pads 0.6 mm at 0.8 mm pitch), +3V3 0.5 mm.
python3 power_classes.py $T/route.dsn
# Back copper is the ground plane: tracks there cost more, so the router keeps them short (Stefan 25.12.)
python3 - $T/route.dsn ${BACK_COST:-0} <<'PY'
import sys
p, c = sys.argv[1], float(sys.argv[2])
if c <= 0:
    sys.exit()
s = open(p).read()
rules = ('    (autoroute_settings (fanout off) (autoroute on) (postroute on) (vias on) (via_costs 50)\n'
         '      (layer_rule F.Cu (active on) (preferred_direction horizontal) (preferred_direction_trace_costs 1.0) (against_preferred_direction_trace_costs 1.2))\n'
         '      (layer_rule B.Cu (active on) (preferred_direction vertical) (preferred_direction_trace_costs %.1f) (against_preferred_direction_trace_costs %.1f)))\n' % (c, c * 1.5))
s = s.replace('    (boundary', rules + '    (boundary', 1)
open(p, 'w').write(s)
PY
rm -f $T/route.ses
(cd $T && timeout 1500 xvfb-run -a java -jar ${FREEROUTING:-/opt/tools/freerouting.jar} -de $T/route.dsn -do $T/route.ses -mp ${PASSES:-60} -mt ${OPT_THREADS:-0} 2>&1 | grep -E "completed|unrouted|incomplete" | tail -3)
python3 finish.py $T/unrouted.kicad_pcb $T/route.ses ../layout/joystick-hauptplatine.kicad_pcb
python3 silk.py ../layout/joystick-hauptplatine.kicad_pcb 2>&1 | grep -v 'memory leak'
python3 serial.py ../layout/joystick-hauptplatine.kicad_pcb 2>&1 | grep -v 'memory leak'  # JLC serial number (2D barcode&Number): solid 5x5 marker on the silkscreen, see serial.py
sh ../../generator/drc.sh ../layout/joystick-hauptplatine.kicad_pcb ../layout/drc-bericht.txt
