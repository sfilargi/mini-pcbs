# Pico USB host carrier

Carrier for a Raspberry Pi Pico whose USB port is used as host. USB-C power comes in at one end, a buck-boost regulator holds 5 V,
the Pico sits at the other end. Family requirements and rules: `../../README.md`, `../../AGENTS.md`.

## Where things stand (2026-12-31)
Rev B: parts approved 2026-12-31 ("1. yes"). Schematic, layout, order files and printed stencil are made and checked; five review rounds, the last one (round 5) without anything that stops the order. **Ready to order.** Committed and merged into `main` at the user's request, 2026-12-31. After that, at the user's request: alignment openings in the stencil (D13, paste layer only); review round 5: 0 MUST-FIX, its one SHOULD-FIX (holder for a steel stencil) fixed. Only the Pico is a module; USB-C socket and converter are single parts on the board.

Rev A used Pololu modules 2585 and 5713 for them. It was drawn completely (ERC 0, DRC 0 / 0 / 0) and four of five reviewers had finished without a MUST-FIX when the
user dropped it (review round 1): "don't use breakout boards for the rest of the stuff" (2026-12-31). Never ordered. Its files were removed.

## Phases
| # | Phase | Status |
|---|---|---|
| 0 | Requirements | R5 changed by the user 2026-12-31 |
| 1 | Architecture, parts | approved by the user 2026-12-31 |
| 2 | Floorplan | part of phase 4 (released together with it, user 2026-12-31) |
| 3 | Schematic | 2026-12-31: netlist OK, ERC 0 |
| 4 | PCB layout | 2026-12-31: DRC 0 / 0 / parity 0, copper check OK |
| 5 | Fab package (bare board), printed stencil | 2026-12-31: `hw/out/fab/` |
| 7 | First board: measurements | not started |

(No firmware requirements beyond "USB host", so no phase 6.)

## Requirements
| # | Requirement | Basis |
|---|---|---|
| R1 | Pico's own USB port works as host, so power must come from elsewhere | user, 2026-12-31 |
| R2 | Pico on one side of the board, USB-C input on the other | user, 2026-12-31 |
| R3 | Buck-boost, output held at 5 V | user, 2026-12-31 |
| R4 | High efficiency | user, 2026-12-31 |
| R5 | No breakout boards except the Pico. Surface-mount parts allowed on this board (exception to family R2 and `AGENTS.md` section 5) | user, 2026-12-31 |
| R6 | Raspberry Pi Pico, non-wireless (shop SKU 1432, $3.95) | user, 2026-12-31 |
| R7 | The user places the parts and solders in a DIY reflow oven | user, 2026-12-31 |
| R8 | Paste stencil printed by the user: Elegoo Saturn 4 Ultra 16K (resin) or Bambu H2D (filament) | user, 2026-12-31 |

## Block diagram
```
USB-C charger - J3 USB-C socket - D1 TVS - U1 buck-boost - 5V - JP1 - VBUS (pin 40) U3 Pico - micro-USB - OTG adapter - USB device
  (5 V only)     (5.1 k on CC1, CC2)        TPS63061       C 3 x 22 uF + 220 uF
```
- In host mode the Pico must get 5 V on **VBUS (pin 40)**, not VSYS (Pico datasheet 4.5, "Important" note). VBUS is wired to the
  micro-USB port, so the same 5 V also feeds the USB device. VSYS is fed by the diode on the Pico.
- No separate regulator after the converter: U1 is the buck-boost and the 5 V regulator in one. A linear regulator behind it would
  need headroom above 5 V and turn it into heat.

## Power budget, at 5 V
| Load | Pico / Pico 2 | Pico W / 2 W | Basis |
|---|---|---|---|
| Pico board | 0.48 W | 0.48 W | 95.6 mA, highest value in Pico datasheet table 2 (video demo, includes the VGA board). Typical, not guaranteed |
| Wi-Fi sending | - | 1.05 W | 271 mA (RM2 datasheet 1.1, same CYW43439 chip) x 3.3 V / 85 % |
| Parts on the 3V3 pin | 1.16 W | 1.16 W | 300 mA recommended limit (Pico datasheet 2.1) x 3.3 V / 85 % |
| USB device | 2.50 W | 2.50 W | 500 mA (USB 2.0, 7.2.1) |
| **Total** | **4.1 W, 0.83 A** | **5.2 W, 1.04 A** | own calculation |

- 85 % for the Pico's own 3.3 V converter is an assumption. The Pico 2 datasheet gives no maximum; its highest listed value is 14.3 mA
  (table 2, peak during boot), so the Pico figure is used for it too.
- Input for the Pico of R6: 4.1 W / 90 % = 4.6 W, about 0.96 A at 4.8 V. Charger: 5 V, 1.5 A or more.

## Parts (JLCPCB stock and price by LCSC number, read 2026-12-31, one piece)
LCSC sells minimum quantities (R 100, C6 50, C1 to C5 20, D1, L1 and C7 10, J3 5) and may hold less stock or ask a little more: about $8 to 9 for one minimum order without shipping (review round 4).

| Ref | Part | LCSC | Stock, price | Key figures |
|---|---|---|---|---|
| U1 | TI TPS63061DSCR, buck-boost, 5 V fixed | C2876326 | 4360, $2.38 | in 2.5-12 V (17 V absolute), out 5.03-5.25 V in power-save mode, 1.3 A typ. with 4 V or more in, WSON-10 3 x 3 mm, 0.5 mm pitch |
| J3 | USB-C socket, power only, HRO TYPE-C-31-M-17 | C283540 | 19252, $0.20 | 6 contacts at 1.0 mm or wider, four pegs soldered through the board |
| L1 | 1 uH, 5 x 5 mm, FNR5020S1R0MT | C167920 | 2316, $0.06 | 26 mohm max., saturation 4.1 A (limit value) / 5.0 A (typ.), heating 3.8 / 4.1 A. U1 limits the coil to 2.5 A average |
| C1, C2 | 22 uF 25 V X5R 0805, Samsung CL21A226MAQNNNE | C45783 | 3.9 million, $0.05 | at least 20 uF in (datasheet 9.2.2.3.1); about 21 uF are left at 5 V (Samsung typical curve, review round 4) |
| C3-C5 | 22 uF 25 V X5R 1206, Samsung CL31A226KAHNNNE | C12891 | 1.5 million, $0.06 | 66 uF out (datasheet table 9-2) |
| C6 | 100 nF 50 V X7R 0805 | C49678 | 12 million, $0.01 | VAUX |
| C7 | 220 uF 16 V low-ESR, radial, 6.3 x 11 mm, Rubycon 16ZLH220MEFC6.3X11 | C338177 | 40950, $0.07 | 94 mohm. USB 2.0, 7.2.4.1: at least 120 uF low-ESR on a host's VBUS. Through-hole, by hand after reflow. Any low-ESR part of that size fits, e.g. Panasonic EEU-FR1C221 |
| R1, R2 | 5.1 k 1 % 0805 | C27834 | 3 million, $0.01 | CC1, CC2: tells the charger to switch on 5 V |
| D1 | SMAJ6.0CA, TVS, bidirectional, hongjiacheng | C19077526 | 161033, $0.04 | clamps plug-in spikes at 10.3 V, below the 12 V of U1. Fits either way round. Not the SMAJ5.0A: a charger may give 5.25 V, above its 5.0 V stand-off |
| U3, JP1, J1, J2 | Pico, 2-pin header with jumper, two optional 20-pin rows | any | | by hand |

Second sources on the same pads (review round 2, from drawings and datasheets, not fitted): J3 SHOU HAN TYPE-C 6P C456012 (3 A, but its drawing allows the ground pins 1.25 A, without saying if each or together; 5 V only); L1 FNR5040S1R5MT C167955 (1.5 uH, allowed by table 9-2, 4 mm high).
TPS63060 is **not** a spare for U1: its FB pin needs a divider.

### Converter choice
| Chip | Package | Efficiency, 5 V out, about 5 V in | For | Against |
|---|---|---|---|---|
| **TPS63061** | 10 pins on two edges + centre pad, 0.5 mm pitch | 90 % at 0.1 A, 93 % at 0.4 A, 90 % at 0.8 A (figure 9-5, 4.8 V in) | every pin can be touched with an iron; fixed 5 V, no divider | centre pad is the power ground and hidden; TI's land pattern brings it out at both sides |
| TPS63070 | 15 pins, some under the chip | up to 95 % (datasheet page 1) | 16 V in | hidden pins, no repair with an iron |
| TPS55165-Q1 | HTSSOP-20, legs at 0.65 mm | up to 85 % | visible legs | $10, lower efficiency, 0.8 A below 5.3 V in |
| LTC3112 / LTC3115 | TSSOP-20, legs at 0.65 mm | not read | visible legs | $10-14, 3 to 25 in stock |

## Phase 3: schematic
`hw/pico-usb-host.kicad_sch` (PDF `hw/out/pico-usb-host.pdf`), generated from `hw/tools/design.py`. 41 nets, 17 parts. ERC 0.
- EN of U1 to VIN: on as soon as there is 5 V. PS/SYNC to GND: power save on, good efficiency at small load.
- PG of U1 is an open-drain output that is not used. It goes to GND: pins 4, 5 are then a short ground path from C1 to the centre pad. Its symbol pin is "passive", or ERC objects.
- AGND (pin 33) goes to the second row only and is not joined to GND on this board (the Pico datasheet calls it a separate analog ground).
- ERC cannot see: two sources on VBUS when JP1 is closed and a computer is plugged in; the pins of J3 and PG are typed passive.

## Phase 4: layout
`hw/pico-usb-host.kicad_pcb`, 2 layers, 1 oz, **30.0 x 77.0 mm**. Pictures `hw/out/copper.png`, `hw/out/render.png` (J3, L1, U1, Pico without 3D model).
Origin = left end of the USB-C edge, x right, y away from that edge, mm (KiCad: +100, +60).
- J3 flush with the edge, its four pegs in plated slots. U1 with pins 1 to 5 towards J3, L1 beside it, all reflowed parts on top between y = 1.7 and 23. The Pico starts at y = 26, micro-USB 1.3 over the far edge.
- Two M2 holes beside J3 take the force of the plug; two more under the Pico (diagonal: one beside pin 40 would pinch VBUS).
- Top: VIN, 5V, VBUS, SW1, SW2 areas, one track per Pico pin (0.5 mm; 1.2 for 3V3, VSYS, VBUS), ground. Bottom: ground only, not cut by any track.
- Ground pads for the iron have thermal spokes; reflowed pads are solid. No copper within 2.3 mm of the screws.
- Pin names are on the back. On top the Pico covers that place.

Footprints from the makers' drawings (`modfp.py`):
- J3: HRO drawing 2021-01-22. Slots 0.6 x 1.2 (drawing 0.5), ring 1.1 x 1.8 (1.0 x 1.7): 0.5 is the smallest plated slot of JLCPCB.
- U1: TI 4210390-5/K. Pins 0.3 mm longer to the outside, for the iron. Mask 0.05 around the pins (drawing 0.07) and 0 around the centre pad: strips of 0.12 between pins, 0.15 elsewhere.
- L1: cjiang FNR series datasheet, page 2. C, R, D1: KiCad library.

- Ground of C3, C5: three vias between their pads to the bottom, back up at the centre pad. Pin 7 of U1 is the control ground and joins the centre pad only (SLVSA92C 11.1: power and control ground separate); a no-fill, no-track area keeps the top ground away from it; DRC enforces it.

`checks.py`: mask strips (DRC does not see them), distances of SLVSA92C 11.1 ("as close as possible"; limits are own judgement) and the voltage drop in the real copper, 1 oz, about 75 C (own calculation). Currents: U1 output 1.3 A typ.,
input for that 1.9 A, coil 2.5 A (highest average limit).

| Path | Current | Drop |
|---|---|---|
| VIN, J3 to U1 | 1.9 A | 5.0 mV |
| SW1, SW2, U1 to L1 | 2.5 A | 2.1 mV each |
| 5V, U1 to JP1 | 1.3 A | 1.0 mV |
| VBUS, JP1 to pin 40 | 1.3 A | 7.5 mV |
| Ground, U1 to J3 / Pico to U1 | 1.9 / 1.3 A | 0.9 / 1.8 mV |

A reviewer's own calculation gave 1.7 mV for 5V and 1.3 / 2.4 mV for ground: of no consequence.

Smallest values against JLCPCB (jlcpcb.com/capabilities/pcb-capabilities, 2026-12-31): spacing 0.20 mm (limit 0.10), mask strip 0.12 (0.10, green), via hole 0.3 / 0.6 (0.15 / 0.25),
plated slot 0.6 x 1.2 (0.5 wide, length 2 x width), holes of pads 0.45 apart or more (0.45).

## Phase 5: ordering
Upload `hw/out/fab/pico-usb-host-gerbers.zip`: 2 layers, FR4, 1.6 mm, 1 oz, **green**, vias tented (not plugged), "confirm production file" on. Other colours than green, red, yellow, blue, purple need wider mask strips. Finish **ENIG**: flat pads for U1 (lead-free HASL works too, less even). No assembly service. Steel stencil: optional, below.
Parts: `hw/out/fab/parts.csv`, LCSC numbers included. Take a spare U1 and L1.

### Stencil and holder (`hw/out/fab/stencil/`)
| File | Printer | Setting |
|---|---|---|
| `stencil-00um.stl`, `-30um`, `-60um` | Saturn (resin) | flat on the plate, no supports, layer 0.03 or 0.02 mm. Sheet 0.12 mm with a 1.5 mm rim |
| `holder.stl` | H2D (filament) | for the resin stencil: four pins. Flat, no supports, layer 0.1 mm |
| `holder-steel.stl` | H2D (filament) | for a steel stencil: no pins, the sheet lies flat on the board. Same settings |

- **Measure the board first**: pocket 1.4 mm deep for boards of 1.5 to 1.76 mm (JLCPCB delivers 1.44 to 1.76). Thinner: set `depth` to thickness minus 0.1.
- Resin grows into small openings. The three versions have openings 0, 0.03 and 0.06 mm wider on each side. Print all three in one go and take the one whose U1 openings measure closest to
  0.23 mm; the bars between them must be unbroken. Few bottom layers with short exposure, or the slicer's bottom compensation: the whole sheet is only 4 to 6 layers.
- One opening per pad, 44 in all. U1's centre pad has four windows, as in TI's stencil drawing; its side fingers get no paste (0.17 mm bars would break), otherwise the same.
- Other sizes: change `t`, `comp`, `pin` in `stencil.scad` or `depth`, `gap`, `pins` in `holder.scad` (OpenSCAD). The board must stand out of the holder, or the stencil rests on the holder.
- Alignment openings of 2.2 mm exactly on the screw holes (footprint `Stencil_Hole_2.2mm`, paste layer only; no copper, no mask, board unchanged). Four in the paste layer; three in the resin stencil,
  the fourth would lie outside its rim.
- `stencil.py` checks area ratio 0.66 or more, alignment openings against the screw holes, and compares the finished STL with the paste layer, and the height of both holders.

### Steel stencil instead (optional, JLCPCB, same order as the boards)
Non-framework, customized size 100 x 100 mm (small, so it can go in the parcel of the boards), top side, 0.12 mm, **Fiducials: Etched Through**. Polishing: electropolishing is "ideal for ICs of 0.5 mm pitch or less" (jlcpcb.com/capabilities/pcb-stencil-manufacturing), U1 has 0.5; useful, not needed (area ratio 0.75, 0.66 wanted). JLCPCB makes fiducials only if the option is chosen *and* they are in the file
(jlcpcb.com/help/article/instructions-for-stencil-order, 2026-12-31); here they are in `F_Paste.gbr`. Remark: "Follow the paste layer 1:1, including the four 2.2 mm round alignment holes. Ignore differences to the mask layer."
Without it they change openings to their own standard and ask about pads without paste (same page). Check the production file: 44 openings and 4 round holes. Not stated by JLCPCB: on which layer they expect fiducials.

## Assembly
1. Board into the holder, stencil over the four pins. Steel: use `holder-steel.stl`, lay the sheet on by the alignment openings (the edge of each screw hole must look the same all around; opening and hole are the same size), then tape one edge down as a hinge. Look through the openings of U1: pads centred. U1 decides, the holes are for finding the place.
   Cover the alignment openings with tape before pasting, or paste goes into the screw holes.
   Paste with powder type 4 or finer, one pass with a flat card, lift straight up. Bad print: wipe off and repeat.
   Card: cut to about 30 mm wide (38 mm are free between the pins), pull it along the board.
   **Take the board out of the holder now** (push through the large hole from below). The holder is plastic: it must not go into the oven.
2. Place R1, R2, C1 to C6, D1 (either way round), L1, U1 (pin 1 at the dot, towards L1), J3 last, pressed down into its slots.
3. Reflow by the profile of the paste. J3 stands 260 C for 10 s (its drawing).
4. Look at U1 from both sides with a magnifier. Bridge: flux and braid. Little room: C1 and C3 are 0.45 mm away, take them off if braid does not reach.
   **Always** add solder at the left fingers of the centre pad with a fine tip until it flows in: the five holes under the chip can swallow the paste.
   **Always** fill the four peg slots of J3 from below: the pegs end inside the board and paste alone fills about a seventh.
5. Measure before power: no short from VIN (the end of D1 beside R1) to GND, nor from 5V (square pin of JP1) to GND.
6. C7 (long leg in the square pad, "+"), JP1. Without the Pico and with JP1 open: USB-C in, **4.95 to 5.25 V** between JP1's square pin and GND. Nothing on VBUS.
7. Second rows J1 / J2, if wanted. Then the Pico on two 20-pin headers, its micro-USB at "USB THIS END". M2 screws: head 3.8 mm or less, nut below.
8. Close JP1, power on: 5 V on VBUS, 3.3 V on 3V3.

## Programming
| | JP1 | Pico's micro-USB |
|---|---|---|
| Use as host | closed | OTG adapter and USB device |
| Program from a computer | **open** | computer; hold BOOTSEL while plugging in |
| Program by SWD | closed | stays as it is |

Change JP1 with both cables unplugged.

## Build
From `boards/pico-usb-host/hw`: `./tools/build.sh` (under a minute). Must end with `BUILD OK`, ERC 0 and three zeros from DRC. The image must exist, see `../../docker/README.md`.

| Tool | Origin |
|---|---|
| `design.py`, `gen_pcb.py`, `stencil.py` | new |
| `modfp.py`, `prep_lib.py`, `gen_sch.py`, `checks.py`, `export.sh`, `build.sh`, `pics.sh`, `proj.py`, `mkpro.py` | adapted from `boards/usb-c-pd` |
| `sexp.py`, `symlib.py`, `check_netlist.py`, `drc.sh`, `sch.sh` | unchanged from `boards/usb-c-pd` |

## Decisions
| # | Date | Decision | Reason |
|---|---|---|---|
| D1 | 2026-12-31 | USB-C at 5 V only, no Power Delivery | 4.6 W needs no more |
| D2 | 2026-12-31 | JP1 between U1 and VBUS | To program over USB from a computer, the computer feeds VBUS: two sources against each other. JP1 open = PROG, closed = HOST. A diode would take 0.3 V or more from the USB device |
| D3 | 2026-12-31 | C7 on the U1 side of JP1 | With JP1 open the computer does not have to charge it |
| D5 | 2026-12-31 | Second row of holes beside each Pico row, 3.81 mm outside | GPIO stays reachable with the Pico fitted. At 2.54 a socket would hit the edge of the Pico |
| D9 | 2026-12-31 | Routing by fixed tracks and areas in `gen_pcb.py`. If a router is ever needed it is C, C++ or Rust | language: user, 2026-12-31 |
| D10 | 2026-12-31 | TPS63061, and all surface-mount parts on the top, 0805 or larger | R7, R8; table above. Approved by the user 2026-12-31 |
| D11 | 2026-12-31 | Stencil in resin with one opening per pad, holder in filament | The resin printer has 0.014 x 0.019 mm pixels (elegoo.com); a 0.4 mm nozzle cannot make 0.23 mm openings |
| D12 | 2026-12-31 | Input capacitance 2 x 22 uF at the socket although USB 2.0 7.2.4.1 allows a device 10 uF at plug-in | TI asks for 20 uF, and the parts lose half at 5 V. Meant for a charger, not for a computer port |
| D13 | 2026-12-31 | Alignment openings in the stencil on the four screw holes, 2.2 mm | user, 2026-12-31. As pads, not drawn circles: a pad is one flash in the gerber, KiCad writes a filled circle as an arc |

D1 to D5: approved with rev A, kept. D4, D6 to D8 of rev A concerned the modules and their screws: dropped.

## Review rounds
Five reviewers of `~/agents/tasks/pcb-review.md`. Reports: `../../docs/reviews/pico-usb-host/`. L layout, P parts, S schematic, T traces, B substitutions.

**Round 1** (2026-12-31, rev A with modules): L, P, T, B finished without MUST-FIX; S was stopped when the user changed the design. Kept from it: screw head 3.8 mm or less, no via under pin names, real currents in `checks.py`.

**Round 2** (2026-12-31, rev B): 0 MUST-FIX.
| # | Finding | By | Change |
|---|---|---|---|
| 1 | Mask strips 0.05 at the fingers of U1, 0.10 to the centre pad; limit 0.10 | P, L, T | mask margin 0 on the centre pad, now 0.12 or more; check added |
| 2 | Ground of C3, C5 stopped 0.04 mm before pin 7, long way back | L | track to pin 7, three vias; check added |
| 3 | Holder 1.5 mm deep, a 1.44 mm board would sit too low | P | 1.4 mm, "measure first" |
| 4 | "D1 bar towards J3" can be read wrong, reversed D1 shorts the charger | S, P, L | text; diode test before power |
| 5 | SMAJ5.0A stand-off below the highest charger voltage | S | SMAJ6.0A |
| 6 | C7 had no stock | P, B | Rubycon C338177 |
| 7 | Holes in the centre pad can take the solder; pegs of J3 hardly filled by paste | L, P, T | fixed soldering steps with the iron |
| 8 | Silkscreen 0.11 to 0.13 mm from mask openings | T | JP1, C3, C5, "C6" moved |
| 9 | Screws beside J3 and a jumper part missing in the list; temperature too optimistic | P, B, L | text |
| 10 | No record of round 1 | S | this section |

**Round 3** (2026-12-31, after the changes of round 2): 0 MUST-FIX. All changes of round 2 confirmed.
| # | Finding | By | Change |
|---|---|---|---|
| 1 | The track of round 2 leads output current through pin 7, the control ground | S (remove), L (keep, record) | removed, no-fill area; the three vias stay. Follows the datasheet |
| 2 | The new C3 check passes the faulty board of round 2 | L, T | new checks: three vias, pin 7 free. Tried on the boards of rounds 2 and 3: both fail |
| 3 | Bidirectional D1 cannot be fitted wrong | B | SMAJ6.0CA |
| 4 | Text: holder out before the oven, size of the card | P | assembly step 1 |
| 5 | Stock is JLCPCB's, LCSC sells minimum quantities; J3 second source has a ground pin limit | B | text |

**Round 4** (2026-12-31, after the changes of round 3): 0 MUST-FIX, 0 SHOULD-FIX. All changes of round 3 confirmed.
| # | Finding | By | Change |
|---|---|---|---|
| 1 | The pin 7 check does not see a track | S, L, T | tracks forbidden in the area, DRC reports them (tried with the old track) |
| 2 | C1, C2: only about 10 uF left at 5 V, TI asks for 20 | B | 22 uF, same pads |
| 3 | LCSC minimum quantity of D1, total price | P, B | text |

Commit 8dd7a5d holds these three changes. Its order files have the same objects as those of round 4; dates and the order of writing differ (compared 2026-12-31).

**Round 5** (2026-12-31, after round 4's changes and the alignment openings D13): 0 MUST-FIX. Board without findings; changes of round 4 confirmed. Against 8dd7a5d only the paste layer differs: 48 flashes instead of 44 (main agent, L, T).
| # | Finding | By | Change |
|---|---|---|---|
| 1 | SHOULD-FIX: a steel stencil cannot lie flat, the pins of the holder stand 1.2 mm above a 1.6 mm board | S, P, L, T | `holder-steel.stl` without pins; `stencil.py` checks the height |
| 2 | README sentence on unchanged order files out of date | S, L, B | text |
| 3 | Polishing option of the steel stencil not named | S, P, T | text |
| 4 | "Must show the whole screw hole": hole tolerance can hide 0.065 mm | P | text |

Changed after round 5, **not re-reviewed**: the four rows above. They touch the second holder and text only, no board or stencil file.

Accepted without change: C7 could be four 100 uF ceramics (B, SUSPECTED, not recommended by the reviewer): new layout, and C7 is cheap and in stock.

Accepted without change: little room for braid at U1 (L, P), because short paths of C1 and C3 matter more. Filled and capped vias (T): costs extra, TI's own pattern has open ones.

## Limits in use
- JP1 must be open before a computer is plugged into the Pico. With SWD programming it can stay closed.
- The family's 4-pin output connector is not on this board; the 5 V goes to the Pico.

## Open items
- Order the board and parts (user).
- Pico W / 2 W instead of the Pico: their antenna would sit above copper.

## Cannot be closed without hardware
- Whether the stencil prints and releases paste cleanly at U1: try it on paper first.
- Temperature of U1 at 1 A (calculated: about 0.6 W, at least 30 C above the room with TI's 48.7 C/W, which is for TI's test board).
- 5 V at the USB device at 0.5 A, through the Pico and the OTG adapter.
- Real consumption with the user's firmware and USB device.

## Sources (read 2026-12-31)
- datasheets.raspberrypi.com: Pico, Pico 2, Pico W, Pico 2 W, RM2 datasheets
- TI TPS6306x SLVSA92C, TPS63070 SLVSC58B, TPS5516x-Q1 SLVSD46A
- USB 2.0 specification, usb.org, usb_20_20240604.zip
- HRO TYPE-C-31-M-17 drawing, cjiang FNR datasheet: datasheet.lcsc.com, by part number
- TI land pattern and stencil: SLVSA92C, drawings 4207383/E, 4210391-5/Q, 4210390-5/K
- Stock, prices, D1 and C7 figures: JLCPCB parts API. Board limits: jlcpcb.com/capabilities/pcb-capabilities
- Printer: elegoo.com, Saturn 4 Ultra 16K. Printed stencils at 0.5 mm pitch: hackaday.com 2020-03-27 (worked with a few defects); 0.12 mm resin sheet: hackaday.io/neotje (flexible, sticks a little)
