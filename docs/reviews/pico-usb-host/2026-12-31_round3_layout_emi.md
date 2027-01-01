# pico-usb-host rev B, review round 3: layout / EMI (2026-12-31)

**Verdict: nothing that must stop the order. 0 MUST-FIX, 0 SHOULD-FIX, 2 NOTE.** Neither NOTE needs a copper change.

Coordinates: board frame, mm. Measured with pcbnew on the frozen `.kicad_pcb` (filled zones, real pad shapes). DRC, `checks.py` and the gerber export were repeated from the frozen files.

## NOTE

### N1. The new check for the ground of C3 would not have caught the round 2 fault. VERIFIED
- Where: `hw/tools/checks.py`, `rules()`: "C3 ground to a via" and "C3 ground to pin 7". README round 2, row 2: "check added".
- The via check takes the nearest ground via on any side of C3.2. That is the old one at (6.4, 19.2), 0.55 mm, on the side away from U1. The new ones at x = 8.75 are 0.65 mm away and do not decide the result.
- The pin 7 check measures the distance between two pads, not whether copper joins them.
- Tests: the round 3 `rules()` on the round 2 board gives 0.64 mm OK and 1.26 mm OK. On the round 3 board with the three tracks and three vias removed in memory it gives 0.55 mm OK, 1.34 mm OK, 0 fails.
- Consequence: the board is right today. If a later edit loses the track or the vias, the build still says OK. DRC is silent too, same net.
- Fix: count only ground vias between the two pads of C3 (x from 8.1 to 9.9, y from 18.5 to 20.6), at least 3. Also require a GND track on F.Cu that ends in pin 7 and a connected one that ends in C3.2.

### N2. Output-capacitor current now also runs through pin 7, the control ground. Geometry VERIFIED, effect SUSPECTED
- Where: track (9.5, 17.475) - (9.5, 18.5) - (9.0, 19.0) - C3.2, 0.28 wide. It passes through the pad of pin 7 to the centre pad.
- SLVSA92C section 6: pin 7 is "Control and logic ground". Section 11.1 asks for separate power-ground and control-ground traces, to avoid ground shift. In TI's figure 11-1 the output capacitors return through vias at the capacitors.
- Part of the current takes the three vias at x = 8.75 and the bottom (2.4 mm to the nearest centre via). The split was not measured. The shared piece, pin 7 to centre pad, is under 1 mm long, so a small ground shift at most; no malfunction expected.
- README phase 4 gives the short return as the reason, but does not say that it departs from 11.1.
- Fix: keep the copper and add one line to "Accepted without change": short output loop preferred over a separate control ground. If the first board shows an unstable 5 V, this track is the first thing to cut; the vias remain.

## Round 2 fixes, verified
| Round 2 finding | Now |
|---|---|
| S1 ground of C3, C5 | Closed. Top path C3.2 to centre pad 2.89 mm (was 6.6), C5.2 4.74 mm (was 8.1). No 0.042 mm gap: continuous copper at pin 7, narrowest 0.28 mm track. Three vias in the board and drill file |
| S2 mask strips | Closed. Smallest 0.12 mm (pin to pin); 0.15 centre pad to pins and finger to finger. Mask gerber agrees with the board |
| N1 solder in the centre vias | Fixed step in Assembly 4 |
| N2 room for the iron | Accepted in the README, left fingers named |
| N3 D1 direction | Text now "bar to the left, towards R1": agrees with pad 1 at (18.6, 10.2) and the silkscreen |
| N4 temperature | Now "at least 30 C" |
| Silkscreen near mask openings (T) | No silkscreen-to-mask finding at a 0.14 mm limit |

Moved parts C3, C5, JP1: no courtyard overlap, no new clearance problem.

## Checked and found fine
- DRC repeated: 0 / 0 / 0. Smallest spacing between nets 0.200 mm (pad 11 to pins 1, 2, 3, 6, 8 among others), as in the README.
- Gerbers and drill files exported again from the board: same content for all copper, mask, paste, silkscreen, edge and drill files. The zip holds the same files.
- U1: pin order and orientation against 4210391-5/Q (bottom view); pin 1 at (11.0, 14.225), dot beside it. J3: pad order, widths, pitch, pegs and edge distance against the HRO drawing; opening at y = 0.
- Input loop: C1.1 to pin 2 0.42 mm, C1.2 to pin 4 0.45 mm, 1.8 mm on top from C1.2 to the centre pad. Output: C3.1 to pin 9 0.45 mm.
- SW1, SW2: 8.7 mm2 each, short, not near VAUX. The output sense (pin 8) joins 5V at the pin. Ground under the coil on both layers, five vias between its pads.
- C6: 2.41 mm to pin 6, ground 3.8 mm on top to the centre pad; enough for 0.1 uF.
- D1 1.97 mm from J3.B9, three ground vias at its pad.
- Bottom: one ground piece, 1801 mm2, no track. Top ground: 14 pieces, all connected (0 unconnected).
- 58 vias, all covered by mask on both sides. Smallest wall between holes 0.48 mm. Via hole to a reflowed pad 0.345 mm or more, outside U1's centre pad.
- Thermal spokes at hand-soldered ground pads, solid at reflowed pads. Voltage drops: all seven as in the README.
- Screw areas free of copper. C7, C4, L1, JP1 and the plug have room. Pico and both second rows turned correctly.
- No USB data, crystal or radio on the carrier: no pair to check.

## Not possible to check
- Ripple, ringing, emissions, temperature: need the board.
- The real share of output current through pin 7 (N2).
- Whether the board house keeps the 0.12 mm mask strips.
