# Erzeugt die runde Platine (ungeroutet) aus design.py: python3 mkpcb.py <variante> <ausgabe.kicad_pcb>
import math, sys, json
import pcbnew
from design import design, R_BOARD, HOLE_X

FP = '/usr/share/kicad/footprints/'
MM = pcbnew.FromMM
D = design(sys.argv[1])
UUIDS = json.load(open('/tmp/uuids-taster-%s.json' % sys.argv[1]))
OX, OY = 100.0, 100.0   # Platinenmitte im KiCad-Koordinatensystem

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetTrackWidth(MM(0.25))
nc.SetClearance(MM(0.15))
nc.SetViaDrill(MM(0.3))
nc.SetViaDiameter(MM(0.6))
ds.m_TrackMinWidth = MM(0.15)
ds.m_CopperEdgeClearance = MM(0.3)

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(b, name if name in ('GND', '+5V') else '/' + name)
        b.Add(n)
        nets[name] = n
    return nets[name]

for ref, (lib_id, value, fpid, _, conn) in D['parts'].items():
    lib, name = fpid.split(':')
    f = pcbnew.FootprintLoad(FP + lib + '.pretty', name)
    f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetReference(ref)
    f.SetValue(value)
    f.SetPath(pcbnew.KIID_PATH('/' + UUIDS[ref]))
    b.Add(f)
    x, y, rot, side = D['place'][ref]
    if ref == 'SW1':
        # Footprint origin is pin 1; the switch centre sits at (-2.54, 5.08) from it.
        f.SetPosition(pcbnew.VECTOR2I(MM(OX + 2.54), MM(OY - 5.08)))
        f.SetOrientationDegrees(rot)
        centre = [p for p in f.Pads() if p.GetNumber() == '' and abs(pcbnew.ToMM(p.GetDrillSize().x) - 4.0) < 0.01][0]
        c = centre.GetPosition()
        f.Move(pcbnew.VECTOR2I(MM(OX + x) - c.x, MM(OY + y) - c.y))
    else:
        f.SetPosition(pcbnew.VECTOR2I(MM(OX), MM(OY)))
        if side == 'B':
            f.Flip(f.GetPosition(), False)
        f.SetOrientationDegrees(rot)
        bb = f.GetBoundingBox(False, False)
        cx, cy = (bb.GetLeft() + bb.GetRight()) // 2, (bb.GetTop() + bb.GetBottom()) // 2
        f.Move(pcbnew.VECTOR2I(MM(OX + x) - cx, MM(OY + y) - cy))
    f.Reference().SetVisible(False)
    for p in f.Pads():
        n = conn.get(p.GetNumber())
        if n:
            p.SetNet(net(n))

# Mounting holes 2.0 mm for the original self-tapping screws
for i, sx in enumerate((-1, 1)):
    f = pcbnew.FOOTPRINT(b)
    f.SetReference('H%d' % (i + 1))
    f.SetValue('Befestigung 2,0')
    f.Reference().SetVisible(False)
    f.Value().SetVisible(False)
    p = pcbnew.PAD(f)
    p.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
    p.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    p.SetSize(pcbnew.VECTOR2I(MM(2.0), MM(2.0)))
    p.SetDrillSize(pcbnew.VECTOR2I(MM(2.0), MM(2.0)))
    ls = pcbnew.LSET.AllCuMask()
    ls.AddLayer(pcbnew.F_Mask)
    ls.AddLayer(pcbnew.B_Mask)
    p.SetLayerSet(ls)
    f.Add(p)
    f.SetPosition(pcbnew.VECTOR2I(MM(OX + sx * HOLE_X), MM(OY)))
    p.SetPosition(f.GetPosition())
    b.Add(f)

c = pcbnew.PCB_SHAPE(b)
c.SetShape(pcbnew.SHAPE_T_CIRCLE)
c.SetLayer(pcbnew.Edge_Cuts)
c.SetWidth(MM(0.1))
c.SetCenter(pcbnew.VECTOR2I(MM(OX), MM(OY)))
# Routed against a slightly smaller outline so the autorouter keeps the edge clearance; finish.py restores it.
c.SetEnd(pcbnew.VECTOR2I(MM(OX + R_BOARD - 0.2), MM(OY)))
b.Add(c)

def text(t, x, y, size, layer, rot=0):
    s = pcbnew.PCB_TEXT(b)
    s.SetText(t)
    s.SetLayer(layer)
    s.SetPosition(pcbnew.VECTOR2I(MM(OX + x), MM(OY + y)))
    s.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
    s.SetTextThickness(MM(size * 0.15))
    s.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS:
        s.SetMirrored(True)
    b.Add(s)

for t, x, y, sz, rot in D.get('btexts', []):
    text(t, x, y, sz, pcbnew.B_SilkS, rot)
b.Save(sys.argv[2])
print('saved', sys.argv[2])
