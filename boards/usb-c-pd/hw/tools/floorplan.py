"""Phase 2 floorplan: places the real footprints, checks outline and collisions. Board frame: origin = left end of the USB edge, mm."""
import os, sys, itertools, pcbnew
from pcbnew import VECTOR2I, FromMM as mm
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, '..', 'lib', 'minipcb.pretty')
KI = '/usr/share/kicad/footprints/'
W, H, OX, OY = 34.0, 58.5, 100.0, 60.0
TB = 'TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal'
P = [  # ref, lib, footprint, x, y, rotation
 ('U1', LIB, 'Adafruit_5807_HUSB238', 0.5, 0.0, 0),
 ('U2', LIB, 'Waveshare_DC5-36-TO-DC3V3-5', 0.5, 25.2, 0),
 ('U3', LIB, 'Waveshare_DC5-36-TO-DC3V3-5', 17.5, 25.2, 0),
 ('J2', KI+'TerminalBlock_Phoenix.pretty', TB, 29.4, 18.3, 90),
 ('J1', KI+'Connector_JST.pretty', 'JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical', 26.5, 14.43, 90),
 ('LED1', KI+'LED_THT.pretty', 'LED_D3.0mm', 29.7, 23.0, 0),
 ('R1', KI+'Resistor_THT.pretty', 'R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical', 22.5, 10.0, 90),
 ('D1', KI+'Diode_THT.pretty', 'D_DO-35_SOD27_P2.54mm_Vertical_AnodeUp', 22.5, 17.0, 90),
]
ALLOWED = {('J1', 'J2')}      # one or the other is fitted
EDGE_OK = {'U1': 0.0, 'J2': 0.0}   # reach the edge on purpose
b = pcbnew.BOARD()
r = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_RECT); r.SetLayer(pcbnew.Edge_Cuts); r.SetWidth(mm(0.1))
r.SetStart(VECTOR2I(mm(OX), mm(OY))); r.SetEnd(VECTOR2I(mm(OX+W), mm(OY+H))); b.Add(r)
fps = {}
for ref, lib, name, x, y, rot in P:
    f = pcbnew.FootprintLoad(lib, name); assert f, name
    f.SetReference(ref); f.Value().SetVisible(False); b.Add(f); f.SetPosition(VECTOR2I(mm(OX+x), mm(OY+y))); f.SetOrientationDegrees(rot); fps[ref] = f
bad = 0
def body(f):     # fabrication outline = real body
    bb = None
    for g in f.GraphicalItems():
        if g.GetLayer() == pcbnew.F_Fab and isinstance(g, pcbnew.PCB_SHAPE):
            q = g.GetBoundingBox(); q.Inflate(-g.GetWidth()//2)
            if bb is None: bb = pcbnew.BOX2I(q.GetPosition(), q.GetSize())
            else: bb.Merge(q)
    return bb
def fmt(q): return '%.2f..%.2f x %.2f..%.2f' % (q.GetLeft()/1e6-OX, q.GetRight()/1e6-OX, q.GetTop()/1e6-OY, q.GetBottom()/1e6-OY)
for ref, f in fps.items():
    q = body(f); print(f'{ref:5s} body {fmt(q)}')
    for p in f.Pads():
        c = p.GetPosition(); rad = max(p.GetSize().x, p.GetSize().y)/2e6
        x, y = c.x/1e6-OX, c.y/1e6-OY
        d = min(x, W-x, y, H-y) - rad
        if d < 0.5: bad += 1; print(f'  FAIL pad {ref}.{p.GetNumber()} copper to edge {d:.2f}')
def gap(a, c):
    dx = max(a.GetLeft(), c.GetLeft()) - min(a.GetRight(), c.GetRight()); dy = max(a.GetTop(), c.GetTop()) - min(a.GetBottom(), c.GetBottom())
    return max(dx, dy)/1e6
for (ra, fa), (rc, fc) in itertools.combinations(fps.items(), 2):
    g = gap(body(fa), body(fc))
    ok = g >= 0.2 or (ra, rc) in ALLOWED or (rc, ra) in ALLOWED
    if g < 1.0: print(f'gap {ra}-{rc} {g:.2f} mm', 'ok' if ok else 'FAIL')
    bad += not ok
    for pa in fa.Pads():
        for pc in fc.Pads():
            q = gap(pa.GetBoundingBox(), pc.GetBoundingBox())
            if q < 0.3: bad += 1; print(f'  FAIL pads {ra}.{pa.GetNumber()} {rc}.{pc.GetNumber()} {q:.2f}')
print('board %.1f x %.1f mm;' % (W, H), 'floorplan', 'OK' if not bad else f'{bad} FAIL')
pcbnew.SaveBoard(sys.argv[1], b); sys.exit(bool(bad))
