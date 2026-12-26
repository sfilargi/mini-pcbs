"""Layout: placement from the floorplan, copper areas, the two thin tracks, silkscreen. Board frame: origin = left end of the USB edge, mm."""
import os, sys, math, pcbnew
sys.path.insert(0, os.path.dirname(__file__))
from pcbnew import VECTOR2I, FromMM as mm
import proj, design
from check_netlist import load_netlist
W, H, OX, OY, RC = 34.0, 58.5, 100.0, 60.0, 1.0
F, B = pcbnew.F_Cu, pcbnew.B_Cu
P = lambda x, y: VECTOR2I(mm(OX + x), mm(OY + y))
PLACE = {"U1": (0.5, 0, 0), "U2": (0.5, 25.2, 0), "U3": (17.5, 25.2, 0), "J1": (29.4, 18.3, 90), "LED1": (29.7, 23.0, 0), "R1": (22.5, 10.0, 90), "D1": (22.5, 17.0, 90)}
comps, netl = load_netlist(f"{proj.OUT}/{proj.PROJ}.net")
b = pcbnew.NewBoard(proj.PROJ + ".kicad_pcb")
b.SetCopperLayerCount(2)
nets = {}
for n in design.nets():
    nets[n] = pcbnew.NETINFO_ITEM(b, "/" + n); b.Add(nets[n])
def shape(layer, w, *pts, arc=None):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC if arc else pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(mm(w))
    if arc: s.SetArcGeometry(P(*pts[0]), P(*arc), P(*pts[1]))
    else: s.SetStart(P(*pts[0])); s.SetEnd(P(*pts[1]))
    b.Add(s)
E, k = pcbnew.Edge_Cuts, RC * (1 - math.sqrt(0.5))
for a, c in (((RC, 0), (W-RC, 0)), ((W, RC), (W, H-RC)), ((W-RC, H), (RC, H)), ((0, H-RC), (0, RC))): shape(E, 0.1, a, c)
for a, c, m in (((0, RC), (RC, 0), (k, k)), ((W-RC, 0), (W, RC), (W-k, k)), ((W, H-RC), (W-RC, H), (W-k, H-k)), ((RC, H), (0, H-RC), (k, H-k))): shape(E, 0.1, a, c, arc=m)

WIDE = {("U1", "3"), ("D1", "1"), ("D1", "2"), ("R1", "1"), ("R1", "2"), ("U3", "3"), ("J1", "1")}      # hand-soldered beside another rail: a bridge would put VIN on 3V3 or 5V
for c in design.COMPONENTS:
    lib, name = c["fp"].split(":"); x, y, rot = PLACE[c["ref"]]
    f = pcbnew.FootprintLoad(f"lib/{lib}.pretty", name); f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetReference(c["ref"]); f.SetValue(c["value"]); b.Add(f); f.SetPosition(P(x, y)); f.SetOrientationDegrees(rot)
    f.SetPath(pcbnew.KIID_PATH("/" + comps[c["ref"]]["tstamp"][0])); f.Value().SetVisible(False)
    if c["mpn"]:
        f.SetField("MPN", c["mpn"]); [q.SetVisible(False) for q in f.GetFields() if q.GetName() == "MPN"]
    for p in f.Pads():
        if (c["ref"], p.GetNumber()) in WIDE: p.SetLocalClearance(mm(0.6))
        n = c["pins"].get(p.GetNumber())
        if n: p.SetNet(nets[n])
        if c["ref"] == "U1" and n == "GND": p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)      # solid, but on the bottom only (area "U1 ground" below)
        elif p.GetNumber():
            u = next(k for k, v in netl.items() if (c["ref"], p.GetNumber()) in v)
            if u not in nets: nets[u] = pcbnew.NETINFO_ITEM(b, u); b.Add(nets[u])
            p.SetNet(nets[u])

def zone(layer, net, pts, prio, name, conn=pcbnew.ZONE_CONNECTION_FULL):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets[net]); z.SetZoneName(name); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.5)); z.SetPadConnection(conn)
    z.SetThermalReliefGap(mm(0.35)); z.SetThermalReliefSpokeWidth(mm(1.0)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(mm(OX + x), mm(OY + y))
    b.Add(z)
full = [(1.0, 0.5), (W-1.0, 0.5), (W-0.5, 1.0), (W-0.5, H-1.0), (W-1.0, H-0.5), (1.0, H-0.5), (0.5, H-1.0), (0.5, 1.0)]
TH = pcbnew.ZONE_CONNECTION_THERMAL                # ground pads: thermal, or the planes take the heat of the iron. Power areas are small: solid
zone(F, "GND", full, 0, "GND top", TH); zone(B, "GND", full, 0, "GND bottom", TH)
for x in (2.913, 18.153):                          # no copper under the M2.5 screws, washers and nuts
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayerSet(pcbnew.LSET.AllCuMask(2)); z.SetZoneName("screw")
    z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for a in range(0, 360, 10): o.Append(mm(OX + x + 2.9*math.cos(math.radians(a))), mm(OY + 2.54 + 2.9*math.sin(math.radians(a))))
    b.Add(z)
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(F); z.SetZoneName("U1 ground")     # solid on both layers would be too hard to solder
z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
o = z.Outline(); o.NewOutline()
for x, y in ((11.1, 17.7), (13.6, 17.7), (14.5, 19.7), (14.5, 22.2), (11.1, 22.2)): o.Append(mm(OX + x), mm(OY + y))
b.Add(z)
# 5V, top: from U2 along the gap between U1 and the regulators, up to J1 pin 1
zone(F, "5V", [(0.8, 22.2), (24.3, 22.2), (24.3, 13.1), (28.2, 13.1), (28.2, 16.3), (31.2, 16.3), (31.2, 20.3), (28.3, 20.3), (28.3, 25.3), (8.4, 25.3), (8.4, 28.2), (0.8, 28.2)], 2, "5V")
# 3V3, bottom: from U3 up past R1 / D1 to J1 pin 4
zone(B, "3V3", [(18.6, 25.6), (19.6, 24.6), (19.6, 6.0), (21.6, 4.0), (21.6, 1.2), (31.2, 1.2), (31.2, 5.3), (28.0, 5.3), (28.0, 8.2), (25.2, 8.2), (25.2, 28.2), (18.6, 28.2)], 2, "3V3")
# VIN, bottom: from U1 over its ground pins to the gap between U2 and U3, down, then to both inputs. U1 ground goes straight down to U2 ground
zone(B, "VIN", [(7.1, 14.3), (18.3, 14.3), (18.3, 25.2), (18.0, 25.6), (18.0, 28.6), (20.5, 31.0), (20.5, 49.5), (25.2, 49.5), (25.2, 56.2), (18.6, 56.2), (18.6, 52.6), (8.3, 52.6),
                (8.3, 56.2), (1.8, 56.2), (1.8, 49.5), (13.5, 49.5), (13.5, 31.0), (16.0, 28.6), (16.0, 25.4), (14.7, 24.1), (14.7, 17.6), (9.9, 17.6), (9.9, 20.4), (9.2, 22.0), (7.1, 22.0)], 2, "VIN")
def track(net, layer, w, *pts):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetLayer(layer); t.SetWidth(mm(w)); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetNet(nets[net]); b.Add(t)
track("VIN", F, 0.5, (17.5, 16.0), (17.5, 17.0), (22.5, 17.0))
track("PD_A", B, 0.5, (22.5, 14.46), (22.5, 10.0))
track("LED_A", F, 0.5, (22.5, 7.46), (22.5, 1.6), (23.1, 1.0), (32.4, 1.0), (33.0, 1.6), (33.0, 22.24), (32.24, 23.0))
def via(x, y, net="GND"):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetDrill(mm(0.4)); v.SetWidth(mm(0.8)); v.SetNet(nets[net]); b.Add(v)
via(17.5, 17.0, "VIN"); via(17.5, 16.0, "VIN")
for x, y in ((1.5, 10), (1.5, 18), (6, 10), (10.5, 10), (15, 10), (4, 13), (11, 12.8), (15, 12.8), (10.7, 24.3), (12.2, 24.3), (31.8, 10.7), (1.5, 31), (1.5, 40), (1.5, 48), (7, 31), (7, 40), (11.5, 31), (11.5, 40),
             (11.5, 48), (6.5, 48), (23, 31), (23, 40), (23, 47.5), (27.5, 31), (27.5, 40), (27.5, 49), (32.5, 30), (32.5, 40), (32.5, 49), (12, 57.2), (16.5, 57.2), (29, 57.2)):
    if y == 24.3: continue                         # 5V is on top there
    via(x, y)
def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS, just=0, bold=False, rot=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(max(0.15, size*0.16)))
    t.SetPosition(P(x, y)); t.SetTextAngleDegrees(rot)
    t.SetHorizJustify({0: pcbnew.GR_TEXT_H_ALIGN_CENTER, -1: pcbnew.GR_TEXT_H_ALIGN_LEFT, 1: pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)
def rect(x0, y0, x1, y1):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): shape(pcbnew.F_SilkS, 0.15, a, c)
BS = pcbnew.B_SilkS
for x, v in ((0.5, "5V"), (17.5, "3.3V")):
    rect(x, 25.2, x+16, 58.2)
    txt("+", x+4.2, 29.3, 1.6); txt("OUT", x+8, 29.3, 1.2); txt("-", x+11.8, 29.3, 1.6)
    txt("+", x+4.5, 51.6, 1.6); txt("IN", x+8, 51.6, 1.2); txt("-", x+11.5, 51.6, 1.6)
    txt(v, x+8, 40.5, 3.0); txt("SET, MEASURE,", x+8, 44.0, 1.0); txt("THEN CONNECT", x+8, 45.8, 1.0)
txt("SET JUMPERS:", 10.6, 12.3, 1.0); txt("15V AND \"2A\"", 10.6, 14.2, 1.0)
for n, x in (("V+", 8.12), ("GND", 13.2)): txt(n, x, 22.8, 1.0)
txt("5V^", 26.6, 22.1, 1.2, just=0); txt("PD OK", 24.6, 24.1, 1.0)
for n, y in (("5V", 18.3), ("GND", 13.22), ("GND", 8.14), ("3V3", 3.06)): txt(n, 32.4, y, 1.0, BS, rot=90)
for n, y in (("5V", 14.43), ("G", 11.93), ("G", 9.43), ("3V3", 6.93), ("JST", 17.6)): txt(n, 24.4, y, 1.0, BS, rot=90)
txt("TB", 32.4, 20.7, 1.0, BS, rot=90)
for x, v in ((0.5, "U2 5V OUT"), (17.5, "U3 3.3V OUT")):
    txt(v, x+8, 29.4, 1.0, BS); txt("+", x+1.8, 29.4, 1.4, BS); txt("-", x+14.2, 29.4, 1.4, BS)
    txt("IN", x+8, 51.6, 1.0, BS); txt("+", x+4.5, 51.6, 1.4, BS); txt("-", x+11.5, 51.6, 1.4, BS)
txt("K", 22.5, 19.1, 1.0); txt("-", 28.0, 22.9, 1.2)
txt("USB-C PD SUPPLY", 17, 34.5, 1.8, BS); txt("5V 3A + 3.3V 3A MAX", 17, 38.0, 1.3, BS); txt("mini-pcbs  rev A  2026-12", 17, 41.0, 1.0, BS)
txt("OUTPUT: FIT JST OR TERMINAL", 17, 44.0, 1.0, BS)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
refs = {"U1": (10.6, 9.6), "U2": (8.5, 36.3), "U3": (25.5, 36.3), "R1": (21.4, 5.4), "D1": (22.4, 20.8), "LED1": (0, 0), "J1": (0, 0)}
for f in b.GetFootprints():
    r = f.Reference(); x, y = refs[f.GetReference()]
    if (x, y) == (0, 0): r.SetVisible(False)
    else: r.SetPosition(P(x, y)); r.SetTextAngleDegrees(0); r.SetTextSize(VECTOR2I(mm(1.0), mm(1.0))); r.SetTextThickness(mm(0.15))
b.GetDesignSettings().SetAuxOrigin(P(0, H))
pcbnew.SaveBoard(proj.PROJ + ".kicad_pcb", b)
for z in b.Zones():
    if not z.GetIsRuleArea(): print(f"{z.GetZoneName():12s} filled {z.GetFilledArea()/1e12:7.1f} mm2, pieces {z.GetFilledPolysList(z.GetLayer()).OutlineCount()}")
