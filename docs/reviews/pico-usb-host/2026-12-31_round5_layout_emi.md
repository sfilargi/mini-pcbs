# pico-usb-host rev B, review round 5: layout / EMI (2026-12-31)

**Verdict: nothing that must stop the board order. 0 MUST-FIX, 1 SHOULD-FIX, 1 NOTE.** Copper, mask, silkscreen, outline and drills are unchanged since round 4. The SHOULD-FIX concerns only the optional steel stencil: it does not lie flat in the printed holder.

Coordinates: board frame, mm. Measured with pcbnew on the frozen `.kicad_pcb`, and on the frozen gerber, drill and STL files.

## SHOULD-FIX

### S1. A 100 x 100 mm steel stencil rests on the pins of the holder, 1.2 mm above the board. VERIFIED (geometry)
- Where: README "Assembly" step 1: "Board into the holder, stencil over the four pins (steel: lay it on by the alignment openings ...)"; README "Steel stencil instead"; `hw/tools/stencil.py`, `holder.scad`, `PINS`.
- `holder.stl`: pins of 4 mm diameter at (-6, -6), (36, -6), (-6, 28), (36, 28), top at z = +1.4. The pocket floor is at z = -1.4, so the top of a 1.6 board is at z = +0.2. The pins stand 1.2 above the board (1.04 to 1.36 for boards of 1.76 to 1.44).
- The resin stencil has 4.2 mm holes there. The steel one has none: `F_Paste.gbr` holds 44 paste openings and the 4 alignment openings, nothing else.
- Centred on the board, the steel sheet spans x -35 to 65, y -11.5 to 88.5 and covers all four pins. Shifting does not help: the sheet must hold openings from y = 2.4 to 76.1, so it always crosses y = 28, and the free width between those two pins is 38.
- Consequence: the steel stencil cannot seat on the pads in this holder. Paste goes under the sheet and smears, worst at U1 (0.5 mm pitch). The board itself is not affected.
- Fix: a parameter `pins` in `holder.scad` and a second file, e.g. `holder-steel.stl`, without pins. Tried in scratch: the highest point is then z = 0, 0.2 below the board top, as intended. README step 1: "steel: use `holder-steel.stl`". Without a second print: cut the pins off flush.

## NOTE

### N1. README: "order files unchanged" is no longer true. VERIFIED
- Where: README "Review rounds", text after the round 4 table: "every object in gerbers and drill files and every triangle of the STL files is the same as in round 4".
- Now `F_Paste.gbr` has 48 flashes instead of 44, and the three stencil STL files differ from round 4. Only `holder.stl` has the same triangles.
- "Changed after round 4: the three rows above" also leaves out D13.
- Fix: limit the sentence to the state of commit 8dd7a5d, and list D13 as the fourth change.

## Changes since round 4, verified
| Change | Result |
|---|---|
| Comparison with 8dd7a5d and with the round 4 copy | F.Cu, B.Cu, both masks, both silkscreens and Edge.Cuts: 0.0000 mm2 difference. F.Paste: 15.14 mm2 in 4 places, the four openings. PTH, NPTH and `parts.csv` the same as 8dd7a5d. Confirms the main agent's comparison |
| Tracks forbidden in area "pin 7" | Set in the board file. With the round 3 track put back, DRC reports "Items not allowed"; without it 0 violations. Round 4 N1 is closed |
| C1, C2 22 uF 0805 | Same footprint, position and nets |
| AL1 to AL4 | At (3.5, 3.5), (26.5, 3.5), (9.3, 28), (20.7, 75), 2.2 mm, F.Paste only. Centres and size equal to the NPTH drill file. No copper, mask or net. Board-only, so parity stays 0 |
| Distance to paste openings | 4.23 (AL3 to C5), 5.28 (AL2 to D1), 5.53 (AL1 to J3): room for the tape of assembly step 1 |
| Resin stencil | Three openings at the right places, diameter 2.20 / 2.26 / 2.32 in the three versions. AL3 ends 2.4 inside the rim, clear of the pin holes |

JLCPCB's pages support the ordering text: fiducials need the option and the design in the file; 0.12 is a standard thickness; custom size within 650 x 580; up to 280 x 280 ships with the boards; openings are changed unless a remark says otherwise.

## Checked and found fine
- DRC repeated: 0 / 0 / 0. Smallest spacing between nets 0.200.
- All eight gerbers and both drill files exported again: same content as `out/fab`. The zip holds the same files.
- J3 against the HRO drawing: B12, B9, A5, B5, A9, A12 from left to right with the opening down, pitch, widths and pegs; opening at the board edge. Turned by 180 on the board.
- U1 against SLVSA92C section 6 and 4210391-5/Q: footprint is the top view turned, not mirrored. Pin 1 at (11.0, 14.225), dot beside it, pin 10 at (11.0, 17.475).
- Input loop: C1.1 to pin 2 0.42, C1.2 to pin 4 0.45, C1.2 to the centre pad 1.8 on top. Output: C3.1 to pin 9 0.45, three vias between the ground and 5V pads of C3, C5. Meets 9.2.2.3 and 11.1.
- SW1, SW2: 8.7 mm2 each, coil pads 1.76 from the pins. VAUX and the sense pin 8 are not beside them.
- Pin 7: ground fill more than 0.25 away from its outer end; joins the centre pad only.
- Bottom: one ground piece, 1801 mm2, no track. 58 vias, all covered by mask. Smallest wall between holes 0.48.
- Mask strips 0.12 or more. All seven voltage drops as in the README.
- No copper within 2.3 of the four screws. No courtyard overlap. Spokes at hand-soldered ground pads, solid at reflowed pads.
- Silkscreen: nothing on pads or mask openings; pin names on the back are readable and next to their pins.
- No USB data, crystal or radio on the carrier: no pair or antenna to check.

## Could not be checked
- Ripple, ringing, emissions, temperature: need the board.
- Whether JLCPCB accepts round paste openings on unplated holes as fiducials: not stated on its pages. The README already says to check the production file.
