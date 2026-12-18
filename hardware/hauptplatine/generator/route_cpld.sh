#!/bin/sh
# Layout CPLD-Zusatzplatine: Platzierung, Freerouting, Masseflächen, DRC: sh generator/route.sh
set -e
export BOARD_W=35 DESIGN=design_cpld
cd "$(dirname "$0")"
T=${TMPDIR:-/tmp}/cpld-pcb
mkdir -p $T ../../zusatzplatine-cpld/layout
python3 mkpcb_cpld.py $T/unrouted.kicad_pcb
python3 -c "import pcbnew;b=pcbnew.LoadBoard('$T/unrouted.kicad_pcb');pcbnew.ExportSpecctraDSN(b,'$T/route.dsn')"
rm -f $T/route.ses
(cd $T && timeout 1500 xvfb-run -a java -jar ${FREEROUTING:-/opt/tools/freerouting.jar} -de $T/route.dsn -do $T/route.ses -mp ${PASSES:-60} -mt ${OPT_THREADS:-0} 2>&1 | grep -E "completed|unrouted|incomplete" | tail -3)
python3 finish.py $T/unrouted.kicad_pcb $T/route.ses ../../zusatzplatine-cpld/layout/joystick-zusatzplatine-cpld.kicad_pcb
python3 silk.py ../../zusatzplatine-cpld/layout/joystick-zusatzplatine-cpld.kicad_pcb 2>&1 | grep -v 'memory leak'
sh ../../generator/drc.sh ../../zusatzplatine-cpld/layout/joystick-zusatzplatine-cpld.kicad_pcb ../../zusatzplatine-cpld/layout/drc-bericht.txt
