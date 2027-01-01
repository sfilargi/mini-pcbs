# pico-usb-host rev B, review round 2: layout / EMI (2026-12-31)

**Verdict: nothing that must stop the order. 0 MUST-FIX, 2 SHOULD-FIX, 4 NOTE.** Both SHOULD-FIX are a few lines in the generator. They were tried together in a scratch copy: DRC 0 / 0 / 0.

Coordinates: board frame, mm. Measured with pcbnew on the frozen `.kicad_pcb` (filled zones, pad shapes) and read in the gerbers.

## SHOULD-FIX

### S1. Ground of the output capacitors does not reach U1 on the top; a 0.042 mm gap sits at pin 7. VERIFIED (geometry), SUSPECTED (size of the effect)
- Where: U1 pin 7 (9.5, 17.475), pad ends at y = 18.05. The top ground that holds C3.2 and C5.2 ends at (9.500, 18.092), also in the gerber (`F_Cu.gbr` line 5206, `X109500334Y-78092085`). Gap 0.042 mm, no contact: between the clearances of pin 6 and of the 5V area about 0.22 mm is left, the zone needs 0.25.
- Consequence 1: the top path from C3.2 to the centre pad runs around VAUX and between the pads of C6: 6.6 mm (C5.2: 8.1 mm). Otherwise the return goes through the vias at (6.4, 19.2) and (6.4, 20.2), on the side away from U1, 1.5 mm down and 4.1 mm along the bottom. C1 on the input side has 1.8 mm on the top. So the pulsed output loop is the worst of the two. SLVSA92C 9.2.2.3.2 wants a ceramic "as close as possible to the VOUT and PGND pins". Expect more ripple and ringing on 5V and SW2, not a failure. TI's own example (figure 11-1) also returns COUT through vias, but these sit directly at the capacitor.
- Consequence 2: the gap is below the board house's 0.10 mm and below the "smallest spacing 0.20" of the README. DRC is silent because it is the same net. Whether it is etched open or closed is chance.
- Consequence 3: `checks.py` "C3 ground to pin 7  1.26 mm  OK" measures the distance of two pads that are not joined there.
- Fix (keeps pin 7, the control ground, free of the output pulses, as 11.1 asks):
  1. `gen_pcb.py`: `for y in (18.65, 19.4, 20.15): via(8.85, y, d=0.3, w=0.6)`. Under the body of C3, 0.36 mm from its ground pad. Bottom run to the centre vias 4.1 -> 2.4 mm.
  2. Small rule area on F.Cu, no fill, (9.2, 18.0) to (9.75, 18.3). Gap becomes 0.25 mm.
  3. `checks.py`: replace the C3 / pin 7 distance by "ground via within 0.7 mm of C3.2, on the U1 side".

### S2. Solder mask of U1: strips of 0.05 and 0.10 mm, README says 0.12 is the smallest. VERIFIED
- Where: pad 11 of U1, `solder_mask_margin 0.05` on fingers and centre (`modfp.py`). Gerber aperture of a finger is 0.90 x 0.35 at 0.40 pitch.
- Measured: between the fingers **0.05 mm** (6 strips); centre pad to all ten pins **0.10 mm**; pin to pin 0.12 mm. README limit for green: 0.10.
- Consequence: the 0.05 strips cannot be made and will be removed, or the order is queried (same net, no short). The 0.10 strips to SW1, VIN, VAUX, 5V, SW2 are exactly at the limit; where one is missing, solder can bridge from the centre pad to a pin, under the chip.
- Fix: margin 0 for the nine pads "11" in `modfp.py`. Measured after that: 0.15 mm at both places, smallest 0.12 pin to pin. Then the README value is right.

## NOTE

### N1. Vias in the centre pad can take more solder than the stencil gives. Volumes VERIFIED, effect SUSPECTED
Five 0.3 mm holes x 1.6 mm = 0.57 mm3. Paste: 4 x 0.90 x 0.65 x 0.12 = 0.28 mm3, about half of it metal = 0.14 mm3. The four corner vias lie inside the paste windows, as in TI's drawing, but TI also prints the eight fingers, left out here. Only the mask on the bottom limits the loss. Assembly step 4 (solder at the fingers) covers it. Fix: make adding solder at the fingers a fixed step, not only a check; keep "vias tented" in the order.

### N2. Room for the iron around U1 is about 1 mm. Distances VERIFIED, usability SUSPECTED
Body to body: U1 - L1 (2.0 mm high) 1.0 mm; U1 - C1 and U1 - C3 about 1.2 mm each. The right-hand fingers end 0.7 mm from the coil. Pins 2 to 5 are behind C1, pins 7 to 9 behind C3. Only the left side (x < 8.2) is open. README "every pin can be touched with an iron" and step 4 are true only for a fine tip held steeply. Moving the parts away would cost loop area, so keep the layout. Fix: step 4: solder at the left fingers (same pad), fine tip for the pins.

### N3. "D1 (bar towards J3)" is ambiguous. VERIFIED
D1.1 (VIN, bar) is at (18.6, 10.2), D1.2 at (22.6, 10.2). The bar faces left, to R1. J3 is above, not beside it. Turned round, D1 shorts VIN in forward direction. The silkscreen is right. Fix in step 2: "bar to the left, towards R1".

### N4. 30 C rise of U1 is optimistic. SUSPECTED
48.7 C/W is TI's table value (7.4); the datasheet does not state the board. This one has 2 layers, 30 x 77 mm, and five 0.3 mm vias under the pad. At 0.6 W even twice the value gives about 60 C rise, 85 C at 25 C room, limit 125 C junction. No layout change. Fix: write "at least 30 C".

## Checked and found fine
- U1: pin order counter-clockwise from above, pin 1 at (11.0, 14.225) towards L1 and J3, dot beside it; agrees with 4210391-5/Q (bottom view) and 4210390-5/K. Nets agree with the pin table (section 6).
- J3: pad centres, widths, 3.80 and 8.64 pitch and 2.60 to the edge agree with the HRO drawing; opening at y = 0. VBUS / GND are symmetric, so turning does not matter.
- Input loop: C1.1 to pin 2 0.42 mm, C1.2 to pin 4 0.45 mm, top copper without a break to the centre pad.
- C3.1 to pin 9 0.45 mm. FB (pin 8) joins VOUT at the pin, away from SW2.
- SW1, SW2: 8.7 mm2 each, 5.9 of it coil pad; unbroken ground under the coil on both layers, six vias between and beside its pads.
- C6 to pin 6: 2.41 mm, its ground 3.8 mm on the top to the centre pad. Acceptable for 0.1 uF.
- D1: 1.97 mm from J3.B9, on the way in, three ground vias at its pad.
- Bottom ground: one piece, 1801 mm2, no track. Top ground: 14 pieces, each tied to ground by pads or, at R1 / R2, by one via (only CC current).
- No USB data, crystal or radio on this board: no pair to check.
- Thermal spokes at THT ground pads, solid at reflowed pads. Voltage drops: `checks.py` repeated on the frozen board, all seven values as in the README.
- Screw areas free of copper; C7, JP1, C4, L1, C3 bodies do not touch; Pico turned correctly (pin 1 at (23.89, 75.63), pin 40 at (6.11, 75.63)).
- Silkscreen: no text on a mask opening (C6 reference touches by 0.002 mm2, clipped in the gerber).
- Via holes on the bottom are covered by mask in the gerber (no openings at U1).

## Not possible to check
- Ringing, ripple, emissions and temperature: need the board.
- Whether the board house keeps the mask strips or asks back.
- Round 1 fixes: those findings concerned the removed modules.
