# Bestückungsdruck nach Stefans Regeln: Referenz an jedem Teil, Legende «Ref Wert Bauform»
# nach Wert gruppiert, Titel mit fambach.net: python3 silk.py <pcb> [legende_x legende_y]
import os, re, sys
import pcbnew
import importlib
design = importlib.import_module(os.environ.get('DESIGN', 'design'))
pcbfile = sys.argv[1]
MM, TO = pcbnew.FromMM, pcbnew.ToMM
OX, OY, W, H = 100.0, 100.0, float(os.environ.get('BOARD_W', 100)), 60.0
EDGE = 0.5
b = pcbnew.LoadBoard(pcbfile)
FS = pcbnew.F_SilkS

def box(o):
    r = o.GetBoundingBox()
    return (TO(r.GetX()), TO(r.GetY()), TO(r.GetRight()), TO(r.GetBottom()))

def grow(r, m):
    return (r[0] - m, r[1] - m, r[2] + m, r[3] + m)

def hit(a, c):
    return a[0] < c[2] and c[0] < a[2] and a[1] < c[3] and c[1] < a[3]

def inside(r):
    return r[0] > OX + EDGE and r[1] > OY + EDGE and r[2] < OX + W - EDGE and r[3] < OY + H - EDGE

# Footprint-Grafik außerhalb der Platine (Stecker über der Kante) entfernen
outside = [(f, g) for f in b.GetFootprints() for g in f.GraphicalItems()
           if g.GetLayer() == FS and g.GetClass() != 'PCB_TEXT' and not inside(box(g))]
for f, g in outside:
    f.Remove(g)

blocked = []
for f in b.GetFootprints():
    for p in f.Pads():
        blocked.append(grow(box(p), 0.2))
    for g in f.GraphicalItems():
        if g.GetLayer() == FS and g.GetClass() != 'PCB_TEXT':
            blocked.append(grow(box(g), 0.1))
soft = {f.GetReference(): grow(box(f), -0.3) for f in b.GetFootprints()}

def style(t, h=0.8, w=None):
    t.SetTextSize(pcbnew.VECTOR2I(MM(w or h), MM(h)))
    t.SetTextThickness(MM(0.13))
    t.SetLayer(FS)
    t.SetKeepUpright(True)

def free(r, own):
    if not inside(r) or any(hit(r, c) for c in blocked):
        return None
    return sum(1 for k, c in soft.items() if k != own and hit(r, c))

# Legende nach Wert gruppiert: R -> Keramik-C -> Elko -> Transistor -> Rest
def size(fp):
    n = fp.GetFPID().GetLibItemName().wx_str()
    for pat, fmt in ((r'^[RC]_(\d{4})_', '{}'), (r'^CP_Radial_D([\d.]+)mm', 'D{}'), (r'^(SOT-23(?:-\d)?)', '{}'),
                     (r'^(SOIC-\d+)', '{}'), (r'^(DIP-\d+)', '{}'), (r'^L_([\d.]+x[\d.]+)', '{}'), (r'^R_Array_SIP(\d+)', 'SIP-{}')):
        m = re.match(pat, n)
        if m:
            return fmt.format(m.group(1))
    return ''

def rank(ref, fp):
    k = re.match(r'[A-Z]+', ref).group(0)
    if k == 'C' and fp.startswith('CP_'):
        return 2
    return {'R': 0, 'RN': 0, 'C': 1, 'Q': 3}.get(k, 4)

def num(ref):
    return int(re.sub(r'\D', '', ref) or 0)

def span(refs):
    refs = sorted(refs, key=num)
    out, run = [], [refs[0]]
    for r in refs[1:]:
        if num(r) == num(run[-1]) + 1:
            run.append(r)
        else:
            out.append(run); run = [r]
    out.append(run)
    return ','.join(x[0] if len(x) == 1 else '%s-%s' % (x[0], x[-1]) if len(x) > 2 else '%s,%s' % (x[0], x[1]) for x in out)

groups = {}
for f in b.GetFootprints():
    ref = f.GetReference()
    s = size(f)
    if not s:
        continue
    key = (rank(ref, f.GetFPID().GetLibItemName().wx_str()), re.match(r'[A-Z]+', ref).group(0), f.GetValue(), s)
    groups.setdefault(key, []).append(ref)
lines = ['%s %s %s' % (span(v), k[2], k[3]) for k, v in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], num(sorted(kv[1], key=num)[0])))]

def text(s, x, y, h=0.8, layer=FS, justify_left=True, w=None, rot=0):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    style(t, h, w)
    t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    t.SetLayer(layer)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    if justify_left:
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    b.Add(t)
    return t

# Freie Flächen für die Legende (x, y, Zeilen), Platinenkoordinaten in mm
# Narrow board: no room on the front, the legend goes to the back under the title
AREAS = []   # legend on the back (Stefan 22.12.)
STEP = 1.15
slots = [(x, y + i * STEP, 0) for x, y, n in AREAS for i in range(n)]
if not AREAS:   # narrow board: legend inside the DIP bodies, between the pad rows
    for f in b.GetFootprints():
        if 'DIP' not in f.GetFPID().GetLibItemName().wx_str():
            continue
        px = sorted({TO(p.GetPosition().x) for p in f.Pads()}); py = sorted({TO(p.GetPosition().y) for p in f.Pads()})
        if len(px) == 2:    # upright: lines run bottom to top, stacked left to right
            x0, x1 = px[0] + 1.3, px[1] - 1.3
            n = int((x1 - x0) / STEP); xs = (x0 + x1) / 2 - (n - 1) * STEP / 2
            slots += [(xs + i * STEP - OX, py[-1] - OY, 90) for i in range(n)]
        else:
            y0, y1 = py[0] + 1.3, py[1] - 1.3
            slots += [(px[0] - OX, y0 + 0.5 + i * STEP - OY, 0) for i in range(int((y1 - y0) / STEP))]
lines = ['fambach.net  Rev %s' % design.REV] + lines
BACK_LEGEND = []
# Legend on the back in the track-free areas reserved by mkpcb.LEGEND_AREAS (Stefan 22.12.)
BACK_AREAS = [(33.5, 20.5, 58.5, 35.6), (7.5, 26.3, 31.0, 34.2)] if W == 100 else []
if BACK_AREAS:
    lines = lines[1:]   # the title block already carries fambach.net and the revision
    todo = list(lines)
    for x1, y1, x2, y2 in BACK_AREAS:
        y = y1 + 0.8
        while todo and y + 0.5 < y2:
            t = text(todo[0], OX + x2 - 0.4, OY + y, 0.8, pcbnew.B_SilkS, w=0.6)
            if not (TO(t.GetBoundingBox().GetLeft()) >= OX + x1 and TO(t.GetBoundingBox().GetRight()) <= OX + x2 + 0.1):
                b.Remove(t)
                break
            todo.pop(0)
            y += STEP
    assert not todo, 'Legende passt nicht auf die Rückseite: %s' % todo
    lines = []
elif not slots:   # no free front area and no DIP body: the legend goes to the back, line by line
    BACK_LEGEND, lines = lines, []
assert len(lines) <= len(slots), 'Legende passt nicht: %d Zeilen' % len(lines)
clash = []
free_slots = list(slots)
for s in lines:
    # First free slot the line fits in: long lines skip slots that a part cuts short.
    for slot in free_slots:
        x, y, rot = slot
        t = text(s, OX + x, OY + y, w=0.6 if rot or not AREAS else 0.7, rot=rot)
        r = box(t)
        if inside(r) and not any(hit(grow(r, -0.3), c) for c in blocked):
            free_slots.remove(slot)
            break
        b.Remove(t)
    else:
        clash.append(s)
        continue
    blocked.append(r)

# Pad-Beschriftung: Akku-Polung (beide Seiten), Pin 1 der Steckverbinder
PAD_LABELS = ({('J13', '1'): '+', ('J13', '2'): '-', ('J11', '1'): '1', ('TP2', '1'): '+5V', ('TP3', '1'): '+3V3',
               ('TP4', '1'): 'VBAT', ('TP5', '1'): 'KEY', ('TP6', '1'): 'EN', ('TP7', '1'): 'LED', ('TP8', '1'): 'GND<',
               ('TP9', '1'): 'GND'} if W == 100
              else {('J1', '1'): '1'})
fp = {f.GetReference(): f for f in b.GetFootprints()}
for (ref, num), s in PAD_LABELS.items():
    p = [p for p in fp[ref].Pads() if p.GetNumber() == num][0]
    x, y = TO(p.GetPosition().x), TO(p.GetPosition().y) - TO(p.GetSize().y) / 2 - 1.0
    if s.endswith('<'):   # label left of the pad instead of above it
        s, x, y = s[:-1], x - TO(p.GetSize().x) / 2 - 0.8, TO(p.GetPosition().y)
    for layer in ((FS, pcbnew.B_SilkS) if ref == 'J13' else (FS,)):
        t = text(s, x, y, 1.2 if s in '+-' else 0.8, layer, False)
    blocked.append(grow(box(t), 0.1))

unplaced = []
for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
    ref = f.GetReference()
    f.Value().SetVisible(False)
    t = f.Reference()
    if not t.IsVisible() or ref.startswith('H'):
        t.SetVisible(False)
        continue
    style(t)
    fb = box(f)
    cx, cy = (fb[0] + fb[2]) / 2, (fb[1] + fb[3]) / 2
    best = None
    for size, rot in ((0.8, 0), (0.8, 90), (0.65, 0), (0.65, 90)):
        if best is not None and size < 0.8:
            break
        style(t, size)
        t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        t.SetPosition(pcbnew.VECTOR2I(MM(cx), MM(cy)))
        tw = TO(t.GetBoundingBox().GetWidth()) / 2
        th = TO(t.GetBoundingBox().GetHeight()) / 2
        for d in (0.0, 0.6, 1.2, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0):
            for k, (x, y) in enumerate(((cx, fb[1] - th - 0.15 - d), (cx, fb[3] + th + 0.15 + d),
                                        (fb[0] - tw - 0.15 - d, cy), (fb[2] + tw + 0.15 + d, cy), (cx, cy))):
                r = (x - tw, y - th, x + tw, y + th)
                s = free(r, ref)
                if s is not None:
                    cost = s * 10 + d + (0.5 if rot else 0)
                    if ref.startswith('JP') and (k != 1 or rot):   # jumper labels below, all alike (Stefan 21.12.)
                        cost += 100
                    if best is None or cost < best[0]:
                        best = (cost, rot, x, y, r, size)
    if best is None:
        unplaced.append(ref)
        t.SetVisible(False)
        continue
    _, rot, x, y, r, size = best
    style(t, size)
    t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    blocked.append(grow(r, 0.1))

# Titel auf der Rückseite, dort wo keine Pads liegen
pads = [grow(box(p), 0.3) for f in b.GetFootprints() for p in f.Pads()
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) or f.IsFlipped()]
pads += [grow(box(t), 0.2) for t in b.GetTracks() if t.IsOnLayer(pcbnew.B_Cu)]
title = (('fambach.net', 2.0), (design.TITLE, 1.2), ('Rev %s' % design.REV, 1.2)) if W >= 60 else \
    (('fambach.net', 2.0),) + tuple((s, 1.0) for s in design.TITLE.split(' - ')) + (('Rev %s' % design.REV, 1.0),)
# Front fallback when the back is full of tracks: avoid every pad, front track and placed silk.
front = [grow(box(p), 0.3) for f in b.GetFootprints() for p in f.Pads()]
front += [grow(box(t), 0.2) for t in b.GetTracks() if t.IsOnLayer(pcbnew.F_Cu)] + list(blocked)
def try_block(block, cx, y0, layer=pcbnew.B_SilkS):
    keep = pads if layer == pcbnew.B_SilkS else front
    ts, y = [], y0
    for s, h in block:
        ts.append(text(s, cx, y, h, layer, False, w=0.7 if h < 1 else None))
        y += max(h * 1.4, 1.15) + (0.8 if h >= 1 else 0)
    if all(inside(box(t)) and not any(hit(box(t), p) for p in keep) for t in ts):
        keep.extend(grow(box(t), 0.3) for t in ts)
        return True
    for t in ts:
        b.Remove(t)
    return False

def place_block(block, name):
    xs = (50, 40, 60, 30, 70) if W >= 60 else (W / 2, W / 2 - 4, W / 2 + 4, W / 2 - 7, W / 2 + 7)
    for scale in (1.0, 0.8, 0.65):
        sb = tuple((s, max(h * scale, 0.8)) for s, h in block)
        for y0, cx in ((OY + 1.5 + k * 0.5, OX + c) for k in range(120) for c in xs):
            if try_block(sb, cx, y0):
                return
    for scale in (1.0, 0.8, 0.65):
        sb = tuple((s, max(h * scale, 0.8)) for s, h in block)
        for y0, cx in ((OY + 1.5 + k * 0.5, OX + c) for k in range(120) for c in xs):
            if try_block(sb, cx, y0, pcbnew.F_SilkS):
                print('%s auf der Vorderseite' % block[0][0])
                return
    raise SystemExit('kein Platz für %s auf der Rückseite' % name)

if W >= 60:
    place_block(title, 'den Titel')
else:   # narrow board: one line per block
    for line in title:
        place_block((line,), 'den Titel')
# Narrow board: legend in chunks wherever the back is free
for i in range(0, len(BACK_LEGEND), 1):
    place_block(tuple((s, 0.8) for s in BACK_LEGEND[i:i + 1]), 'die Legende')
b.Save(pcbfile)
print('legend lines', len(lines), 'clash', clash, 'refs unplaced', unplaced)
