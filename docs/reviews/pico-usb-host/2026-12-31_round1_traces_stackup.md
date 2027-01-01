# Pico USB host carrier, review round 1: traces, current, stackup, order options (2026-12-31)

**Verdict: nothing stops the order.** 0 MUST-FIX, 0 SHOULD-FIX, 6 NOTE. Copper, drills and rules are well inside the cheapest JLCPCB 2-layer option.

Measured on the frozen copy with pcbnew 10.0.9 (read-only). Coordinates are in the board frame, mm.

## Recommended order settings
| Option | Setting | Basis |
|---|---|---|
| Base material / layers | FR-4, 2 layers, standard Tg (offered as TG130 to TG140) | no impedance or heat need; [J2], [J5] |
| Size | 30.0 x 76.9 mm, single PCB | inside 100 x 100 mm, the promotional price range [J3] |
| Thickness | 1.6 mm (±10 %) | as designed; standard price [J3] |
| Outer copper | 1 oz | as designed; 2 oz brings nothing (hottest path about 1 K, below) |
| Surface finish | lead-free HASL | hand-soldered THT, no fine pitch; offered for 2-layer FR-4 [J1] |
| Solder mask | green | all colours fit (smallest pad gap 0.645 mm, limit 0.10, black / white 0.13 [J1]); other colours add two days [J4] |
| Silkscreen | white | fixed by the mask colour [J4] |
| Via covering | tented | the mask files have no via openings; 0.4 mm holes are within "ideally 0.4 mm or less" [J2b] |
| Min via hole / diameter | 0.4 / 0.8 mm | no small-hole surcharge [J1] |
| Outline tolerance | regular, ±0.2 mm | copper is 0.5 mm from the edge. High precision needs 50 x 50 mm at least, this board is 30 wide [J1] |
| Mark on PCB | none / remove | page says no mark is added by default [J4] |
| Impedance control, gold fingers, castellated holes, edge plating, assembly | no | not used |

README phase 5 agrees with this (2 layers, FR4, 1.6 mm, 1 oz, lead-free HASL, no assembly).

## Findings

### MUST-FIX
None.

### SHOULD-FIX
None.

### NOTE
**N1. "ON=USB HOST" touches the outline of C1 (top silkscreen).** VERIFIED
- Where: text at (6.5, 23.6), `gen_pcb.py`. Top of the letters y = 23.02, lowest point of C1's silkscreen y = 23.095: about 0.07 mm overlap. DRC is silent because `silk_overlap` is set to ignore.
- Consequence: cosmetic, the top edge of some letters merges with the circle.
- Fix: text to y = 23.8 and "OFF=PC" to y = 25.1 (gap 0.1 or more to C1, to each other and to the line at 25.9).

**N2. `checks.py` and the README table use 1.5 A for VIN, but U2 at its own limit draws more.** VERIFIED (arithmetic)
- README: U2 gives about 1.65 A at 4.8 V in, efficiency 92 %. Input = 1.65 x 5 / (4.8 x 0.92) = 1.87 A.
- Consequence: none for the board. VIN then drops 3.9 mV, about 0.8 K rise. Even 3 A from the charger gives 6.2 mV and about 2.4 K.
- Fix: use 1.9 A for the VIN case, or state that 1.5 A is not the limit on VIN.

**N3. The two ground drops in the README are low.** VERIFIED (own solver)
- U2 to U1: 1.9 mV, README 1.3. Pico pins 3 and 38 to U2: 3.4 mV, README 2.6.
- Cause: `checks.py` treats each whole pad as a perfect conductor and as a perfect joint between the layers. My solver feeds the current in at the hole wall and gives the plating its resistance (18 um, [J1]).
- The load current returns from the Pico to U1; U2's ground pin carries only input minus output current. That direct path, which the script does not have, is 3.3 mV at 1.5 A with all of it on pin 38.
- Consequence: none, all values are far below the script's 30 mV limit.
- Fix: correct the two values, or label them "without pads and hole walls".

**N4. `checks.py` says "in every power net" but leaves out four paths.** VERIFIED
- Missing: the 1.2 mm tracks for VBUS, VSYS and 3V3 to the second row, and Pico ground to U1 (N3).
- By hand: VBUS pin 40 to J1 pin 20, 3.81 x 1.2 mm = 1.9 mOhm; at 1.5 A 2.8 mV and 2.6 K. 3V3 at 0.3 A: below 0.1 K. All fine.
- Fix: add the cases, or change the first line of the script.

**N5. Via at (15, 75.5) lies under the printed "GP0" on the back.** VERIFIED
- Consequence: cosmetic, the tented 0.4 mm hole shows in the text.
- Fix: via to (15.2, 74.26), between the lines "GP1" and "GP0". VBUS area stays 0.8 mm away.

**N6. README phase 5 does not list the measured minima against JLCPCB's limits or the via covering.** VERIFIED
- The USB-C PD board's README has this line; here the limits are only in `mkpro.py`.
- Fix: add the table below and "vias tented".

## Checked and found fine

### Measured minima against JLCPCB limits [J1]
| Item | Board | Limit |
|---|---|---|
| Copper to copper, different nets | 0.30 mm | 0.10 |
| Narrowest track | 0.5 mm (30 tracks); 1.2 mm (VBUS, VSYS, 3V3) | 0.10 |
| Hole wall of a pad to other copper | 0.65 mm | 0.28, recommended 0.35 |
| Ring, pads / vias | 0.35 or more by pad size / 0.20 | 0.18, recommended 0.25; the separate via row prefers via diameter = hole + 0.15, here + 0.40 |
| Hole to hole | 1.54 mm | 0.45 |
| Screw hole (2.2 mm, unplated) to copper | 1.19 mm | 0.2 |
| Copper to edge | 0.50 mm | 0.2 |
| Hole to edge | 0.87 mm | not stated for plain holes |
| Solder mask between pads | 0.645 mm | 0.10 (0.13 black / white) |
| Silkscreen line / height | 0.15 / 1.0 mm | 0.15 / 1.0 |
| Silkscreen to pad | 0.15 mm or more | 0.15 |
| Drills | 0.4, 0.8, 1.0, 2.2 mm | 0.15 to 6.3 |

The rules in `mkpro.py` are all equal to or stricter than JLCPCB's absolute minima. DRC repeated with zones refilled: 0 / 0 / 0.

### Current and voltage drop
Own solver: shapely raster at 0.1 mm (ground 0.15), 35 um, about 75 C. "Width" is the widest strip that passes the whole way. Rise: IPC-2221 formula for outer layers [I1], on that width.

| Path | Width | Current | Drop, own | Drop, README | Peak load | Rise |
|---|---|---|---|---|---|---|
| VIN, U1 to U2 | 3.27 mm | 1.5 A | 3.1 mV | 2.8 | 1.1 A/mm | 0.5 K |
| 5V, U2 to JP1 | 2.5 mm | 1.5 A | 1.5 mV | 1.2 | 1.4 A/mm | 0.8 K |
| VBUS, JP1 to pin 40 | 2.0 mm | 1.5 A | 10.5 mV | 10.4 | 1.5 A/mm | 1.1 K |
| Ground, U2 to U1 | plane | 1.5 A | 1.9 mV | 1.3 | 1.2 A/mm | - |
| Ground, pins 3 and 38 to U2 | plane | 1.5 A | 3.4 mV | 2.6 | 1.3 A/mm | - |
| Ground at the Pico W budget (1.04 A load, 1.2 A in) | plane | real split | 1.8 mV | - | 0.3 A/mm | - |

- Loss in VBUS at 1.5 A: 16 mW over 338 mm2.
- Vias: no supply current depends on one. Ground vias carry at most 0.10 A each in the worst case; 30 vias, 0.4 mm.
- U2's ground pad joins the bottom by two spokes of 0.8 mm. In use it carries about 0.16 A; at 1.5 A it would be 0.75 A per spoke, about 1 K.
- USB margin: 4.85 V (lowest from U2) minus 9 mV of board copper at 0.83 A = 4.84 V at pin 40. A high-power port needs 4.75 V (USB 2.0, 7.2.2 and table 7-7), so 0.09 V is left for the jumper, headers, Pico and adapter. The README already lists this for the first board.

### `checks.py`, verified independently
- Repeated as shipped: gives exactly the README's five lines.
- My solver agrees within 0.3 mV on the three supply paths; ground see N3.
- It reacts to damage (areas changed in memory only): VBUS cut at y = 50 stops with an error; narrowed to about 0.6 mm at the screw gives 16.5 mV and 2.49 A/mm; a slot gives 12.1 mV and 1.22 A/mm.
- The limits (30 mV, 4 A/mm) are wide but safe: at 1.5 A, 4 A/mm is a 0.38 mm strip.

### README statements
- "Bottom: ground only, not cut by any track": true, one piece, no track.
- "U2 ground joins the bottom only": true.
- "No copper within 2.3 mm of the four screws": true (1.19 mm from the hole wall).
- D8 "only 0.27 mm of copper": true. Pin 39 to the screw centre 3.72 - 2.3 - 0.85 - 0.3 = 0.27.
- VBUS way "about 55 mm": true, 54.6 straight.
- The top ground has 13 small pieces between the pads without a via. Each hangs on a ground pad that also joins the bottom, so none floats.

### Impedance and radio
- No USB data pair on this board: D+ and D- of U1 have no hole, and the Pico's USB runs on the Pico. No controlled impedance needed. JLCPCB gives 4.5 as dielectric constant for 2-layer FR-4 [J1]; not used.
- The approved Pico has no radio. Antenna clearance for a Pico W was not reviewed.

### Order files
- Layer and drill files exported again from the board: same as the zip except for the date lines.
- Outline closed, 30.0 x 76.9 mm.

## Could not be checked
- IPC-2152 charts (not free). IPC-2221 used instead; with rises of 1 to 3 K the choice does not change the result.
- The live order form with this board loaded: final price, and whether all options appear as listed.
- Resistance of jumper, headers, Pico and adapter: needs hardware.

## Sources (read 2026-12-31)
- [J1] https://jlcpcb.com/capabilities/pcb-capabilities
- [J2] https://jlcpcb.com/help/article/jlcpcb-base-material (TG130)
- [J2b] https://jlcpcb.com/help/article/pcb-via-covering
- [J3] https://jlcpcb.com/blog/custom-pcb-cost
- [J4] https://cart.jlcpcb.com/quote (page text, read through a converter)
- [J5] https://jlcpcb.com/pcb-fabrication/fr4-pcb (search result text: TG135 to 140)
- [I1] IPC-2221 constants 0.048 / 0.44 / 0.725: https://www.digikey.ca/en/resources/conversion-calculators/conversion-calculator-pcb-trace-width (search result text)
- pololu.com/product/5713 and the Pico datasheet, local copies; USB 2.0 specification, 7.2.2 and table 7-7
- Scripts in this folder: `measure.py`, `solve2.py`, `silk.py`, `mut.py`, `misc.py`, `c1.py`
