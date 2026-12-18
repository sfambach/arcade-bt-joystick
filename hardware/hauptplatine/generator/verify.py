# Compares the exported netlist with design.P as a partition: same intended net <=> same KiCad net.
import sys
from sexpr import parse, find, first
import os, importlib
P = importlib.import_module(os.environ.get('DESIGN', 'design')).P
t = parse(open(sys.argv[1]).read())[0]
got = {}
for n in find(first(t, 'nets'), 'net'):
    name = first(n, 'name')[1]
    for nd in find(n, 'node'):
        got[(first(nd, 'ref')[1], first(nd, 'pin')[1])] = name
want = {}
for ref, (l, v, f, p, r, conn) in P.items():
    for pin, net in conn.items():
        want[(ref, pin)] = 'GND' if net and net.startswith('GND@') else net
err = 0
by_want, by_got = {}, {}
for k, net in want.items():
    g = got.get(k)
    if net is None:
        if g and not g.startswith('unconnected'):
            print('NC but connected', k, g); err += 1
        continue
    by_want.setdefault(net, set()).add(g)
    by_got.setdefault(g, set()).add(net)
for net, gs in by_want.items():
    if len(gs) != 1:
        print('split', net, gs); err += 1
for g, ns in by_got.items():
    if len(ns) != 1:
        print('merged', g, ns); err += 1
print('errors', err, 'nets', len(by_want))
sys.exit(1 if err else 0)
