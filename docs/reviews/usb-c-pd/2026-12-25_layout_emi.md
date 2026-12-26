# Layout / EMI review, round 2: usb-c-pd @ bb4fe6b (2026-12-25)

**Verdict: nothing stops the order.** No MUST-FIX. One SHOULD-FIX (0.30 mm gaps between 15 V and the 3.3 V rail at hand-soldered pads);
the fix is one line in `gen_pcb.py` and was tried on a scratch copy.

Coordinates: board frame of the README (KiCad minus 100, 60), mm. JLCPCB assembly, LCSC BOM, CPL and Basic/Extended do not apply
(bare board, hand-soldered: `export.sh`, README Phase 5); checks were made against the makers' data for the modules instead.
The board has no radio, crystal, analogue or data nets. The USB pair stays on U1.

## MUST-FIX
None.

## SHOULD-FIX

### S1. VIN (15 V) and 3V3 only 0.30 mm apart at hand-soldered pads, on the solder side. VERIFIED
Measured on the real pad shapes and filled copper, bottom layer:

| Pad | Net | Neighbour | Gap | Share of the pad outline that has the neighbour at this distance |
|---|---|---|---|---|
| D1.1 (22.5, 17.0) | VIN | 3V3 area | 0.300 | 88 % |
| U3.3, square (19.15, 26.8) | 3V3 | VIN neck | 0.300 | 24 % |
| D1.2 (22.5, 14.46), R1.1 (22.5, 10.0) | PD_A, about 9.4 V | 3V3 area | 0.301 | 71 %, 75 % |
| R1.2 (22.5, 7.46) | LED_A | 3V3 area | 0.301 | 92 % |
| J1.1 JST (26.5, 14.43) | 5V | 3V3 area | 0.325 | 16 % |

- The gap is legal (JLCPCB minimum 0.10) and the neighbour is covered by solder mask. It takes scratched or misplaced mask plus excess solder to bridge.
- Consequence of a bridge at D1.1 or U3.3: up to 15 V on the 3.3 V rail. U3's own output capacitor is rated 6.3 V (Waveshare schematic, C5
  100uF/6.3V), so U3 is damaged at the first power-up. Assembly step 9 (measure J1 before connecting) protects only the load.
- Cause: all areas use one clearance, `z.SetLocalClearance(mm(0.3))`.
- **Fix** in `gen_pcb.py`, pad loop, before the U1 GND line:
  ```
  if (c["ref"], p.GetNumber()) in (("D1", "1"), ("D1", "2"), ("R1", "1"), ("R1", "2"), ("U3", "3"), ("J1", "1")): p.SetLocalClearance(mm(0.6))
  ```
  Tried on a scratch copy: all six gaps become 0.60; DRC 0 / 0 / parity 0; `checks.py` OK (VIN 16.0 mV, 3V3 11.8 mV, highest load 1.64 A/mm).
  The README tables for copper drop then need the new values.
- Without a new layout: add to assembly step 9 "before power: no short between V+ and each J1 pin".

## NOTE

### N1. `checks.py` feeds the U1 ground current into the wrong hole. VERIFIED, no change of result
- `hs[:1]` for U1 is commented "header pin only, without the optional wire". pcbnew sorts the pads: the first U1.4 is the terminal hole
  (12.36, 18.92), not the header pin (13.20, 20.95). U1.3 is right by luck of the order.
- Own solver with the header pin: ground from the inputs 2.6 mV (README 3 mV). Result unchanged.
- **Fix:** for U1 choose the hole with the larger y.

### N2. README, copper table: "Ground, everything at once, 4 mV" is an average, not the worst path. VERIFIED
- `solve()` returns mean(sources) minus mean(sinks). In the combined case these include pads that lie between the others, so it comes out lower
  than the 8 mV of the partial case above it.
- Worst pad to pad in the same case: 9.1 mV (terminal), 9.7 mV (JST), J1.2 to U1.4. Harmless.
- "99.9 % of the copper is below 1.3 A/mm" is right; the highest single spot is 3.0 A/mm at the bottom ground corner (30.1, 21.6) beside J1.1 / LED1.
  A corner point, no heating problem.
- **Fix:** return max(vs) - min(vd), update the row.

### N3. README step 5 warns about the wrong pads for the iron. VERIFIED by own heat model (approximate)
- After the round-1 change U1 GND is no longer the hardest joint. Thermal resistance pad to air, heated from the bottom: U2 GND output pins 57 to 68 K/W,
  U3 GND output pins 61 to 69, LED1 "-" 70, U1 GND 74 to 83, J1 GND 77 to 92, U2.3 (5V) 105 to 113.
- The 1.0 mm spokes over a 0.35 mm gap on both layers give little relief. About 3.5 W holds the worst pad 200 K above ambient, so an ordinary
  temperature-controlled iron copes.
- **Fix:** step 5 / 6: "GND pins of U1, U2 and U3 need a wide tip". Layout can stay.

## Round-1 fixes in this area
| Fix | Result |
|---|---|
| Second label column for the JST | OK. Back labels at x = 24.4 match pads y 14.43 / 11.93 / 9.43 / 6.93 = 5V, G, G, 3V3; terminal column x = 32.4 matches 18.30 / 13.22 / 8.14 / 3.06 |
| U1 ground solid on the bottom only | OK. No top copper at either U1.4 pad; bottom joined over 6.2 and 6.5 mm of outline. Ground neck to U2 4.2 mm wide at y = 19 |
| + and - for U2 / U3 on the back, "K", "-" | OK, all beside the right pads. D1.1 = cathode = VIN, LED1.1 = cathode = GND |
| Triangle outside the board removed, lines 0.15 mm | OK. No silkscreen beyond the edge (nearest 0.22 mm); smallest silkscreen aperture 0.15 mm |
| JST and combined case in `checks.py` | Present, see N1 and N2 |
| 1:1 print sheet | OK, board measures 34 x 58.5 mm on the page |

## Checked and fine
- **DRC** repeated with refilled areas and parity: 0 / 0 / 0. All seven Gerber layers exported again: identical to `out/fab/gerber` apart from the date lines.
- **Current paths**, own solver, 0.1 mm grid, 1 oz, about 75 C: VIN 2.25 A 15 to 17 mV; 5V 3 A 13 to 14 mV; 3V3 3 A 9 to 10 mV; ground, J1 to outputs, 6 A 6 to 8 mV.
  Agrees with the README. Narrowest VIN place 1.90 mm at y = 26.8. Highest via current 0.83 A, at (1.5, 18.0).
- **Ground**: every ground piece on both layers is connected; no floating islands. 30 ground vias.
- **Switching loops** are on the modules (input and output capacitors, inductor, feedback). No switch node or feedback net on this board.
- **Return paths**: 85 % of the VIN area has top ground above it, 3 % the 5V area. The 5V area cuts the top ground at y = 22.2 to 25.3; there the U1 return
  runs beside VIN on the bottom layer. No signal net crosses the cut that would care.
- **Input ripple**: U2, U3 and U1 capacitors plus 6 to 20 nH of own copper resonate at about 0.4 to 0.7 MHz. Worst case of the sweep about 0.2 ohm, roughly
  0.35 V peak at 3 A. No danger to U1 or the modules (36 V). SUSPECTED values: inductance and capacitor derating are estimates.
- **U1 geometry** against Adafruit's board file: outline, both holes, header and terminal holes, pin order and orientation right. USB-C shell 1.14 mm beyond our edge.
  Mounting holes of U1 are not connected to a net, so the screws make no ground path.
- **U2 / U3 geometry** against the dimension drawing: rows 27.8, pitch 2.54 / 3.50, 1.6 and 3.6 from the edges, "+" on the left with the outputs towards J1. Right.
- **Screws**: nearest copper 2.89 mm from the centre on both layers; only ground nearby.
- **Bodies**: terminal to LED1 0.25, terminal to R1 0.11 between courtyards, U1 to D1 / R1 0.33 / 0.08 between courtyards. Terminal openings face the board edge.
- **Clearances**: smallest between nets 0.30; pad to pad of different nets 0.71 (J1.1 JST to J1.2 terminal); copper to edge 0.50; hole to hole 0.60.
- **Silkscreen**: clipped off pads in the Gerbers. Only "U1", the end of "SET JUMPERS:" and the two large "5V" / "3.3V" touch a via; still readable. Vias are covered with mask.
- **Heat**: both modules stand over continuous top ground with the bottom ground stitched by 21 vias. Copper loss of the board about 0.16 W at full load.

## Could not be checked
- Fit of a real Waveshare module, module temperature at 3 A (already in the README's list).
- Waveshare wiki page (server error 524) and MP9447 datasheet (download returned a web page). The local drawing and schematic were used; switching frequency not confirmed.
- Emissions: no measurement possible; the module's own layout is not published in detail.
