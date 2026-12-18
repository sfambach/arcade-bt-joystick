# Writes a BOM (Wert;Bauform;Anzahl;Referenzen) from a design module: DESIGN=<module> python3 bom.py <out.csv>
import os, sys, re, importlib
P = importlib.import_module(os.environ.get('DESIGN', 'design')).P
rows = {}
for ref, (lib, value, fp, pos, rot, conn) in P.items():
    rows.setdefault((value, fp.split(':')[-1]), []).append(ref)
key = lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0))
with open(sys.argv[1], 'w') as f:
    f.write('Wert;Bauform;Anzahl;Referenzen\n')
    for (v, fp), refs in sorted(rows.items()):
        f.write('%s;%s;%d;%s\n' % (v, fp, len(refs), ' '.join(sorted(refs, key=key))))
