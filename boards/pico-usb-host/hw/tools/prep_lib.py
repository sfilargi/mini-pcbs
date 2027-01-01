"""Project library: own symbols + KiCad stock symbols -> lib/minipcb.kicad_sym; stock footprints -> lib/minipcb.pretty."""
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
import design
GND = [k for k, v in design.PICO.items() if v == "GND"]
TYP = {"VBUS": "power_in", "VSYS": "passive", "3V3": "power_out", "GND": "power_in", "AGND": "passive", "VREF": "passive", "3V3_EN": "input", "RUN": "input"}
pico = [(str(n), design.PICO[n], TYP.get(design.PICO[n], "bidirectional"), "L" if n <= 20 else "R", 24.13 - 2.54*(n-1 if n <= 20 else 40-n)) for n in range(1, 41)]
# PG is open drain and deliberately on GND (not used): passive, or ERC objects
lib = [S("kicad_symbol_lib"), [S("version"), 20241209], [S("generator"), "prep_lib"], [S("generator_version"), "10.0"],
    box("USB_C_6P", 15.24, 20.32, [("A9", "VBUS", "passive", "R", 7.62), ("B9", "VBUS", "passive", "R", 5.08), ("A5", "CC1", "passive", "R", 2.54), ("B5", "CC2", "passive", "R", 0),
        ("A12", "GND", "passive", "R", -2.54), ("B12", "GND", "passive", "R", -5.08), ("SH", "SHIELD", "passive", "R", -7.62)], "USB-C socket, 6 contacts, power only"),
    box("TPS63061", 17.78, 20.32, [("2", "VIN", "power_in", "L", 7.62), ("3", "EN", "input", "L", 5.08), ("4", "PS/SYNC", "input", "L", 2.54), ("5", "PG", "passive", "L", 0), ("6", "VAUX", "passive", "L", -5.08),
        ("1", "L1", "passive", "R", 7.62), ("10", "L2", "passive", "R", 5.08), ("9", "VOUT", "power_out", "R", 2.54), ("8", "FB", "input", "R", 0), ("7", "GND", "power_in", "R", -5.08), ("11", "PGND", "power_in", "R", -7.62)],
        "TI TPS63061 buck-boost, 5 V fixed"),
    box("PICO", 22.86, 53.34, pico, "Raspberry Pi Pico")]
for f, n in (("Device", "C_Polarized"), ("Device", "C"), ("Device", "R"), ("Device", "L"), ("Device", "D_TVS"), ("Connector_Generic", "Conn_01x02"), ("Connector_Generic", "Conn_01x20"), ("power", "PWR_FLAG")):
    lib.append(copy.deepcopy(next(s for s in findall(parse(open(f"{KS}{f}.kicad_sym").read()), "symbol") if s[1] == n)))
open("lib/minipcb.kicad_sym", "w").write(dumps(lib) + "\n")

st = lambda: [[S("stroke"), [S("width"), 0.05], [S("type"), S("solid")]], [S("fill"), S("no")], [S("layer"), "F.CrtYd"]]
for d, n in (("Capacitor_SMD", "C_0805_2012Metric"), ("Capacitor_SMD", "C_1206_3216Metric"), ("Resistor_SMD", "R_0805_2012Metric"), ("Diode_SMD", "D_SMA"), ("Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm"), ("Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical"), ("Connector_PinHeader_2.54mm", "PinHeader_1x20_P2.54mm_Vertical")):
    fp = parse(open(f"{KF}{d}.pretty/{n}.kicad_mod").read())
    lay = lambda e: find(e, "layer")[1] if isinstance(e, list) and find(e, "layer") else ""
    if n.startswith("PinHeader"):               # hand-soldered: courtyard = real body. The long rows end at the board edge: no legend lines
        k = int(n[12:14]); fp[:] = [e for e in fp if lay(e) != "F.CrtYd" and not (k == 20 and lay(e) == "F.SilkS" and str(e[0]).startswith("fp_"))]
        fp.append([S("fp_rect"), [S("start"), -1.27, -1.27], [S("end"), 1.27, 2.54*(k-1) + 1.27]] + st())
    for g in fp:                                # JLCPCB: legend lines 0.15 mm or more
        if isinstance(g, list) and str(g[0]).startswith("fp_") and lay(g) == "F.SilkS" and find(g, "stroke"):
            w = find(find(g, "stroke"), "width"); w[1] = max(float(w[1]), 0.15)
    open(PRETTY + n + ".kicad_mod", "w").write(dumps(fp) + "\n")
for t in ("sym", "fp"):
    ext = "kicad_sym" if t == "sym" else "pretty"
    open(f"{t}-lib-table", "w").write(f'({t}_lib_table\n\t(version 7)\n\t(lib (name "minipcb")(type "KiCad")(uri "${{KIPRJMOD}}/lib/minipcb.{ext}")(options "")(descr "Project parts"))\n)\n')
