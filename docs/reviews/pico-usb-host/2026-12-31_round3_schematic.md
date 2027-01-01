# Pico USB host carrier rev B, review round 3: schematic / docs (2026-12-31)

## Verdict
Nothing stops the order. 0 MUST-FIX, 1 SHOULD-FIX, 0 NOTE. The schematic, pin numbers and circuit function are right; all round 2 schematic fixes hold.
The one finding comes from the round 2 fix for the output-capacitor ground. It is a copper change, so it is only possible before ordering.

## MUST-FIX
None.

## SHOULD-FIX
### S1. The new ground track sends the output-capacitor return through pin 7, the control ground of U1. Connection VERIFIED, effect SUSPECTED
- Where: net GND, `gen_pcb.py` line `track("GND", F, 0.28, R1P(7), (R1P(7)[0], 18.5), (9.0, 19.0), pos["C3", "2"])`; U1 pin 7 at (9.50, 17.475), C3 pad 2 at (7.525, 19.4), C5 pad 2 at (7.525, 21.8).
- Measured on the board file: near U1, the direct top-copper link from C3 / C5 ground to the centre pad is this 0.28 mm track, the pad of pin 7 and the 0.28 mm track from pin 7 to the centre pad. Pin 7 is in series with it. The bottom plane is parallel, through the vias at (8.75, 18.7 / 19.6 / 20.5) and the five in the centre pad (2.4 mm between the nearest two).
- Datasheet: SLVSA92C section 6: pin 7 = "Control and logic ground". Section 11.1: "Use a common ground node for power ground and a different one for control ground", control ground traces separate from the power ground traces, to avoid "ground shift problems ... due to superimposition of power ground current and control ground current". Figure 11-1 returns COUT through a ground area with vias at the capacitors, not through pin 7.
- The round 2 layout report (S1) proposed vias plus a small no-fill area so that the fix "keeps pin 7, the control ground, free of the output pulses, as 11.1 asks". The vias were added; the track does the opposite of the second part. README Phase 4 and round 2 row 2 do not mention the departure. `AGENTS.md` section 6: datasheet layout guidelines are adopted as rules.
- Size, own estimate: in boost the output capacitors take current steps of about 1.5 A (1.3 A / 0.88 at 4.4 V in). About 0.8 mm of 0.28 mm track 1.6 mm above the plane is about 0.6 nH; with an assumed 5 ns edge that is up to 0.18 V for some ns between pin 7 and the centre pad if all of it goes this way. The vias take a share that was not calculated.
- Consequence: noise on the reference of the 5 V regulation: possible jitter or extra ripple. No damage, and no evidence that the converter fails.
- Fix: delete that one `track(...)` line. Keep the three vias and the track from pin 7 to the centre pad. Add a no-fill rule area on F.Cu from (9.2, 18.0) to (9.75, 18.3), or the 0.042 mm gap of round 2 comes back. In `checks.py` drop "C3 ground to pin 7"; "C3 ground to a via" covers the return. Correct README Phase 4 and round 2 row 2.
- Cost of the fix: the direct top path goes, the return then uses the vias. If the track is kept for that reason, record it in the README as a deliberate departure from 11.1.

## NOTE
None.

## Round 2 fixes verified
| Round 2 | Result |
|---|---|
| S N1, D1 | SMAJ6.0A / C223993 in `design.py`, schematic, board netlist, `parts.csv`, README. Littelfuse table: stand-off 6.0 V, breakdown 6.67-7.37 V, clamp 10.3 V at 38.8 A. Below 12 V (SLVSA92C 7.3) and 17 V (7.1). Same footprint, cathode = pad 1 = VIN |
| S N2, text | "bar to the left, towards R1" agrees with the board: pad 1 at x = 18.6, pad 2 at 22.6. Diode test is right, also with D1 reversed: red on GND then still reads a diode (the one inside U1), but the other direction reads about 0.6 V too, which the "clearly more" test catches |
| S N3, rounds | section present; rounds 1 and 2 agree with the reports on verdicts. Round 1 has no schematic report, as the README says |
| C7 | 16ZLH220MEFC6.3X11: Rubycon table 220 uF, 16 V, 6.3 x 11, 0.094 ohm, 540 mA. 2.5 mm pitch, stock 40950 (JLC API). Above the 120 uF of USB 2.0 7.2.4.1. Pad 1 (square) = 5V = "+" |
| U1 mask | gerber F_Mask: centre pad 2.15 x 1.70 and fingers 0.80 x 0.25, no margin; pins +0.05. Thinnest strip 0.12 |
| C3 / C5 ground | connected, vias present. See S1 |
| `build.sh` | reads `drc.json` and `erc.rpt` and fails on any entry |

## Checked and found fine
- **Netlist**: exported again from the frozen schematic: 17 parts, 41 nets, equal to `design.py`, to `hw/out/pico-usb-host.net` and to the pad nets of the board. ERC re-run 0. DRC re-run with parity 0 / 0 / 0. Text of the schematic PDF equals a fresh export. Zip equals the gerber folder.
- **J3** against the HRO drawing: order B12 B9 A5 B5 A9 A12 from the left with the opening down; on the board turned by 180 degrees: CC1 at x = 15.5 to R1, CC2 at 14.5 to R2, VBUS 13.48 / 16.52, GND 12.25 / 17.75. Separate 5.1 k on each CC.
- **U1** against SLVSA92C section 6, all pins: 1 L1, 2 VIN, 3 EN to VIN, 4 PS/SYNC to GND (power save on), 5 PG to GND (open drain, no conflict), 6 VAUX 100 nF (limit 0.22 uF), 7 GND, 8 FB to VOUT (required on the fixed version), 9 VOUT, 10 L2, pad to ground. Pin 1 at (11.0, 14.22) beside the dot.
- **Converter values**: 1 uH with 66 uF is TI's typical pair (table 9-2); no upper limit for the output capacitance (9.2.2.3.2), so C7 is allowed; 20 uF in (9.2.2.3.1). Lowest current limit 2.0 A, 80 %, 4.4 V in: 1.41 A out, above the 0.83 / 1.04 A of the budget. Coil saturation 4.1 A against 2.5 A average limit.
- **Output**: 0.6 to 5 % above 5 V in power save (7.5) = 5.03 to 5.25 V. Test window 4.95 to 5.25 V fits.
- **Start, short circuit**: soft start from 400 mA (8.3.2), current limit kept low below 1.2 V out (8.3.3). This is the overload protection of the USB device; no fuse needed for function.
- **Power paths**: host: U1 - JP1 - pin 40, as the "Important" note in Pico datasheet 4.5 asks. JP1 open: U1, C3-C5 and C7 are off VBUS. JP1 closed with a computer: known limit, in the README and on the board.
- **Pico, J1, J2**: pins 1, 2, 20, 21, 40 by position, all 40 names on the back against the pad nets by script: 0 wrong. J1 pin n = Pico pin 20 + n, J2 pin n = Pico pin 21 - n.
- **`checks.py`** run on the frozen board: all OK, all seven drops equal the README table.
- **README numbers** read again: 4.1 W / 0.83 A, 5.2 W / 1.04 A, 0.96 A input, 0.6 W and about 30 C at 1 A, 10 uF and 120 uF (USB 2.0), 44 stencil openings, jumper C5305 3 A, second sources C456012 (3 A) and C167955 (1.5 uH).

## Could not be checked
- Real size of the effect in S1, and ripple on 5V: needs the board and an oscilloscope.
- Effective capacitance of C1 to C5 at 5 V: no bias curves read.
- Temperature of U1 on this board (already in the README).
- Fit of the second sources on the pads: not repeated, see round 2 reports.
- No firmware and no `FIRMWARE.md`: nothing to compare with the pin map.
