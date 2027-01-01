# Parts / footprints / fab outputs / stencil, review round 3, 2026-12-31

## Verdict
Nothing stops the order. No MUST-FIX, no SHOULD-FIX, two NOTES (both text in the README, no effect on gerbers or STL files).
All round 2 fixes in this area are present in the real files.

Frame: board frame of the brief, mm. Reviewed zip: sha256 34c9d8af82b1...

## NOTE

### N1. Assembly text never takes the board out of the printed holder before reflow. VERIFIED (text)
- Where: README "Assembly", steps 1 to 3. Step 1 puts the board into the holder, step 2 places the parts, step 3 is "Reflow by the profile of the paste". The holder is filament (README "Stencil and holder").
- Consequence: read literally, the holder goes into the oven with the board. Common printing filaments soften far below reflow temperature (own knowledge; the README does not name the filament).
- Fix: at the end of step 1, before the parts are placed: "Lift the stencil, push the board out from below through the 18 mm hole (15, 60). The holder never goes into the oven."

### N2. A normal bank card does not fit inside the stencil frame. VERIFIED (geometry)
- Where: README "Assembly" step 1, "one pass with a flat card"; `stencil.scad`, `holder.scad`.
- Inside of the rim 49 x 41. The four pins stand 0.9 to 1.2 above the sheet; between them 38 remain across the board and 30 along it. A bank card is 85.6 x 54. The openings span 20.3 x 21.0 (x 3.55 to 23.85, y 1.7 to 22.7).
- Consequence: the user finds out with paste on the sheet.
- Fix: "a flat card cut to about 30 mm wide, pulled along the board".

## Round 2 fixes checked
| Round 2 | Result |
|---|---|
| S1 mask strips at U1 | Fixed. Measured on the mask shapes: 0.12 between pins (8 places), 0.15 between fingers and from pins to the centre pad. No strip below 0.12 on the board. JLCPCB limit 0.10, and it allows openings 1:1 with the pad. Same apertures in the F_Mask gerber. The new check in `checks.py` runs and reports 0.12 |
| S2 holder depth | Fixed. STL: pocket 1.40 deep, floor 2.0, total 3.4, both whole layers at 0.1 and 0.2. Boards of 1.44 to 1.76 stand out 0.04 to 0.36 |
| N1 C7 | Fixed. C338177, 40950 in stock. Rubycon ZLH: 220 uF 16 V, 6.3 x 11, pitch 2.5, legs 0.5, 0.094 ohm max. Hole 0.8, pad 1 (square, "+") = 5V |
| N2 pegs of J3 | Fixed in step 4 |
| N3 room at U1 | Fixed in step 4; accepted in the README |
| N4 screws beside J3 | Fixed in `parts.csv` |
| N5 D1 direction | Fixed. Cathode pad (18.6, 10.2) = VIN, on the R1 side, as the text says |
| D1 now SMAJ6.0A (S) | C223993 is the unidirectional type in SMA. Littelfuse table: stand-off 6.0 V, breakdown 6.67 to 7.37 V, clamp 10.3 V at 38.8 A. README figures right |
| Moves of C3, C5, JP1; new track and vias | Footprints, paste openings and courtyards follow. Silkscreen to mask openings 0.16 or more. Vias at x = 8.75 are 0.25 from the pads of C3 and covered by mask |

## Parts (JLC parts API, 2026-12-31)
No assembly service, so "Economic OK" does not apply. All README stock and price figures agree with today's data.

| Ref | LCSC | Part | Class | Stock | Price |
|---|---|---|---|---|---|
| U1 | C2876326 | TPS63061DSCR | extended | 4360 | $2.38 |
| J3 | C283540 | TYPE-C-31-M-17 | extended | 19252 | $0.20 |
| L1 | C167920 | FNR5020S1R0MT | extended | 2316 | $0.06 |
| D1 | C223993 | SMAJ6.0A Littelfuse | extended | 13590 | $0.13 |
| C1, C2 | C15850 | 10 uF 25 V X5R 0805 | basic | 9264264 | $0.02 |
| C3-C5 | C12891 | 22 uF 25 V X5R 1206 | basic | 1465127 | $0.06 |
| C6 | C49678 | 100 nF 50 V X7R 0805 | basic | 12146631 | $0.01 |
| C7 | C338177 | 16ZLH220MEFC6.3X11 | extended | 40950 | $0.07 |
| R1, R2 | C27834 | 5.1 k 1 % 0805 | basic | 3007735 | $0.003 |
| JP1 jumper | C5305 | 2.54 mm, 3 A | extended | 736170 | $0.01 |
| second source J3 | C456012 | SHOU HAN TYPE-C 6P | extended | 1040070 | $0.04 |
| second source L1 | C167955 | FNR5040S1R5MT | extended | 766 | $0.06 |

## Checked and fine
- **J3** against the HRO drawing: order B12 B9 A5 B5 A9 A12 with the opening down, contacts at 2.75 / 1.52 / 0.5, pads 0.9 / 0.8 / 0.7 x 1.6, pegs 8.64 x 3.80, 2.60 to the edge. On the board turned by 180: opening at y = 0; A9, B9 = VIN, A12, B12 = GND, A5 = CC1, B5 = CC2.
- **U1** against TI 4207383/E, 4210391-5/Q, 4210390-5/K: pin 1 bottom left seen from above, counter-clockwise. Centre pad 2.15 x 1.70, fingers 0.25 at 0.40, five 0.3 holes at the drawn places. On the board pin 1 is at (11.0, 14.2), dot beside it.
- **L1**: land 2.3 / 1.4 / 4.2, the same row for FNR5020S and FNR5040S (4.0 high). C456012 drawing: same pin order and peg grid as J3.
- **Gerbers**: fresh export of 8 gerbers, 2 drill files and the job file: no difference apart from dates. Zip = the 10 files. Fresh DRC 0 / 0 / 0, ERC 0, netlist from the schematic = netlist in `hw/out`.
- **`parts.csv`**: references, quantities, part and LCSC numbers agree with `design.py` and the board.
- **Stencil**: 44 paste flashes in the gerber = 44 pads = 44 openings. All three STL files cut at 0.02, 0.06 and 0.11 height: every opening edge within 0.001 of pad size plus 0 / 0.03 / 0.06. Closed meshes, not mirrored, sheet 0.12, rim on the upper side. Smallest area ratio 0.75.
- **Holder**: closed mesh, pocket 30.3 x 77.3, pins 4.0 in holes of 4.2.

## Could not be checked
- Real opening width and paste release of the resin print, real pocket depth and fit of the filament print.
- EasyEDA footprints this round (the site refused the request, HTTP 403). J3 and U1 were compared with them in round 2; both pad layouts are unchanged since.
- Fit of the second sources on a real board.
