# Traces / stackup review, round 3: usb-c-pd, commit da250eb

## Verdict
**Nothing stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 1 NOTE. The round 2 changes in this area are in place and correct. They made two areas narrower (VIN 1.90 to 1.60 mm, 3V3 3.40 to 2.52 mm); both still have ample margin.

**Prompt defaults that do not apply** (confirmed in the repo README R2 / R7 and board README Phase 5): Economic PCBA, LCSC BOM, CPL. Bare board, soldered by hand. No impedance-controlled net: no USB data pads on this board, SDA / SCL are unconnected pads, no radio.

## Recommended order settings
| Option | Setting | Basis |
|---|---|---|
| Layers / material | 2, standard FR-4 (Er 4.5, not used by any net) | [1]; default grade TG135-140 according to JLCPCB's blog, seen as a search result only |
| Thickness | 1.6 mm (+/-10 %) | [1], board file 1.6 |
| Copper | 1 oz | [1]; worst drop 18 mV, 2 oz not needed |
| Finish | lead-free HASL | [1] |
| Mask | green; any colour works | smallest pad gap 0.46 mm; limit 0.10, black / white 0.13 [1] |
| Vias | tented, as in the Gerbers; 0.4 / 0.8 mm | no surcharge size: surcharge applies to holes of 0.15 mm or less, and to 0.2 / 0.25 mm with a diameter under 0.45 [1] |
| Outline | routed, regular, +/-0.2 mm | [1] |
| Impedance control, assembly, stencil | none | no such nets / parts |

[1] https://jlcpcb.com/capabilities/pcb-capabilities, page source read 2026-12-25. https://jlcpcb.com/impedance: its page text lists controlled stackups from 4 layers up only.

## Findings
### MUST-FIX
None.
### SHOULD-FIX
None.
### NOTE
**N1. The 0.6 mm rule of round 2 (row 3) misses one pad of the same kind: U1 V+ beside the 5V area. Gap VERIFIED, bridge SUSPECTED.**
- Where: top, U1 pad 3 (VIN, header pin) at board (8.12, 20.955). Pad edge to the 5V area (upper edge y = 22.2): **0.397 mm**. All six pads in `WIDE` measure 0.60 mm or more to other areas.
- Consequence: a solder bridge there puts VIN (15 V) on the 5V rail. The place is under U1, so it cannot be seen after assembly.
- Why only a NOTE: the area is under solder mask, the pin is soldered from the back, and the short check in assembly step 9 (V+ to 5V) finds it before power.
- Fix: `gen_pcb.py`, add `("U1", "3")` to `WIDE`. Tried on a scratch copy: gap 0.601 mm, DRC 0 / 0 / parity 0, 5V drop 14.1 / 15.1 mV, VIN 17.0 mV, ground 2.7 mV, i.e. no side effect.

## Checked and fine
### Current and voltage drop
Own solver, separate from `checks.py`: 0.1 mm grid, real pad shapes, via barrels included, 35 um, about 75 C, U1 fed by the header pins only. "Peak" is a single point at an inside corner or spoke.

| Path | Load | Worst drop | `checks.py` / README | Peak density | Narrowest copper (round 2) |
|---|---|---|---|---|---|
| VIN | 2.25 A | 17.8 mV | 17.0 / 17 | 2.9 A/mm at (9.9, 17.6) | 1.60 mm at y 26.7, between U2 pad 4 and U3 pad 3 (1.90) |
| 5V, terminal / JST | 3 A | 14.2 / 15.2 mV | 14.0, 15.1 / 15 | 3.2 A/mm at (8.4, 25.2) | 3.10 mm at x 8.5 (3.10) |
| 3V3, terminal / JST | 3 A | 12.3 / 11.2 mV | 11.9, 10.9 / 12 | 3.2 A/mm at (25.2, 8.2) | 2.52 mm at y 14.4, in two legs 1.50 + 1.02 around D1 (3.40) |
| Ground, inputs to U1 | 2.25 A | 3.0 mV | 2.7 / 3 | 1.2 A/mm | - |
| Ground, all at once, terminal / JST | 6 + 2.25 A | 11.9 / 12.3 mV | 11.0, 11.3 / 11 | 3.9 A/mm at the LED1 spoke (30.2, 21.7) | 5.14 mm, both layers, at y 17.15 beside J1 pin 1 (5.74) |
| Ground, one GND wire only | 6 A in J1 pin 2 | 9.9 / 10.8 mV | - | 4.0 A/mm | same |

- README copper table: matches the output of `checks.py` on this commit, and my solver within 1.3 mV.
- Temperature rise of the narrowest section, taken as an endless trace (IPC-2221, outer layer; the IPC-2152 charts were not available):

| Net | Normal load | Overload |
|---|---|---|
| VIN, 1.60 mm | 4 K at 2.25 A, 8 K at 3 A | 25 K at 5 A |
| 5V, 3.10 mm | 3 K at 3 A | 24 K at 8 A |
| 3V3, 2.52 mm | 4 K at 3 A | 34 K at 8 A |

  So the board copper also survives the module's own limit (6 to 8 A); J1 is the weak point, as the README says.
- Vias: at most 0.52 A in one 0.4 mm GND via (1.5, 18.0). VIN vias and the 0.5 mm tracks carry only the LED current, 18 mA at most. High currents change layers in soldered pin holes.
- Thermal spokes, 1.0 mm: U2 / U3 / J1 ground pads have 5 to 8 over both layers, LED1 has 5. U1 ground pads: none on top, solid on the bottom, as intended.
- Areas VIN, 5V, 3V3: one piece each. DRC with refilled areas: 0 unconnected.

### Measured minima against JLCPCB [1]
| Item | Board | Limit |
|---|---|---|
| Track width | 0.50 | 0.10 |
| Copper spacing | 0.30 | 0.10 |
| Via drill / diameter | 0.40 / 0.80 | 0.15 / 0.25 |
| Pad ring | 0.35 (U1, J1 JST); J1 terminal 0.50 | 0.18, recommended 0.25 |
| Via hole to copper | 0.50 | 0.20 |
| Pad hole to copper | 0.65 | 0.28, recommended 0.35 |
| NPTH to copper | 1.54 | 0.20 |
| Via hole to hole | 0.60 | 0.20 |
| Pad hole to hole | 1.16 | 0.45 |
| Copper to edge | 0.50 | 0.20 routed |
| Hole to edge | 1.10 | no limit listed |
| Gap between pads (mask) | 0.46 same net, 0.71 different nets | 0.10 / 0.13 |
| Silk text / line | 1.0 / 0.15 | 1.0 / 0.15 |
| Silk to pad | outlines of LED1 0.10; J1 outlines cross pads and are cut there by the export. All texts 0.25 or more | 0.15, cosmetic only |

No slots. README Phase 5 minima match the board.

### Round 2 changes in this area
| Change | Result |
|---|---|
| J1 drills | OK. Terminal 1.6 mm (finished 1.52 to 1.73; a 0.8 x 1.2 mm pin has a 1.44 mm diagonal). JST 1.0 mm (finished 0.92 to 1.13; JST asks 0.9 or more). Pads and drill file agree |
| 0.6 mm at D1, R1, U3 pin 3, J1 pin 1 | OK, 0.600 to 0.602 mm to the nearest area on both layers, or more. One similar pad is left: N1 |
| Narrower areas as a side effect | harmless, see tables above |
| `checks.py`: U1 hole, worst pair | OK. Picks the header pin at y 20.955 for both V+ and GND; the drop is now highest source minus lowest sink |
| Copper table in the README | OK |
| `mkpro.py` ring rule 0.20 and comment | OK, also in the committed `.kicad_pro`. All rules are equal to or stricter than JLCPCB's limits |
| LED1 "-" | OK, 0.25 mm from the pad |

### Files
- DRC with refilled areas and schematic parity, on a scratch copy: 0 / 0 / 0.
- Gerber and drill files exported again from the committed board: identical apart from dates. ZIP content identical to `gerber/`. 72 plated and 2 unplated holes.

## Could not be checked
- JLCPCB's order form (exact Tg wording, order-number marking): not opened.
- IPC-2152 charts.
- Real copper and plating thickness. Average plating 18 um [1] was used for the vias.
- Heat from U2 / U3 into the board: needs hardware, already in the README.
