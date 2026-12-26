"""Single source of truth: parts, values, pins -> nets. Read by gen_sch.py, check_netlist.py and gen_pcb.py.
Module pin numbers are those of tools/modfp.py; sources in ../README.md."""
COMPONENTS = []
def add(ref, sym, value, pins, block, fp, mpn="", rot=0):
    COMPONENTS.append(dict(ref=ref, sym=sym, value=value, lcsc=None, pins=pins, block=block, rot=rot, dnp=False, bom=True, fp="minipcb:" + fp, mpn=mpn))

# Adafruit board file: header SDA SCL V+ GND D- D+. Jumpers set the voltage: I2C stays open, D- / D+ have no hole here
add("U1", "PD_5807", "Adafruit 5807", {"1": None, "2": None, "3": "VIN", "4": "GND"}, "in", "Adafruit_5807_HUSB238", "5807")
# Waveshare schematic: P1 VIN / GND, P2 VOUT / GND, one common ground
for ref, v, net in (("U2", "5V", "5V"), ("U3", "3.3V", "3V3")):
    add(ref, "BUCK_WS", f"Waveshare buck, set to {v}", {"1": "VIN", "2": "GND", "3": net, "4": "GND"}, "reg", "Waveshare_DC5-36-TO-DC3V3-5", "DC5-36-TO-DC3V3-5")
# PD OK: dark at 5 V, lit from 9 V. LED current = (VIN - 5.6 - Vf) / 680: about 2 mA at 9 V, 11 mA at 15 V, 18 mA at 20 V (Vf 2 V)
add("D1", "D_Zener", "1N5232B 5.6V", {"1": "VIN", "2": "PD_A"}, "led", "D_DO-35_SOD27_P2.54mm_Vertical_AnodeUp", "1N5232B")
add("R1", "R", "680", {"1": "PD_A", "2": "LED_A"}, "led", "R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical")
add("LED1", "LED", "PD OK", {"1": "GND", "2": "LED_A"}, "led", "LED_D3.0mm")
# family pinout, ../../../README.md D1
add("J1", "Conn_01x04", "JST XH-4 or terminal", {"1": "5V", "2": "GND", "3": "GND", "4": "3V3"}, "out", "OUT_XH4_or_TB4_5.08", "B4B-XH-A or MKDS 1,5/4-5,08")

POWER_FLAGS = [("GND", "in")]
BLOCK_TITLES = {"in": "USB-C PD in", "reg": "Regulators", "led": "PD OK light", "out": "Output"}
def nets():
    d = {}
    for c in COMPONENTS:
        for p, n in c["pins"].items():
            if n: d.setdefault(n, []).append((c["ref"], p))
    return d
