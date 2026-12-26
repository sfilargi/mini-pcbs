# Traces / stackup review, round 2: usb-c-pd, commit bb4fe6b

## Verdict
**Nothing stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 3 NOTE. Copper, vias and all fab limits have ample margin on the cheapest 2-layer, 1.6 mm, 1 oz option.

**Prompt defaults that do not apply** (repo README R2, R7; board README Phase 5): Economic PCBA, LCSC BOM, CPL. Bare board, soldered by hand. No impedance-controlled net: U1 D+ / D- have no hole here, SDA / SCL are unconnected pads, no radio, no fuse on the board (decision D3).

## Recommended order settings
| Option | Setting | Basis |
|---|---|---|
| Layers / material | 2, FR-4 standard | JLCPCB blog lists TG135-140 as default (search result, order form not opened); Er 4.5 for 2 layers [1], not used by any net |
| Thickness | 1.6 mm (+/-10 %) | [1]; JST XH specifies 1.6 mm boards |
| Copper | 1 oz | [1]; worst drop 17 mV, 2 oz not needed |
| Finish | lead-free HASL | [1]; allowed at 1.6 mm |
| Mask | green; any colour works | bridge 0.10 mm, 0.13 for black / white [1]; smallest pad gap on the board 0.46 mm |
| Vias | tented (as in the Gerbers) | 0.4 / 0.8 mm: no surcharge size (surcharge starts at 0.25 mm holes under 0.45 mm diameter) [1] |
| Outline | routed, regular, +/-0.2 mm | [1] |
| Impedance control, assembly, stencil | none | no such nets / parts |

[1] https://jlcpcb.com/capabilities/pcb-capabilities, page source read 2026-12-25. https://jlcpcb.com/impedance has only 4 and 6 layer stackups.

## Findings
### MUST-FIX
None.
### SHOULD-FIX
None.
### NOTE
**N1. JST holes can come out slightly below JST's figure. VERIFIED (numbers), consequence SUSPECTED.**
- J1 JST pads, x 26.5, y 14.43 / 11.93 / 9.43 / 6.93: drill 0.95. JLCPCB hole tolerance +0.13 / -0.08 [1]: finished 0.87 to 1.08.
- JST XH drawing, 3 circuits or more: 0.9 +0.1 / 0, "should be larger" for hard board material.
- Consequence: at the low end of the tolerance the header may go in tightly. 0.95 is mid-range of JST's figure; most boards will be fine.
- Fix (optional): in `hw/tools/prep_lib.py` set the drill of the four JST pads to 1.0. Finished 0.92 to 1.13, ring 0.35 mm (limit 0.18, recommended 0.25).

**N2. `checks.py` takes the wrong U1 ground hole, and the README table does not quite match its output. VERIFIED.**
- `solve()`: `if k[0] == "U1": hs = hs[:1]`, commented "header pin only". Pad order gives the header for V+ (8.12, 20.955), but for GND the terminal hole (12.36, 18.923) instead of the header pin (13.20, 20.955).
- Effect is negligible: GND-IN 2.7 -> 2.6 mV with the right hole, GND-ALL unchanged.
- README Phase 4 says "worse of the two J1 options": 5V is 14.9 mV (JST), table says 14. Density: 3V3 1.24, ground 1.21 / 1.24, table says 1.3.
- "99.9 % of the copper is below" hides the corner peaks: 2.3 to 2.7 A/mm at full load (table below). Harmless, they are points beside wide copper.
- Fix: select the U1 hole by position (largest y); update the table (5V 15 mV; 1.2 for 3V3 and ground).

**N3. Two DRC rules are looser than, or equal to, the fab limit, although `mkpro.py` says "Ours are wider". VERIFIED.**
- `min_via_annular_width` 0.15; JLCPCB 2-layer 1 oz PTH ring: 0.18 absolute, 0.25 recommended. `min_hole_to_hole` 0.45, text 1.0 / 0.15: equal to the limits.
- This board is not affected: smallest pad ring 0.35, via ring 0.20, hole to hole 0.60. A later edit or a sister board copied from it could pass DRC below the limit.
- README compares the via ring 0.20 with 0.18. That is the PTH ring limit; for vias JLCPCB asks only for diameter = hole + 0.1 mm (0.15 preferred). Ours is hole + 0.4.
- Fix: `min_via_annular_width` 0.18 or more (0.20 passes this board); correct the comment.

## Checked and fine
### Current and voltage drop
Own solver, separate from `checks.py`: 0.1 mm grid, real pad shapes, drilled holes, barrels included, 35 um, about 75 C, U1 fed by the header pins only.

| Path | Load | Drop | Peak density (point) | Narrowest copper |
|---|---|---|---|---|
| VIN | 2.25 A | 16.6 mV | 2.2 A/mm at (9.9, 17.6) | 1.90 mm at y = 26.7 |
| VIN, overload | 5 A | 37 mV | 5.0 A/mm, same place | same |
| 5V, terminal / JST | 3 A | 13.9 / 14.9 mV | 2.7 A/mm at (24.4, 22.2) | 3.10 mm at x = 8.5 |
| 3V3, terminal / JST | 3 A | 11.1 / 10.0 mV | 2.3 A/mm at (25.2, 8.2) | 3.38 mm at y = 10.0 (around R1 / D1) |
| Ground, inputs to U1 | 2.25 A | 3.3 mV | 1.0 A/mm | - |
| Ground, all at once | 6 A + 2.25 A | 3.8 / 4.1 mV mean, 11.6 worst pair | 2.7 A/mm at the LED1 spoke (30.2, 21.7) | spokes 1.0 mm |

- Temperature rise of the narrowest section, as an endless trace (IPC-2221 external formula): VIN 3 K at 2.25 A, 6 K at 3 A, 19 K at 5 A; 5V 3 K; 3V3 2 K. The IPC-2152 charts were not available; the margin does not depend on the choice of method.
- Vias carry little: at most 0.53 A in one 0.4 mm GND via (1.5, 18.0). VIN vias carry only the LED current. The high currents change layers in soldered 1.0 to 1.3 mm pad holes.
- Thermal spokes, 1.0 mm: every U2 / U3 and J1 ground pad has 5 to 8 over both layers; LED1 has 5.
- Areas VIN, 5V, 3V3: one piece each. All ground pieces reach a pad; the four small ones (1.2 to 2 mm2 between pads on top, two similar on the bottom) are tied by spokes.
- LED tracks 0.5 mm for 18 mA at most.

### Measured minima against JLCPCB [1]
| Item | Board | Limit |
|---|---|---|
| Track width | 0.50 | 0.10 |
| Copper spacing | 0.30 | 0.10 |
| Via drill / diameter | 0.40 / 0.80 | 0.15 / 0.25 |
| Pad ring | 0.35 (U1); JST 0.375 | 0.18, recommended 0.25 |
| Via hole to copper | 0.50 | 0.20 |
| Pad hole to copper | 0.65 | 0.28, recommended 0.35 |
| NPTH to copper | 1.54 | 0.20 |
| Via hole to hole | 0.60 | 0.20 |
| Pad hole to hole | 1.16 | 0.45 |
| Copper to edge | 0.50 | 0.20 routed |
| Hole to edge | 1.10 | no limit listed |
| Gap between pads (mask) | 0.46, same net; 0.71 different nets | 0.10 / 0.13 |
| Silk text / line | 1.0 / 0.15 | 1.0 / 0.15 |

No slots. J1's two outlines cross the pads of the other pattern and are cut away there by the export; no label is lost.

### Files
- DRC with refilled areas and schematic parity, on a scratch copy: 0 / 0 / 0.
- Gerber and drill files exported again from the committed board: identical apart from dates. ZIP content identical to `gerber/`.
- README Phase 5 minima (0.30, 0.50, 0.65, 0.50, 0.20, 1.0 / 0.15): match the board.

### Round 1 fixes in this area
| Fix | Result |
|---|---|
| U1 ground solid on the bottom only | OK: no copper on top at both GND holes, full contact on the bottom, 3.3 mV at 2.25 A through the header pin |
| Legend lines 0.15 mm | OK, smallest line and text stroke 0.15 |
| `checks.py`: JST and combined case | OK, both run and agree with my solver within 1.5 mV; see N2 |
| Triangle outside the board | gone |

## Could not be checked
- JLCPCB's order form (exact Tg wording, order-number marking): not opened.
- Real copper and plating thickness: JLCPCB states 18 um average plating; I used 20 um, no effect on the result.
- Pin size of the terminal actually bought against the 1.3 mm hole (finished 1.22 to 1.43).
- Heat from U2 / U3 into the board: needs hardware, already listed in the README.
