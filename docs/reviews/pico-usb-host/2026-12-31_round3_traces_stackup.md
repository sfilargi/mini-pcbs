# Traces / stackup review, pico-usb-host rev B, round 3 (2026-12-31)

## Verdict
**Nothing stops the order.** No MUST-FIX, no SHOULD-FIX, one NOTE about a script check. The copper and mask fixes of round 2 are on the board and in the gerbers.

Coordinates: board frame of the brief, mm. Reviewed: the round 3 frozen copy.

## Findings

### NOTE 1: the check added for round 2 finding 2 would not have caught it - VERIFIED
- Where: `hw/tools/checks.py`, `rules()`, "C3 ground to a via", limit 1 mm; README "Review rounds", round 2, row 2 ("check added").
- Test: the new `rules()` run on the round 2 board, which had the fault (no direct ground path from C3 and C5 to pin 7, no vias between their pads). Result there: via distance 0.64 mm, **OK**; C3 to pin 7 1.26 mm, **OK**. Round 3 board: 0.55 and 1.34 mm.
- The other new check works: the mask strip test gives 0.05 mm, FAIL on the round 2 board, and 0.12 mm, OK now.
- Consequence: none for this board, the track and the vias are there. If a later change removes them, the build still ends with `BUILD OK`.
- Fix: test the thing itself, e.g. that a GND track runs from U1.7 to C3.2 on F.Cu and that at least 3 GND vias lie between the pads of C3 and C5 (x 8.1 to 9.9, y 18.5 to 22.7). Or say in the README that this fix has no check.

## Round 2 fixes in this area

| Round 2 item | Result on the round 3 files |
|---|---|
| Mask strips at U1 | Fixed. Pin to pin 0.12 (8), pins to centre pad 0.15 (10), finger to finger 0.15 (6). Limit 0.10 |
| Ground of C3, C5 | Fixed. 0.28 mm track (9.5, 17.475) - (9.5, 18.5) - (9.0, 19.0) - C3.2. Vias 0.4 / 0.8 at (8.75, 18.7 / 19.6 / 20.5), joined to both ground areas, 0.45 from hole to C3.2 |
| Silkscreen 0.11 to 0.13 from mask openings | Fixed. No silkscreen closer than 0.15 on either side |
| Vias in the centre pad | Unchanged, accepted. README says tented, not plugged: correct for these holes |
| Voltage-drop table | README now gives both calculations |
| Moved parts C3, C5, JP1 | No new spacing below 0.20 |

## Recommended order settings

| Option | Setting | Basis |
|---|---|---|
| Base material, layers | FR-4, 2 | README |
| Tg | standard | round 2, not read again |
| Thickness | 1.6 mm, 1.44 to 1.76 delivered | capabilities page |
| Outer copper | 1 oz | all figures below |
| Mask colour | green; red, yellow, blue, purple also allow 0.10 | black and white need 0.13, U1 has 0.12 |
| Finish | ENIG | flat pads at 0.5 mm pitch |
| Via covering | tented, not plugged | plugging is excluded for holes in pads and under 0.35 from a pad |
| Smallest via | 0.3 / 0.6 mm | extra cost only from 0.25 mm holes with pads under 0.45, or 0.15 mm holes |
| Impedance control | no | no controlled pair |
| Outline tolerance | regular, +/-0.2 | copper is 0.50 from the edge |
| Confirm production file | yes | shows what the fab does with the mask at U1 |

Economic PCBA does not apply: the user assembles.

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
| New ground track U1.7 to C3, if it carried 1 A alone | 0.28 | 1 A | 11 K | 16 K |

**Voltage drop.** `checks.py` repeated: same values as the README, all OK. Independent solver (0.05 mm grid, 18 um hole plating):

| Path | README | This review |
|---|---|---|
| VIN, 1.9 A | 5.0 mV | 6.0 (B9), 3.7 (A9) |
| SW1, SW2, 2.5 A | 2.1 | 1.9 |
| 5V, 1.3 A | 1.0 | 1.7 |
| VBUS, 1.3 A | 7.5 | 7.6 |
| Ground, U1 to J3 / Pico to U1 | 0.9 / 1.8 | 1.3 / 2.3 |

- Highest ground via current 0.17 A at (12.7, 15.85). J3 peg slots up to 0.30 A each. Pico pin 38 up to 0.96 A if all load current returns there, 3.1 mV.
- Bottom is ground only, with no tracks. No starved neck.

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

**Files:** DRC on a scratch copy with the areas filled again: 0 / 0 / 0. Gerbers and drill files exported again are identical to `hw/out/fab/gerber` except for dates. The zip holds the same gerber and drill files (not the `.gbrjob`, which the fab does not need).

## Not checked
- Live quote form: price of ENIG and of filled vias.
- IPC-2152 charts (paid standard).
- Solder loss into the centre-pad vias and real temperature: first board.

## Sources (2026-12-31)
jlcpcb.com/capabilities/pcb-capabilities and jlcpcb.com/help/article/pcb-via-covering (both fetched again today); TI SLVSA92C 7.5 (coil limit 2.5 A max., 1.3 A out in boost), 11.1.
Scripts in this folder: `geo.py`, `mask.py`, `extra.py`, `rules.py`, `ret.py`, `solve.py`, `run2.py`, `rast.sh`.
