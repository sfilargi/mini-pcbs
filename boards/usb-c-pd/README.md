# USB-C PD supply

USB-C Power Delivery in, 5 V and 3.3 V out. Family requirements, connector pinout and common decisions: `../../README.md`.

## Phases
| # | Phase | Status |
|---|---|---|
| 0 + 1 | Requirements, architecture, parts | approved 2026-12-25 ("let's go with the waveshare") |
| 2 | Floorplan | approved 2026-12-25 ("yes, go, design it and build it"), mounting at the USB end only included |
| 3 | Schematic | done 2026-12-25, for user review: netlist OK, ERC 0 |
| 4 | PCB layout | done 2026-12-25, for user review: DRC 0 / 0 / parity 0, copper check OK |
| 5 | Fab package (bare board) | done 2026-12-25, for user review: `hw/out/fab/`. Review round 1: no blockers, fixes in |
| 7 | First board: measurements | open |

(No firmware, so no phase 6.)

## Block diagram
```
USB-C charger ─ U1 Adafruit 5807 ─ VIN (5 / 9 / 15 V) ┬─ U2 Waveshare, 5 V mode ─── 5V  ─┬─ J1: JST XH 4-pin or
                (HUSB238, jumpers)                    ├─ U3 Waveshare, 3.3 V mode ─ 3V3 ─┼─     screw terminal 4-way
                                                      └─ D1 zener + R1 + LED1 "PD OK"
```

## Parts (prices and status read 2026-12-25)
| Ref | Part | Source | Key figures |
|---|---|---|---|
| U1 | Adafruit 5807, HUSB238 breakout | adafruit.com/product/5807, $5.95, in stock | 5-20 V, jumpers; V+ and GND on the 2.54 mm header |
| U2, U3 | Waveshare DC5-36-TO-DC3V3-5, SKU 29035, **without** header and terminal | waveshare.com, $2.99 (29036, with header and terminal: $3.49) | 5 V mode: 6-36 V in. 3.3 V mode: 5-36 V in. 0-4 A, extra cooling recommended above 3 A. 90 % efficiency (conditions not stated) |
| J1 | JST XH, 4-pin, B4B-XH-A | any | 3 A, AWG 22 (JST eXH) |
| or J1 | screw terminal, 4-way, 5.08 mm (footprint: Phoenix MKDS 1,5/4-5,08) | any | rating of the bought part must be 3 A or more |
| D1 | zener 1N5232B, 5.6 V, 0.5 W, axial | any | 5.6 V at 20 mA, 5 uA at 3 V (Vishay 85588) |
| LED1 | LED 3 mm, PD OK, standard red or yellow | any | about 2 V. Pure green, blue and white need about 3 V and stay dim at 9 V |
| R1 | resistor, 1/4 W axial, upright | any | 680 ohm: LED about 2 mA at 9 V, 11 mA at 15 V, 18 mA and 0.22 W at 20 V (own calculation, LED 2 V) |

No extra capacitors: U1 has 3 x 4.7 uF on its output, U2 / U3 have 11 uF in and 122 uF out each (makers' schematics).

## Settings
### U1 current jumper
The labels on U1 are not what the HUSB238 requests. U1's board file has 14 k at the "2A" jumper; HUSB238 datasheet
Rev 2.6, table 7:

| U1 jumper | ISET | Requested current |
|---|---|---|
| "1A" closed (factory) | 0 ohm | 1.25 A |
| "2A" closed, "1A" cut | 14 k (table: 13.7 k) | 2.25 A |
| both open ("3A") | open | 3.25 A |

The chip takes the highest voltage not above the set one whose current is at least the requested one; without a match it
ends at 5 V (datasheet p. 10, "RDO determination"). So with both jumpers open, a charger that offers 3 A at most gives
only 5 V. **Do not use "3A".**

### Chosen: 15 V, "2A" jumper
Cut "5V", close "15V"; cut "1A", close "2A". The voltage steps down by itself on smaller chargers.

| Charger label offers | Jumper "2A" (2.25 A) | Jumper "1A" (1.25 A) |
|---|---|---|
| 15 V, 2.25 A or more | 15 V, 30 W out | 15 V, 17 W out |
| 15 V 2 A and 9 V 3 A | 9 V, 18 W out | 15 V, 17 W out |
| 12 V, 2.25 A or more, no 15 V | 12 V, 24 W out | 12 V, 13 W out |
| 9 V, 2-2.24 A, nothing higher | **5 V only** | 9 V, 10 W out |
| 5 V only | 5 V only | 5 V only |

Own calculation: voltage x requested current x 90 %, for both rails together. Both rails at 3 A need 24.9 W out.
For phone chargers with 9 V and less than 2.25 A use the "1A" jumper.

### With 5 V only
- 3V3 works. Waveshare asks for 5 V in; the regulator chip itself for 4.5 V (MP9447 datasheet), so a charger that sags a little is fine.
- 5V is **not** regulated: U2 needs 6 V. Expect about 4.5 to 4.9 V. PD OK stays dark.
- U2 cannot be switched off: the module has no enable pin (Waveshare schematic).

PD OK: 5.6 V zener + LED, so dark at 5 V and lit at 9 V or more.

### Limits in use
- **Start-up:** U1 passes 5 V on before it gets the higher voltage. Connect heavy loads (more than about 13 W in total) after
  PD OK is lit, or the charger may switch off and retry.
- **One source per rail:** do not connect a second supply to 5V or 3V3, also not a microcontroller board with its own USB cable
  plugged in. The current would flow back through U2 / U3 and U1 to the USB-C socket.
- **Cable:** 5V, GND, GND, 3V3 is symmetrical. A cable wired crosswise swaps 5 V and 3.3 V: check it before use.
- **Accepted single fault:** if the 0 ohm link on U2 / U3 opens, the full input voltage (up to 15 V) appears on that rail. The module has
  no protection against it. Hence assembly step 3.

### U2, U3 output voltage
Factory setting is 5 V. For U3 move the 0 ohm resistor to the "3.3V" side (Waveshare wiki). **Measure each module
before connecting anything to it.**

## Dimensions for the footprints
U1, from Adafruit's board file (origin: corner at the header end, mm):
- outline 20.32 x 23.495; USB-C connector at the far end; two 2.5 mm holes at (2.413, 20.955) and (17.653, 20.955)
- header, y = 2.54, drill 1.0: SDA 2.54, SCL 5.08, V+ 7.62, *gap at 10.16*, GND 12.70, D- 15.24, D+ 17.78.
  Our board has no holes for D- and D+ (D5)
- terminal holes, y = 4.572, drill 1.0: V+ 8.36, GND 11.86

U2 / U3, from Waveshare's dimension drawing and schematic (mm):
- outline 33 x 16, height 5.7, all parts on top
- input: 4 holes at 3.5 pitch, 3.6 from the edge: VIN+, VIN+, VIN-, VIN-
- output: 6 holes at 2.54 pitch, 1.6 from the edge: V+, V+, V+, GND, GND, GND; rows 27.8 apart
- not stated, measured on the drawing (scale 19.4 px/mm, checks against its 2.54 and 3.50): holes about 1.0, both rows
  centred on the 16 mm width within 0.1. Check against a real module before ordering

## Phase 2: floorplan
(As approved. Phase 3 joined J1 and J2 into one part J1; everything else stands.)

Board **34.0 x 58.5 mm**. Drawing `hw/out/floorplan.png`, 3D `hw/out/floorplan-3d.png` (modules shown as holes only).
Origin = left end of the USB edge, x right, y away from the USB edge, mm.

| Part | Place |
|---|---|
| U1 | top left, USB-C over the edge by 1 mm |
| J1 / J2 | top right, wires leave to the right. From the module side: 5V, GND, GND, 3V3. J1 and J2 overlap: fit one |
| U2 (5 V), U3 (3.3 V) | side by side below, outputs towards J1 / J2, inputs at the far end |
| R1, D1 | upright between U1 and the connector |
| LED1 | at the right edge under the connector |

- `floorplan.py` checks on the part outlines: 0.2 mm or more between bodies (smallest 0.26, J2-LED1), 0.5 mm or more from
  pad copper to the board edge, 0.3 mm or more between pads of different parts. Result: OK.
- U1-U3 stand on 2.54 mm pin headers. The 3.5 mm input rows of U2 / U3 take four single pins each.
- Mounting: only the two U1 holes (M2.5, through both boards). The end with U2 / U3 has none.
- Wiring plan, 2 layers: VIN from U1 to the far end, 5V and 3V3 as wide areas, ground on the rest.

Rebuild the floorplan, from `boards/usb-c-pd/hw`:
```
../../../docker/kicad.sh python3 tools/modfp.py
../../../docker/kicad.sh python3 tools/floorplan.py out/floorplan.kicad_pcb
```

## Phase 3: schematic
`hw/usb-c-pd.kicad_sch` (PDF `hw/out/usb-c-pd.pdf`), generated from `hw/tools/design.py`. 6 nets, 7 parts.
ERC 0. ERC cannot see: the jumpers on U1 and the output setting of U2 / U3.

## Phase 4: layout
`hw/usb-c-pd.kicad_pcb`, 2 layers, 1 oz, 34.0 x 58.5 mm. Pictures `hw/out/copper.png`, `hw/out/render.png`.
- Top: 5V area, ground. Bottom: VIN area, 3V3 area, ground. U1 ground runs straight down to U2 ground.
- Ground pads have thermal spokes. U1 ground is solid, on the bottom only. Power areas join their pads solidly.
- No copper within 2.9 mm of the two screws.
- Two thin tracks for the PD OK light (0.5 mm).

`checks.py` solves the real copper on a 0.2 mm grid, 1 oz, about 75 C (own calculation):

| Path | Load | Drop | Highest load (99.9 % of the copper is below) |
|---|---|---|---|
| VIN, U1 to U2 + U3 | 2.25 A | 15 mV | 1.2 A per mm width |
| 5V, U2 to J1 | 3 A | 14 mV | 1.5 |
| 3V3, U3 to J1 | 3 A | 10 mV | 1.3 |
| Ground, inputs to U1 | 2.25 A | 3 mV | 0.5 |
| Ground, J1 to outputs | 6 A | 8 mV | 1.3 |
| Ground, everything at once | 6 A + 2.25 A | 4 mV | 1.3 |

Worse of the two J1 options (terminal, JST).

## Phase 5: ordering
Upload `hw/out/fab/usb-c-pd-gerbers.zip`. 2 layers, FR4, 1.6 mm, 1 oz, any colour, lead-free HASL. No assembly service.
Measured in review round 1; smallest values on the board against JLCPCB's limits (jlcpcb.com/capabilities/pcb-capabilities, 2026-12-25): spacing 0.30 mm (0.10),
copper to via hole 0.50 (0.20), to pad hole 0.65 (0.28), copper to edge 0.50 (0.20), via ring 0.20 (0.18), text 1.0 / 0.15 (same).

Parts: `hw/out/fab/parts.csv`. **Before ordering:** print `hw/out/print-1to1.pdf` at 100 % (the board must measure 34.0 mm),
lay a real Waveshare module on it and compare the holes.

## Assembly
1. U1 jumpers: cut "5V", bridge "15V"; cut "1A", bridge "2A".
2. U3: move the 0 ohm resistor from "5V" to "3.3V". Mark the module. U2 stays as delivered.
3. Test U2 and U3 alone, before anything is connected to them: first at **6.0 V with the current limited** (0.2 A), then at 15 V.
   A bad joint at the 0 ohm link puts the input voltage on the output; press lightly on the link while measuring.
   Good: U2 4.92 to 5.24 V, U3 3.22 to 3.42 V (reviewer's calculation from Waveshare's schematic values).
4. Solder R1, D1 (upright, ring at the bottom, at "K"), LED1 (short leg in the square pad, at "-").
5. Screw U1 down with 2.5 mm spacers and put its 3 + 1 pins in, then solder them. GND of U1 needs a hot iron with a wide tip.
6. U2, U3: one 6-pin strip and four single pins each. Put the pins in the board, the module on
   top, then solder. Keep "+" on the "+" side: IN at the far end, OUT towards J1.
7. J1: JST **or** screw terminal. From the LED side: **5V, GND, GND, 3V3**. On the back: column "JST" or "TB" (terminal).
8. Optional for more than 2 A in: short wires through the two extra holes V+ and GND of U1.
9. First power-up without load: PD OK on, then measure J1 before connecting anything.

## Decisions
| # | Date | Decision | Reason |
|---|---|---|---|
| D1 | 2026-12-25 | Request 15 V, not 9 V | More power at the same current; falls back to 9 V by itself |
| D2 | 2026-12-25 | U1's two mounting holes repeated on our board | Plugging the cable must not load the solder joints |
| D6 | 2026-12-25 | JST and screw terminal are one part (J1) with both hole patterns | Same pin order by construction; no overlapping parts |
| D5 | 2026-12-25 | No holes for D- and D+ of U1 | Not used. VIN passes there, so that the ground of U1 has a direct way to U2 |
| D4 | 2026-12-25 | No LEDs for 5V and 3V3 | Size; PD OK is the one that tells something the user cannot see otherwise |
| D3 | 2026-12-25 | No fuse on this board | Charger limits the current. The other inputs need one |

## Cannot be closed without hardware
- Fit of the Waveshare holes.
- Start-up with a load, and at which load the charger gives up.
- Which voltage U1 really gets with each jumper setting and charger.
- Temperature of U2, U3 and J1 at 3 A each (estimate: 50 to 60 K above room; JST XH allows 85 C).
- Voltage on 5V when the charger gives only 5 V.

## Review round 1 (2026-12-25, commit fc4e303)
Three independent reviewers: schematic + function, layout + mechanics, fab files + parts. **No blockers.**

| Finding | Change |
|---|---|
| Labels on the back followed the terminal; beside the JST pins they were wrong | second column of labels for the JST |
| Moved 0 ohm link can put 15 V on a rail | first test at 6 V with current limit, pass bands, listed as accepted fault |
| Start-up under load, back-feeding, crossed cable, 12 V chargers not described | "Limits in use", charger table |
| U1 screwed down after soldering | order of the steps |
| U1 ground hard to solder (solid on both layers) | solid on the bottom only |
| Modules, D1, LED1 poorly marked | U2 / U3 with + and - on the back, "K", "-" |
| `parts.csv`: no JST plug, unclear entries, green LED too dim | rows added, red or yellow |
| Legend: triangle outside the board, 0.12 mm lines | removed; 0.15 mm |
| `checks.py` tested only the terminal, ground currents separately | JST and combined case added |

Not re-reviewed: the changes above. They were checked with DRC, copper check and by eye.

## Build
From `boards/usb-c-pd/hw`: `./tools/build.sh` (under a minute). Library, schematic, netlist check, ERC, layout, DRC, copper check, pictures,
fab files. Must end with `BUILD OK`, ERC 0 and three zeros from DRC.

| Tool | Origin |
|---|---|
| `design.py`, `modfp.py`, `prep_lib.py`, `gen_pcb.py`, `checks.py`, `mkpro.py`, `export.sh`, `pics.sh`, `build.sh`, `floorplan.py` | new |
| `sexp.py`, `symlib.py`, `check_netlist.py` | unchanged from an earlier project |
| `gen_sch.py`, `sch.sh`, `drc.sh` | adapted from an earlier project |

## Sources (read 2026-12-25)
- github.com/adafruit/Adafruit-USB-Type-C-Power-Delivery-Dummy-Breakout-PCB (board file)
- HUSB238 datasheet Rev 2.6, from en.hynetek.com/2421.html
- waveshare.com/wiki/DC5-36-TO-DC3V3-5: page, dimension drawing, schematic
- JST eXH datasheet: jst.com/wp-content/uploads/2021/01/eXH-new.pdf
- MP9447 datasheet Rev 1.22 (read by the reviewer)
- Vishay 1N5221 to 1N5267 datasheet: vishay.com/docs/85588/1n5221.pdf
- pololu.com/product/2857, /2858; dfrobot.com/product-2599.html; adafruit.com/product/4654
