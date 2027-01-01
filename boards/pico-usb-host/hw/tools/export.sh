#!/bin/bash
# Files for the board house (bare board) and stencil -> out/fab. In the container from hw/.
set -e
P=pico-usb-host; G=out/fab/gerber; mkdir -p $G
kicad-cli pcb export gerbers -o $G/ --subtract-soldermask --no-protel-ext -l F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,F.Paste,Edge.Cuts $P.kicad_pcb >/dev/null
kicad-cli pcb export drill -o $G/ --format excellon --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th $P.kicad_pcb >/dev/null
kicad-cli pcb export pdf --mode-single -l F.Mask,F.SilkS,Edge.Cuts --drill-shape-opt 2 --black-and-white -o out/print-1to1.pdf $P.kicad_pcb >/dev/null
python3 - <<'E'
import csv, glob, os, sys, zipfile
sys.path.insert(0, "tools")
import design
fs = sorted(f for f in glob.glob("out/fab/gerber/*") if f.endswith((".gbr", ".drl")))
with zipfile.ZipFile("out/fab/pico-usb-host-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.writestr(zipfile.ZipInfo(os.path.basename(f), (2026, 12, 31, 0, 0, 0)), open(f, "rb").read())
NAME = {"J3": "USB-C socket, 6 contacts", "D1": "TVS diode 6 V, bidirectional, SMA", "U1": "buck-boost 5 V", "L1": "coil 1 uH, 5 x 5 mm", "C7": "electrolytic 220 uF 16 V low-ESR, 6.3 mm, 2.5 mm pitch", "JP1": "pin header 1x2, 2.54 mm", "U3": "Raspberry Pi Pico"}
NOTE = {"C7": "by hand after reflow. Any low-ESR part of this size fits", "JP1": "by hand, with a jumper for 2 A or more, e.g. LCSC C5305 (3 A)", "U3": "by hand. Non-wireless, shop SKU 1432"}
grp = {}
for c in design.COMPONENTS:
    if c["ref"] not in ("J1", "J2"): grp.setdefault((NAME.get(c["ref"], c["value"]), c["mpn"], c["lcsc"] or "", NOTE.get(c["ref"], "reflow"), c["fp"].split(":")[1]), []).append(c["ref"])
rows = [(", ".join(r), len(r), n, m, l, f, t) for (n, m, l, t, f), r in grp.items()]
rows += [("U3", 2, "pin header 1x20, 2.54 mm", "", "", "", "if the Pico comes without; to unplug the Pico add two 1x20 sockets"), ("J1, J2", 2, "pin header or socket 1x20, 2.54 mm", "", "", "", "second rows, optional"),
         ("-", 2, "screw M2 x 10, nut, spacer 2.5 mm long", "", "", "", "Pico, optional. Head 3.8 mm or less, nut below. With sockets under the Pico: M2 x 16, spacer about 11 mm"),
         ("-", 2, "screw M2 x 8 and standoff or nut", "", "", "", "the two holes beside J3: hold the board when the plug is pulled"),
         ("-", 1, "adapter micro-USB plug to USB-A socket (OTG)", "", "", "", "between the Pico and the USB device"), ("-", 1, "USB-C charger 5 V, 1.5 A or more, and cable", "", "", "", "")]
csv.writer(open("out/fab/parts.csv", "w", newline="")).writerows([("Ref", "Qty", "Part", "Part number", "LCSC", "Footprint", "Note")] + rows)
print(len(fs), "fab files:", ", ".join(map(os.path.basename, fs)))
E

python3 tools/stencil.py
