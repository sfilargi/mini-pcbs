# Parts / footprints / fab outputs / stencil, review round 5, 2026-12-31

## Verdict
Nothing stops the order of the boards, the parts or the steel stencil. No MUST-FIX, one SHOULD-FIX (the printed holder does not work with the steel stencil), two NOTES.
The changes since round 4 are in the real files. The board itself is unchanged.

Frame: board frame of the brief, mm. Reviewed zip: sha256 71e7a527bbd2...

## SHOULD-FIX

### S1. The steel stencil cannot lie on the board while the board is in the holder: the four pins are in the way. VERIFIED
- Where: README "Assembly" step 1 ("Board into the holder, stencil over the four pins (steel: lay it on by the alignment openings ...)"), `hw/tools/stencil.py` (`PINS`, `holder.scad`), `holder.stl`.
- Measured: pins of 4.0 mm at (-6, -6), (36, -6), (-6, 28), (36, 28), tops 1.4 above the holder face. The top of a 1.6 mm board is 0.2 above that face. So the pins stand 1.2 above the board.
- The steel sheet is 100 x 100. Centred on the board it covers x -35 to 65, y -11.5 to 88.5, that is all four pins. It has no holes for them: they are not in `F_Paste.gbr`. The pins are 38 mm apart inside, so no shift of a 100 mm sheet avoids them.
- Checked by intersecting a 100 x 100 x 0.12 sheet at board height with `holder.stl`: four separate overlaps. The same test with the resin stencil gives none.
- Consequence: the sheet rests on the pins, 1.2 mm above the pads. No print is possible until the pins are cut off. Nothing is wrong with the order itself.
- Fix: a switch `pins` in `holder.scad` and a second file `holder-steel.stl` without pins; name it in the README file table and in step 1. Without a new file: "steel: cut the four pins off the holder first". Do not add the pin holes to the paste layer, they lie outside the board.

## NOTES

### N1. "They must show the whole screw hole" can be impossible to meet. VERIFIED (tolerance), effect is small
- Where: README "Assembly" step 1.
- Opening and hole are both 2.2 nominal. JLCPCB's hole tolerance is +0.13 / -0.08 (capabilities page), so the hole may be 2.33: a ring of up to 0.065 stays covered even in perfect position.
- Consequence: none for the print, U1 decides, as the README says. The user may look for an error that is not there.
- Fix, text only: "the edge of the hole must look the same all around". The size of 2.2 can stay.

### N2. The ordering text leaves out the polishing option. VERIFIED (option exists)
- Where: README "Steel stencil instead".
- JLCPCB offers sanding, etching polish and electropolishing, and calls the last "Ideal for ICs <= 0.5 mm pitch". U1 has 0.5 mm pitch.
- Not required: U1's openings have area ratio 0.75 (0.66 needed) and width / thickness 1.92 (1.5 is the usual limit).
- Fix: one phrase, "polishing: electropolishing if the extra price is small, otherwise the default". The price was not read.

## Changes since round 4
| Change | Result |
|---|---|
| Alignment openings AL1 to AL4 | At (3.5, 3.5), (26.5, 3.5), (9.3, 28.0), (20.7, 75.0), 2.2 round, paste layer only. Same centre and size as the holes H1, H2 and the two of the Pico. No pad on copper or mask |
| Rest of the board | All 8 gerbers compared object by object with round 4: the only difference is four added flashes C,2.2 in F_Paste (44 to 48). Drill files the same. `holder.stl` the same |
| Resin stencil | AL1 to AL3 are in all three STL files, AL4 left out as the README says (rim starts at y = 31.5) |
| "pin 7" area | Tracks forbidden; fresh DRC 0 / 0 / 0; `checks.py` rules all OK |
| C1, C2 = C45783 | CL21A226MAQNNNE, 22 uF 25 V X5R 20 %, 0805, 2.00 x 1.25 x 1.25 (+/-0.15): fits the pads. Same number in `design.py`, board and `parts.csv`; C15850 is gone from them |
| Minimum quantities, total | Right. Sum of one minimum order at LCSC: $8.74, with the jumper C5305 $9.24, no shipping |

## Steel stencil: README against JLCPCB's pages
| README | JLCPCB | Result |
|---|---|---|
| Non-framework, customized 100 x 100 | custom size up to 650 x 580; 8 mm in one direction may be lost to the clamp | OK: openings span 74.4 in y, 12 or more to the sheet edge |
| Goes in the parcel of the boards | up to 280 x 280 | OK |
| 0.12 mm | standard thickness, no extra cost | OK |
| Fiducials: Etched Through, and in the file | both needed, "if any inconsistency ... will not be made" | OK. On which layer: not stated, README says so |
| Remark "1:1", ignore mask differences | JLCPCB asks for such a remark, offers 1:1 | OK |
| Without it they change openings | 0.5 mm pitch: 0.24 wide, 0.1 longer; 0805 and larger get solder-bead shapes | OK |
| Check for 44 openings and 4 holes | 48 flashes in F_Paste | OK |

U1's openings suit a 0.12 sheet: 0.23 x 0.85 at 0.5 pitch, 0.27 of steel between them; smallest opening JLCPCB cuts is 0.08.

## Parts (JLC parts API and LCSC product data, 2026-12-31)
No assembly service, so "Economic OK" does not apply. README stock and prices agree with the JLC data.

| Ref | LCSC | Part | Class | Stock JLC | Stock LCSC | LCSC min. | Price JLC |
|---|---|---|---|---|---|---|---|
| U1 | C2876326 | TPS63061DSCR | extended | 4360 | 4360 | 1 | $2.38 |
| J3 | C283540 | TYPE-C-31-M-17 | extended | 19252 | 18810 | 5 | $0.20 |
| L1 | C167920 | FNR5020S1R0MT | extended | 2316 | 2310 | 10 | $0.06 |
| D1 | C19077526 | SMAJ6.0CA | extended | 161043 | 153600 | 10 | $0.04 |
| C1, C2 | C45783 | 22 uF 25 V X5R 0805 | basic | 3931843 | 199280 | 20 | $0.05 |
| C3-C5 | C12891 | 22 uF 25 V X5R 1206 | basic | 1464210 | 133300 | 20 | $0.06 |
| C6 | C49678 | 100 nF 50 V X7R 0805 | basic | 12144850 | 4000 | 50 | $0.01 |
| C7 | C338177 | 16ZLH220MEFC6.3X11 | extended | 40950 | 40810 | 10 | $0.07 |
| R1, R2 | C27834 | 5.1 k 1 % 0805 | basic | 3027885 | 1262200 | 100 | $0.003 |
| JP1 jumper | C5305 | 2.54 mm, 3 A | extended | 736120 | 734250 | 50 | $0.01 |
| second source J3 | C456012 | SHOU HAN TYPE-C 6P | extended | 1040053 | not read | not read | $0.04 |
| second source L1 | C167955 | FNR5040S1R5MT | extended | 766 | not read | not read | $0.06 |

## Checked and fine
- **J3** against the HRO drawing (component side, opening down: B12 B9 A5 B5 A9 A12): turned 180 on the board, B12 at x = 17.75 to A12 at 12.25, opening at y = 0. Pads 0.9 / 0.8 / 0.7 x 1.6, pegs 8.64 x 3.80, 2.60 from the edge. A9, B9 = VIN; A12, B12 = GND; A5 = CC1; B5 = CC2.
- **U1** against TI 4210391-5/Q and 4210390-5/K: the drawing's bottom view, mirrored, gives pin 1 at (11.0, 14.2), pin 5 at 9.0, pin 6 below pin 5, pin 10 at (11.0, 17.5), as on the board. Dot beside pin 1. Centre pad 2.15 x 1.70, paste windows 0.90 x 0.65, pins 0.23 wide as in TI's stencil.
- **Mask**: 0.12 between pins of U1, 0.15 to the centre pad. Silkscreen 0.16 or more from openings.
- **Holes**: 82 x 1.0, 2 x 0.8, 4 slots 0.6 x 1.2, 52 vias 0.4, 6 vias 0.3, 4 x 2.2 unplated. Smallest distance between holes 0.48.
- **Gerbers**: fresh export of 8 gerbers, 2 drill files and the job file: no difference apart from dates. Zip = the 10 files. Fresh DRC 0 / 0 / 0, ERC 0, netlist = the one in `hw/out`.
- **`parts.csv`**: agrees with `design.py` and the board; the alignment openings are not in it.
- **Resin stencil**: three closed meshes, cut at three heights: 44 openings, 3 alignment holes and 4 pin holes, every edge where the size plus 0 / 0.03 / 0.06 puts it. Sheet 0.12, rim on the upper side, not mirrored. Alignment holes 4.2 or more from the nearest paste opening: room for the tape.
- **Resin stencil on the holder**: no overlap at 1.6 mm board thickness.

## Could not be checked
- JLCPCB's order form itself (needs a login): names and prices of the options, and whether their engineers accept holes on the paste layer as fiducials.
- Real opening width and paste release of the resin print; fit of the filament print.
