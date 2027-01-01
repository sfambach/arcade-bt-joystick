# Moves the power nets of a Specctra DSN (KiCad 7 export) out of class kicad_default into their own classes,
# because KiCad 7 leaves every net in kicad_default. Usage: python3 power_classes.py <route.dsn>
import re
import sys

CLASSES = {  # class: (width um, vias "diameter:drill" um, nets)
    'Power': (1000, '800:400', ['+BATT', 'SW', '+5V']),
    # VBUS: the USB-C VBUS pads are 0.6 mm wide at 0.8 mm pitch beside GND (0.2 mm gap), and the router cannot neck a track down
    'PowerUsb': (500, '800:400', ['VBUS']),
    'Power3V3': (500, '600:300', ['+3V3']),
}

path = sys.argv[1]
s = open(path).read()
m = re.search(r'\(class kicad_default "" (.*?)\n\s*\(circuit', s, re.S)
nets = m.group(1).split()
moved = {n for _, _, names in CLASSES.values() for n in names}
missing = moved - set(nets)
if missing:
    sys.exit('power_classes: nets not in kicad_default: %s' % ', '.join(sorted(missing)))
rest = ' '.join(n for n in nets if n not in moved)
s = s[:m.start(1)] + rest + s[m.end(1):]
# drop the empty class «Power» the export writes, then add the filled ones
s = re.sub(r'\n\s*\(class Power\n.*?\n    \)\n', '\n', s, flags=re.S)
via_names = re.findall(r'\(padstack "?(Via\[0-1\]_(\d+):(\d+)_um)', s)
blocks = ''
for name, (width, via, members) in CLASSES.items():
    use = next((v for v, d, r in via_names if '%s:%s' % (d, r) == via), via_names[0][0] if via_names else None)
    circuit = '      (circuit\n        (use_via %s)\n      )\n' % use if use else ''
    blocks += '    (class %s %s\n%s      (rule\n        (width %d)\n        (clearance 200.1)\n      )\n    )\n' % (name, ' '.join(members), circuit, width)
i = s.rfind('  )\n  (wiring')
s = s[:i] + blocks + s[i:]
open(path, 'w').write(s)
print('power_classes: %s' % ', '.join('%s %d um' % (k, v[0]) for k, v in CLASSES.items()))
