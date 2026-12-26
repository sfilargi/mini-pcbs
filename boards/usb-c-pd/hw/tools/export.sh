#!/bin/bash
# Files for the board house (bare board) -> out/fab. In the container from hw/.
set -e
P=usb-c-pd; G=out/fab/gerber; mkdir -p $G
kicad-cli pcb export gerbers -o $G/ --subtract-soldermask --no-protel-ext -l F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts $P.kicad_pcb >/dev/null
kicad-cli pcb export drill -o $G/ --format excellon --excellon-units mm --excellon-zeros-format decimal --excellon-separate-th $P.kicad_pcb >/dev/null
kicad-cli pcb export pdf --mode-single -l F.Mask,F.SilkS,Edge.Cuts --drill-shape-opt 2 --black-and-white -o out/print-1to1.pdf $P.kicad_pcb >/dev/null
python3 - <<'E'
import csv, glob, os, sys, zipfile
sys.path.insert(0, "tools")
import design
fs = sorted(f for f in glob.glob("out/fab/gerber/*") if f.endswith((".gbr", ".drl")))
with zipfile.ZipFile("out/fab/usb-c-pd-gerbers.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in fs: z.writestr(zipfile.ZipInfo(os.path.basename(f), (2026, 12, 25, 0, 0, 0)), open(f, "rb").read())
SHOP = {"U1": "adafruit.com/product/5807", "U2": "waveshare.com SKU 29035, option SMD version (bare module, has the through holes). Not the option with header and terminal", "U3": "same as U2; move the 0 ohm resistor to 3.3V",
        "D1": "any 5.6 V 0.5 W zener", "R1": "any", "LED1": "standard red or yellow, about 2 V; blue, white and pure green need too much voltage"}
NAME = {"U2": "Waveshare buck, 5V", "U3": "Waveshare buck, 3.3V", "D1": "zener diode 5.6 V, axial", "R1": "resistor 680 ohm, 1/4 W, axial", "LED1": "LED 3 mm, red or yellow"}
rows = [(c["ref"], 1, NAME.get(c["ref"], c["value"]), c["mpn"], SHOP[c["ref"]]) for c in design.COMPONENTS if c["ref"] != "J1"]
rows += [("J1 option A", 1, "JST XH header, 4-pin", "B4B-XH-A", "fit A or B, not both"), ("option A cable", 1, "JST XH housing, 4-pin", "XHP-4", "or a ready-made XH-4 cable with AWG 22 wire"),
         ("option A cable", 4, "JST XH contact", "SXH-001T-P0.6", "plus spares; AWG 22 wire for 3 A; needs a crimping tool"),
         ("J1 option B", 1, "screw terminal, 4-way, 5.08 mm", "Phoenix 1715747 (MKDS 1,5/4-5,08)", "or any with 3 A or more, pins up to 0.8 x 1.2 mm, at most 5.6 mm of body behind the pins, such as DORABO DB128V-5.08-4P. Cut off the small tab on the end beside LED1 if it touches (DB129VG)")]
rows += [("-", 1, "pin header 2.54 mm, 1x40, break to length", "", "24 pins used: U1 3 + 1, U2 and U3 6 + 4 single pins each"), ("-", 2, "screw M2.5 x 10 with nut, spacer 2.5 mm long", "", "holds U1 and the board. If M2.5 does not pass U1 freely: M2 with washers")]
csv.writer(open("out/fab/parts.csv", "w", newline="")).writerows([("Ref", "Qty", "Part", "Part number", "Where / note")] + rows)
print(len(fs), "fab files:", ", ".join(map(os.path.basename, fs)))
E
