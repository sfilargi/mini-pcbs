# Pico USB host carrier rev B, review round 5: schematic / docs (2026-12-31)

## Verdict
Nothing stops the board order. 0 MUST-FIX, 1 SHOULD-FIX, 2 NOTE. Circuit and netlist are correct. The SHOULD-FIX is in the assembly text for the optional steel stencil, not in the board or its order files.

## MUST-FIX
None.

## SHOULD-FIX
### S1. The steel stencil cannot lie on the board in the printed holder: the four holder pins hold it up. VERIFIED (geometry)
- Where: README "Assembly" step 1 ("Board into the holder, stencil over the four pins (steel: lay it on by the alignment openings ...)"), README "Steel stencil instead", `hw/tools/stencil.py` holder part.
- `holder.stl`, measured: top face z = 0, pocket floor z = -1.4, pins up to z = +1.4. Pins 4 mm thick at board frame (-6, -6), (36, -6), (-6, 28), (36, 28).
- A 1.6 mm board stands 0.2 mm above the holder, so the pins end 1.2 mm above the board (1.04 mm with a 1.76 mm board).
- The resin stencil has 4.2 mm holes for the pins. The steel one has only what is in `F_Paste.gbr`: 44 paste openings and 4 alignment openings, none at the pins.
- A 100 x 100 mm sheet always covers pins: the left and right pins lie 6 mm outside a 30 mm wide board, and the sheet extends 70 mm in total beyond the board's width.
- Consequence: the sheet rests on the pins about 1.2 mm above the pads, no usable print. Seen at once by the user, but the written procedure does not work.
- Fix: a switch in `holder.scad` (e.g. `pins = true;`) and a second file `holder-steel.stl` without pins; name it in the file table, in "Steel stencil instead" and in step 1. Text-only alternative: "steel: cut the four pins off the holder first". Do not add pin holes to the paste layer: they lie outside the board outline.

## NOTE
### N1. README "Review rounds", paragraph after round 4, no longer describes the files. VERIFIED
- Where: "Changed after round 4, **not re-reviewed**: the three rows above. Order files unchanged in substance: every object in gerbers and drill files and every triangle of the STL files is the same as in round 4".
- Against the round 4 copy: `F_Paste.gbr` has four more flashes (C,2.2 at the screw holes), and the three `stencil-*.stl` differ. The sentence was true before D13. D13 is missing from the list of changes.
- Consequence: the design record contradicts the order files. No effect on the board.
- Fix: add D13 as a fourth change; limit the sentence to "before D13", or write "all layers except F.Paste, the drill files and `holder.stl` are the same".

### N2. Steel stencil order text does not name the polishing option. VERIFIED (JLCPCB page), effect SUSPECTED
- Where: README "Steel stencil instead". JLCPCB's stencil capability page lists sanding, etching polish and electropolishing, the last "Ideal for ICs <= 0.5 mm pitch". U1 has 0.5 mm pitch.
- Consequence: the user meets a choice the README does not cover. The area ratio at U1 is 0.75 with 0.12 mm, so the print should work without it.
- Fix: one line, "Polishing: electropolishing if the surcharge is acceptable, otherwise default". Surcharge not read.

## Changes since round 4, verified
| Change | Result |
|---|---|
| Tracks forbidden in "pin 7" | Rule area has tracks and fills forbidden. Old track of round 3 added in a scratch copy: DRC reports 1 error "Items not allowed". Unchanged board: 0 |
| C1, C2 = CL21A226MAQNNNE, C45783 | Same value, MPN and LCSC number in `design.py`, schematic, netlist, board, `parts.csv`, README. JLC API: 22 uF 25 V X5R 20 % 0805, Basic, 3 931 843 in stock. Pads and position unchanged. SLVSA92C 9.2.2.3.1 asks for 20 uF and 9.2.2.3.2 says to allow for the DC-bias loss: the change follows it. D12 states the plug-in capacitance |
| Alignment openings | AL1 to AL4 at (3.5, 3.5), (26.5, 3.5), (9.3, 28.0), (20.7, 75.0), 2.2 mm, equal to H1, H2 and the two holes of U3. F.Paste only, no net, board-only, so no netlist or parity effect |
| Resin stencil | `stencil.py` run again in a scratch copy: all OK, 51 holes = 44 + 3 + 4 pins, STL files equal the frozen ones |
| Comparison with round 4 | Gerbers compared object by object: seven layers equal, F.Paste +4 flashes, nothing removed. Drill files equal. Board objects: only AL1 to AL4, the value of C1 / C2 and the track flag of "pin 7" differ. Compared with the round 4 copy, not with commit 8dd7a5d |
| README steel stencil text against JLCPCB | Fiducials need the option and the file; default apertures are changed unless a remark is left; question for mask openings without paste; 0.12 mm is a standard thickness; custom size allowed; up to 280 x 280 mm ships with the boards. All as the README says |

## Checked and found fine
- **Netlist**: exported again: 17 parts, 41 nets, equal to `design.py`, to `hw/out/pico-usb-host.net` and to the pad nets of the board. ERC again: 0. DRC with parity again: 0 / 0 / 0. Schematic PDF text equals a fresh export. Gerbers equal a fresh export, the zip holds the same 10 files.
- **J3** against the HRO drawing (component side, opening down): B12 B9 A5 B5 A9 A12 from the left. On the board, turned by 180 degrees: B12 17.75, B9 16.52, A5 15.5, B5 14.5, A9 13.48, A12 12.25. Signals agree with the drawing's table. A separate 5.1 k on each CC.
- **U1** against SLVSA92C section 6, all pins: 1 L1, 2 VIN, 3 EN to VIN, 4 PS/SYNC to GND (power save on), 5 PG to GND (open drain, allowed), 6 VAUX 100 nF (limit 0.22 uF), 7 control ground, 8 FB to VOUT (fixed version), 9 VOUT, 10 L2, pad to ground. Top view order and pin 1 at (11.0, 14.22) agree with figure 6-1.
- **Ratings**: VIN at most 5.25 V from the charger, D1 clamps at 10.3 V, U1 17 V absolute. C1 to C5 25 V, C7 16 V on a 5 V rail.
- **Converter**: 1 uH with 66 uF; no upper limit for output capacitance, so C7 is allowed; current limit 2.0 to 2.5 A average, L1 saturation 4.1 A; 1.3 A typ. above 4 V in, against 0.83 / 1.04 A in the budget. Output 0.6 to 5 % above 5 V = 5.03 to 5.25 V, inside the test window of step 6.
- **Host power path**: U1 - JP1 - pin 40 (VBUS), as the Pico datasheet asks for host mode. JP1 open takes U1, C3 to C5 and C7 off VBUS.
- **Pico, J1, J2**: 40 names on the back against the pad nets by script: 0 wrong.
- **`checks.py` rules** on the frozen board: all OK. 44 paste openings counted.

## Could not be checked
- On which layer JLCPCB expects fiducials, and whether it treats the 2.2 mm openings as such: not stated on its pages (the README says so too).
- Price of the steel stencil and of electropolishing.
- Capacitance of C1, C2 at 5 V: figure of the round 4 report (Samsung curve, typical, 25 C), not read again.
- LCSC minimum quantities; voltage drop table of `checks.py` (copper unchanged since round 4, not run again).
- No firmware and no `FIRMWARE.md`: nothing to compare with the pin map.
