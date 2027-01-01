# Parts / footprints / fab outputs / stencil, review round 4, 2026-12-31

## Verdict
Nothing stops the order. No MUST-FIX, no SHOULD-FIX, one NOTE (README text only).
The round 3 changes in this area are present in the real files.

Frame: board frame of the brief, mm. Reviewed zip: sha256 17db31a425ff...

## NOTE

### N1. Minimum quantity of D1 is 10, not 5, and the parts total is out of date. VERIFIED
- Where: README "Parts", line above the table: "J3 and D1 5" and "about $8.80 for one minimum order".
- LCSC product data, 2026-12-31: C19077526 minimum 10, $0.0411 each. J3 minimum 5 is right, and so are the other minimums.
- One minimum order of every LCSC part in the table, at LCSC's own prices: U1 2.39, J3 1.00, L1 1.00, C1/C2 0.39, C3-C5 1.24, C6 0.62, C7 0.74, R1/R2 0.27, D1 0.41 = **$8.06**; with the jumper C5305 (minimum 50) $8.56. No shipping included (own sum).
- Consequence: none for the board; the order list needs 10 pieces of D1.
- Fix: "J3 5, D1, L1 and C7 10", "about $8.10".

## Round 3 changes checked
| Change | Result |
|---|---|
| Track U1.7 to C3.2 removed, no-fill area "pin 7" | Done. New `checks.py` test passes. Footprint, mask and paste of U1 unchanged |
| D1 = SMAJ6.0CA, C19077526 | Right part: hongjiacheng datasheet rev 2.2, page 2: bidirectional, 6 V stand-off, breakdown 6.67 to 7.37 V, clamp 10.3 V at 38.8 A, marking WG, no band. Same number in `design.py`, board field and `parts.csv`; no SMAJ6.0A / C223993 left in the design files |
| D1 on the D_SMA pads | Leads 1.25 to 1.65 wide, 4.70 to 5.30 over the ends. Pads 2.5 x 1.8 at +/-2.0 cover x 0.75 to 3.25 from the middle: fits. The datasheet allows a gap of 2.74 at most, here 1.5. The bar in the silkscreen has no meaning now; README says so |
| Two new checks in `checks.py` | Run on three boards. Round 4: both pass. Round 3: pin 7 fails. Round 2: both fail. README wording "both fail" is right for the boards, each by at least one of the two |
| Holder out before the oven, card 30 mm | In assembly step 1 |

## Parts (JLC parts API and LCSC product data, 2026-12-31)
No assembly service, so "Economic OK" does not apply. README stock and prices agree with the JLC data.

| Ref | LCSC | Part | Class | Stock JLC | Stock LCSC | LCSC min. | Price JLC |
|---|---|---|---|---|---|---|---|
| U1 | C2876326 | TPS63061DSCR | extended | 4360 | 4360 | 1 | $2.38 |
| J3 | C283540 | TYPE-C-31-M-17 | extended | 19252 | 18810 | 5 | $0.20 |
| L1 | C167920 | FNR5020S1R0MT | extended | 2316 | 2310 | 10 | $0.06 |
| D1 | C19077526 | SMAJ6.0CA | extended | 161033 | 153600 | 10 | $0.04 |
| C1, C2 | C15850 | 10 uF 25 V X5R 0805 | basic | 9264329 | 1610980 | 20 | $0.02 |
| C3-C5 | C12891 | 22 uF 25 V X5R 1206 | basic | 1465224 | 133400 | 20 | $0.06 |
| C6 | C49678 | 100 nF 50 V X7R 0805 | basic | 12146795 | 4000 | 50 | $0.01 |
| C7 | C338177 | 16ZLH220MEFC6.3X11 | extended | 40950 | 40810 | 10 | $0.07 |
| R1, R2 | C27834 | 5.1 k 1 % 0805 | basic | 3007735 | 1262300 | 100 | $0.003 |
| JP1 jumper | C5305 | 2.54 mm, 3 A | extended | 736170 | 734300 | 50 | $0.01 |
| second source J3 | C456012 | SHOU HAN TYPE-C 6P | extended | 1040077 | not read | not read | $0.04 |
| second source L1 | C167955 | FNR5040S1R5MT | extended | 766 | not read | not read | $0.06 |

## Checked and fine
- **J3** against the HRO drawing: order B12 B9 A5 B5 A9 A12 with the opening down, contacts at 2.75 / 1.52 / 0.50, pads 0.9 / 0.8 / 0.7 x 1.6, pegs 8.64 x 3.80, 2.60 to the edge. Opening at y = 0. A9, B9 = VIN; A12, B12 = GND; A5 = CC1; B5 = CC2. EasyEDA footprint of C283540: same order and same peg grid (round 3 could not read it).
- **U1** against TI 4207383/E, 4210391-5/Q, 4210390-5/K: pin 1 bottom left from above, counter-clockwise; the TI bottom view agrees. Centre pad 2.15 x 1.70, fingers 0.25 at 0.40 pitch, five 0.3 holes at the drawn places, paste windows 0.90 x 0.65. EasyEDA footprint and pin names of C2876326 agree. On the board pin 1 is at (11.0, 14.2), dot at (11.65, 13.55).
- **Pico**: rows 17.78 apart, pin 1 at (23.89, 75.63), pin 40 at (6.11, 75.63) = VBUS, both screw holes at the Pico's holes.
- **Mask**: 0.12 between pins of U1, 0.15 elsewhere at U1, nothing thinner on the board. Silkscreen 0.16 or more from openings.
- **Holes**: 82 x 1.0, 2 x 0.8, 4 slots 0.6 x 1.2, 52 vias 0.4, 6 vias 0.3, 4 x 2.2 unplated. Smallest distance between holes 0.48 (vias under U1); pad holes 1.15 or more from any other hole.
- **Gerbers**: fresh export of 8 gerbers, 2 drill files and the job file: no difference apart from dates. Zip = the 10 files. Fresh DRC 0 / 0 / 0, ERC 0, netlist from the schematic = netlist in `hw/out`. 41 nets, 17 parts, as the README says.
- **`parts.csv`**: agrees with `design.py` and the board.
- **Stencil**: 44 paste flashes = 44 pads = 44 openings. All three STL files cut at three heights: every opening edge where the pad size plus 0 / 0.03 / 0.06 puts it. Closed meshes, not mirrored, sheet 0.12, rim on the upper side. Smallest area ratio 0.75. Thinnest bar 0.15 in the widest version.
- **Holder**: closed mesh, pocket 30.3 x 77.3 x 1.4, floor 2.0. Pins 4.0 at the same four places as the 4.2 holes of the stencil.

## Could not be checked
- Real opening width and paste release of the resin print; real depth and fit of the filament print.
- Fit of the second sources on a real board.
