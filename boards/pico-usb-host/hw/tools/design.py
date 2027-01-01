"""Single source of truth: parts, values, pins -> nets. Read by gen_sch.py, check_netlist.py and gen_pcb.py.
Pin names of J3 and pad 11 of U1 are those of tools/modfp.py; sources in ../README.md."""
COMPONENTS = []
def add(ref, sym, value, pins, block, fp, mpn="", lcsc=None, rot=0):
    COMPONENTS.append(dict(ref=ref, sym=sym, value=value, lcsc=lcsc, pins=pins, block=block, rot=rot, dnp=False, bom=True, fp="minipcb:" + fp, mpn=mpn))

# Raspberry Pi Pico datasheet, figure 2. AGND stays its own net: the datasheet treats it as a separate analog ground, the Pico joins it itself
PICO = {1: "GP0", 2: "GP1", 3: "GND", 4: "GP2", 5: "GP3", 6: "GP4", 7: "GP5", 8: "GND", 9: "GP6", 10: "GP7", 11: "GP8", 12: "GP9", 13: "GND", 14: "GP10", 15: "GP11",
        16: "GP12", 17: "GP13", 18: "GND", 19: "GP14", 20: "GP15", 21: "GP16", 22: "GP17", 23: "GND", 24: "GP18", 25: "GP19", 26: "GP20", 27: "GP21", 28: "GND", 29: "GP22",
        30: "RUN", 31: "GP26", 32: "GP27", 33: "AGND", 34: "GP28", 35: "VREF", 36: "3V3", 37: "3V3_EN", 38: "GND", 39: "VSYS", 40: "VBUS"}
# HRO drawing: A5 = CC1, B5 = CC2, A9 / B9 = VBUS, A12 / B12 = GND. Shell to GND
add("J3", "USB_C_6P", "USB-C 5V in", {"A9": "VIN", "B9": "VIN", "A12": "GND", "B12": "GND", "A5": "CC1", "B5": "CC2", "SH": "GND"}, "in", "USB-C_HRO_TYPE-C-31-M-17", "TYPE-C-31-M-17", "C283540")
# 5.1 k to GND on each CC: the source switches 5 V on (USB Type-C, Rd)
add("R1", "R", "5.1k 1%", {"1": "CC1", "2": "GND"}, "in", "R_0805_2012Metric", "0805W8F5101T5E", "C27834")
add("R2", "R", "5.1k 1%", {"1": "CC2", "2": "GND"}, "in", "R_0805_2012Metric", "0805W8F5101T5E", "C27834")
# a charger may give 5.25 V, above the 5.0 V stand-off of the SMAJ5.0A: 6 V type, bidirectional: cannot be fitted the wrong way round. Clamps plug-in ringing at 10.3 V; U1 takes 12 V, 17 V absolute (SLVSA92C 7.1, 7.3)
add("D1", "D_TVS", "SMAJ6.0CA", {"1": "VIN", "2": "GND"}, "in", "D_SMA", "SMAJ6.0CA", "C19077526")
# SLVSA92C 9.2.2.3.1: at least 20 uF in, to be met at working voltage: 22 uF parts keep about half at 5 V
for r in ("C1", "C2"): add(r, "C", "22uF 25V X5R", {"1": "VIN", "2": "GND"}, "in", "C_0805_2012Metric", "CL21A226MAQNNNE", "C45783")
# SLVSA92C pin table: EN high = on; PS/SYNC low = power save on; FB of the fixed version to VOUT; centre pad = PGND. PG (open drain) is not used: to GND, it then carries the C1 return
add("U1", "TPS63061", "TPS63061DSCR", {"1": "SW1", "2": "VIN", "3": "VIN", "4": "GND", "5": "GND", "6": "VAUX", "7": "GND", "8": "5V", "9": "5V", "10": "SW2", "11": "GND"},
    "reg", "TI_DSC_WSON-10", "TPS63061DSCR", "C2876326")
add("L1", "L", "1uH 4A", {"1": "SW1", "2": "SW2"}, "reg", "L_cjiang_FNR5020S", "FNR5020S1R0MT", "C167920")
# 9.2.2.3.3: 0.1 uF, not more than 0.22 uF
add("C6", "C", "100nF 50V X7R", {"1": "VAUX", "2": "GND"}, "reg", "C_0805_2012Metric", "CC0805KRX7R9BB104", "C49678")
# table 9-2: 66 uF with 1 uH
for r in ("C3", "C4", "C5"): add(r, "C", "22uF 25V X5R", {"1": "5V", "2": "GND"}, "reg", "C_1206_3216Metric", "CL31A226KAHNNNE", "C12891")
# USB 2.0 7.2.4.1: at least 120 uF low-ESR on the VBUS of a host. On the U1 side of JP1: a computer on the Pico must not charge it
add("C7", "C_Polarized", "220uF 16V", {"1": "5V", "2": "GND"}, "reg", "CP_Radial_D6.3mm_P2.50mm", "16ZLH220MEFC6.3X11", "C338177")
# closed = HOST. Open before a computer is plugged into the Pico, or U1 and the computer feed VBUS together
add("JP1", "Conn_01x02", "HOST", {"1": "5V", "2": "VBUS"}, "reg", "PinHeader_1x02_P2.54mm_Vertical")
# host mode needs 5 V on VBUS, not VSYS (Pico datasheet 4.5)
add("U3", "PICO", "Raspberry Pi Pico", {str(k): v for k, v in PICO.items()}, "pico", "RaspberryPi_Pico_THT", "Raspberry Pi Pico")
add("J1", "Conn_01x20", "Pico pins 21-40", {str(i+1): PICO[21+i] for i in range(20)}, "rows", "PinHeader_1x20_P2.54mm_Vertical")
add("J2", "Conn_01x20", "Pico pins 20-1", {str(i+1): PICO[20-i] for i in range(20)}, "rows", "PinHeader_1x20_P2.54mm_Vertical")

POWER_FLAGS = [("GND", "in"), ("VIN", "in"), ("VBUS", "reg")]
BLOCK_TITLES = {"in": "USB-C in, 5 V", "reg": "Buck-boost 5 V, host jumper", "pico": "Pico", "rows": "Second rows"}
def nets():
    d = {}
    for c in COMPONENTS:
        for p, n in c["pins"].items():
            if n: d.setdefault(n, []).append((c["ref"], p))
    return d
