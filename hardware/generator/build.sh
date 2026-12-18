#!/bin/sh
# Erzeugt Schaltplan, Platine (Freerouting), DRC und Bilder: sh build.sh smd
set -e
export KICAD7_FOOTPRINT_DIR=${KICAD7_FOOTPRINT_DIR:-/usr/share/kicad/footprints}
export KICAD7_SYMBOL_DIR=${KICAD7_SYMBOL_DIR:-/usr/share/kicad/symbols}
cd "$(dirname "$0")"
V=$1
H=$(cd .. && pwd)/$V
T=${TMPDIR:-/tmp}/taster-$V
mkdir -p $H $T
N=taster-rgb-sjjx-$V
python3 mksch.py $V $H/$N.kicad_sch
kicad-cli sch export netlist -o $T/net.net $H/$N.kicad_sch >/dev/null
python3 verify.py $V $T/net.net
rm -f $T/route.kicad_pro $H/$N.kicad_pro
python3 mkpcb.py $V $T/route.kicad_pcb
python3 -c "import pcbnew;b=pcbnew.LoadBoard('$T/route.kicad_pcb');pcbnew.ExportSpecctraDSN(b,'$T/route.dsn')"
rm -f $T/route.ses
(cd $T && timeout 900 xvfb-run -a java -jar ${FREEROUTING:-/opt/tools/freerouting.jar} -de $T/route.dsn -do $T/route.ses -mp ${PASSES:-40} 2>&1 | grep -E "completed|unrouted|incomplete" | tail -3)
python3 finish.py $V $T/route.kicad_pcb $T/route.ses $H/$N.kicad_pcb
sh drc.sh $H/$N.kicad_pcb $H/drc-bericht.txt
python3 render.py $H/$N.kicad_pcb $T/bild
