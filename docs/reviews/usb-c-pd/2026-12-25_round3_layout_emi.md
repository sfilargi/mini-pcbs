# Layout / EMI review, round 3: usb-c-pd @ da250eb (2026-12-25)

**Verdict: nothing stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 1 NOTE. The round 2 changes in this area are in the board, correct, and cause no
harmful side effect.

Coordinates: board frame of the README (KiCad minus 100, 60), mm. Assembly checks for JLCPCB (LCSC BOM, CPL, Basic/Extended) do not apply: bare
board, hand-soldered (`export.sh`, README Phase 5). Checked against the makers' data instead. No radio, crystal, analogue or data nets on this
board; the USB pair stays on U1.

## MUST-FIX
None.

## SHOULD-FIX
None.

## NOTE

### N1. The 0.6 mm rule leaves out one pad: U1 V+ (15 V) is 0.40 mm from the 5V area. VERIFIED (geometry)
- Where: header pin U1.3 (8.12, 20.955), net VIN, **top** side. 5V area edge at y = 22.2. Gap 0.396 mm on the real pad shape;
  11 % of the pad outline is within 0.45 mm. Round 2 (S1) looked at VIN against 3V3 on the bottom and did not list this pad.
- It is the only hand-soldered VIN pad left with less than 0.6 mm to another rail. Next closest pair of different rails: VIN area to 3V3 area 0.53 mm, both under mask.
- Consequence of a bridge: 15 V on 5V. One output capacitor of U2 is rated 6.3 V (Waveshare schematic, C5 100uF/6.3V).
- Unlikely: the joint is made from the bottom, the 5V area is under mask, and the header strip covers the spot. For the same reason such a bridge
  could not be seen. README step 9 (meter, V+ to 5V) finds it before power.
- **Fix** in `gen_pcb.py`, `WIDE`: add `("U1", "3")`. Tried on a scratch copy: gap 0.601 to 5V and to ground on both layers, DRC 0 / 0 / parity 0,
  every `checks.py` figure rounds to the present README table. README Phase 4, list of the 0.6 mm pads: add "U1 V+".
- Without a new layout nothing else is needed; step 9 already covers it.

## Round 2 changes in this area
| Change | Result |
|---|---|
| 0.6 mm at D1, R1, U3 pin 3, J1 pin 1 | In place. All nine pads (both J1 patterns, all three U3.3) measure 0.601 or more to every foreign area, both layers |
| Side effect: narrower areas | VIN neck beside U3.3 now 1.60 mm at y = 26.7 (was 1.90). 3V3 beside D1.2: two strips, 1.50 + 1.02 = 2.52 mm at y = 14.4. By IPC-2221 (outer layer) about 4 K rise at 2.25 A and at 3 A, about 33 K at 8 A in 3V3. Harmless |
| Side effect: ground pieces, spokes | None lost. Every ground pad has 2 or more spokes on each layer, except the two U1.4 holes, solid on the bottom by design. All pieces connected |
| J1 drills 1.6 and 1.0 mm | In board and drill file. Ring 0.50 (terminal), 0.35 (JST). Hole edge to foreign copper still 0.65 or more; nearest J1 holes to each other 1.50 |
| LED1 "-" moved | Clear of the pad and of "5V^"; legible |
| `checks.py`: header pin, worst pair | Right pin (larger y) and max minus min are used. Own solver agrees, table below |
| Copper table in the README | All six rows match a fresh run |
| README step 5: wide tip for the ground pins of U1, U2, U3 | In place |
| End tab of DORABO DB128V beside LED1 | Drawing: tab 0.57 mm, on the LED1 end when the wires leave at the board edge. README is right |

Own solver (0.15 mm grid, real pad shapes, 1 oz, about 75 C) against the README:

| Path | Own, mV | README, mV |
|---|---|---|
| VIN 2.25 A | 17.2 | 17 |
| 5V 3 A, terminal / JST | 13.4 / 14.4 | 15 (worse of the two) |
| 3V3 3 A, terminal / JST | 11.8 / 10.8 | 12 |
| Ground, everything at once, terminal / JST | 10.8 / 11.0 | 11 |

Highest single spot 3.3 A/mm (ground, bottom, (30.2, 14.5), at a spoke of J1.2). Highest current in one ground via 0.90 A at (1.5, 18.0). Both harmless.

## Checked and fine
- **DRC** repeated with refilled areas and parity: 0 / 0 / 0.
- **Fab files**: zip equals the folder. All seven Gerber layers and both drill files exported again: identical apart from date lines. 72 plated + 2 unplated hits
  = 74 holes on the board. Running `gen_pcb.py` on a scratch copy gives the same copper (difference 0.05 mm2 or less per area).
- **README Phase 5 minimum values**: spacing 0.30, copper to via hole 0.50, to pad hole 0.65, copper to edge 0.50, via ring 0.20: all measured, all right.
- **Clearances**: pads of different nets 0.71 or more (J1.1 JST to J1.2 terminal). The remaining 0.30 mm gaps at pads are to ground or to unconnected
  pads, or between ground pads and a rail.
- **Switching loops, switch node, feedback**: all on the modules, none on this board.
- **Return paths**: 85 % of the VIN area has top ground above it. The 5V area cuts the top ground at y = 22.2 to 25.3; there the bottom ground carries
  the U1 return straight to U2. No signal crosses the cut that would care.
- **U1** against Adafruit's board file: outline 20.32 x 23.495, holes, header and terminal positions, pin order: right.
- **U2 / U3** against the dimension drawing: rows 27.8, pitches 2.54 and 3.50, 3.6 and 1.6 from the edges, "+" left with the outputs towards J1: right.
- **Terminal** DORABO DB128V: 5.0 mm behind the pins (limit in the README 5.6), 5.2 in front, so it stands 0.6 mm over the edge. Fits.
- **Screws**: nearest copper 2.89 mm from the centre, ground only; 3V3 at 3.45.
- **Vias** are covered with mask on both sides, also under U1 to U3.
- **Silkscreen**: no text on pads; J1 labels on the back match the nets in both columns; "K", "-", "+" at the right pads.

## Could not be checked
- Fit of a real Waveshare module, module and connector temperature at 3 A (already in the README's list).
- Emissions: no measurement, and the module's layout is not published in detail.
- Input ripple was not calculated again; the round 2 estimate stands (VIN copper changed only at the neck).
