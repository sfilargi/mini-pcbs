#!/bin/bash
# Pictures of the board for review -> out/. In the container from hw/.
P=pico-usb-host
for s in "F F.Cu,F.Mask,F.SilkS" "B B.Cu,B.Mask,B.SilkS"; do set -- $s; m=""; [ $1 = B ] && m=--mirror
kicad-cli pcb export svg --mode-single --page-size-mode 2 --exclude-drawing-sheet $m -l $2,Edge.Cuts -o /tmp/$1.svg $P.kicad_pcb >/dev/null 2>&1; rsvg-convert -h 1500 -b white /tmp/$1.svg -o /tmp/$1.png
kicad-cli pcb render --side $([ $1 = F ] && echo top || echo bottom) -w 900 -h 1500 --zoom 1.0 -o /tmp/r$1.png $P.kicad_pcb >/dev/null 2>&1; done
convert /tmp/F.png /tmp/B.png +append out/copper.png; convert /tmp/rF.png /tmp/rB.png +append out/render.png
