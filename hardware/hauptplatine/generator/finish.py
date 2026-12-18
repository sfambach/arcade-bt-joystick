# Imports the Freerouting result, restores the real outline, pours GND on both layers:
# python3 finish.py <unrouted.kicad_pcb> <route.ses> <out.kicad_pcb>
import os, re, sys
import pcbnew
from sexpr import parse, find, first
src, ses, out = sys.argv[1:4]
MM = pcbnew.FromMM
OX, OY, W, H = 100.0, 100.0, float(os.environ.get('BOARD_W', 100)), 60.0
b = pcbnew.LoadBoard(src)
t = parse(open(ses).read())[0]
res = first(first(t, 'routes'), 'resolution')
scale = {'um': 1e-3, 'mm': 1.0}[res[1]] / float(res[2])
P = lambda x, y: pcbnew.VECTOR2I(MM(float(x) * scale), MM(-float(y) * scale))
layers = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu}
nt = nv = 0
for n in find(first(first(t, 'routes'), 'network_out'), 'net'):
    net = b.FindNet(n[1])
    assert net is not None, n[1]
    for w in find(n, 'wire'):
        path = first(w, 'path')
        layer, width, c = path[1], float(path[2]) * scale, path[3:]
        for i in range(0, len(c) - 2, 2):
            tr = pcbnew.PCB_TRACK(b)
            tr.SetStart(P(c[i], c[i + 1])); tr.SetEnd(P(c[i + 2], c[i + 3]))
            tr.SetWidth(MM(width)); tr.SetLayer(layers[layer]); tr.SetNet(net)
            b.Add(tr); nt += 1
    for v in find(n, 'via'):
        m = re.search(r'_(\d+):(\d+)_um', v[1])
        via = pcbnew.PCB_VIA(b)
        via.SetPosition(P(v[2], v[3]))
        via.SetWidth(MM(int(m.group(1)) / 1000)); via.SetDrill(MM(int(m.group(2)) / 1000))
        via.SetNet(net); b.Add(via); nv += 1
for d in list(b.GetDrawings()):
    if d.GetLayer() == pcbnew.Edge_Cuts:
        b.Remove(d)
pts = [(0, 0), (W, 0), (W, H), (0, H)]
for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1))
    s.SetStart(pcbnew.VECTOR2I(MM(OX + x1), MM(OY + y1))); s.SetEnd(pcbnew.VECTOR2I(MM(OX + x2), MM(OY + y2)))
    b.Add(s)
gnd = b.FindNet('GND')
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer); z.SetNet(gnd)
    z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.4))
    ol = z.Outline(); ol.NewOutline()
    for x, y in pts:
        ol.Append(MM(OX + x), MM(OY + y))
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(out)
print('tracks', nt, 'vias', nv)
