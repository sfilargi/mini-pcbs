# Parts / footprints / fab outputs / stencil, review round 2, 2026-12-31

## Verdict
No MUST-FIX. Nothing found in this area that stops the order. J3 and U1 pin order and orientation are right, gerbers match the board, all reflowed parts are in stock.
Two SHOULD-FIX: solder-mask strips at U1 below the board house's limit (changes the gerbers), depth of the printed holder (no effect on the order).

Frame: board frame of the brief, mm.

## SHOULD-FIX

### S1. U1: six mask strips of 0.05 mm, ten of 0.10 mm; README says the smallest is 0.12. VERIFIED
- Where: `modfp.py`, TI_DSC_WSON-10, pad 11 with `solder_mask_margin 0.05`. README "Phase 4", "Smallest values against JLCPCB: mask strip 0.12 (0.10, green)".
- Measured on the mask shapes of the board file:

| Between | Strip |
|---|---|
| side fingers of pad 11 (0.25 wide, 0.40 pitch), 3 per side, x = 8.2-8.9 and 11.1-11.8, y = 15.25-16.45 | **0.05** |
| pins 1-10 and the centre pad | **0.10** |
| neighbouring pins | 0.12 |

- Limit: JLCPCB "Soldermask bridge 0.10mm", 1 oz, green (capabilities page, read 2026-12-31). The 0.05 strips are below it, the 0.10 strips exactly at it.
- DRC does not see it: minimum mask width in the board is 0.
- Consequence: the 0.05 strips get dropped by the fab, raise a question, or flake off beside U1. All eight fingers and the copper between them are GND, so no short by itself. The 0.10 strips matter more: they keep solder of the centre pad away from SW1, VIN, VAUX, 5V and SW2.
- Fix: mask margin 0 on all pads "11" (the same page allows openings 1:1 with the pad). Calculated: 0.15 between fingers, 0.15 from centre pad to pins. Correct the README figure and add a mask-strip check of 0.10 (`min_solder_mask_width` or `checks.py`).

### S2. Holder: pocket 1.5 deep does not guarantee that the board stands out. Geometry VERIFIED, slicer rounding SUSPECTED
- Where: `stencil.py` -> `holder.scad`, `depth = 1.5`. README: "must stand out of the holder by about 0.1 mm".
- JLCPCB thickness for 1.6 mm: 1.44 to 1.76 (+/-10 %, capabilities page). Board top is then -0.06 to +0.26 relative to the holder.
- The pocket floor is at 2.0 and the rim at 3.5 above the plate (STL: z = -3.5, -1.5, 0). With 0.2 mm layers 3.5 is not a whole number of layers, so the pocket can come out 1.4 or 1.6. Worst case: board 0.16 below the holder. README gives no layer height for the holder.
- Consequence: the sheet rests on the holder and not on the board. Paste creeps under it at U1, where the gaps between pads are 0.22.
- Fix: `depth = 1.4` (7 layers of 0.2; board stands out 0.04 to 0.36), state the layer height in the README, and add "measure the board, set `depth` 0.1 to 0.2 less" to assembly step 1.

## NOTE

### N1. C7 can come from the same shop. VERIFIED
README and `parts.csv`: no stock at LCSC, buy elsewhere. Same size, 2.5 mm pitch, 0.5 mm legs (Rubycon YXJ datasheet):

| LCSC | Part | Stock | Price | Impedance, 100 kHz |
|---|---|---|---|---|
| **C88729** | Rubycon 25YXJ220M6.3X11, 220 uF 25 V | 200000 | $0.064 | 0.22 ohm |
| C47344177 | jieerrui ERG25V220M6X11, 220 uF 25 V | 195787 | not read | 0.13 ohm (JLC data, datasheet not read) |
| C264061 (now) | Panasonic EEU-FR1C221, 16 V | 0 | $0.47 | 0.13 ohm |

Fix: put C88729 in the table and in `parts.csv`.

### N2. J3 pegs end inside the board. VERIFIED
Pegs are 0.80 long (HRO drawing), the board is 1.6: the tips sit about 0.8 below the top side and do not show at the back. README calls them "soldered through the board".
The stencil gives 1.1 x 1.8 x 0.12 = 0.24 mm3 of paste per slot, about 0.12 mm3 of solder (half by volume, own assumption). Free slot volume is about 0.84 mm3. So the filling by iron in step 4 is needed for strength, not optional.
Fix: say so in step 4: heat the ring from below until solder rises to the peg, check from the top.

### N3. Iron and braid at U1: less room than the README suggests. VERIFIED (distances), access SUSPECTED
Pin pads end 0.43 from the pads of C1 and 0.45 from those of C3. The right-hand fingers end 0.73 from the body of L1 (2.0 high). Only the left fingers are open to the side. "Every pin can be touched with an iron" holds for a fine tip from above; braid does not fit flat between U1 and C1 / C3.
Fix: one line in step 4: fine tip, touch the left fingers; for a bridge at pins 2-5 or 7-9 remove C1 or C3 first. Moving the capacitors away would work against TI's layout rule.

### N4. No screws listed for the two holes beside J3. VERIFIED
README: the holes at (3.5, 3.5) and (26.5, 3.5) "take the force of the plug". `parts.csv` has two M2 screws, for the Pico only.
Fix: add 2 x M2 screw and standoff for H1, H2.

### N5. D1 direction in assembly step 2 is ambiguous. VERIFIED
"Bar towards J3": D1 lies across the board at y = 10.2, J3 is above and to the left of it. The cathode pad is the left one, (18.6, 10.2), beside R1. Turned round, D1 conducts and shorts VIN.
Fix: "bar to the left, towards R1, at the closed end of the outline".

## Parts (JLC parts API, 2026-12-31)
No assembly service, so "Economic OK" does not apply. All README stock and price figures agree with today's data.

| Ref | LCSC | Part | Class | Stock | Price | Result |
|---|---|---|---|---|---|---|
| U1 | C2876326 | TPS63061DSCR, WSON-10 3x3 | extended | 4360 | $2.38 | OK |
| J3 | C283540 | TYPE-C-31-M-17 | extended | 19252 | $0.20 | OK |
| L1 | C167920 | FNR5020S1R0MT | extended | 2316 | $0.06 | OK |
| D1 | C83329 | SMAJ5.0A Littelfuse, unidirectional | extended | 43959 | $0.11 | OK |
| C1, C2 | C15850 | 10 uF 25 V X5R 0805 | basic | 9267825 | $0.02 | OK |
| C3-C5 | C12891 | 22 uF 25 V X5R 1206 | basic | 1465083 | $0.06 | OK |
| C6 | C49678 | 100 nF 50 V X7R 0805 | basic | 12146586 | $0.01 | OK |
| R1, R2 | C27834 | 5.1 k 1 % 0805 | basic | 3007735 | $0.003 | OK |
| C7 | C264061 | EEU-FR1C221 | extended | 0 | $0.47 | N1 |

## Checked and fine
- **J3** against the HRO drawing and the EasyEDA footprint: order B12 B9 A5 B5 A9 A12 from the left with the opening down; x = 2.75 / 1.52 / 0.5; pads 0.9 / 0.8 / 0.7 x 1.6; pegs 8.64 x 3.80; edge 2.60 from the front pegs. On the board (rotated 180): opening at y = 0, contacts on VIN, GND, CC1, CC2 as named. Peg 0.30 x 0.80 fits a slot of 0.52 x 1.12 (JLC tolerance -0.08). EasyEDA has pads 1.2 long, placed 0.12 further from the front pegs; the maker's drawing was followed.
- **U1** against TI 4207383/E, 4210391-5/Q, 4210390-5/K: pin 1 bottom left, counter-clockwise. Pads 0.28 wide from 1.05 to 2.20 (TI 1.90), centre 2.15 x 1.70, fingers 0.25 at 0.40, five 0.3 mm holes. Pin functions match the datasheet table and EasyEDA. On the board pin 1 is at (11.0, 14.2), towards J3 and L1; the dot is visible beside it.
- **L1**: land 2.3 / 1.4 / 4.2 and ratings (26 mohm, 4.10 / 5.00 A, 3.80 / 4.10 A) match the datasheet.
- **D1**: cathode = pad 1 = VIN. **C7**: pad 1 (square, "+") = 5V, hole 0.8 for 0.5 mm legs.
- **Pico**: rows 17.78 apart, 1.37 from the end, screw holes 2.0 / 4.8, pin 1 at (23.89, 75.63), USB at the far edge.
- **Fab files**: fresh export of all 10 gerber / drill files and the job file: no difference apart from dates. Zip = the 10 files. Fresh DRC 0 / 0 / 0. Netlist from the schematic = committed netlist.
- **`parts.csv`**: references, quantities and LCSC numbers agree with `design.py` and the board.
- **Stencil**: 44 openings at the 44 positions of the paste gerber (0.0005 or less off). Not mirrored. STL files closed, sheet 0.12, rim on the upper side only. U1 openings measured in the STL: 0.23 / 0.29 / 0.35. Centre pad coverage 64 %, as TI. Rim and pins are clear of all pads.
- **Holder**: STL closed. Pocket 30.3 x 77.3 takes a board of 30.2 x 77.2 (JLC routing +/-0.2). Pins 4.0 in holes of 4.2, 1.4 high. The pegs of J3 do not reach the holder floor.

## Could not be checked
- Real opening width and paste release of the resin print, real pocket depth of the filament print.
- Height and fit of the user's own Pico headers, sockets and OTG adapter.
- EasyEDA footprints of L1 and D1 (not fetched; checked against the datasheet and the KiCad library).
