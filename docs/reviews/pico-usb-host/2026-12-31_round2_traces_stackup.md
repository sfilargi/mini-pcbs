# Traces / stackup review, pico-usb-host rev B, round 2 (2026-12-31)

## Verdict
**Nothing stops the order.** No MUST-FIX. One SHOULD-FIX: the solder-mask webs at U1 are smaller than the README states, six of them below JLCPCB's limit. Three NOTEs.

Coordinates: board frame of the brief, mm. Reviewed: the frozen copy.

## Findings

### SHOULD-FIX 1: mask webs at U1 are 0.05 and 0.10 mm, README says the smallest is 0.12 - VERIFIED
- Where: U1, `modfp.py` `TI_DSC_WSON-10` (mask margin 0.05 on every pad); README Phase 4, "Smallest values against JLCPCB".
- Measured on the mask openings in the board file:

  | Web | Number | Width | Nets |
  |---|---|---|---|
  | between the side fingers of pad 11, x 8.62 and 11.38, y 15.25 to 16.45 | 6 | **0.05** | GND / GND |
  | pins 1 to 10 to the centre pad | 10 | **0.10** | 7 of them different nets (pins 1, 2, 3, 6, 8, 9, 10) |
  | pin to pin | 8 | 0.12 | the value in the README |

- Limit: soldermask bridge 0.10 mm, 1 oz, green (jlcpcb.com/capabilities/pcb-capabilities, 2026-12-31). The fingers are below it, pin to centre pad is exactly on it.
- Consequence: the 0.05 webs will be removed by the fab or may come loose. Same net, so no short. The 0.10 webs are the only barrier between the pins and the ground pad under the chip and have no reserve.
- DRC cannot see it: `mkpro.py` sets no minimum mask web.
- Fix: mask margin 0 on all pads "11" (centre and fingers), keep 0.05 on the pins. JLCPCB accepts 1:1 openings (same page, "Soldermask Expansion 1:1"). Result: fingers 0.15, pin to centre pad 0.15, pin to pin 0.12 (calculated). Then the README statement is true. Add a minimum web of 0.10 to the board rules or to `checks.py`.

### NOTE 1: the five open vias in U1's centre pad can take solder - geometry VERIFIED, effect SUSPECTED
- 5 x 0.3 mm at (10, 15.85) and +/-0.6 / +/-0.5; open on top, mask-covered below (no opening in B_Mask). The outer four lie under the paste windows.
- Paste on the centre pad: 4 x 0.90 x 0.65 x 0.12 = 0.28 mm3, about 0.14 mm3 of solder (50 % metal by volume, assumption). Hole volume: 0.11 mm3 each, 0.57 mm3 together.
- TI's land pattern 4210390-5/K has the same five 0.3 mm holes, so this is the maker's pattern and not an error. JLCPCB: with tented or untented vias solder may enter the hole (jlcpcb.com/help/article/pcb-via-covering).
- Consequence if it happens: thin or open joint on the pad that is the power ground and the heat path. Assembly step 4 (side fingers wet) partly covers it.
- Fix, only if wanted: order the 0.3 mm vias "epoxy filled & capped" (free from 6 layers on, so a surcharge is likely here; amount not checked). Do **not** choose "plugged": JLCPCB excludes holes in pads and vias less than 0.35 mm from a pad.

### NOTE 2: silkscreen 0.11 mm from mask openings - VERIFIED
- JP1 outline at x = 11.32 to C3 pad 1 and C5 pad 1: 0.11. Text "C6" to C6 pad 2: 0.13. JLCPCB asks for 0.15 (pad to silkscreen). The silkscreen rules are set to "ignore" in `mkpro.py`.
- Consequence: the fab may trim the line; cosmetic.
- Fix: drop or shift the left side of the JP1 outline, move "C6" by 0.05.

### NOTE 3: README voltage-drop table slightly low for 5V and ground - VERIFIED
- Independent solver (0.05 mm grid, hole barrels with 18 um plating) against `checks.py`:

  | Path | README | This review |
  |---|---|---|
  | VIN, 1.9 A | 5.0 mV | 6.0 mV (B9), 3.7 mV (A9) |
  | SW1, SW2, 2.5 A | 2.1 mV | 1.9 mV |
  | 5V, 1.3 A | 1.0 mV | 1.7 mV |
  | VBUS, 1.3 A | 7.5 mV | 7.6 mV |
  | Ground, U1 to J3 / Pico to U1 | 0.9 / 1.8 mV | 1.3 / 2.4 mV |

- Likely reason: `checks.py` treats every pad on the net, and every via, as a perfect conductor. Everything stays far below its own 30 mV limit; no change to the copper needed.
- The comment in `checks.py` derives 1.8 A input, the code and README use 1.9 A.
- Fix: none in the layout; note the simplification in the README.

## Recommended order settings
| Option | Setting | Basis |
|---|---|---|
| Base material, layers | FR-4, 2 | README |
| Tg | standard TG135-140 | JLCPCB blog "how to select Tg": enough below 90-100 C continuous |
| Thickness | 1.6 mm (+/-10 %) | README; capabilities page |
| Outer copper | 1 oz | all rises below are for 1 oz |
| Mask colour | green | web limit 0.10; black and white need 0.13 and would fail the 0.12 pin webs |
| Finish | ENIG | flat pads at 0.5 mm pitch |
| Via covering | tented; not "plugged" | NOTE 1 |
| Smallest via | 0.3 / 0.6 mm | no surcharge: that starts at 0.25 mm holes with pads under 0.45, or 0.15 mm holes |
| Impedance control | no | no controlled pair on the board |
| Outline tolerance | regular, +/-0.2 mm | copper is 0.5 from the edge |
| Confirm production file | yes | to see what the fab does with the U1 mask |

Economic PCBA does not apply (brief: own assembly).

## Checked and found fine

**Current and heating** (1 oz; IPC-2221 external formula, used as the conservative stand-in for IPC-2152; treats each neck as infinitely long)

| Place | Width | Current | Rise | With -20 % width |
|---|---|---|---|---|
| VIN at pins 2, 3 of U1 | 0.78 | 1.9 A | 9 K | 13 K |
| same, at U1's highest coil limit | 0.78 | 2.5 A | 17 K | 24 K |
| VIN at one J3 contact, all current | 0.80 | 1.9 A | 9 K | 12 K |
| SW1, SW2 | 1.35 | 2.5 A | 7 K | 10 K |
| 5V at pins 8, 9 | 0.78 | 1.3 A | 4 K | 5 K |
| VBUS, narrowest (near pin 40) | 2.0 | 1.3 A | 1 K | 1 K |
| VBUS track to J1 | 1.2 | 1.3 A | 2 K | 3 K |
| 3V3 track | 1.2 | 0.3 A | < 1 K | < 1 K |

- The 0.78 mm necks are under 1.5 mm long, so the real rise is lower. At 2.5 A the VIN drop is 7.8 mV.
- Vias: VIN, SW, 5V and VBUS use none. Ground: highest via current 0.18 A at (12.7, 15.85); a 0.4 mm via carries about 1.7 A for 10 K. J3 peg slots up to 0.30 A each. Pico pin 38 up to 0.96 A if all load current returns there, 3.1 mV.
- Bottom ground has no tracks in it; no starved neck. Highest density there 0.66 A/mm, at pin 38.

**Impedance:** not applicable. J3 has no data contacts and the netlist has no USB data net; the Pico's USB pair stays on the Pico.

**Measured minima against JLCPCB (1 oz, 2 layers)**

| Item | Board | Limit |
|---|---|---|
| Copper spacing, top / bottom | 0.20 / 0.30 | 0.10; SMD pads of different nets 0.15 |
| Track width | 0.28 | 0.10 |
| Smallest SMD pad side | 0.25 (fingers of U1) | 0.25 |
| Via hole / pad | 0.3 / 0.6 | 0.15 / 0.25 |
| Via hole to via hole | 0.48 | 0.20 |
| Via hole to other net | 0.35 | 0.20 |
| Ring, J3 slots | 0.25 (sides), 0.30 (ends) | 0.18, 0.25 recommended |
| Plated slot | 0.6 x 1.2 | 0.5 wide, length 2 x width |
| Copper to edge | 0.50 | 0.20 |
| Screw hole to copper | 1.2 (rule area 2.3 radius, hole 1.1) | 0.20 |
| Mask opening to other copper, U1 | 0.15 | 0.09 |
| Silkscreen text / line | 1.0 / 0.15 | 1.0 / 0.15 |

- Pin order and orientation: J3 pads match the HRO drawing (component side, edge 6.4 from the rear pegs, flush at y = 0). U1 pins 1 to 10 run counter-clockwise as in SLVSA92C figure 6-1.
- DRC repeated on a scratch copy with zones refilled: 0 / 0 / 0. Gerbers and drill files exported again: identical to `hw/out/fab/gerber` except dates; the zip holds the same files.

## Not checked
- The live quote form (needs JavaScript): price of ENIG and of epoxy-filled vias on 2 layers.
- IPC-2152 charts themselves (paid standard); see the formula above.
- Real solder loss into the vias and real temperature: first board.

## Sources (2026-12-31)
jlcpcb.com/capabilities/pcb-capabilities; jlcpcb.com/help/article/pcb-via-covering; jlcpcb.com/blog/how-to-select-tg-of-pcb; TI SLVSA92C 7.5, figure 6-1, drawing 4210390-5/K; HRO TYPE-C-31-M-17 drawing 2021-01-22.
Scripts in this folder: `geo.py`, `mask.py`, `holes.py`, `solve.py`, `run2.py`.
