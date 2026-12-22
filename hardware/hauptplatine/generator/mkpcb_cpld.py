# Places the CPLD retro add-on board (35 x 60 mm, unrouted) from design_cpld.P: python3 mkpcb_cpld.py <out.kicad_pcb>
# J1 socket at the left edge mates with J11 of the main board (same y frame, boards top-aligned).
import sys
import pcbnew
from design_cpld import P

FP = '/usr/share/kicad/footprints/'
MM, TOMM = pcbnew.FromMM, pcbnew.ToMM
OX, OY = 100.0, 100.0          # board corner (back left) in KiCad coordinates
W, H = 35.0, 60.0
INSET = 0.3                    # routing outline inset, finish.py restores the real outline
POWER = {'GND', '+5V', '+3V3', 'HOST_5V'}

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

# --- J1: header J11 of the main board: pin 1 at main x 94, its body ends at 100.58 and the socket mouth
# sits against it. Add-on left edge = main x 101, so socket pin 1 is at local x 100.58 + 12.57 - 101 = 12.15.
place('J1', 12.15, 22.0, 0, at_pad='1')
# --- J2 retro port at the back edge (cable leaves backwards), clear of the corner holes
place('J2', 17.5, 10.6, 90)
# --- CPLD in the middle, decoupling directly below, JTAG header in the free corner under the socket
place('U1', 25.0, 33.0, 0)
for i, ref in enumerate(['C1', 'C2', 'C3', 'C4']):
    place(ref, 19.0 + i * 3.5, 43.0, 90)
place('C5', 24.5, 46.5, 0)
for i, ref in enumerate(['R1', 'R2', 'R3', 'R4', 'R5']):
    place(ref, 21.0 + i * 2.6, 50.0, 90)
place('J3', 12.5, 49.8, 90)
# Alternative XC9572XL and its decoupling on the back, under U1 (only one CPLD is fitted)
for ref, x, y, rot in [('U2', 25.0, 33.0, 0), ('C6', 20.0, 23.5, 0), ('C7', 24.0, 23.5, 0), ('C8', 28.0, 23.5, 0)]:
    f = place(ref, x, y, rot)
    f.Flip(f.GetPosition(), False)
    l, t, r, btm = bbox(f)
    f.Move(pcbnew.VECTOR2I(MM(OX + x - (l + r) / 2), MM(OY + y - (t + btm) / 2)))
missing = set(P) - set(FPS)
assert not missing, missing

for i, (x, y) in enumerate([(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)]):
    f = pcbnew.FootprintLoad(FP + 'MountingHole.pretty', 'MountingHole_3.2mm_M3')
    f.SetReference('H%d' % (i + 1))
    f.SetValue('M3')
    f.SetPosition(pcbnew.VECTOR2I(MM(OX + x), MM(OY + y)))
    b.Add(f)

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
outline(INSET)
# The socket body overhangs the left edge by 0.42 mm on purpose: it butts against the header body.
b.Save(sys.argv[1])
print('saved', sys.argv[1], len(FPS), 'parts')
