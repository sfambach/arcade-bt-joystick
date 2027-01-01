# Fertigungsdaten: Gerber + Bohrdaten (ZIP), BOM und CPL fuer JLCPCB, Schaltplan-PDF: python3 outputs.py <variante>
import csv, os, subprocess, sys, zipfile
import pcbnew
from design import design
V = sys.argv[1]
D = design(V)
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', V)
N = D['name']
pcb, sch = '%s/%s.kicad_pcb' % (H, N), '%s/%s.kicad_sch' % (H, N)
out = '%s/fertigung' % H
os.makedirs(out + '/gerber', exist_ok=True)
run = lambda *a: subprocess.run(a, check=True, capture_output=True)
run('kicad-cli', 'pcb', 'export', 'gerbers', '-o', out + '/gerber/', '-l',
    'F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts', '--subtract-soldermask', pcb)
run('kicad-cli', 'pcb', 'export', 'drill', '-o', out + '/gerber/', '--excellon-separate-th', pcb)
# ZIP name = board name + version: the logistics assigns a JLCPCB order by the Gerber file name (Stefan 01.01.2027)
REV = '1.0'
for old in [f for f in os.listdir(out) if f.endswith('.zip')]:
    os.remove(os.path.join(out, old))
with zipfile.ZipFile('%s/Arcade-Joystick-RGB-Taster-Platine-v%s.zip' % (out, REV), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(out + '/gerber')):
        z.write(out + '/gerber/' + f, f)
run('kicad-cli', 'sch', 'export', 'pdf', '-o', '%s/%s-schaltplan.pdf' % (H, N), sch)

# JLCPCB assembly: only SMD parts that the factory places; JP1 stays open, SW1 is fitted by hand.
ASSEMBLE = ('D1', 'D2', 'C1', 'C2', 'J1')
# C49678: YAGEO CC0805KRX7R9BB104 (JLC Basic); C2886570: OPSCO SK6812mini. JST GH BM05B-GHS-TBT: LCSC number still open.
LCSC = {'100n': 'C49678', 'SK6812MINI': 'C2886570'}
b = pcbnew.LoadBoard(pcb)
rows = {}
with open('%s/%s-cpl.csv' % (out, N), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
        ref = f.GetReference()
        if ref not in ASSEMBLE:
            continue
        p = f.GetPosition()
        w.writerow([ref, '%.3fmm' % (pcbnew.ToMM(p.x) - 100), '%.3fmm' % (100 - pcbnew.ToMM(p.y)),
                    'Bottom' if f.IsFlipped() else 'Top', '%g' % (f.GetOrientationDegrees() % 360)])
        rows.setdefault((f.GetValue(), f.GetFPID().GetLibItemName().wx_str()), []).append(ref)
with open('%s/%s-bom.csv' % (out, N), 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC'])
    for (val, fp), refs in sorted(rows.items(), key=lambda kv: kv[1][0]):
        w.writerow([val, ','.join(refs), fp, LCSC.get(val, '')])
print('ok', out)
