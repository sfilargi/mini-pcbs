"""Layout: placement, copper areas, one straight track per Pico pin, silkscreen. No router. Board frame: origin = left end of the USB-C edge, mm."""
import os, sys, math, pcbnew
sys.path.insert(0, os.path.dirname(__file__))
from pcbnew import VECTOR2I, FromMM as mm
import proj, design
from check_netlist import load_netlist
W, H, OX, OY, RC = 30.0, 77.0, 100.0, 60.0, 1.0
YP = H - 51.0                                       # near edge of the Pico; U1 centre below
F, B = pcbnew.F_Cu, pcbnew.B_Cu
P = lambda x, y: VECTOR2I(mm(OX + x), mm(OY + y))
XU, YU = 10.0, 15.85
PLACE = {"J3": (15.0, 6.4, 180), "R2": (13.95, 9.9, 270), "R1": (16.05, 9.9, 270), "D1": (20.6, 10.2, 0), "C2": (9.65, 10.2, 180), "C1": (9.65, 12.5, 180), "U1": (XU, YU, 180),
         "L1": (15.0, YU, 270), "C6": (5.0, 17.4, 180), "C3": (9.0, 19.4, 180), "C5": (9.0, 21.8, 180), "C4": (17.2, 20.0, 0), "C7": (23.5, 20.3, 90), "JP1": (12.75, 20.5, 0),
         "U3": (25.5, H, 180), "J1": (2.3, YP+1.37, 0), "J2": (27.7, YP+1.37, 0)}
SCREWS = ((3.5, 3.5), (26.5, 3.5), (9.3, YP+2.0), (20.7, YP+49.0)); RS = 2.3      # M2: nut or spacer up to 4 mm, 0.3 mm margin
comps, netl = load_netlist(f"{proj.OUT}/{proj.PROJ}.net")
b = pcbnew.NewBoard(proj.PROJ + ".kicad_pcb"); b.SetCopperLayerCount(2)
nets = {}
for n in design.nets(): nets[n] = pcbnew.NETINFO_ITEM(b, "/" + n); b.Add(nets[n])
def shape(layer, w, *pts, arc=None):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_ARC if arc else pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(mm(w))
    if arc: s.SetArcGeometry(P(*pts[0]), P(*arc), P(*pts[1]))
    else: s.SetStart(P(*pts[0])); s.SetEnd(P(*pts[1]))
    b.Add(s)
E, k = pcbnew.Edge_Cuts, RC * (1 - math.sqrt(0.5))
for a, c in (((RC, 0), (W-RC, 0)), ((W, RC), (W, H-RC)), ((W-RC, H), (RC, H)), ((0, H-RC), (0, RC))): shape(E, 0.1, a, c)
for a, c, m in (((0, RC), (RC, 0), (k, k)), ((W-RC, 0), (W, RC), (W-k, k)), ((W, H-RC), (W-RC, H), (W-k, H-k)), ((RC, H), (0, H-RC), (k, H-k))): shape(E, 0.1, a, c, arc=m)

pos = {}
for c in design.COMPONENTS:
    lib, name = c["fp"].split(":"); x, y, rot = PLACE[c["ref"]]
    f = pcbnew.FootprintLoad(f"lib/{lib}.pretty", name); f.SetFPID(pcbnew.LIB_ID(lib, name))
    f.SetReference(c["ref"]); f.SetValue(c["value"]); b.Add(f); f.SetPosition(P(x, y)); f.SetOrientationDegrees(rot)
    f.SetPath(pcbnew.KIID_PATH("/" + comps[c["ref"]]["tstamp"][0])); f.Value().SetVisible(False)
    for k, v in (("MPN", c["mpn"]), ("LCSC Part", c["lcsc"])):
        if v: f.SetField(k, v); [q.SetVisible(False) for q in f.GetFields() if q.GetName() == k]
    for p in f.Pads():
        if not p.GetNumber(): continue
        pos[c["ref"], p.GetNumber()] = (p.GetPosition().x/1e6 - OX, p.GetPosition().y/1e6 - OY)
        n = c["pins"].get(p.GetNumber())
        if n: p.SetNet(nets[n]); continue
        u = next(k for k, v in netl.items() if (c["ref"], p.GetNumber()) in v)
        if u not in nets: nets[u] = pcbnew.NETINFO_ITEM(b, u); b.Add(nets[u])
        p.SetNet(nets[u])

for i, (x, y) in enumerate(SCREWS[:2]):            # two holes beside the socket: not in the schematic
    f = pcbnew.FootprintLoad("/usr/share/kicad/footprints/MountingHole.pretty", "MountingHole_2.2mm_M2"); f.SetReference(f"H{i+1}"); f.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
    b.Add(f); f.SetPosition(P(x, y)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
    for g in list(f.GraphicalItems()):
        if g.GetLayer() in (pcbnew.F_CrtYd, pcbnew.Cmts_User): f.Remove(g)
for i, (x, y) in enumerate(SCREWS):                 # round pad on the paste layer only, as large as the screw hole: stencil opening to line the stencil up. A pad is flashed (C,2.2); a drawn circle would be an arc
    f = pcbnew.FootprintLoad("lib/minipcb.pretty", "Stencil_Hole_2.2mm"); f.SetFPID(pcbnew.LIB_ID("minipcb", "Stencil_Hole_2.2mm")); f.SetReference(f"AL{i+1}")
    f.SetAllowMissingCourtyard(True)
    b.Add(f); f.SetPosition(P(x, y)); f.Reference().SetVisible(False); f.Value().SetVisible(False)
def zone(layer, net, pts, prio, name, conn=pcbnew.ZONE_CONNECTION_FULL, clr=0.3, mw=0.5):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets[net]); z.SetZoneName(name); z.SetAssignedPriority(prio)
    z.SetLocalClearance(mm(clr)); z.SetMinThickness(mm(mw)); z.SetPadConnection(conn)
    z.SetThermalReliefGap(mm(0.35)); z.SetThermalReliefSpokeWidth(mm(0.8)); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline(); o.NewOutline()
    for x, y in pts: o.Append(mm(OX + x), mm(OY + y))
    b.Add(z)
full = [(1.0, 0.5), (W-1.0, 0.5), (W-0.5, 1.0), (W-0.5, H-1.0), (W-1.0, H-0.5), (1.0, H-0.5), (0.5, H-1.0), (0.5, 1.0)]
TH = pcbnew.ZONE_CONNECTION_THERMAL                # ground pads: thermal, or the planes take the heat of the iron. Power areas are small: solid
for f in b.GetFootprints():                         # reflowed pads: solid
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD and p.GetNumber(): p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
zone(F, "GND", full, 0, "GND top", TH, 0.25, 0.25); zone(B, "GND", full, 0, "GND bottom", TH, 0.3, 0.3)
for x, y in SCREWS:
    z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayerSet(pcbnew.LSET.AllCuMask(2)); z.SetZoneName("screw")
    z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
    o = z.Outline(); o.NewOutline()
    for a in range(0, 360, 10): o.Append(mm(OX + x + RS*math.cos(math.radians(a))), mm(OY + y + RS*math.sin(math.radians(a))))
    b.Add(z)
# Top. VIN: both contacts of J3 around R1, R2, past D1, to C2, C1 and pins 2, 3 of U1. SW1, SW2: U1 to L1. 5V: pins 8, 9 to C3, C5, JP1, C4, C7. VBUS: JP1, between the Pico rows, to pin 40
zone(F, "VIN", [(9.9, 7.75), (13.08, 7.75), (13.08, 5.8), (13.88, 5.8), (13.88, 8.1), (16.12, 8.1), (16.12, 5.8), (16.92, 5.8), (16.92, 7.75), (19.9, 7.75), (19.9, 12.95), (11.4, 12.95), (11.3, 13.3), (10.64, 13.45),
     (10.64, 14.75), (9.86, 14.75), (9.86, 13.3)], 3, "VIN", clr=0.2, mw=0.25)
zone(F, "SW1", [(10.87, 13.65), (11.9, 13.3), (17.1, 13.3), (17.1, 14.7), (12.9, 14.7), (12.2, 14.8), (10.87, 14.8)], 4, "SW1", clr=0.2, mw=0.25)
zone(F, "SW2", [(10.87, 18.05), (11.9, 18.4), (17.1, 18.4), (17.1, 17.0), (12.9, 17.0), (12.2, 16.9), (10.87, 16.9)], 4, "SW2", clr=0.2, mw=0.25)
zone(F, "5V", [(9.86, 16.95), (10.64, 16.95), (10.64, 18.3), (11.0, 18.65), (16.4, 18.65), (16.4, 21.1), (22.4, 21.1), (22.4, 19.3), (24.6, 19.3), (24.6, 22.6), (14.1, 22.6), (14.1, 21.7), (11.3, 21.7), (11.3, 22.8), (9.8, 22.8), (9.86, 18.3)], 3, "5V", clr=0.2, mw=0.25)
zone(F, "VBUS", [(11.75, 22.15), (13.65, 22.15), (13.65, 23.0), (15.0, 24.4), (15.0, H-0.5), (4.9, H-0.5), (4.9, H-2.5), (7.5, H-2.5), (7.5, YP+5.0), (11.75, YP+4.0)], 2, "VBUS")
z = pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetLayer(F); z.SetZoneName("pin 7")       # control ground of U1 joins the centre pad only (SLVSA92C 11.1); ground of C3, C5 goes down the vias between their pads
z.SetDoNotAllowZoneFills(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
o = z.Outline(); o.NewOutline()
for x, y in ((9.2, 18.0), (9.75, 18.0), (9.75, 18.3), (9.2, 18.3)): o.Append(mm(OX + x), mm(OY + y))
b.Add(z)
def track(net, layer, w, *pts):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetLayer(layer); t.SetWidth(mm(w)); t.SetStart(P(*a)); t.SetEnd(P(*c)); t.SetNet(nets[net]); b.Add(t)
for i in range(20):                                # second rows: straight across
    for h, n in (("J1", 21+i), ("J2", 20-i)):
        net = design.PICO[n]
        if net != "GND": track(net, F, 1.2 if net in ("VBUS", "3V3", "VSYS") else 0.5, pos["U3", str(n)], pos[h, str(i+1)])
R1P = lambda n: pos["U1", str(n)]
for n in (4, 5, 7): track("GND", F, 0.28, R1P(n), (R1P(n)[0], YU))                                 # PS/SYNC, PG, GND pins to the centre pad
track("VAUX", F, 0.28, R1P(6), (R1P(6)[0], 17.4), pos["C6", "1"])
for r, c in (("R2", "B5"), ("R1", "A5")): track(design.COMPONENTS[0]["pins"][c], F, 0.4, (pos["J3", c][0], 7.1), (pos["J3", c][0], 7.8), (pos[r, "1"][0], 8.5), pos[r, "1"])
track("GND", F, 0.5, pos["R2", "2"], pos["R1", "2"]); track("GND", F, 0.4, (15, pos["R1", "2"][1]), (15, 9.95))
def via(x, y, net="GND", d=0.4, w=0.8):
    v = pcbnew.PCB_VIA(b); v.SetPosition(P(x, y)); v.SetDrill(mm(d)); v.SetWidth(mm(w)); v.SetNet(nets[net]); b.Add(v)
for dx, dy in ((0, 0), (-.6, -.5), (.6, -.5), (-.6, .5), (.6, .5)): via(XU+dx, YU+dy, d=0.3, w=0.6)  # TI land pattern: five 0.3 mm holes, covered by mask below
via(15, 9.95, d=0.3, w=0.6)
for x, y in ((7.5, 9.8), (7.5, 10.7), (7.5, 12.1), (7.5, 13.0), (7.5, 14.6), (7.5, 15.5), (6.6, 15.05), (12.7, 15.85), (13.7, 15.85), (14.7, 15.85), (15.7, 15.85), (16.7, 15.85), (18.5, 15.85),
             (8.75, 18.7), (8.75, 19.6), (8.75, 20.5), (6.4, 19.2), (6.4, 20.2), (6.4, 21.3), (6.4, 22.3), (7.6, 23.3), (2.9, 17.4), (18.7, 18.5), (20.0, 19.0), (24.5, 9.7), (24.5, 10.7), (24.5, 12.0), (20.9, 7.2), (9.0, 7.6),
             (1.5, 8), (1.5, 13), (1.5, 20), (28.5, 8), (28.5, 14), (28.5, 20), (17.0, YP+1.0), (26.5, YP-1.0), (15.8, H-2.64)): via(x, y)
for k in (1, 4, 6, 9, 11, 14, 17):                 # between the lines of the pin names on the back
    for x in (16.4, 21.0): via(x, YP + 1.37 + 2.54*(k + 0.5))
def txt(s, x, y, size=1.0, layer=pcbnew.F_SilkS, just=0, rot=0):
    t = pcbnew.PCB_TEXT(b); t.SetText(s); t.SetLayer(layer); t.SetTextSize(VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(max(0.15, size*0.16)))
    t.SetPosition(P(x, y)); t.SetTextAngleDegrees(rot)
    t.SetHorizJustify({0: pcbnew.GR_TEXT_H_ALIGN_CENTER, -1: pcbnew.GR_TEXT_H_ALIGN_LEFT, 1: pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    b.Add(t)
def rect(x0, y0, x1, y1, open_end=False):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))[open_end:]: shape(pcbnew.F_SilkS, 0.15, a, c)
BS = pcbnew.B_SilkS
for a, c in (((4.5, H-0.3), (4.5, YP)), ((4.5, YP), (25.5, YP)), ((25.5, YP), (25.5, H-0.3))): shape(pcbnew.F_SilkS, 0.15, a, c)
txt("USB-C", 5.0, 7.2, 1.2); txt("5V IN", 24.9, 7.2, 1.2)
txt("JP1 ON=USB HOST", 14.4, 23.75, just=-1); txt("OFF=PC", 18.0, 25.15, just=-1)
txt("PICO", 15, H-28.9, 2.5); txt("USB THIS END", 15, H-6.9, 1.3); txt("V", 15, H-4.3, 1.6)
NAME = {"3V3_EN": "3V3EN"}
for i in range(20):
    y = pos["J1", str(i+1)][1]
    for n, x, j in ((21+i, 7.4, -1), (20-i, 22.6, 1)):
        if (n, j) in ((21, -1), (22, -1)): x = 12.0                     # beside the screw
        if (n, j) in ((1, 1), (2, 1)): x = 18.0
        txt(NAME.get(design.PICO[n], design.PICO[n]), x, y, 1.0, BS, -j)      # mirrored text: left and right swap
txt("PICO USB HOST CARRIER", 15, H-26.9, 1.5, BS, rot=90); txt("mini-pcbs  rev B  2026-12", 17.5, H-26.9, 1.0, BS, rot=90); txt("OPEN JP1 BEFORE PC USB", 12.9, H-26.9, 1.0, BS, rot=90)
txt("JP1", 15.2, 21.8, 1.0, BS); txt("USB-C IN", 15, 11.6, 1.2, BS); txt("5V ONLY", 15, 13.4, 1.2, BS)
b.BuildConnectivity(); pcbnew.ZONE_FILLER(b).Fill(b.Zones())
refs = {"J3": (15, 3.4), "R2": (13.3, 12.1), "R1": (16.0, 12.1), "D1": (24.9, 8.9), "C2": (6.3, 10.2), "C1": (6.3, 12.5), "U1": (5.3, 14.7), "L1": (19.0, 14.5), "C6": (2.7, 15.8), "C3": (5.0, 19.9), "C5": (5.0, 21.8),
        "C4": (17.2, 21.8), "C7": (28.0, 17.5), "JP1": (0, 0), "U3": (15, H-32.4), "J1": (0, 0), "J2": (0, 0), "H1": (0, 0), "H2": (0, 0), **{f"AL{i+1}": (0, 0) for i in range(len(SCREWS))}}
for f in b.GetFootprints():
    r = f.Reference(); x, y = refs[f.GetReference()]
    if (x, y) == (0, 0): r.SetVisible(False)
    else: r.SetPosition(P(x, y)); r.SetTextAngleDegrees(0); r.SetTextSize(VECTOR2I(mm(1.0), mm(1.0))); r.SetTextThickness(mm(0.15))
b.GetDesignSettings().SetAuxOrigin(P(0, H))
pcbnew.SaveBoard(proj.PROJ + ".kicad_pcb", b)
for z in b.Zones():
    if not z.GetIsRuleArea(): print(f"{z.GetZoneName():12s} filled {z.GetFilledArea()/1e12:7.1f} mm2, pieces {z.GetFilledPolysList(z.GetLayer()).OutlineCount()}")
