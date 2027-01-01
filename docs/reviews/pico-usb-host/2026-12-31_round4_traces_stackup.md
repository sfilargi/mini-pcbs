# Traces / stackup review, pico-usb-host rev B, round 4 (2026-12-31)

## Verdict
**Nothing stops the order.** No MUST-FIX, no SHOULD-FIX, one NOTE about a script check. The round 3 changes are on the board and in the gerbers.

Coordinates: board frame of the brief, mm. Reviewed: the round 4 frozen copy.

## Findings

### NOTE 1: the new pin 7 check does not see a track - VERIFIED
- Where: `hw/tools/checks.py`, `rules()`, "pin 7 (control ground) 0.2 mm or more from the ground of C3"; `hw/tools/gen_pcb.py`, no-fill area "pin 7", `SetDoNotAllowTracks(False)`; README round 3, row 2.
- The check measures only from pin 7 to the filled area "GND top". The round 3 board fails it because the fill came close, not because of the track.
- Test: the round 3 track U1.7 to C3.2 (0.28 mm) put back on the round 4 board in memory, areas filled again. `rules()`: pin 7 **OK**, bad = 0. DRC: 0 violations.
- Consequence: none for this board, the track is gone. If it comes back in a later change, the build still ends with `BUILD OK`.
- Fix: `z.SetDoNotAllowTracks(True)` on the area "pin 7". Tried on scratch copies: board as it is 0 violations; with the old track 1 violation, `items_not_allowed`. The track from pin 7 to the centre pad is not affected.

## Round 3 changes in this area

| Change | Result on the round 4 files |
|---|---|
| Track U1.7 to C3.2 removed | Confirmed. Pin 7 has one track, 0.28 mm, to the centre pad. No copper joins it on the C3 side; gap from the end of the pin to the ground fill 0.25 |
| No-fill area "pin 7" | (9.2, 18.0) to (9.75, 18.3), top only. Leaves no loose copper and no new neck |
| Three vias between C3 and C5 | Still there: (8.75, 18.7 / 19.6 / 20.5), 0.4 / 0.8, joined to both ground areas |
| Ground of C3 to the centre pad without the track | 0.61 mV per ampere, was 0.54. Highest via share 0.12 A per ampere. No consequence |
| New checks | Run on the boards of rounds 2, 3, 4: 3, 1, 0 failures. README statement "both fail" is correct; gap see NOTE 1 |
| D1 SMAJ6.0CA | Pads, net widths and spacing unchanged |

## Recommended order settings

| Option | Setting | Basis |
|---|---|---|
| Base material, layers | FR-4, 2 | README |
| Tg | standard | round 2, not read again |
| Thickness | 1.6 mm, 1.44 to 1.76 delivered | capabilities page |
| Outer copper | 1 oz | all figures below |
| Mask colour | green; red, yellow, blue, purple also allow 0.10 | black and white need 0.13, U1 has 0.12 |
| Finish | ENIG | flat pads at 0.5 mm pitch |
| Via covering | tented, not plugged | plugging does not work for holes in pads |
| Smallest via | 0.3 / 0.6 mm | no extra cost at this size |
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

**Voltage drop.** `checks.py` repeated: all values equal the README table, all OK. Independent solver (0.05 mm grid, 18 um hole plating):

| Path | README | This review |
|---|---|---|
| VIN, 1.9 A | 5.0 mV | 6.0 (B9), 3.7 (A9) |
| SW1, SW2, 2.5 A | 2.1 | 1.9 |
| 5V, 1.3 A | 1.0 | 1.7 |
| VBUS, 1.3 A | 7.5 | 7.6 |
| Ground, U1 to J3 / Pico to U1 | 0.9 / 1.8 | 1.3 / 2.4 |

- Highest ground via current 0.18 A at (12.7, 15.85). J3 peg slots up to 0.30 A each. Pico pin 38 up to 0.96 A if all load current returns there, 3.1 mV.
- Bottom is one piece of ground, with no tracks. No starved neck.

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
- Live quote form: price of ENIG.
- IPC-2152 charts (paid standard).
- Solder loss into the centre-pad vias and real temperature: first board.

## Sources (2026-12-31)
jlcpcb.com/capabilities/pcb-capabilities and jlcpcb.com/help/article/pcb-via-covering (both fetched again for this round); TI SLVSA92C 7.5 (coil limit, output current) and 11.1 (power and control ground).
Scripts in this folder: `geo.py`, `mask.py`, `extra.py`, `isl.py`, `p7.py` (track test), `mut.py`, `mut2.py` (DRC tests), `rules.py`, `solve.py`, `run2.py`, `rast.sh`.
