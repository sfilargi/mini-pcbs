"""Project library: own module symbols + KiCad stock symbols -> lib/minipcb.kicad_sym; stock footprints and the combined output footprint -> lib/minipcb.pretty."""
import copy, os, shutil, sys
sys.path.insert(0, os.path.dirname(__file__))
from sexp import parse, dumps, find, findall, Sym as S
KS, KF, PRETTY = "/usr/share/kicad/symbols/", "/usr/share/kicad/footprints/", "lib/minipcb.pretty/"
eff = lambda hide=False: [S("effects"), [S("font"), [S("size"), 1.27, 1.27]]]
def prop(k, v, x, y, hide=False):
    e = [S("property"), k, v, [S("at"), x, y, 0]]
    if hide: e.append([S("hide"), S("yes")])
    return e + [eff()]
def box(name, w, h, pins, descr):
    body = [S("symbol"), name + "_0_1", [S("rectangle"), [S("start"), -w/2, h/2], [S("end"), w/2, -h/2],
            [S("stroke"), [S("width"), 0.254], [S("type"), S("default")]], [S("fill"), [S("type"), S("background")]]]]
    pp = [S("symbol"), name + "_1_1"]
    for num, pn, typ, side, y in pins:
        x, a = (-w/2 - 2.54, 0) if side == "L" else (w/2 + 2.54, 180)
        pp.append([S("pin"), S(typ), S("line"), [S("at"), x, y, a], [S("length"), 2.54], [S("name"), pn, eff()], [S("number"), num, eff()]])
    return [S("symbol"), name, [S("exclude_from_sim"), S("no")], [S("in_bom"), S("yes")], [S("on_board"), S("yes")],
            prop("Reference", "U", 0, h/2 + 2), prop("Value", name, 0, -h/2 - 2), prop("Footprint", "", 0, 0, True),
            prop("Datasheet", "", 0, 0, True), prop("Description", descr, 0, 0, True), body, pp]
lib = [S("kicad_symbol_lib"), [S("version"), 20241209], [S("generator"), "prep_lib"], [S("generator_version"), "10.0"],
    box("PD_5807", 15.24, 17.78, [("3", "V+", "power_out", "R", 5.08), ("4", "GND", "power_in", "R", -5.08), ("1", "SDA", "bidirectional", "L", 5.08),
        ("2", "SCL", "input", "L", 2.54)], "Adafruit 5807 USB-C PD sink breakout"),
    box("BUCK_WS", 17.78, 10.16, [("1", "VIN+", "power_in", "L", 2.54), ("2", "VIN-", "power_in", "L", -2.54), ("3", "VOUT", "power_out", "R", 2.54),
        ("4", "GND", "power_in", "R", -2.54)], "Waveshare DC5-36-TO-DC3V3-5")]
for f, n in (("Device", "R"), ("Device", "D_Zener"), ("Device", "LED"), ("Connector_Generic", "Conn_01x04"), ("power", "PWR_FLAG")):
    lib.append(copy.deepcopy(next(s for s in findall(parse(open(f"{KS}{f}.kicad_sym").read()), "symbol") if s[1] == n)))
open("lib/minipcb.kicad_sym", "w").write(dumps(lib) + "\n")

for d, n in (("LED_THT", "LED_D3.0mm"), ("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical"), ("Diode_THT", "D_DO-35_SOD27_P2.54mm_Vertical_AnodeUp")):
    shutil.copy(f"{KF}{d}.pretty/{n}.kicad_mod", PRETTY)
# screw terminal + the four JST XH pads between its pins and its back edge. Same pin order, fit one of the two
DX, DY = 3.87, -2.9
tb = parse(open(KF + "TerminalBlock_Phoenix.pretty/TerminalBlock_Phoenix_MKDS-1,5-4-5.08_1x04_P5.08mm_Horizontal.kicad_mod").read())
xh = parse(open(KF + "Connector_JST.pretty/JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical.kicad_mod").read())
tb[1] = "OUT_XH4_or_TB4_5.08"
tb[:] = [e for e in tb if not (isinstance(e, list) and e[0] in ("descr", "tags"))]
for p in findall(tb, "pad"): find(p, "drill")[1] = 1.6      # generic terminals: pins up to 0.8 x 1.2 (DORABO DB128V / DB129VG drawings: hole 1.6 / 1.7)
for p in findall(xh, "pad"):
    find(p, "drill")[1] = 1.0                               # JST: 0.9 +0.1 / 0, larger in hard board; JLCPCB finishes 0.08 smaller at worst
    at = find(p, "at"); at[1], at[2] = round(float(at[1]) + DX, 3), round(float(at[2]) + DY, 3); tb.append(p)
for g in xh:
    if isinstance(g, list) and g[0] in ("fp_line", "fp_rect") and find(g, "layer")[1] in ("F.Fab", "F.SilkS"):
        for k in ("start", "end"):
            q = find(g, k); q[1], q[2] = round(float(q[1]) + DX, 3), round(float(q[2]) + DY, 3)
        tb.append(g)
for g in tb:                               # silkscreen stays on the board: the wire side is flush with the edge
    if isinstance(g, list) and g[0] in ("fp_line", "fp_rect") and find(g, "layer")[1] == "F.SilkS":
        for k in ("start", "end"): q = find(g, k); q[2] = min(float(q[2]), 4.3)
tb[:] = [g for g in tb if not (isinstance(g, list) and g[0] == "fp_poly" and find(g, "layer")[1] == "F.SilkS")]      # pin 1 triangle lies outside the board
for p in findall(tb, "property"):
    if p[1] == "Value": p[2] = tb[1]
# hand-soldered: courtyard = real body
def court(fp, shape):
    fp[:] = [e for e in fp if not (isinstance(e, list) and find(e, "layer") and find(e, "layer")[1] == "F.CrtYd")] + [shape]
st = lambda: [[S("stroke"), [S("width"), 0.05], [S("type"), S("solid")]], [S("fill"), S("no")], [S("layer"), "F.CrtYd"]]
court(tb, [S("fp_rect"), [S("start"), -2.54, -5.3], [S("end"), 17.78, 4.6]] + st())
led = parse(open(PRETTY + "LED_D3.0mm.kicad_mod").read()); court(led, [S("fp_circle"), [S("center"), 1.27, 0], [S("end"), 3.2, 0]] + st())
open(PRETTY + "LED_D3.0mm.kicad_mod", "w").write(dumps(led) + "\n")
open(PRETTY + tb[1] + ".kicad_mod", "w").write(dumps(tb) + "\n")
for n in os.listdir(PRETTY):                # JLCPCB: legend lines 0.15 mm or more
    fp = parse(open(PRETTY + n).read())
    for g in fp:
        if isinstance(g, list) and str(g[0]).startswith("fp_") and find(g, "layer") and find(g, "layer")[1] == "F.SilkS" and find(g, "stroke"):
            w = find(find(g, "stroke"), "width"); w[1] = max(float(w[1]), 0.15)
    open(PRETTY + n, "w").write(dumps(fp) + "\n")
for t in ("sym", "fp"):
    ext = "kicad_sym" if t == "sym" else "pretty"
    open(f"{t}-lib-table", "w").write(f'({t}_lib_table\n\t(version 7)\n\t(lib (name "minipcb")(type "KiCad")(uri "${{KIPRJMOD}}/lib/minipcb.{ext}")(options "")(descr "Project parts"))\n)\n')
