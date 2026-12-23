#!/bin/sh
# Layout Hauptplatine: Platzierung, Freerouting, Masseflächen, DRC: sh generator/route.sh
set -e
cd "$(dirname "$0")"
T=${TMPDIR:-/tmp}/main-pcb
mkdir -p $T ../layout
python3 mkpcb.py $T/unrouted.kicad_pcb
python3 -c "import pcbnew;b=pcbnew.LoadBoard('$T/unrouted.kicad_pcb');pcbnew.ExportSpecctraDSN(b,'$T/route.dsn')"
rm -f $T/route.ses
(cd $T && timeout 1500 xvfb-run -a java -jar ${FREEROUTING:-/opt/tools/freerouting.jar} -de $T/route.dsn -do $T/route.ses -mp ${PASSES:-60} -mt ${OPT_THREADS:-0} 2>&1 | grep -E "completed|unrouted|incomplete" | tail -3)
python3 finish.py $T/unrouted.kicad_pcb $T/route.ses ../layout/joystick-hauptplatine.kicad_pcb
python3 silk.py ../layout/joystick-hauptplatine.kicad_pcb 2>&1 | grep -v 'memory leak'
python3 serial.py ../layout/joystick-hauptplatine.kicad_pcb 2>&1 | grep -v 'memory leak'  # JLC serial number (2D barcode&Number): solid 5x5 marker on the silkscreen, see serial.py
sh ../../generator/drc.sh ../layout/joystick-hauptplatine.kicad_pcb ../layout/drc-bericht.txt
