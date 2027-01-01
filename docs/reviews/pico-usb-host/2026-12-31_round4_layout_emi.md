# pico-usb-host rev B, review round 4: layout / EMI (2026-12-31)

**Verdict: nothing that must stop the order. 0 MUST-FIX, 0 SHOULD-FIX, 1 NOTE.** The NOTE concerns a check script, not the copper.

Coordinates: board frame, mm. Measured with pcbnew on the frozen `.kicad_pcb` (filled zones, real pad shapes). DRC, `checks.py`, gerbers and drill files were repeated from the frozen files.

## NOTE

### N1. The new pin 7 check does not see a track, only the filled area. VERIFIED
- Where: `hw/tools/checks.py`, `rules()`, "pin 7 (control ground) 0.2 mm or more from the ground of C3"; `hw/tools/gen_pcb.py`, rule area "pin 7", `SetDoNotAllowTracks(False)`.
- The check tests only the filled polygon of "GND top". Tracks are not in that polygon.
- Test: the removed round 3 track, pin 7 (9.5, 17.475) - (9.5, 18.5) - (9.0, 19.0) - C3.2, put back in memory with the no-fill area present, zones refilled. Result: check OK, 0 fails, DRC 0.
- The round 3 board fails the check only because it has no no-fill area, so the ground fill reaches pin 7. The README sentence "Tried on the boards of rounds 2 and 3: both fail" is true, but the track alone would pass.
- Consequence: none for this board. A later edit that brings the track back would pass every gate.
- Fix: `z.SetDoNotAllowTracks(True)` for the area "pin 7". Tested: DRC then reports "Items not allowed" with the track, and stays at 0 violations on the present board. No change to the copper.

## Round 3 changes, verified
| Change | Result |
|---|---|
| Track U1.7 to C3.2 removed | Gone; the three segments are the only tracks that differ from round 3 |
| No-fill area "pin 7" | Works. Ground fill is more than 0.25 from the outer end of pin 7. Pin 7 joins the centre pad by its own 0.28 track, as SLVSA92C 11.1 asks. With the area removed and zones refilled, the check fails, as it should |
| Return of C3, C5 | Three vias at x = 8.75, y = 18.7 / 19.6 / 20.5, then the uncut bottom, 2.44 from the first via to the nearest centre-pad via. Top-only path is 6.5 (C3) and 8.1 (C5), so the vias are what matters. TI's figure 11-1 also returns the output capacitors through vias |
| Via check | Counts only vias between the pads of C3 and C5. Round 2 board: 0, FAIL. This board: 3, OK |
| D1 SMAJ6.0CA | Same footprint, position and nets (1 = VIN, 2 = GND). 1.97 from J3.B9, three ground vias at its ground pad |
| Anything else | Footprints, pads, vias, silkscreen and the other areas are identical to round 3 |

## Checked and found fine
- DRC repeated: 0 / 0 / 0. Smallest spacing between nets 0.200.
- Gerbers and drill files exported again: same content as `out/fab`; the zip holds the same files.
- J3 against the HRO drawing: pad order, pitch, widths and pegs; opening at y = 0. U1 against 4210391-5/Q (bottom view): pin 1 at (11.0, 14.225), pin 10 at (11.0, 17.475), dot beside pin 1.
- Input loop: C1.1 to pin 2 0.42, C1.2 to pin 4 0.45, C1.2 to the centre pad 1.8 on top. Output: C3.1 to pin 9 0.45.
- SW1, SW2: 8.7 mm2 each, coil pads 1.76 from the pins, ground and five vias under the coil. VAUX and the sense pin 8 are not beside them.
- C6: 2.41 to pin 6.
- Bottom: one ground piece, 1801 mm2, no track. Every top ground piece is connected.
- 58 vias, all covered by mask. Smallest wall between holes 0.48. Via hole to a reflowed pad 0.345 or more, outside the centre pad of U1.
- Mask strips 0.12 or more. All seven voltage drops as in the README.
- No copper within 2.3 of the four screws. No courtyard overlap. The holes under the Pico match its own.
- Thermal spokes at hand-soldered ground pads, solid at reflowed pads.
- Silkscreen: no text on pads or mask openings. The two outline marks of J3 end 0.125 from the board edge; cosmetic.
- No USB data, crystal or radio on the carrier: no pair or antenna to check.

## Could not be checked
- Ripple, ringing, emissions, temperature: need the board.
- Whether the board house keeps the 0.12 mask strips.
