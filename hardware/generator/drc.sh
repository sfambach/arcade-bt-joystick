#!/bin/sh
# DRC fuer eine Platinendatei, Zusammenfassung nach Fehlerart
python3 -c "import pcbnew;b=pcbnew.LoadBoard('$1');pcbnew.WriteDRCReport(b,'$2',pcbnew.EDA_UNITS_MILLIMETRES,True)"
grep -E "^\[" $2 | sed 's/\]:.*/]/' | sort | uniq -c
grep -E "unconnected pads" $2
