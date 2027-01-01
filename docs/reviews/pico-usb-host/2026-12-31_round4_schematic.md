# Pico USB host carrier rev B, review round 4: schematic / docs (2026-12-31)

## Verdict
Nothing stops the order. 0 MUST-FIX, 0 SHOULD-FIX, 1 NOTE. All round 3 changes are in the files and correct. The NOTE is about a check script, not about the board.

## MUST-FIX
None.

## SHOULD-FIX
None.

## NOTE
### N1. The new "pin 7" check does not see a track, the fault it was written for. VERIFIED
- Where: `hw/tools/checks.py`, `rules()`, lines with `z.Collide(...)`, text "pin 7 (control ground) 0.2 mm or more from the ground of C3".
- It looks only at the filled area "GND top". The fault of round 3 was a track. The no-fill area "pin 7" allows tracks (`SetDoNotAllowTracks(False)`), so a track there changes nothing the check reads.
- Test: round 4 board loaded in memory, the 0.28 mm track of round 3 added again (U1.7 - (9.5, 18.5) - (9.0, 19.0) - C3.2), areas refilled: the check says OK, `rules()` returns 0 failures.
- README round 3 row 2 is true as written (run again: the round 3 board fails on this check, the round 2 board on both), but the round 3 board fails because its ground area reached pin 7, not because of the track.
- Consequence: none for this board, where the track is gone. A later change could bring it back unnoticed.
- Fix: also fail when a GND track on F.Cu touches pin 7 and its other end is not in the centre pad. Not needed before ordering.

## Round 3 changes verified
| Change | Result |
|---|---|
| Track U1.7 to C3.2 removed | not in the board. Pin 7 at (9.50, 17.475) has one track, 0.28 mm, to the centre pad at (9.50, 15.85). Nearest top ground area below the pin starts at about y = 18.35, pin ends at 18.05. Agrees with SLVSA92C 11.1 (control ground separate from power ground, joined near a ground pin) |
| Three vias stay | (8.75, 18.7 / 19.6 / 20.5), between the pads of C3 and C5. DRC: nothing unconnected |
| D1 SMAJ6.0CA, C19077526 | same value, MPN and LCSC number in `design.py`, schematic, netlist, board, `parts.csv`, README. Hongjiacheng datasheet page 2: 6.0 V stand-off, 6.67 to 7.37 V breakdown, 10.3 V at 38.8 A, 800 uA at 6 V, "Cathode Band: unidirectional only". JLC API: 161033 in stock, $0.0408 |
| D1 bidirectional, effect on U1 | Positive clamp as before, below 12 V (7.3) and 17 V (7.1). It no longer clamps negative voltage at about 1 V. No consequence: a USB-C plug cannot reverse VBUS, and an 8 kV / 150 pF discharge moves the 20 uF at VIN by about 0.06 V (own calculation) |
| Symbol D_TVS | pins 1 = VIN, 2 = GND, same pads as before, ERC 0 |
| README | assembly steps 1, 2, 5, parts table, Phase 4 and round 3 table agree with the files. The old type is left only in the round 2 history |

## Checked and found fine
- **Netlist**: exported again from the frozen schematic: 17 parts, 41 nets, equal to `design.py`, to `hw/out/pico-usb-host.net` and to the pad nets of the board. ERC run again: 0. DRC with parity run again: 0 / 0 / 0.
- **Outputs**: gerbers and drill files exported again equal `hw/out/fab/gerber` apart from dates; the zip holds the same files. Text of the schematic PDF equals a fresh export.
- **J3** against the HRO drawing: B12 B9 A5 B5 A9 A12 from the left with the opening down; on the board turned by 180 degrees: GND 17.75 / 12.25, VBUS 16.52 / 13.48, CC1 15.5 to R1, CC2 14.5 to R2. Separate 5.1 k on each CC.
- **U1** against SLVSA92C section 6, all pins: 1 L1, 2 VIN, 3 EN to VIN, 4 PS/SYNC to GND (power save on), 5 PG to GND (open drain), 6 VAUX 100 nF (limit 0.22 uF), 7 GND, 8 FB to VOUT, 9 VOUT, 10 L2, pad to ground. Pin 1 at (11.0, 14.22), beside the dot, on the side of L1.
- **Converter values**: 1 uH with 66 uF is the typical pair of table 9-2; no upper limit for output capacitance (9.2.2.3.2), so C7 is allowed; 20 uF in (9.2.2.3.1). Lowest current limit 2.0 A, 80 %, 4.4 V in, 5.25 V out: 1.34 A, above the 0.83 / 1.04 A of the budget. Coil peak at the highest limit about 2.6 A, saturation 4.1 A.
- **Output voltage**: 0.6 to 5 % above 5 V in power save (7.5) = 5.03 to 5.25 V; test window 4.95 to 5.25 V fits.
- **Start and short circuit**: 400 mA soft start (8.3.2), limit kept low below 1.2 V (8.3.3).
- **Power paths**: U1 - JP1 - pin 40, as the "Important" note in the Pico datasheet asks for host mode. JP1 open: U1, C3 to C5 and C7 are off VBUS.
- **Pico, J1, J2**: pins 1, 2, 20, 21, 40 by position; 40 names on the back against the pad nets by script: 0 wrong.
- **`checks.py`** on the frozen board: all OK, all seven drops equal the README table.
- **README numbers** read at the source: 95.6 mA, 300 mA, 14.3 mA (Pico 2 table 2: 14260 uA), 271 mA, 10 uF and 120 uF (USB 2.0), 1.3 A, 48.7 C/W, 44 openings (counted from the pads). JLC stock and price of all nine LCSC parts equal the table.

## Could not be checked
- Ripple and noise on 5V with the new ground return: needs the board.
- Effective capacitance of C1 to C5 at 5 V: no bias curves read.
- LCSC shop stock and minimum quantities in the README: taken from the round 3 report, not read again.
- No firmware and no `FIRMWARE.md`: nothing to compare with the pin map.
