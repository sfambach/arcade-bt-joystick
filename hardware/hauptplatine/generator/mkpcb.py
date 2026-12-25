# Places the main board (100 x 60 mm, unrouted) from design.P: python3 mkpcb.py <out.kicad_pcb>
# Placement follows the sketch skizze-layout/layout-skizze.png agreed with Stefan on 2026-12-16.
import sys
import pcbnew
from design import P

FP = '/usr/share/kicad/footprints/'
MM, TOMM = pcbnew.FromMM, pcbnew.ToMM
OX, OY = 100.0, 100.0          # board corner (back left) in KiCad coordinates
W, H = 100.0, 60.0
INSET = 0.3                    # routing outline inset, finish.py restores the real outline
POWER = {'GND', '+5V', 'VBUS', '+BATT', 'SW', '+3V3'}

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()
ns = ds.m_NetSettings
dflt = ns.m_DefaultNetClass
dflt.SetTrackWidth(MM(0.25))
dflt.SetClearance(MM(0.2))
dflt.SetViaDrill(MM(0.3))
dflt.SetViaDiameter(MM(0.6))
pwr = pcbnew.NETCLASS('Power')
pwr.SetTrackWidth(MM(0.6))
pwr.SetClearance(MM(0.2))
pwr.SetViaDrill(MM(0.4))
pwr.SetViaDiameter(MM(0.8))
ns.m_NetClasses['Power'] = pwr
ds.m_TrackMinWidth = MM(0.2)
ds.m_CopperEdgeClearance = MM(0.3)

nets = {}
def net(name):
    name = 'GND' if name.startswith('GND@') else name
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(b, name if name in POWER else '/' + name)
        b.Add(n)
        if name in POWER:
            n.SetNetClass(pwr)
        nets[name] = n
    return nets[name]

def bbox(f):
    bb = f.GetBoundingBox(False, False)
    return TOMM(bb.GetLeft()), TOMM(bb.GetTop()), TOMM(bb.GetRight()), TOMM(bb.GetBottom())

def pad(f, num):
    return [p for p in f.Pads() if p.GetNumber() == num][0]

FPS = {}
def load(ref):
    lib, value, fpid, _, _, conn = P[ref]
    l, name = fpid.split(':')
    f = pcbnew.FootprintLoad(FP + l + '.pretty', name)
    f.SetFPID(pcbnew.LIB_ID(l, name))
    f.SetReference(ref)
    f.SetValue(value)
    b.Add(f)
    for p in f.Pads():
        n = conn.get(p.GetNumber())
        if n:
            p.SetNet(net(n))
    FPS[ref] = f
    return f

def place(ref, x, y, rot=0, top=None, right=None, at_pad=None):
    """Centre of the footprint body at board (x, y); or its top/right edge on a line; or a given pad on (x, y)."""
    f = FPS.get(ref) or load(ref)
    f.SetPosition(pcbnew.VECTOR2I(MM(OX), MM(OY)))
    f.SetOrientationDegrees(rot)
    l, t, r, btm = bbox(f)
    if at_pad:
        p = pad(f, at_pad).GetPosition()
        dx, dy = OX + x - TOMM(p.x), OY + y - TOMM(p.y)
    else:
        dx, dy = OX + x - (l + r) / 2, OY + y - (t + btm) / 2
        if top is not None:
            dy = OY + top - t
        if right is not None:
            dx = OX + right - r
    f.Move(pcbnew.VECTOR2I(MM(dx), MM(dy)))
    return f

def pin_xy(ref, num):
    p = pad(FPS[ref], num).GetPosition()
    return TOMM(p.x) - OX, TOMM(p.y) - OY

# --- back edge: on/off switch, USB-C, ESP module ------------------------------------------
place('SW1', 15, 0, 0, top=-5.8)                 # angled, body flush with the back edge, plunger through the wall (Stefan 22.12.)
place('J12', 38, 0, 180, top=-0.6)                # mouth to the back edge
# >= 3 mm between the fine-pitch USB-C pins and the next part, for hand soldering (Stefan 22.12.)
place('U2', 40, 14.5, 90)
place('R1', 36, 14, 90)
place('R2', 44.2, 14, 90)
# Module body is 18 x 25.6 mm around its origin, pad 1 at (-8.75, -5.26); antenna end flush with the back edge.
ESP = (68.0, 13.1)   # its antenna keep-out spans x 44..92 for y < 6.3
place('U1', ESP[0] - 8.75, ESP[1] - 5.26, 0, at_pad='1')
# --- power, left ----------------------------------------------------------------------
# moved down and spread (Stefan 22.12.)
place('U3', 12, 17, 0)
place('L1', 21.5, 17, 0)
place('C8', 30.5, 17, 0)
place('Q1', 23, 6.5, 0)
place('R5', 27, 6.5, 90)
for i, ref in enumerate(['C1', 'R3', 'C2', 'C3', 'R4', 'C4', 'C5', 'C6', 'C7']):
    place(ref, 8 + i * 3.5, 25, 90)
for i, ref in enumerate(['R6', 'R7', 'C9']):
    place(ref, 20 + i * 3.5, 30.5, 90)
place('J13', 4.5, 29.4, 90)   # left edge, room for the ADC above J1/J2 (Stefan 21.12.)
# --- ESP support, right of the module -------------------------------------------------
place('U10', 85, 8.2, 0)
# 3.5 mm grid, >= 1.5 mm between pads for hand soldering (Stefan 25.12.)
place('C40', 81.5, 12.8, 90)
place('C41', 85, 12.8, 90)
place('C42', 88.5, 12.8, 90)
place('R40', 81.5, 17.3, 90)
place('C43', 85, 17.3, 90)
place('R41', 88.5, 17.3, 90)
place('SW2', 85, 23.2, 0)
place('SW3', 85, 30.5, 0)
# --- analog: ADS1115 module flat on a 1x10 socket between RN1 and RN2, body towards the ESP (Stefan 22.12.) ---
place('U11', (14.4 + 5 * 2.54 + 57.2 + 2 * 2.54) / 2, 37.5, 90)   # centred between RN1 and RN2 (Stefan 22.12.)
place('J11', 94.0, 22.0, 0, at_pad='1')          # pins stick out over the right edge into the add-on board
# --- middle: pull-ups, debounce, LED buffer ---------------------------------------------
place('RN1', 14.4, 37.5, 0, at_pad='1')   # RN1, ADS, RN2 evenly spaced (Stefan 22.12.)   # above J2/J3, near the jumpers (Stefan 21.12.)
place('RN2', 57.2 + 2 * 2.54, 37.5, 0, at_pad='1')   # above J6 (Stefan 21.12.)
for i in range(6, 10):   # joystick debounce caps under RN2; button caps sit at their sockets (below)
    x, _ = pin_xy('RN%d' % (i // 5 + 1), str(i % 5 + 2))
    place('C%d' % (20 + i), 65.9 + (i - 6) * 3.2, 33.6, 90)   # 3.2 mm grid, >= 1.5 mm between pads
place('U4', 64.6, 29.0, 0)
place('C10', 59.6, 29.0, 0)
place('R8', 69.6, 29.0, 0)
# --- sockets, front: pin 1 (GND) towards the front edge, all pins of one kind on one line ---
SY = 48.5   # XH bodies (12.4 mm) clear of U4
for i in range(7):
    ref = 'J%d' % (i + 1)
    cx = 11 + i * 11
    for rot in (90, 270):
        place(ref, cx, SY, rot)
        if pin_xy(ref, '1')[1] > pin_xy(ref, '5')[1]:
            break
    if i < 6:
        jp = 'JP%d' % (i + 1)
        y3, y4 = pin_xy(ref, '3')[1], pin_xy(ref, '4')[1]
        place(jp, cx + 5.6, (y3 + y4) / 2, 0)
        if pin_xy(jp, '1')[1] > pin_xy(jp, '2')[1]:
            place(jp, cx + 5.6, (y3 + y4) / 2, 180)
place('TP1', 11 + 5 * 11 + 5.6, SY + 5, 0)
# analog sockets: stick J8 next to J7, single channel J9 left of RN1 on the ADS row, J10 above J8 (Stefan 22.12.)
place('J8', 88, SY + 0.5, 90)
if pin_xy('J8', '1')[1] < pin_xy('J8', '5')[1]:
    place('J8', 88, SY + 0.5, 270)
place('J9', 7.2, 37.0, 0)
place('J10', 86.5, 37.6, 0)
place('R9', 78.0, 29.0, 90)
place('C30', 74.4, 29.0, 0)
place('R10', 30, 31.5, 90)
place('C31', 33.5, 31.5, 90)
# Button debounce caps in the gap above each jumper, next to pin 5 (Stefan 21.12.)
for i in range(6):
    jx, jy = pin_xy('JP%d' % (i + 1), '1')
    jy2 = pin_xy('JP%d' % (i + 1), '2')[1]
    y5 = pin_xy('J%d' % (i + 1), '5')[1]   # level with the button pin 5 (Stefan 22.12.)
    place('C%d' % (20 + i), 11 + i * 11 + 5.6, y5 - 0.6, 0)
# --- test points in the free spots, labelled on the silkscreen by their value ---
for ref, x, y, rot in [('TP2', 49, 18.5, 0), ('TP3', 53.5, 18.5, 0), ('TP4', 4.8, 11.5, 0), ('TP5', 4.8, 16, 0),
                       ('TP6', 96.5, 11.5, 0), ('TP7', 4.8, 20.5, 0), ('TP8', 50, 9.5, 0), ('TP9', 51, 14.2, 0)]:
    place(ref, x, y, rot)

missing = set(P) - set(FPS)
assert not missing, missing

# Mounting holes M3, corners
for i, (x, y) in enumerate([(4, 4), (96, 4), (4, 56), (96, 56)]):
    f = pcbnew.FootprintLoad(FP + 'MountingHole.pretty', 'MountingHole_3.2mm_M3')
    f.SetReference('H%d' % (i + 1))
    f.SetValue('M3')
    f.SetPosition(pcbnew.VECTOR2I(MM(OX + x), MM(OY + y)))
    b.Add(f)

# Solder holes from the back under the thermal pads (Stefan solders v1 himself)
def solder_hole(ref, padnum, drill):
    p = pad(FPS[ref], padnum)
    c = p.GetPosition()
    if ref == 'U1':   # centre of the 3 x 3 GND pad grid
        c = pcbnew.VECTOR2I(MM(OX + ESP[0] - 1.5), MM(OY + ESP[1] + 2.46))
    f = pcbnew.FOOTPRINT(b)
    f.SetReference('LOCH_' + ref)
    f.SetValue('Lötloch')
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    h = pcbnew.PAD(f)
    h.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    h.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    h.SetSize(pcbnew.VECTOR2I(MM(drill + 0.6), MM(drill + 0.6)))
    h.SetDrillSize(pcbnew.VECTOR2I(MM(drill), MM(drill)))
    h.SetLayerSet(pcbnew.PAD.PTHMask())
    h.SetNumber('1')
    h.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
    f.Add(h)
    f.SetPosition(c)
    h.SetPosition(c)
    b.Add(f)
    h.SetNet(net('GND'))
solder_hole('U3', '9', 1.5)
solder_hole('U1', '41', 1.8)
# The module's own 0.2 mm thermal vias are below JLC's drill minimum; the solder hole replaces them
for p in list(FPS['U1'].Pads()):
    if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
        FPS['U1'].Remove(p)
for ref, num in (('U1', '41'), ('U3', '9')):
    for p in FPS[ref].Pads():
        if p.GetNumber() == num:
            p.SetZoneConnection(pcbnew.ZONE_CONNECTION_FULL)


# Outline (inset for routing)
def outline(inset):
    pts = [(inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        s = pcbnew.PCB_SHAPE(b)
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(MM(0.1))
        s.SetStart(pcbnew.VECTOR2I(MM(OX + x1), MM(OY + y1)))
        s.SetEnd(pcbnew.VECTOR2I(MM(OX + x2), MM(OY + y2)))
        b.Add(s)
# Back-side areas without tracks for the parts legend (Stefan 22.12.: legend on the back), must match silk.BACK_AREAS
LEGEND_AREAS = [(33.5, 20.5, 58.5, 35.6), (7.5, 26.3, 31.0, 34.2)] if W == 100 else []
for x1, y1, x2, y2 in LEGEND_AREAS:
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
    z.SetDoNotAllowCopperPour(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    z.SetLayer(pcbnew.B_Cu)
    ol = z.Outline(); ol.NewOutline()
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        ol.Append(MM(OX + x), MM(OY + y))
    b.Add(z)
outline(INSET)
b.Save(sys.argv[1])
print('saved', sys.argv[1], len(FPS), 'parts')
