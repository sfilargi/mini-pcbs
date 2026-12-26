#!/bin/bash
# Files for the board house (bare board) -> out/fab. In the container from hw/.
set -e
P=usb-c-pd; G=out/fab/gerber; mkdir -p $G
kicad-cli pcb export gerbers -o $G/ --subtract-soldermask --no-protel-ext -l F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts $P.kicad_pcb >/dev/null
kicad-cli pcb export drill -o $G/ --format excellon --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th $P.kicad_pcb >/dev/null
python3 - <<'E'
import csv, glob, os, sys, zipfile
sys.path.insert(0, "tools")
import design
fs = sorted(f for f in glob.glob("out/fab/gerber/*") if f.endswith((".gbr", ".drl")))
with zipfile.ZipFile("out/fab/usb-c-pd-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.writestr(zipfile.ZipInfo(os.path.basename(f), (2026, 12, 25, 0, 0, 0)), open(f, "rb").read())
SHOP = {"U1": "adafruit.com/product/5807", "U2": "waveshare.com SKU 29035 (version without header and terminal)", "U3": "same as U2; move the 0 ohm resistor to 3.3V",
        "J1": "fit ONE: JST B4B-XH-A, or 4-way 5.08 mm screw terminal (3 A or more)", "D1": "any, 5.6 V 0.5 W", "R1": "any, 1/4 W", "LED1": "any 3 mm LED, green suggested"}
rows = [(c["ref"], 1, c["value"], c["mpn"], SHOP[c["ref"]]) for c in design.COMPONENTS]
rows += [("-", 1, "pin header 2.54 mm, 1x40, break to length", "", "24 pins used: U1 3 + 1, U2 and U3 6 + 4 single pins each"), ("-", 2, "screw M2.5 x 10 with nut, spacer 2.5 mm long", "", "holds U1 and the board")]
csv.writer(open("out/fab/parts.csv", "w", newline="")).writerows([("Ref", "Qty", "Part", "Part number", "Where / note")] + rows)
print(len(fs), "fab files:", ", ".join(map(os.path.basename, fs)))
E
