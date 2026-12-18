# Writes the main board schematic: symbols, power symbols, wires inside each block, one net label per block.
import copy, uuid, sys, os, re, math
from sexpr import parse, dump, Sym, find, first
import importlib
D = importlib.import_module(os.environ.get('DESIGN', 'design'))
P, POWER, BLOCKS, MANUAL, MANUAL_BLOCKS, LABEL_ONLY, NO_LABEL = D.P, D.POWER, D.BLOCKS, D.MANUAL, D.MANUAL_BLOCKS, D.LABEL_ONLY, D.NO_LABEL

HERE = os.path.dirname(os.path.abspath(__file__))
LIBS = {'hauptplatine': HERE + '/../lib/hauptplatine.kicad_sym'}
PROJECT = D.PROJECT
ROOT = str(uuid.uuid4())
_cache = {}

def U():
    return str(uuid.uuid4())

def lib_symbols(lib):
    if lib not in _cache:
        path = LIBS.get(lib, '/usr/share/kicad/symbols/%s.kicad_sym' % lib)
        _cache[lib] = {x[1]: x for x in find(parse(open(path).read())[0], 'symbol')}
    return _cache[lib]

def flat(lib, name):
    s = copy.deepcopy(lib_symbols(lib)[name])
    ext = first(s, 'extends')
    if not ext:
        return s
    base, pname = flat(lib, ext[1]), ext[1]
    out = [Sym('symbol'), name]
    child = {p[1]: p for p in find(s, 'property')}
    for x in base[2:]:
        if isinstance(x, list) and x[0] == 'property':
            out.append(child.pop(x[1], x))
        elif isinstance(x, list) and x[0] == 'symbol':
            y = copy.deepcopy(x)
            y[1] = name + y[1][len(pname):]
            out.append(y)
        else:
            out.append(x)
    for p in child.values():
        out.insert(3, p)
    return out

def pins(sym):
    res = {}
    for sub in find(sym, 'symbol'):
        unit = int(sub[1].rsplit('_', 2)[-2])
        if unit not in (0, 1):
            continue
        for p in find(sub, 'pin'):
            at = first(p, 'at')
            res[first(p, 'number')[1]] = (float(at[1]), float(at[2]), int(float(at[3])) if len(at) > 3 else 0)
    return res

def eff(hide=False, justify=None):
    e = [Sym('effects'), [Sym('font'), [Sym('size'), 1.27, 1.27]]]
    if justify:
        e.append([Sym('justify'), Sym(justify)])
    if hide:
        e.append(Sym('hide'))
    return e

def prop(k, v, x, y, hide=False, justify=None):
    return [Sym('property'), k, v, [Sym('at'), x, y, 0], eff(hide, justify)]

def rnd(v):
    return round(v, 2)

items, libs, UUIDS, pwr = [], {}, {}, [0]

def place(lib_id, ref, value, fp, x, y, rot, pinnums, in_bom=True, props=None):
    lib, name = lib_id.split(':')
    if lib_id not in libs:
        s = flat(lib, name)
        s[1] = lib_id
        libs[lib_id] = s
    e = [Sym('symbol'), [Sym('lib_id'), lib_id], [Sym('at'), x, y, rot], [Sym('unit'), 1],
         [Sym('in_bom'), Sym('yes' if in_bom else 'no')], [Sym('on_board'), Sym('yes')], [Sym('dnp'), Sym('no')],
         [Sym('uuid'), UUIDS.setdefault(ref, U())]] + (props or []) + [
         prop('Footprint', fp, x, y, hide=True), prop('Datasheet', '~', x, y, hide=True)]
    for n in pinnums:
        e.append([Sym('pin'), n, [Sym('uuid'), U()]])
    e.append([Sym('instances'), [Sym('project'), PROJECT, [Sym('path'), '/' + ROOT, [Sym('reference'), ref], [Sym('unit'), 1]]]])
    items.append(e)

def power(net, x, y, away):
    pwr[0] += 1
    rot = ((270 if net == 'GND' else 90) - away) % 360
    d = 5 if net != 'GND' else (6 if away in (90, 270) else 4)
    a = math.radians(away)
    place('power:' + net, '#PWR%03d' % pwr[0], net, '', x, y, rot, ['1'], in_bom=False,
          props=[prop('Reference', '#PWR%03d' % pwr[0], x, y, hide=True),
                 prop('Value', net, rnd(x + d * math.cos(a)), rnd(y - d * math.sin(a)))])

def abs_pin(x, y, rot, px, py, ang):
    t = math.radians(rot)
    rx, ry = px * math.cos(t) - py * math.sin(t), px * math.sin(t) + py * math.cos(t)
    return rnd(x + rx), rnd(y - ry), (ang + rot + 180) % 360

def wire(a, b):
    if a != b:
        items.append([Sym('wire'), [Sym('pts'), [Sym('xy'), *a], [Sym('xy'), *b]],
                      [Sym('stroke'), [Sym('width'), 0], [Sym('type'), Sym('default')]], [Sym('uuid'), U()]])

POWER_PTS = []
STUBS = []
BLOCK_OF = {r: b for b, refs in BLOCKS.items() for r in refs}
groups = {}
for ref, (lib_id, value, fp, (x, y), rot, conn) in P.items():
    lib, name = lib_id.split(':')
    pp = pins(flat(lib, name))
    assert set(pp) == set(conn), (ref, sorted(set(pp) ^ set(conn)))
    vert = rot in (0, 180) and lib_id in ('Device:R', 'Device:C', 'Device:C_Polarized', 'Device:L')
    if ref[0] in 'RCL' and lib_id.startswith('Device:'):
        dx = 2.54 if vert else 0
        dy = 0 if vert else -2.54
        props = [prop('Reference', ref, x + dx, y + dy - (1.27 if vert else 0), justify='left' if vert else None),
                 prop('Value', value, x + dx, y + (1.27 if vert else 2.54 + 2.54), justify='left' if vert else None)]
    else:
        top = min(rnd(y - py) for px, py, a in pp.values()) if pp else y
        bot = max(rnd(y - py) for px, py, a in pp.values()) if pp else y
        hp = any(abs(px) < 1e-6 and ang in (90, 270) for px, py, ang in pp.values())
        off = 8.89 if hp else 3.81
        props = [prop('Reference', ref, x, top - off), prop('Value', value, x, bot + off)]
    order = sorted(pp, key=lambda n: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', n)])
    place(lib_id, ref, value, fp, x, y, rot, order, props=props)
    seen = set()
    for num, (px, py, ang) in pp.items():
        ax, ay, away = abs_pin(x, y, rot, px, py, ang)
        net = conn[num]
        if (ax, ay) in seen:
            continue
        seen.add((ax, ay))
        if net is None:
            items.append([Sym('no_connect'), [Sym('at'), ax, ay], [Sym('uuid'), U()]])
        elif net in POWER and re.fullmatch(r'J[1-6]', ref) and away == 0:
            sx = rnd(ax + 5.08)
            wire((ax, ay), (sx, ay))
            power(net, sx, ay, 90 if net != 'GND' else 0)
            POWER_PTS.append((ax, ay, net))
            POWER_PTS.append((sx, ay, net))
            STUBS.append(((ax, ay), (sx, ay), net))
        elif net in POWER:
            power(net, ax, ay, away)
            POWER_PTS.append((ax, ay, net))
        else:
            groups.setdefault((net, BLOCK_OF[ref]), []).append((ax, ay, away))

PIN_NET = {}
for (net, block), pts in groups.items():
    for p in pts:
        PIN_NET[p[:2]] = net
for p in POWER_PTS:
    PIN_NET.setdefault(p[:2], p[2])
SEGS = [tuple(x) for x in STUBS]  # (a, b, net)

def on(p, a, b):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    return min(x1, x2) - 1e-6 <= x <= max(x1, x2) + 1e-6 and min(y1, y2) - 1e-6 <= y <= max(y1, y2) + 1e-6 and (
        abs(x1 - x2) < 1e-6 and abs(x - x1) < 1e-6 or abs(y1 - y2) < 1e-6 and abs(y - y1) < 1e-6)

def free(a, b, net):
    if a == b:
        return True
    for p, n in PIN_NET.items():
        if n != net and on(p, a, b):
            return False
    for c, d, n in SEGS:
        if n == net:
            continue
        if on(c, a, b) or on(d, a, b) or on(a, c, d) or on(b, c, d):
            return False
    return True

def add(path, net):
    for a, b in zip(path, path[1:]):
        if a != b:
            SEGS.append((a, b, net))
            wire(a, b)

def g(v):
    return round(round(v / 1.27) * 1.27, 2)

def route(a, b, net, ax_dir):
    cands = [[a, (b[0], a[1]), b], [a, (a[0], b[1]), b]]
    for k in range(1, 6):
        mx = g((a[0] + b[0]) / 2 + (k // 2) * 2.54 * (1 if k % 2 else -1))
        cands.append([a, (mx, a[1]), (mx, b[1]), b])
        my = g((a[1] + b[1]) / 2 + (k // 2) * 2.54 * (1 if k % 2 else -1))
        cands.append([a, (a[0], my), (b[0], my), b])
    for d in range(1, 8):
        off = 2.54 * d * (1 if ax_dir == 0 else -1)
        cands.append([a, (a[0] + off, a[1]), (a[0] + off, b[1]), b])
    for path in cands:
        if all(free(p, q, net) for p, q in zip(path, path[1:])):
            add(path, net)
            return True
    return False

for w in MANUAL['wires']:
    add([tuple(map(rnd, p)) for p in w], None)
for x, y in MANUAL['junctions']:
    items.append([Sym('junction'), [Sym('at'), rnd(x), rnd(y)], [Sym('diameter'), 0], [Sym('color'), 0, 0, 0, 0], [Sym('uuid'), U()]])

def label(net, x, y, away):
    just = 'left' if away in (0, 90) else 'right'
    items.append([Sym('label'), net, [Sym('at'), x, y, away], eff(justify=just), [Sym('uuid'), U()]])

for (net, block), pts in sorted(groups.items()):
    pts.sort(key=lambda p: (p[0], p[1]))
    if block in MANUAL_BLOCKS and net in NO_LABEL:
        continue
    if block in MANUAL_BLOCKS or net in LABEL_ONLY:
        for p in (pts if net in LABEL_ONLY or block not in MANUAL_BLOCKS else pts[:1]):
            label(net, *p)
        continue
    done, todo = [pts[0]], pts[1:]
    if net.startswith('GND@'):
        power('GND', *pts[-1])
        pts = [pts[-1]] + pts[:-1]
        done, todo = [pts[0]], pts[1:]
    else:
        label(net, *pts[0])
    while todo:
        best = None
        for t in todo:
            for d in sorted(done, key=lambda d: abs(d[0] - t[0]) + abs(d[1] - t[1])):
                if route(d[:2], t[:2], net, d[2]):
                    best = t
                    break
            if best:
                break
        if not best:
            for t in todo:
                label(net, *t)
            break
        done.append(best)
        todo.remove(best)

for i, net in enumerate(D.FLAGS):
    x = 25.4 + i * 12.7
    pwr[0] += 1
    place('power:PWR_FLAG', '#FLG%02d' % (i + 1), 'PWR_FLAG', '', x, 22.86, 0, ['1'], in_bom=False,
          props=[prop('Reference', '#FLG%02d' % (i + 1), x, 19, hide=True), prop('Value', 'PWR_FLAG', x, 19.05)])
    power(net, x, 22.86, 270 if net == 'GND' else 90)

note = D.NOTE
texts = [[Sym('text'), note, [Sym('at'), 20.32, 280, 0], eff(justify='left'), [Sym('uuid'), U()]]]
sch = [Sym('kicad_sch'), [Sym('version'), 20230121], [Sym('generator'), Sym('eeschema')], [Sym('uuid'), ROOT],
       [Sym('paper'), 'A3'],
       [Sym('title_block'), [Sym('title'), D.TITLE], [Sym('date'), '2026-12-16'],
        [Sym('rev'), D.REV], [Sym('company'), 'fambach.net']],
       [Sym('lib_symbols')] + list(libs.values())] + items + texts + [
       [Sym('sheet_instances'), [Sym('path'), '/', [Sym('page'), '1']]]]
open(sys.argv[1], 'w').write(dump(sch) + '\n')
print('ok', len(items))
