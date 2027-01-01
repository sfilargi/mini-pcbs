# Traces / stackup review, pico-usb-host rev B, round 5 (2026-12-31)

## Verdict
**Nothing stops the board order.** No MUST-FIX. One SHOULD-FIX, one NOTE; both concern only the optional steel stencil.
The board is the same as in round 4 and in commit 8dd7a5d; only the paste layer gained four round openings.

Coordinates: board frame of the brief, mm. Reviewed: the round 5 frozen copy.

## Findings

### SHOULD-FIX 1: the steel stencil cannot lie flat on the board while the board is in the printed holder - VERIFIED
- Where: README "Assembly" step 1 ("Board into the holder, stencil over the four pins (steel: lay it on by the alignment openings ...)") and "Steel stencil instead" (100 x 100 mm); `hw/tools/stencil.py`, `holder.scad`, `PINS`.
- The holder has four fixed 4 mm pins at x = -6 and 36, y = -6 and 28. In `holder.stl` they end 1.4 above the top of the holder. The pocket is 1.4 deep, so a 1.6 mm board stands 0.2 out: the pins are 1.2 higher than the board (1.04 to 1.36 for boards of 1.76 to 1.44).
- The resin stencil has 4.2 mm holes for them. The steel sheet has none: the paste layer holds only the 44 openings and the four 2.2 mm holes.
- A 100 x 100 sheet cannot avoid them. Free width between the pins is 38. Tried in 0.1 mm steps: in every position that covers all 44 paste openings at least one pin is under the sheet; centred on the paste openings, all four.
- Consequence: the sheet rests on the pins about 1.2 mm above the board. Printing is not possible as described. The board and the resin stencil are not affected.
- Fix: a switch `pins = true;` in `holder.scad` and a second file `holder-flat.stl` without pins. README step 1: "steel: use the holder without pins". Cutting the pins off a printed holder does the same. Not recommended: pin holes in the paste layer, they would lie outside the board outline.

### NOTE 1: polishing option of the steel stencil is not named - VERIFIED (page), need SUSPECTED
- Where: README "Steel stencil instead".
- JLCPCB offers sanding, etching polish and electropolishing, the last "Ideal for ICs <= 0.5 mm pitch and BGA packages" (capabilities/pcb-stencil-manufacturing). U1 has 0.5 mm pitch.
- The openings do not depend on it: 0.23 x 0.85 in a 0.12 sheet gives an area ratio of 0.75 (0.66 wanted), width to thickness 1.9.
- Fix: one line in the README: electropolishing if its price is acceptable, otherwise the default. Price not checked.

## Changes since round 4

| Change | Result on the round 5 files |
|---|---|
| Tracks forbidden in "pin 7" | Confirmed. DRC with areas filled again: 0 / 0 / 0. With the round 3 track put back on a scratch copy: 1 violation, `items_not_allowed`. Closes NOTE 1 of round 4 |
| C1, C2 22 uF | Same pads, copper and distances: C1 to VIN pin 0.42, C1 ground to pin 4 0.45 |
| Alignment openings | `F_Paste.gbr`: 44 objects before, 48 now. The four new ones are flashes `C,2.2` at (3.5, 3.5), (26.5, 3.5), (9.3, 28.0), (20.7, 75.0), equal to the four NPTH holes in place and size |
| Alignment openings, distance | 4.2 or more to the nearest paste opening; 2.4 from the third to the rim of the resin stencil; the fourth lies outside it, as the README says |
| "All other layers unchanged" | Confirmed by own comparison, object by object, against commit 8dd7a5d and against round 4: copper, mask, silkscreen, outline 0 differences; both drill files the same. `parts.csv` same as 8dd7a5d |
| `stencil.py` | Run on a scratch copy: all OK, 51 holes per stencil (44 + 3 + 4 pin holes). STL files have the same triangles as `hw/out/fab/stencil` |

## Recommended order settings, board

| Option | Setting | Basis |
|---|---|---|
| Base material, layers | FR-4, 2 | README |
| Tg | standard | round 2, not read again |
| Thickness | 1.6 mm, 1.44 to 1.76 delivered | capabilities page |
| Outer copper | 1 oz | all figures below |
| Mask colour | green; red, yellow, blue, purple also allow 0.10 | black and white need 0.13, U1 has 0.12 |
| Finish | ENIG | flat pads at 0.5 mm pitch |
| Via covering | tented, not plugged | holes in pads cannot be plugged with ink |
| Smallest via | 0.3 / 0.6 mm | no extra cost at this size |
| Impedance control | no | no controlled pair |
| Outline tolerance | regular, +/-0.2 | copper is 0.50 from the edge |
| Confirm production file | yes | shows what the fab does with the mask at U1 |

Economic PCBA does not apply: the user assembles.

## Steel stencil, README text against JLCPCB's pages

| README | JLCPCB | Result |
|---|---|---|
| Non-framework, 100 x 100 | custom size up to 650 x 580; smallest size not stated | OK |
| In the parcel of the boards | up to 280 x 280 ships with the boards | OK |
| 0.12 mm | standard, no extra cost | OK |
| Openings 0.23 wide | smallest opening over 0.08, cutting +/-0.003 | OK |
| Fiducials "Etched Through", and in the file | both needed, or they are not made | OK |
| Remark "1:1" | needed, or U1 becomes 0.24 wide with round ends and 0805 and larger pads are changed | OK |
| Remark on mask differences | same sense as JLCPCB's own example sentence | OK |
| Layer for fiducials not stated | not found on the three pages | OK |

## Checked and found fine

**Current and heating.** 1 oz, IPC-2221 external formula as a stand-in for IPC-2152, each neck treated as infinitely long.

| Place | Width | Current | Rise | At -20 % width |
|---|---|---|---|---|
| VIN at pins 2, 3 of U1 | 0.78 | 1.9 A | 9 K | 13 K |
| same, at the highest coil limit | 0.78 | 2.5 A | 17 K | 24 K |
| VIN at one J3 contact, all current | 0.80 | 1.9 A | 9 K | 12 K |
| SW1, SW2 | 1.35 | 2.5 A | 7 K | 10 K |
| 5V at pins 8, 9 | 0.78 | 1.3 A | 4 K | 5 K |
| VBUS, narrowest | 2.0 | 1.3 A | 1 K | 1 K |
| VBUS track to J1 | 1.2 | 1.3 A | 2 K | 3 K |

**Voltage drop.** `checks.py` repeated: all values equal the README table. Independent solver run again, same result as round 4:

| Path | README | This review |
|---|---|---|
| VIN, 1.9 A | 5.0 mV | 6.0 (B9), 3.7 (A9) |
| SW1, SW2, 2.5 A | 2.1 | 1.9 |
| 5V, 1.3 A | 1.0 | 1.7 |
| VBUS, 1.3 A | 7.5 | 7.6 |
| Ground, U1 to J3 / Pico to U1 | 0.9 / 1.8 | 1.3 / 2.4 |

- Highest ground via current 0.18 A at (12.7, 15.85). J3 peg slots up to 0.30 A each. Pico pin 38 up to 0.96 A if all load current returns there, 3.1 mV.
- Bottom is one piece of ground with no tracks. No starved neck.

**Impedance:** not applicable. J3 has no data contacts; the Pico's USB pair stays on the Pico.

**Measured minima against JLCPCB, 2 layers, 1 oz**

| Item | Board | Limit |
|---|---|---|
| Copper spacing, top / bottom | 0.20 / 0.30 | 0.10; SMD pads of different nets 0.15 |
| Track width | 0.28 | 0.10 |
| Smallest SMD pad side | 0.25 | 0.25 |
| Mask strip | 0.12 | 0.10 |
| Mask opening to copper of another net | 0.15 | 0.09 |
| Via hole / pad | 0.3 / 0.6 | 0.15 / 0.25 |
| Hole to hole, smallest (vias) | 0.48 | 0.20 vias, 0.45 pads |
| Via hole to copper of another net | 0.35 | 0.20 |
| Ring of plated part holes, smallest (J3 slot sides) | 0.25 | 0.18, 0.25 recommended |
| Plated slot | 0.6 x 1.2 | 0.5 wide, length 2 x width |
| Copper to edge | 0.50 | 0.20 |
| Silkscreen text / line | 1.0 / 0.15 | 1.0 / 0.15 |
| Silkscreen to mask opening | 0.15 or more | 0.15 |

**Files:** gerbers and drill files exported again are identical to `hw/out/fab/gerber` except for dates. The zip holds the same ten gerber and drill files, without the `.gbrjob`, which the fab does not need.

## Not checked
- Live quote form: prices of ENIG, steel stencil and electropolishing.
- IPC-2152 charts (paid standard).
- Solder loss into the centre-pad vias and real temperature: first board.

## Sources (2026-12-31)
jlcpcb.com, all fetched again for this round: capabilities/pcb-capabilities, capabilities/pcb-stencil-manufacturing, help/article/instructions-for-stencil-order, help/article/opening-process-standard-of-stencil, help/article/pcb-via-covering.
Scripts in this folder: `gcmp.py` (gerber comparison), `stlcmp.py`, `pins.py` (sheet against holder pins), `geo.py`, `mask.py`, `extra.py`, `isl.py`, `rules.py`, `solve.py`, `run2.py`, `rast.sh`.
